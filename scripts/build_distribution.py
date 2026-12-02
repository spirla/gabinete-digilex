#!/usr/bin/env python3
"""Materializa distribuições isoladas do gabinete a partir de uma allowlist."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path, PurePosixPath
from typing import Any, Dict, List, Mapping, Sequence, Tuple


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_INVENTORY = PROJECT_ROOT / "docs" / "runtime-inventory.json"
SUPPORTED_TARGETS = ("codex", "claude", "cursor", "antigravity")
MARKDOWN_LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\n]+)\)")
BACKTICK_PATH = re.compile(r"`([^`\n]+)`")
PRIVATE_NAMES = {
    ".env", ".env.local", "credentials.json", "cookies.json", "secrets.json",
    "tokens.json", "private-key.pem",
}
PRIVATE_FRAGMENTS = ("credential", "secret", "private-key", "access-token", "refresh-token")


class DistributionError(RuntimeError):
    """Falha fechada de inventário ou materialização."""


def _sha256(conteudo: bytes) -> str:
    return hashlib.sha256(conteudo).hexdigest()


def _caminho_seguro(valor: Any, papel: str) -> str:
    if not isinstance(valor, str) or not valor or "\\" in valor or "\x00" in valor:
        raise DistributionError(f"caminho {papel} inseguro: {valor!r}")
    caminho = PurePosixPath(valor)
    if caminho.is_absolute() or any(parte in ("", ".", "..") for parte in caminho.parts):
        raise DistributionError(f"caminho {papel} inseguro: {valor!r}")
    return caminho.as_posix()


def _lista_de_caminhos(valor: Any, campo: str) -> List[str]:
    if not isinstance(valor, list) or not all(isinstance(item, str) for item in valor):
        raise DistributionError(f"{campo} deve ser uma lista de caminhos")
    return [_caminho_seguro(item, campo) for item in valor]


def _privado(relativo: str) -> bool:
    partes = [parte.lower() for parte in PurePosixPath(relativo).parts]
    texto = relativo.lower()
    return any(parte in PRIVATE_NAMES for parte in partes) or any(
        fragmento in texto for fragmento in PRIVATE_FRAGMENTS
    )


def _ler_inventario(caminho: Path) -> Tuple[Mapping[str, Any], bytes]:
    try:
        bruto = caminho.read_bytes()
        dados = json.loads(bruto.decode("utf-8"))
    except FileNotFoundError as erro:
        raise DistributionError(f"inventário ausente: {caminho}") from erro
    except (UnicodeDecodeError, json.JSONDecodeError) as erro:
        raise DistributionError(f"inventário JSON inválido: {caminho}") from erro
    if not isinstance(dados, dict) or dados.get("schema_version") != 1:
        raise DistributionError("schema de inventário incompatível")
    if dados.get("package_name") != "gabinete-digilex" or not re.fullmatch(r"\d+\.\d+\.\d+", str(dados.get("plugin_version", ""))):
        raise DistributionError("inventário deve declarar gabinete e versão semântica válida")
    return dados, bruto


def _especificacao_alvo(inventario: Mapping[str, Any], alvo: str) -> Mapping[str, Any]:
    alvos = inventario.get("targets")
    if not isinstance(alvos, dict) or alvo not in alvos or not isinstance(alvos[alvo], dict):
        raise DistributionError(f"alvo incompatível: {alvo}")
    return alvos[alvo]


def _mapeamento_adicional(valor: Any, alvo: str) -> List[Tuple[str, str]]:
    if valor is None:
        return []
    if not isinstance(valor, list):
        raise DistributionError(f"additional_files de {alvo} deve ser uma lista")
    resultado: List[Tuple[str, str]] = []
    for item in valor:
        if not isinstance(item, dict):
            raise DistributionError(f"additional_files de {alvo} contém item inválido")
        resultado.append((
            _caminho_seguro(item.get("source"), f"origem adicional de {alvo}"),
            _caminho_seguro(item.get("destination"), f"destino adicional de {alvo}"),
        ))
    return resultado


def _plano(inventario: Mapping[str, Any], alvo: str) -> List[Tuple[str, str]]:
    plano = [(item, item) for item in _lista_de_caminhos(
        inventario.get("common_runtime_files"), "common_runtime_files")]
    spec = _especificacao_alvo(inventario, alvo)
    plano.extend([
        (
            _caminho_seguro(spec.get("manifest_source"), f"manifesto de {alvo}"),
            _caminho_seguro(spec.get("manifest_destination"), f"destino do manifesto de {alvo}"),
        ),
        (
            _caminho_seguro(spec.get("adapter_source"), f"adaptador de {alvo}"),
            _caminho_seguro(spec.get("adapter_destination"), f"destino do adaptador de {alvo}"),
        ),
    ])
    plano.extend(_mapeamento_adicional(spec.get("additional_files", []), alvo))
    destinos = [destino for _, destino in plano]
    repetidos = sorted({item for item in destinos if destinos.count(item) > 1})
    if repetidos:
        raise DistributionError(
            "plano tentaria sobrescrever destino: " + ", ".join(repetidos))
    return plano


def _arquivo_fonte(raiz: Path, relativo: str) -> Path:
    atual = raiz
    for parte in PurePosixPath(relativo).parts:
        atual = atual / parte
        if atual.is_symlink():
            raise DistributionError(f"link simbólico rejeitado: {relativo}")
    if not atual.is_file():
        raise DistributionError(f"arquivo runtime ausente: {relativo}")
    try:
        atual.resolve(strict=True).relative_to(raiz)
    except ValueError as erro:
        raise DistributionError(f"arquivo runtime sai da fonte: {relativo}") from erro
    return atual


def _todos_os_arquivos(raiz: Path) -> List[str]:
    encontrados: List[str] = []
    for pasta, nomes_pastas, nomes_arquivos in os.walk(str(raiz), followlinks=False):
        base = Path(pasta)
        for nome in nomes_pastas:
            caminho = base / nome
            if caminho.is_symlink():
                relativo = caminho.relative_to(raiz).as_posix()
                raise DistributionError(f"link simbólico rejeitado: {relativo}")
        for nome in nomes_arquivos:
            caminho = base / nome
            relativo = caminho.relative_to(raiz).as_posix()
            if caminho.is_symlink():
                raise DistributionError(f"link simbólico rejeitado: {relativo}")
            if _privado(relativo):
                raise DistributionError(f"arquivo privado rejeitado: {relativo}")
            encontrados.append(relativo)
    return sorted(encontrados)


def _conferir_fonte_completa(
    raiz: Path,
    inventario: Mapping[str, Any],
    planos: Mapping[str, List[Tuple[str, str]]],
) -> None:
    reconhecidos = {origem for plano in planos.values() for origem, _ in plano}
    exclusoes = inventario.get("source_exclusions")
    if not isinstance(exclusoes, dict):
        raise DistributionError("source_exclusions deve ser um objeto")
    prefixos = _lista_de_caminhos(exclusoes.get("prefixes", []), "source_exclusions.prefixes")
    arquivos = set(_lista_de_caminhos(exclusoes.get("files", []), "source_exclusions.files"))
    for relativo in _todos_os_arquivos(raiz):
        if relativo in reconhecidos or relativo in arquivos:
            continue
        if any(relativo.startswith(prefixo) for prefixo in prefixos):
            continue
        raise DistributionError(f"arquivo não classificado pela allowlist: {relativo}")


def _validar_manifesto(conteudo: bytes, alvo: str, versao: str) -> None:
    try:
        dados = json.loads(conteudo.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as erro:
        raise DistributionError(f"manifesto {alvo} inválido") from erro
    if not isinstance(dados, dict) or dados.get("name") != "gabinete-digilex":
        raise DistributionError(f"manifesto {alvo} não declara o pacote gabinete")
    if dados.get("version") != versao:
        raise DistributionError(f"manifesto {alvo} diverge da versão {versao}")


def _validar_marketplace_claude(conteudo: bytes, versao: str) -> None:
    try:
        dados = json.loads(conteudo.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as erro:
        raise DistributionError("marketplace Claude inválido") from erro
    plugins = dados.get("plugins") if isinstance(dados, dict) else None
    gabinete = [item for item in plugins or [] if isinstance(item, dict) and item.get("name") == "gabinete-digilex"]
    if len(gabinete) != 1 or gabinete[0].get("version") != versao:
        raise DistributionError(f"marketplace Claude diverge da versão {versao}")


def _alvos_relativos(texto: str) -> List[str]:
    alvos: List[str] = []
    for bruto in MARKDOWN_LINK.findall(texto):
        alvo = bruto.strip()
        if alvo.startswith("<") and alvo.endswith(">"):
            alvo = alvo[1:-1]
        alvo = alvo.split("#", 1)[0].split("?", 1)[0].strip()
        if alvo.startswith(("./", "../")):
            alvos.append(alvo)
    for bruto in BACKTICK_PATH.findall(texto):
        alvo = bruto.strip()
        if "<" in alvo or ">" in alvo:
            continue
        if alvo.endswith(".md") and alvo.startswith(("./", "../")):
            alvos.append(alvo)
    return list(dict.fromkeys(alvos))


def _validar_links(pacote: Path) -> None:
    raiz = pacote.resolve()
    for markdown in sorted(pacote.rglob("*.md")):
        for alvo in _alvos_relativos(markdown.read_text(encoding="utf-8")):
            resolvido = (markdown.parent / alvo).resolve()
            try:
                resolvido.relative_to(raiz)
            except ValueError as erro:
                raise DistributionError(
                    f"referência relativa sai do pacote em {markdown}: {alvo}") from erro
            if not resolvido.is_file():
                raise DistributionError(
                    f"referência relativa ausente em {markdown}: {alvo}")


def _recibo(pacote: Path, alvo: str, inventario_hash: str) -> Dict[str, Any]:
    hashes = {
        arquivo.relative_to(pacote).as_posix(): _sha256(arquivo.read_bytes())
        for arquivo in sorted(pacote.rglob("*")) if arquivo.is_file()
    }
    return {
        "schema_version": 1,
        "package_name": "gabinete-digilex",
        "plugin_version": json.loads((pacote / ("plugin.json" if alvo == "antigravity" else f".{alvo}-plugin/plugin.json")).read_text(encoding="utf-8"))["version"],
        "target": alvo,
        "inventory_sha256": inventario_hash,
        "file_count": len(hashes),
        "files": hashes,
        "limits": [
            "O recibo prova composição e hashes locais; não certifica a integração nativa do host.",
            "A construção não instala, ativa, publica nem copia o acervo jurídico.",
        ],
    }


def build_distributions(
    source_root: Path,
    inventory_path: Path,
    output_dir: Path,
    targets: Sequence[str],
) -> Dict[str, int]:
    """Constrói pacotes por host e devolve a contagem de arquivos de cada um."""
    source_root = Path(source_root).resolve(strict=True)
    if not source_root.is_dir():
        raise DistributionError(f"fonte não é diretório: {source_root}")
    inventory_path = Path(inventory_path).resolve(strict=True)
    output_dir = Path(output_dir)
    if output_dir.exists() or output_dir.is_symlink():
        raise DistributionError(f"diretório de saída já existe: {output_dir}")
    if not targets or len(set(targets)) != len(targets):
        raise DistributionError("seleção de alvos vazia ou repetida")
    desconhecidos = sorted(set(targets) - set(SUPPORTED_TARGETS))
    if desconhecidos:
        raise DistributionError("alvo incompatível: " + ", ".join(desconhecidos))

    inventario, inventario_bytes = _ler_inventario(inventory_path)
    alvos_declarados = inventario.get("targets")
    if not isinstance(alvos_declarados, dict):
        raise DistributionError("targets deve ser um objeto")
    if set(alvos_declarados) != set(SUPPORTED_TARGETS):
        raise DistributionError("inventário deve declarar codex, claude, cursor e antigravity")
    planos = {alvo: _plano(inventario, alvo) for alvo in targets}
    # Usa todos os alvos declarados para distinguir controles de build de arquivos esquecidos.
    planos_declarados = {alvo: _plano(inventario, alvo) for alvo in alvos_declarados}
    _conferir_fonte_completa(source_root, inventario, planos_declarados)

    conteudos: Dict[str, bytes] = {}
    for plano in planos.values():
        for origem, _ in plano:
            if origem not in conteudos:
                conteudos[origem] = _arquivo_fonte(source_root, origem).read_bytes()
    for alvo in targets:
        manifesto = _caminho_seguro(
            _especificacao_alvo(inventario, alvo).get("manifest_source"),
            f"manifesto de {alvo}",
        )
        _validar_manifesto(conteudos[manifesto], alvo, str(inventario["plugin_version"]))
        if alvo == "claude":
            marketplace = ".claude-plugin/marketplace.json"
            if marketplace not in conteudos:
                raise DistributionError("marketplace Claude ausente do plano")
            _validar_marketplace_claude(
                conteudos[marketplace], str(inventario["plugin_version"]))

    output_dir.parent.mkdir(parents=True, exist_ok=True)
    estagio = Path(tempfile.mkdtemp(prefix=".gabinete-build-", dir=str(output_dir.parent)))
    contagens: Dict[str, int] = {}
    try:
        for alvo in targets:
            pacote = estagio / alvo / "gabinete-digilex"
            for origem, destino in planos[alvo]:
                caminho = pacote.joinpath(*PurePosixPath(destino).parts)
                caminho.parent.mkdir(parents=True, exist_ok=True)
                caminho.write_bytes(conteudos[origem])
            _validar_links(pacote)
            recibo = _recibo(pacote, alvo, _sha256(inventario_bytes))
            recibo_path = estagio / "receipts" / f"{alvo}.json"
            recibo_path.parent.mkdir(parents=True, exist_ok=True)
            recibo_path.write_text(
                json.dumps(recibo, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
            contagens[alvo] = int(recibo["file_count"])
        os.replace(str(estagio), str(output_dir))
    except Exception:
        shutil.rmtree(str(estagio), ignore_errors=True)
        raise
    return contagens


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Constrói pacotes gabinete isolados para Codex, Claude, Cursor e Antigravity.")
    parser.add_argument("--source-root", type=Path, default=PROJECT_ROOT)
    parser.add_argument("--inventory", type=Path, default=DEFAULT_INVENTORY)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--target", action="append")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(sys.argv[1:] if argv is None else argv)
    try:
        contagens = build_distributions(
            args.source_root,
            args.inventory,
            args.output_dir,
            tuple(args.target or ("codex", "claude", "cursor", "antigravity")),
        )
    except DistributionError as erro:
        print(f"ERRO: {erro}", file=sys.stderr)
        return 1
    for alvo, total in sorted(contagens.items()):
        print(f"{alvo}: {total} arquivos; recibo em receipts/{alvo}.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
