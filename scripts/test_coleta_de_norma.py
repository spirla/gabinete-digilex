"""Coerência entre a skill de coleta e o inventariante que ela manda rodar.

A skill descreve o que `inventario.py --adicionar` grava, e o assessor confia nessa
descrição para decidir o que revisar antes de coletar. Descrição e código divergindo, a
revisão que a skill pede recai sobre campo que não é mais o crítico — foi assim que
`min_marcacoes: 0` sobreviveu, documentado como se fosse inevitável.
"""

import os
import re
import types
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
VAULT = Path(os.environ.get("GABINETE_TEST_VAULT", str(RAIZ.parent.parent)))
PARSER = VAULT / "02 - Magistratura" / "legislacao" / "_parser"
INVENTARIO = PARSER / "inventario.py"
README_PARSER = PARSER / "README.md"
SKILL = RAIZ / "skills" / "gabinete-coletar-norma" / "SKILL.md"


def _inventario():
    """Carrega o inventariante pelo caminho: ele mora no vault, fora do plugin.

    Compila a fonte em vez de importar, para o resultado nunca vir de `__pycache__` — o
    valor conferido aqui é uma linha, e edição que não mude o tamanho do arquivo revalida
    o bytecode antigo.
    """
    assert INVENTARIO.is_file(), INVENTARIO
    modulo = types.ModuleType("inventario_legislacao")
    modulo.__file__ = str(INVENTARIO)
    fonte = INVENTARIO.read_text(encoding="utf-8")
    exec(compile(fonte, str(INVENTARIO), "exec"), modulo.__dict__)  # noqa: S102
    return modulo


def test_diploma_novo_nasce_com_a_guarda_de_historico_ligada():
    """`0` desliga a guarda que faz o parser falhar em vez de gravar texto sem histórico."""
    assert _inventario().MIN_MARCACOES_PADRAO == 1


def test_o_padrao_e_o_que_a_entrada_gravada_carrega():
    """Morre se o dicionário voltar a trazer o número solto em vez da constante."""
    fonte = INVENTARIO.read_text(encoding="utf-8")
    assert '"min_marcacoes": MIN_MARCACOES_PADRAO' in fonte, \
        "a entrada gravada deixou de usar a constante"
    assert not re.search(r'"min_marcacoes":\s*\d', fonte), \
        "há número solto: a constante deixaria de valer para a entrada gravada"


@pytest.mark.parametrize("arquivo", [SKILL, README_PARSER], ids=lambda p: p.name)
def test_texto_nao_anuncia_o_padrao_antigo(arquivo):
    """A skill dizia `O inventariante grava min_marcacoes: 0`. Instrução assim sobrevive ao código."""
    assert arquivo.is_file(), arquivo
    texto = arquivo.read_text(encoding="utf-8")
    assert not re.search(r"grava\s+`?min_marcacoes:\s*0", texto), arquivo
    assert "min_marcacoes" in texto


def test_skill_manda_manter_o_piso_e_diz_quando_baixar():
    """Ligar a guarda sem dizer quando desligá-la empurraria o assessor a desligá-la sempre."""
    texto = SKILL.read_text(encoding="utf-8")
    assert "`min_marcacoes: 1`" in texto
    assert "PDF" in texto and "ato de tribunal" in texto


@pytest.mark.parametrize("arquivo", sorted(PARSER.glob("README.md")), ids=lambda p: p.name)
def test_readme_do_parser_chama_python3(arquivo):
    """Mac primário: `python` sem o 3 não existe lá."""
    for linha in arquivo.read_text(encoding="utf-8").splitlines():
        assert not re.search(r"(?<![\w.-])python(?!3)", linha), linha


def test_readme_do_parser_nao_promete_pasta_derivada():
    """O dicionário gravado por `--adicionar` não tem a chave `pasta`."""
    fonte = INVENTARIO.read_text(encoding="utf-8")
    assert '"pasta"' not in fonte, "o inventariante passou a gravar `pasta`: reveja o README"
    texto = README_PARSER.read_text(encoding="utf-8")
    assert "`pasta` **não** é gravado" in texto
