"""Confere o pacote do gabinete e, quando configurado, suas integrações externas.

Uso:
    python3 checar_plugin.py [raiz-do-pacote] [--vault RAIZ] [--roteadores] [--wrappers]

Sem ``--vault`` a checagem certifica apenas a estrutura autocontida do pacote e declara essa
limitação. A raiz do vault nunca é inferida da posição do pacote instalado.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


NOME_VALIDO = re.compile(r"^[a-z0-9-]+$")
LINK_MARKDOWN = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\n]+)\)")
TRECHO_ENTRE_CRASES = re.compile(r"`([^`\n]+)`")
CITACAO_DE_SKILL = re.compile(r"^(?:([a-z0-9-]+):)?([a-z0-9-]+)$")
CAMINHO_VAULT = re.compile(r"^(?:0\d|99) - .+\.md$")
MATERIA_NO_ROTEADOR = re.compile(
    r"\.\./\.\./plugin-gabinete/skills/orientacoes-judiciais/referencias/materia-[a-z0-9-]+\.md")
HOST_MANIFESTS = (
    Path(".claude-plugin/plugin.json"),
    Path(".codex-plugin/plugin.json"),
    Path(".cursor-plugin/plugin.json"),
    Path(".antigravity-plugin/plugin.json"),
    Path("plugin.json"),
)

PALAVRA_DA_MODALIDADE = {
    "analisar-processo": "análise",
    "mapa-de-provas": "provas",
    "mapa-de-provas-criminal": "criminais",
    "mapa-de-provas-rural": "segurado especial",
    "assessor": "plantão",
    "auditar-modelos": "auditoria",
    "coletar-norma": "norma",
    "configurar-gabinete": "configuração",
    "criar-modelo": "modelo",
    "escrever-prosa": "prosa",
    "minutar": "minuta",
    "minutar-criminal": "dosimetria",
    "parecer": "parecer",
    "pesquisar-tema": "pesquisa",
    "preparar-audiencia": "audiência",
    "preparar-audiencia-rural": "rurais",
    "refinar-juridico": "refinamento de rotinas",
    "relatorio-processual": "relatório",
    "revisar-minuta": "revisão",
    "orientacoes-judiciais": "orientações",
}


def ler_frontmatter(texto: str) -> dict[str, str] | None:
    """Lê os escalares usados pelas skills, inclusive ``|`` e ``>`` multilinha."""
    if not texto.startswith("---\n"):
        return None
    linhas = texto.splitlines()
    try:
        fim = linhas.index("---", 1)
    except ValueError:
        return None
    campos: dict[str, str] = {}
    i = 1
    while i < fim:
        linha = linhas[i]
        if not linha or linha[0].isspace() or ":" not in linha:
            i += 1
            continue
        chave, valor = linha.split(":", 1)
        chave, valor = chave.strip(), valor.strip()
        if valor in ("|", ">"):
            partes: list[str] = []
            i += 1
            while i < fim and (not linhas[i] or linhas[i][0].isspace()):
                partes.append(linhas[i].strip())
                i += 1
            separador = "\n" if valor == "|" else " "
            campos[chave] = separador.join(partes).strip()
            continue
        campos[chave] = valor.strip('"').strip("'")
        i += 1
    return campos


def _rotulo(arquivo: Path, raiz: Path) -> str:
    try:
        return arquivo.resolve().relative_to(raiz.resolve()).as_posix()
    except ValueError:
        return arquivo.as_posix()


def _alvos_markdown(texto: str) -> list[str]:
    alvos: list[str] = []
    for bruto in LINK_MARKDOWN.findall(texto):
        alvo = bruto.strip()
        if alvo.startswith("<") and alvo.endswith(">"):
            alvo = alvo[1:-1]
        alvo = alvo.split("#", 1)[0].split("?", 1)[0].strip()
        if alvo:
            alvos.append(alvo)
    for trecho in TRECHO_ENTRE_CRASES.findall(texto):
        alvo = trecho.strip()
        if alvo.endswith(".md") and (alvo.startswith(("./", "../")) or CAMINHO_VAULT.match(alvo)):
            alvos.append(alvo)
    return list(dict.fromkeys(alvos))


def _conferir_links(
    arquivo: Path,
    raiz: Path,
    problemas: list[str],
    vault: Path | None,
) -> None:
    texto = arquivo.read_text(encoding="utf-8")
    rotulo = _rotulo(arquivo, raiz)
    raiz_resolvida = raiz.resolve()
    for alvo in _alvos_markdown(texto):
        if alvo.startswith(("http://", "https://", "mailto:")):
            continue
        if CAMINHO_VAULT.match(alvo):
            if vault is not None and not (vault / alvo).resolve().is_file():
                problemas.append(f"{rotulo}: caminho externo inexistente -> {alvo}")
            continue
        if not alvo.startswith(("./", "../")):
            continue
        resolvido = (arquivo.parent / alvo).resolve()
        try:
            resolvido.relative_to(raiz_resolvida)
        except ValueError:
            problemas.append(f"{rotulo}: referência relativa sai do pacote -> {alvo}")
            continue
        if not resolvido.is_file():
            problemas.append(f"{rotulo}: referência inexistente -> {alvo}")


def _descricoes(dados: object) -> str:
    partes: list[str] = []
    if not isinstance(dados, dict):
        return ""
    for chave in ("description", "shortDescription", "longDescription"):
        if isinstance(dados.get(chave), str):
            partes.append(dados[chave])
    interface = dados.get("interface")
    if isinstance(interface, dict):
        partes.append(_descricoes(interface))
    plugins = dados.get("plugins")
    if isinstance(plugins, list):
        partes.extend(_descricoes(item) for item in plugins)
    return " ".join(partes).lower()


def _modalidades_do_plugin(raiz: Path) -> list[str]:
    pasta = raiz / "skills"
    if not pasta.is_dir():
        return []
    return sorted(p.name for p in pasta.iterdir() if p.is_dir() and (p / "SKILL.md").is_file())


def _ler_json(caminho: Path, problemas: list[str]) -> dict | None:
    try:
        dados = json.loads(caminho.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as erro:
        detalhe = erro.msg if isinstance(erro, json.JSONDecodeError) else str(erro)
        problemas.append(f"{caminho.as_posix()}: JSON inválido ou ilegível ({detalhe})")
        return None
    if not isinstance(dados, dict):
        problemas.append(f"{caminho.as_posix()}: manifesto não é objeto JSON")
        return None
    return dados


def _conferir_manifests(raiz: Path, problemas: list[str]) -> None:
    caminhos = [raiz / relativo for relativo in HOST_MANIFESTS if (raiz / relativo).is_file()]
    if len(caminhos) not in (1, 3, 4):
        problemas.append("o pacote precisa conter um, três ou quatro manifests de host")
    modalidades = _modalidades_do_plugin(raiz)
    for skill in modalidades:
        if skill not in PALAVRA_DA_MODALIDADE:
            problemas.append(f"{skill}: skill sem palavra de vitrine")

    lidos: list[tuple[Path, dict]] = []
    for caminho in caminhos:
        dados = _ler_json(caminho, problemas)
        if dados is not None:
            lidos.append((caminho, dados))
    nomes = {dados.get("name") for _, dados in lidos}
    versoes = {dados.get("version") for _, dados in lidos}
    if len(nomes) > 1 or None in nomes or "" in nomes:
        problemas.append("manifests de host têm nomes divergentes ou vazios")
    if len(versoes) > 1 or None in versoes or "" in versoes:
        problemas.append("manifests de host têm versões divergentes ou vazias")

    marketplace = raiz / ".claude-plugin" / "marketplace.json"
    if marketplace.is_file():
        dados = _ler_json(marketplace, problemas)
        if dados is not None:
            lidos.append((marketplace, dados))
            plugins = dados.get("plugins") or []
            versao_market = plugins[0].get("version") if plugins and isinstance(plugins[0], dict) else None
            if versoes and versao_market not in versoes:
                problemas.append("marketplace e manifests de host têm versões divergentes")

    for caminho, dados in lidos:
        texto = _descricoes(dados)
        for skill in modalidades:
            palavra = PALAVRA_DA_MODALIDADE.get(skill)
            if palavra and palavra.lower() not in texto:
                problemas.append(
                    f"{caminho.relative_to(raiz).as_posix()}: descrição não enumera "
                    f"'{palavra}' ({skill})")


def _conferir_skills(raiz: Path, problemas: list[str], vault: Path | None) -> None:
    pasta = raiz / "skills"
    if not pasta.is_dir():
        problemas.append("skills/: pasta ausente")
        return
    for skill in sorted(p for p in pasta.iterdir() if p.is_dir()):
        entrada = skill / "SKILL.md"
        if not entrada.is_file():
            problemas.append(f"{skill.name}/SKILL.md: ausente")
            continue
        campos = ler_frontmatter(entrada.read_text(encoding="utf-8"))
        if campos is None:
            problemas.append(f"{skill.name}/SKILL.md: frontmatter ausente ou não fechado")
        else:
            nome = campos.get("name", "")
            if not NOME_VALIDO.match(nome):
                problemas.append(f"{skill.name}/SKILL.md: name inválido '{nome}'")
            elif nome != skill.name:
                problemas.append(f"{skill.name}/SKILL.md: name '{nome}' diverge da pasta")
            if not campos.get("description", "").strip():
                problemas.append(f"{skill.name}/SKILL.md: frontmatter sem 'description'")
        for md in sorted(skill.rglob("*.md")):
            _conferir_links(md, raiz, problemas, vault)


def _conferir_referencias(raiz: Path, problemas: list[str], vault: Path | None) -> None:
    pasta = raiz / "referencias"
    if not pasta.is_dir():
        problemas.append("referencias/: pasta ausente")
        return
    for md in sorted(pasta.rglob("*.md")):
        _conferir_links(md, raiz, problemas, vault)
    readme = raiz / "README.md"
    if readme.is_file():
        _conferir_links(readme, raiz, problemas, vault)


def _prefixo_do_plugin(raiz: Path) -> str:
    for relativo in HOST_MANIFESTS:
        caminho = raiz / relativo
        if caminho.is_file():
            try:
                nome = json.loads(caminho.read_text(encoding="utf-8")).get("name")
                return nome if isinstance(nome, str) else ""
            except json.JSONDecodeError:
                return ""
    return ""


def _pastas_de_skill(raiz: Path) -> set[str]:
    pasta = raiz / "skills"
    return {p.name for p in pasta.iterdir() if p.is_dir()} if pasta.is_dir() else set()


def _corpo(texto: str) -> str:
    if not texto.startswith("---"):
        return texto
    fim = texto.find("\n---", 3)
    return texto if fim == -1 else texto[fim + 4:]


def _conferir_invocacoes(raiz: Path, problemas: list[str]) -> None:
    comandos = raiz / "commands"
    if not comandos.is_dir():
        return
    prefixo, skills = _prefixo_do_plugin(raiz), _pastas_de_skill(raiz)
    for md in sorted(comandos.rglob("*.md")):
        invoca = False
        for trecho in TRECHO_ENTRE_CRASES.findall(_corpo(md.read_text(encoding="utf-8"))):
            casamento = CITACAO_DE_SKILL.match(trecho.strip())
            if not casamento:
                continue
            citado, nome = casamento.groups()
            if citado == prefixo and nome in skills:
                invoca = True
            elif nome in skills:
                problemas.append(
                    f"{_rotulo(md, raiz)}: use '{prefixo}:{nome}' para invocar a skill")
        if not invoca:
            problemas.append(f"{_rotulo(md, raiz)}: comando não invoca skill existente")


def _conferir_roteadores(roteadores: list[Path], problemas: list[str]) -> None:
    for pasta in roteadores:
        agents = pasta / "AGENTS.md"
        if not agents.is_file():
            problemas.append(f"{pasta.name}: AGENTS.md ausente")
            continue
        claude = pasta / "CLAUDE.md"
        # O CLAUDE.md que só importa o AGENTS.md serve ao Claude Code e não duplica regra.
        if claude.is_file() and claude.read_text(encoding="utf-8").strip() != "@AGENTS.md":
            problemas.append(f"{pasta.name}: CLAUDE.md paralelo")
        if pasta.name == "assessores-ia":
            continue
        texto = agents.read_text(encoding="utf-8")
        if "## O mínimo que vale mesmo sem skill" in texto:
            problemas.append(f"{pasta.name}/AGENTS.md: duplica regras canônicas")
        if "../../plugin-gabinete/referencias/nucleo-do-gabinete.md" not in texto:
            problemas.append(f"{pasta.name}/AGENTS.md: fallback sem núcleo canônico")
        if not MATERIA_NO_ROTEADOR.search(texto):
            problemas.append(f"{pasta.name}/AGENTS.md: fallback sem referência de matéria")
        if "impedimento real" not in texto or "inacess" not in texto:
            problemas.append(f"{pasta.name}/AGENTS.md: fallback não trata dependência inacessível")


def _conferir_wrappers(wrappers: list[Path], problemas: list[str]) -> None:
    for pasta in wrappers:
        entrada = pasta / "SKILL.md"
        if not entrada.is_file():
            problemas.append(f"{pasta.name}: wrapper sem SKILL.md")
            continue
        texto = entrada.read_text(encoding="utf-8")
        # Os wrappers do vault conservam o prefixo `gabinete-`; as skills o perderam em 3.12.0.
        nome = pasta.name[len("gabinete-"):] if pasta.name.startswith("gabinete-") else pasta.name
        esperado = f"02 - Magistratura/plugin-gabinete/skills/{nome}/SKILL.md"
        if esperado not in texto:
            problemas.append(f"{pasta.name}: wrapper não aponta para a skill canônica")
        tem_impedimento = "impedimento real" in texto or "real impediment" in texto
        tem_inacessivel = "inacess" in texto or "inaccess" in texto
        if not tem_impedimento or not tem_inacessivel:
            problemas.append(f"{pasta.name}: wrapper não trata fonte canônica inacessível")


def roteadores_padrao(vault: Path) -> list[Path]:
    raiz = vault.resolve()
    area = raiz / "02 - Magistratura" / "assessores-ia"
    if not area.is_dir():
        area = raiz / "assessores-ia"
    if not area.is_dir():
        return []
    # Blocos compartilhados e pastas de apoio não são espaços de uma matéria.
    return [area] + sorted(p for p in area.iterdir()
                           if p.is_dir() and not p.name.startswith("_") and p.name != "BLOCOS COMUNS")


def wrappers_padrao(vault: Path) -> list[Path]:
    pasta = vault.resolve() / ".agents" / "skills"
    return sorted(p for p in pasta.glob("gabinete-*") if p.is_dir()) if pasta.is_dir() else []


def verificar(
    raiz: Path,
    roteadores: list[Path] | None = None,
    *,
    vault: Path | None = None,
    wrappers: list[Path] | None = None,
) -> list[str]:
    """Devolve problemas estruturais e, com ``vault``, de referências externas."""
    raiz = Path(raiz).resolve()
    vault = Path(vault).resolve() if vault is not None else None
    problemas: list[str] = []
    _conferir_manifests(raiz, problemas)
    _conferir_skills(raiz, problemas, vault)
    _conferir_referencias(raiz, problemas, vault)
    _conferir_invocacoes(raiz, problemas)
    _conferir_roteadores(roteadores or [], problemas)
    _conferir_wrappers(wrappers or [], problemas)
    return problemas


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Confere o pacote do gabinete.")
    parser.add_argument("raiz", nargs="?", type=Path,
                        default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--vault", type=Path)
    parser.add_argument("--roteadores", action="store_true")
    parser.add_argument("--wrappers", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(sys.argv[1:] if argv is None else argv)
    if (args.roteadores or args.wrappers) and args.vault is None:
        print("--roteadores e --wrappers exigem --vault explícito", file=sys.stderr)
        return 2
    raiz = args.raiz.resolve()
    problemas = verificar(
        raiz,
        roteadores=roteadores_padrao(args.vault) if args.roteadores else [],
        wrappers=wrappers_padrao(args.vault) if args.wrappers else [],
        vault=args.vault,
    )
    for problema in problemas:
        print(problema)
    if problemas:
        print(f"\n{len(problemas)} problema(s).")
        return 1
    if args.vault is None:
        print("Pacote estruturalmente íntegro.")
        print("LIMITAÇÃO: referências externas não certificadas; informe --vault para integrá-las.")
    else:
        print("Pacote íntegro, inclusive referências externas configuradas.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
