"""Converte um roteiro de audiência em Markdown para DOCX.

Uso:
    python3 gerar_roteiro_docx.py <entrada.md> <saida.docx>
    python3 gerar_roteiro_docx.py <entrada.md> <saida.docx> --modo caso [--inventario <json>]

Irmão de `gerar_docx.py`, e deliberadamente separado dele. O conversor de minuta
bloqueia colchete residual, porque campo não preenchido em minuta é defeito que não
pode chegar ao PJe. Roteiro de audiência é o contrário: `[AUTOR]`, `[TESTEMUNHA]` e
`[Se de terceiro]` são o próprio instrumento — marcam o que o juiz completa na sala.
Enfraquecer a trava da minuta para acomodar o roteiro tiraria a proteção de onde ela
importa, então o roteiro ganha caminho próprio.

O dialeto do Markdown continua sendo lido uma única vez: este módulo importa
`document_xml()` de `gerar_docx.py` em vez de reinterpretar o texto. O dia em que o
dialeto mudar, os dois conversores mudam juntos.

O template preserva campos entre colchetes e separadores de página. O roteiro de um caso
concreto rejeita resíduos de preenchimento próprios desse produto e, quando recebe inventário,
confere o membership dos `Num.` citados. Essa conferência não lê o documento nem prova teor,
fato, página ou localização.
As travas editoriais de sentença não se aplicam ao roteiro.
"""

from __future__ import annotations

import argparse
import re
import sys
import zipfile
from enum import Enum
from pathlib import Path

from gerar_docx import (CHAVES_PJE, TAG_MARK, ErroDeEntrada, _ler, conferir_inventario,
                        document_xml, ha_colchete_residual)

CONTENT_TYPES = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
    '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
    '<Default Extension="xml" ContentType="application/xml"/>'
    '<Override PartName="/word/document.xml" '
    'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
    "</Types>"
)

RELS = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" '
    'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
    'Target="word/document.xml"/></Relationships>'
)

INSTRUCAO_EDITORIAL_DE_ROTEIRO = re.compile(
    r"^#{1,6}[^\n]*\bSE HOUVER\b|"
    r"\brisque os blocos\b|"
    r"\brepetir (?:as perguntas|os blocos|o roteiro)\b|"
    r"\bum bloco por ponto controvertido\b|"
    r"\bd\.2 a d\.n\b",
    flags=re.IGNORECASE | re.MULTILINE,
)


class ModoRoteiro(str, Enum):
    """Tipo do artefato convertido, sem confundir modelo reutilizável com caso preenchido."""

    TEMPLATE = "template"
    CASO = "caso"


def validar_roteiro(markdown: str, modo: ModoRoteiro = ModoRoteiro.TEMPLATE,
                    inventario: Path | None = None) -> list[str]:
    """Devolve resíduos incompatíveis com o tipo declarado do roteiro."""
    if modo is ModoRoteiro.TEMPLATE:
        if inventario is not None:
            raise ErroDeEntrada("--inventario exige --modo caso")
        return []
    bloqueios: list[str] = []
    if TAG_MARK.search(markdown):
        bloqueios.append("há campo <mark> não preenchido no roteiro do caso")
    if any(chave in markdown for chave in CHAVES_PJE):
        bloqueios.append("há chave automática do PJe não substituída no roteiro do caso")
    if ha_colchete_residual(markdown):
        bloqueios.append("há campo entre colchetes não preenchido no roteiro do caso")
    if INSTRUCAO_EDITORIAL_DE_ROTEIRO.search(markdown):
        bloqueios.append("há instrução editorial do template no roteiro do caso")
    if inventario is not None:
        bloqueios.extend(conferir_inventario(markdown, inventario))
    return bloqueios


