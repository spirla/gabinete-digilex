"""O piso de versão do `python3` que o plugin promete rodar.

O README promete que todo comando usa `python3` e não pede instalação nenhuma. No Mac isso é
o 3.9.6 de `/usr/bin/python3`, que vem antes do Homebrew no PATH das sessões de agente.
`Path.write_text(..., newline=...)` entrou em `bootstrap_materia.py` sem que se notasse que o
parâmetro só existe a partir do 3.10: no 3.13 a suíte passava inteira, e no python3 da máquina
32 testes do bootstrap caíam com `TypeError`. O `open(...)` equivalente escreve a mesma coisa
e roda nas duas. Este arquivo é o que faz o erro reaparecer cedo e dizer o que fazer.
"""

import ast
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent
DOCUMENTOS_QUE_PODEM_DECLARAR = (RAIZ.parent / "docs" / "INSTALACAO.md", RAIZ.parent / "README.md")
PISO = "3.9"

# Métodos de `pathlib` que só ganharam `newline=` no 3.10. O `open()` embutido sempre aceitou.
SO_A_PARTIR_DO_310 = {"write_text": "newline", "read_text": "newline"}

SCRIPTS = sorted(RAIZ.glob("*.py"))


@pytest.mark.parametrize("arquivo", SCRIPTS, ids=lambda p: p.name)
def test_nenhum_script_usa_parametro_que_o_piso_nao_tem(arquivo):
    """A chamada passa no 3.13 e explode no 3.9: só quem roda na máquina do magistrado vê cair."""
    arvore = ast.parse(arquivo.read_text(encoding="utf-8"), filename=str(arquivo))
    for chamada in (no for no in ast.walk(arvore) if isinstance(no, ast.Call)):
        if not isinstance(chamada.func, ast.Attribute):
            continue
        proibido = SO_A_PARTIR_DO_310.get(chamada.func.attr)
        if proibido is None:
            continue
        assert proibido not in [kw.arg for kw in chamada.keywords], (
            f"{arquivo.name}:{chamada.lineno}: `{chamada.func.attr}({proibido}=...)` só existe "
            f"do Python 3.10 em diante, e o piso do plugin é o {PISO}. Escreva com "
            f'`with open(caminho, "w", encoding="utf-8", newline="\\n") as f: f.write(...)`.')


def test_documentacao_declara_o_piso():
    """Sem a versão escrita na documentação, a próxima chamada de 3.10 entra pela mesma porta."""
    existentes = [d for d in DOCUMENTOS_QUE_PODEM_DECLARAR if d.is_file()]
    assert existentes, DOCUMENTOS_QUE_PODEM_DECLARAR
    assert any(PISO in d.read_text(encoding="utf-8") for d in existentes), (
        f"a documentação de instalação não declara o piso de versão do python3 ({PISO}); "
        f"esperado em um destes: {[d.name for d in existentes]}")
