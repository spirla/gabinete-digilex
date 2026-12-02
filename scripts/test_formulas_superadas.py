"""Trava contra fórmula superada.

Cada linha de SUPERADAS é uma redação que o magistrado aposentou, com a regra que vale hoje
em `skills/orientacoes-judiciais/referencias/regras-dos-modelos.md`. Quando uma regra mudar, edite aquele documento e
acrescente aqui a redação antiga: a cópia velha num gerador, num `AGENTS.md` ou numa
referência passa a reprovar o teste, em vez de voltar aos modelos.
"""
import re
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent  # plugin-gabinete
MAGISTRATURA = RAIZ.parent
BIBLIOTECA = MAGISTRATURA / "biblioteca-modelos"

# (padrão, onde procurar, regra vigente)
DOCS = "documentos"  # referências do plugin, skills, AGENTS.md da biblioteca e das matérias
GERADORES = "geradores"  # _gerador/*.js e _comum/*.js
SUPERADAS = [
    (r"NOMEIE-SE advogado dativo pelo sistema AJG", {DOCS, GERADORES}, "dativo: a decisão nomeia (NOMEIO)"),
    (r"dativo nomeado pelo sistema AJG", {DOCS, GERADORES}, "dativo: a decisão nomeia (NOMEIO)"),
    (r"Publique-se\. Registre-se", {GERADORES}, "fecho: Comunique-se. Cumpra-se."),
    (r"É o breve relatório", {GERADORES}, "relatório: nunca 'breve relatório'"),
    (r"REJEITO OS EMBARGOS DE DECLARAÇÃO", {DOCS, GERADORES}, "NEGO PROVIMENTO AOS EMBARGOS DE DECLARAÇÃO (03/11/2026)"),
    (r"indicar outra providência útil", {DOCS, GERADORES}, "indicar providência útil (03/11/2026)"),
    (r"Ficam delegados", {GERADORES}, "fecho: sem delegação à Secretaria"),
    (r"concentra as providências previsíveis", {DOCS}, "um ato por etapa (04/11/2026)"),
    (r"Rótulos amarelos identificam alternativas", {DOCS}, "rótulo e instrução em azul-claro (13/11/2026)"),
    (r"três chaves do PJe", {DOCS}, "classe fixa e duas chaves das partes (13/11/2026)"),
    (r"independe(?:m)? de alvará", {GERADORES}, "não afirmar que o saque independe de alvará (04/11/2026)"),
    (r"defensor dativo[^']*em \[VALOR\]", {GERADORES}, "honorários do dativo no valor máximo da tabela, sem campo de valor"),
    (r"DEFIRO a gratuidade da justiça à [^(]*\(arts\. 98 e 99, § 3º, do CPC\)", {DOCS, GERADORES}, "gratuidade pelo critério da Justiça Federal: art. 98 do CPC e art. 1º, §§ 6º e 8º, da Lei 9.289/1996 (19/11/2026)"),
]

# Mecanismos de `_comum/` que reconhecem a redação antiga para retirá-la na geração.
MECANISMOS = {"dispositivo-formato.js", "fecho-ordinatorio.js", "fecho-relatorio.js"}


def _arquivos(onde):
    if onde == DOCS:
        yield from (RAIZ / "referencias").glob("*.md")
        yield from (RAIZ / "skills").rglob("*.md")
        if BIBLIOTECA.is_dir():
            yield BIBLIOTECA / "AGENTS.md"
            yield from BIBLIOTECA.glob("*/AGENTS.md")
    elif onde == GERADORES and BIBLIOTECA.is_dir():
        yield from BIBLIOTECA.glob("*/_gerador/*.js")
        yield from (a for a in BIBLIOTECA.glob("_comum/*.js") if a.name not in MECANISMOS)


def _ocorrencias(padrao, onde):
    rx = re.compile(padrao)
    for arquivo in _arquivos(onde):
        for n, linha in enumerate(arquivo.read_text(encoding="utf-8").splitlines(), 1):
            if rx.search(linha):
                yield f"{arquivo.relative_to(MAGISTRATURA)}:{n}"


@pytest.mark.parametrize("padrao,escopo,vigente", SUPERADAS, ids=[s[0] for s in SUPERADAS])
def test_formula_superada_nao_volta(padrao, escopo, vigente):
    achados = [o for onde in sorted(escopo) for o in _ocorrencias(padrao, onde)]
    assert not achados, f"fórmula superada ({vigente}) em: " + ", ".join(achados)


def test_regras_dos_modelos_aponta_para_esta_trava():
    assert "test_formulas_superadas.py" in (RAIZ / "skills" / "orientacoes-judiciais" / "referencias" / "regras-dos-modelos.md").read_text(encoding="utf-8")


# Word dos modelos: nada de recurso automático, que não chega ao PJe com a mesma forma (magistrado, 18/11/2026).
WORD_PROIBIDO = {
    "estilo de título ou de parágrafo": re.compile(r'<w:pStyle w:val="(?!Normal")[^"]+"'),
    "lista ou marcador automático": re.compile(r"<w:numPr>"),
    "tabulação": re.compile(r"<w:tab/>"),
    "quebra de página": re.compile(r'<w:br w:type="page"/>'),
}
DATALESS = 0x40000000  # arquivo só na nuvem: não se força o download


def test_word_dos_modelos_sem_recurso_automatico():
    import zipfile
    if not BIBLIOTECA.is_dir():
        pytest.skip("biblioteca fora desta instalação")
    achados = []
    for docx in BIBLIOTECA.glob("*/[SDE]*/*.docx"):
        if getattr(docx.stat(), "st_flags", 0) & DATALESS:
            continue
        xml = zipfile.ZipFile(docx).read("word/document.xml").decode("utf-8", "ignore")
        achados += [f"{docx.relative_to(MAGISTRATURA)} ({nome})" for nome, rx in WORD_PROIBIDO.items() if rx.search(xml)]
    assert not achados, "Word com recurso automático: " + "; ".join(achados[:20])
