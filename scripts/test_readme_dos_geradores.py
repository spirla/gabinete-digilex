"""Coerência entre a skill e os README: conferir antes de sincronizar.

O bootstrap não deve publicar uma referência a uma etapa removida da skill.
Os README legados continuam sujeitos à mesma separação entre geração e espelho.
"""

import os
import re
from pathlib import Path

import pytest

from bootstrap_materia import GERADOR_README

RAIZ = Path(__file__).resolve().parent.parent
VAULT = Path(os.environ.get("GABINETE_TEST_VAULT", str(RAIZ.parent.parent)))
BIBLIOTECA = VAULT / "02 - Magistratura" / "biblioteca-modelos"
SKILL = RAIZ / "skills" / "gabinete-criar-modelo" / "SKILL.md"

SECAO = "Por que `gerar.sh` não é o caminho padrão"


def _readme(caminho):
    assert caminho.is_file(), caminho
    return caminho.read_text(encoding="utf-8")


TEXTOS = {
    "mandados-de-seguranca": lambda: _readme(
        BIBLIOTECA / "mandados-de-seguranca" / "_gerador" / "README.md"),
    "previdenciario": lambda: _readme(
        BIBLIOTECA / "previdenciario" / "_gerador" / "README.md"),
    "template-do-bootstrap": lambda: GERADOR_README,
}


def _primeiro_bloco_de_uso(texto):
    """O bloco de comandos logo abaixo de `## Uso` — o que o leitor apressado copia."""
    depois = texto.split("\n## Uso", 1)
    assert len(depois) == 2, "README sem seção `## Uso`"
    blocos = re.findall(r"```bash\n(.*?)```", depois[1], flags=re.DOTALL)
    assert blocos, "seção `## Uso` sem bloco de comandos"
    return blocos[0]


@pytest.mark.parametrize("materia", sorted(TEXTOS))
def test_o_uso_recomendado_e_a_geracao_filtrada(materia):
    bloco = _primeiro_bloco_de_uso(TEXTOS[materia]())
    assert "gerar.sh" not in bloco, f"{materia}: `gerar.sh` de volta ao bloco de uso"
    assert "TRECHO DO NOME" in bloco, f"{materia}: o bloco de uso não gera pelo filtro"
    assert "genall.js" in bloco and "gen-decisoes.js" in bloco, materia


@pytest.mark.parametrize("materia", sorted(TEXTOS))
def test_o_readme_registra_por_que_gerar_sh_nao_e_o_padrao(materia):
    texto = TEXTOS[materia]()
    assert SECAO in texto, f"{materia}: falta a seção que registra o motivo"
    corpo = texto.split(SECAO, 1)[1].split("\n## ", 1)[0]
    assert "gabinete-criar-modelo" in corpo, f"{materia}: o motivo não aponta a skill que recusa"
    assert "veredito" in corpo, f"{materia}: falta explicar a conferência anterior ao espelho"
    if materia == "template-do-bootstrap":
        assert "passo 12" not in corpo
        for titulo in re.findall(r"`(#+ [^`]+)`", corpo):
            assert titulo in _readme(SKILL).splitlines(), titulo


def test_a_skill_continua_recusando_o_gerar_sh():
    """As duas pontas precisam dizer o mesmo: soltar uma delas reabre a contradição."""
    texto = _readme(SKILL)
    assert "`_gerador/gerar.sh`" in texto
    assert "não serve como atalho" in texto
