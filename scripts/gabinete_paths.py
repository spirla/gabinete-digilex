"""Resolve a raiz operacional do gabinete (GABINETE_ROOT).

A raiz é a pasta do acervo do gabinete (Entregas/, biblioteca-modelos/,
legislacao/, …). Num clone de repositório do acervo, é a raiz do clone; num vault,
pode ser uma subpasta como ``…/02 - Magistratura``.

Ordem de resolução:
1. ``$GABINETE_ROOT`` se existir e for diretório;
2. ``git rev-parse --show-toplevel`` quando o topo já contém ``plugin-gabinete/``;
3. ancestral de ``plugin-gabinete/`` (este arquivo vive em ``plugin-gabinete/scripts/``);
4. caminho gravado em ``~/.config/gabinete/raiz`` pela skill ``configurar-gabinete``.
"""
from __future__ import annotations

import os
import subprocess
from pathlib import Path

ARQUIVO_DA_RAIZ = Path.home() / ".config" / "gabinete" / "raiz"


def raiz_configurada() -> Path | None:
    """Raiz gravada pela configuração, ou None quando não há ou não é diretório."""
    try:
        texto = ARQUIVO_DA_RAIZ.read_text(encoding="utf-8").strip()
    except OSError:
        return None
    if not texto:
        return None
    candidato = Path(texto).expanduser()
    return candidato.resolve() if candidato.is_dir() else None


def _parece_raiz(caminho: Path) -> bool:
    return (caminho / "plugin-gabinete").is_dir() and (
        (caminho / "biblioteca-modelos").is_dir()
        or (caminho / "Entregas").exists()
        or (caminho / "legislacao").is_dir()
    )


def gabinete_root(inicio: Path | None = None) -> Path:
    env = os.environ.get("GABINETE_ROOT")
    if env:
        candidato = Path(env).expanduser().resolve()
        if candidato.is_dir():
            return candidato
        raise FileNotFoundError(f"GABINETE_ROOT não é diretório: {candidato}")

    if inicio is None:
        inicio = Path(__file__).resolve()

    try:
        topo = subprocess.check_output(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=str(inicio if inicio.is_dir() else inicio.parent),
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
        git_root = Path(topo).resolve()
        if _parece_raiz(git_root):
            return git_root
        nested = git_root / "02 - Magistratura"
        if _parece_raiz(nested):
            return nested
    except (subprocess.CalledProcessError, FileNotFoundError, OSError):
        pass

    aqui = Path(__file__).resolve().parent  # scripts/
    plugin = aqui.parent  # plugin-gabinete/
    candidato = plugin.parent
    if _parece_raiz(candidato):
        return candidato

    configurada = raiz_configurada()
    if configurada is not None:
        return configurada

    raise FileNotFoundError(
        "Não foi possível resolver a raiz do gabinete. Rode a skill configurar-gabinete, "
        f"exporte GABINETE_ROOT ou grave o caminho em {ARQUIVO_DA_RAIZ}."
    )


def entregas_dir(cnj: str | None = None) -> Path:
    base = gabinete_root() / "Entregas"
    return base / cnj if cnj else base


def plugin_dir() -> Path:
    return gabinete_root() / "plugin-gabinete"


def em_nuvem() -> bool:
    """Ambiente de clone/CI: declarado por GABINETE_CLOUD ou sem raiz configurada na máquina."""
    if os.environ.get("GABINETE_CLOUD", "").strip() in {"1", "true", "yes"}:
        return True
    return not os.environ.get("GABINETE_ROOT") and raiz_configurada() is None


__all__ = ["gabinete_root", "raiz_configurada", "entregas_dir", "plugin_dir", "em_nuvem"]