def isolar_itens(markdown: str) -> str:
    """Põe cada item numerado em parágrafo próprio.

    O dialeto do gabinete junta linhas consecutivas num só parágrafo, que é o certo
    para a prosa de uma minuta e o errado para um roteiro: colados, os itens viram um
    bloco corrido que ninguém consegue seguir lendo em voz alta na sala. Aqui se
    insere a linha em branco que o dialeto exige para separar parágrafos, sem obrigar
    o autor a escrever o Markdown com um vão entre cada pergunta.
    """
    linhas = markdown.replace("\r\n", "\n").split("\n")
    saida: list[str] = []
    for i, linha in enumerate(linhas):
        saida.append(linha)
        e_item = re.match(r"^\d+\.\s+", linha) is not None
        proxima = linhas[i + 1] if i + 1 < len(linhas) else ""
        if e_item and proxima.strip():
            saida.append("")
    return "\n".join(saida)


QUEBRA_DE_PAGINA = '<w:p><w:r><w:br w:type="page"/></w:r></w:p>'


def quebrar_paginas(xml: str) -> str:
    """Troca o parágrafo `---` por quebra de página.

    O roteiro tem partes que se lêem em momentos diferentes — o relatório antes da
    sessão, o roteiro na sala, o anexo só quando o caso pede — e emendadas na mesma
    página elas se atrapalham. O dialeto do gabinete não conhece quebra de página,
    porque minuta não tem: numa peça, quebra manual desloca texto quando o conteúdo
    acima muda de tamanho. Aqui a quebra é estrutural, e por isso mora só neste
    conversor.
    """
    padrao = re.compile(
        r"<w:p>(?:(?!</w:p>).)*?<w:t[^>]*>---</w:t>(?:(?!</w:p>).)*?</w:p>", re.S
    )
    return padrao.sub(QUEBRA_DE_PAGINA, xml)


def escrever_roteiro(markdown: str, saida: Path,
                     modo: ModoRoteiro = ModoRoteiro.TEMPLATE,
                     inventario: Path | None = None) -> None:
    """Grava o DOCX do roteiro conforme o tipo declarado."""
    saida = Path(saida)
    bloqueios = validar_roteiro(markdown, modo, inventario)
    if bloqueios:
        raise ValueError("; ".join(bloqueios))
    saida.parent.mkdir(parents=True, exist_ok=True)
    arquivos = {
        "[Content_Types].xml": CONTENT_TYPES,
        "_rels/.rels": RELS,
        "word/document.xml": quebrar_paginas(document_xml(isolar_itens(markdown))),
    }
    with zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as pacote:
        for nome, conteudo in arquivos.items():
            pacote.writestr(nome, conteudo.encode("utf-8"))
    with zipfile.ZipFile(saida) as pacote:
        if "word/document.xml" not in pacote.namelist() or pacote.testzip() is not None:
            raise RuntimeError("o DOCX gerado é inválido")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Gera o DOCX de um roteiro de audiência a partir do Markdown."
    )
    parser.add_argument("entrada", help="arquivo Markdown do roteiro, ou - para a entrada padrão")
    parser.add_argument("saida", type=Path, help="arquivo DOCX a gerar")
    parser.add_argument("--modo", choices=[modo.value for modo in ModoRoteiro],
                        default=ModoRoteiro.TEMPLATE.value,
                        help="template reutilizável (padrão compatível) ou roteiro de caso")
    parser.add_argument("--inventario", type=Path,
                        help="no modo caso, confere se os Num. citados constam do inventário")
    args = parser.parse_args()

    try:
        markdown = _ler(args.entrada)
        escrever_roteiro(
            markdown,
            args.saida,
            modo=ModoRoteiro(args.modo),
            inventario=args.inventario,
        )
    except ErroDeEntrada as erro:
        print(f"ERRO DE ENTRADA: {erro}", file=sys.stderr)
        return 1
    except ValueError as erro:
        for bloqueio in str(erro).split("; "):
            print(f"BLOQUEIO: {bloqueio}", file=sys.stderr)
        return 1
    print(f"gerado: {args.saida}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
