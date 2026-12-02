"""Converte uma minuta Markdown já preenchida em DOCX pronto para assinatura.

Uso:
    python3 gerar_docx.py <entrada|-> <saida.docx> [--inventario <json>]
    python3 gerar_docx.py --validar <entrada|-> [--inventario <json>]

A entrada é a minuta definitiva. O conversor aceita títulos Markdown (## e ###),
negrito (**texto**), parágrafos, citações diretas abertas por `>` e tabelas em pipe. A
trava separa bloqueio de aviso:
bloqueio impede a geração; aviso vai para a saída de erro e a geração segue. Inventário
ausente ou ilegível é erro de entrada, não bloqueio da minuta: sai como `ERRO DE ENTRADA`
em stderr nos dois modos, com o mesmo texto.

Formatação fixa do gabinete: Arial 12, A4, margens de 2 cm, texto justificado,
entrelinha 1,15 e recuo de primeira linha de 1,5 cm. Título e subtítulo são o mesmo parágrafo
de corpo com negrito — sem tamanho próprio, sem alinhamento próprio e com o mesmo recuo —,
como `H()` e `subH()` do gerador dos modelos. A citação direta tem recuo esquerdo de 4 cm,
sem recuo de primeira linha. Só a célula de tabela desce para corpo 10.

Este módulo é o dono do dialeto. `blocos()` e `segmentos()` são a leitura única do Markdown
do gabinete, e `gerar_html.py` — o irmão que produz a pré-visualização — consome as mesmas
duas funções em vez de reinterpretar o texto. Dialeto lido duas vezes é dialeto que diverge:
o dia em que o DOCX e o HTML discordassem sobre o que é tabela, a conferência feita na tela
deixaria de valer para o arquivo colado no PJe.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
import zipfile
from pathlib import Path
from typing import NamedTuple

NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
RNS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"

CHAVES_PJE = (
    "#{processoTrfHome.instance.classeJudicial}",
    "#{processoTrfHome.processoPartePoloAtivoSemAdvogadoStr}",
    "#{processoTrfHome.processoPartePoloPassivoSemAdvogadoStr}",
)
CLICHES = ("crucial", "em conclusão", "em síntese")
NUM_CITADO = re.compile(r"Num\.\s*(\d{4,})")

# Basta a tag aparecer, aberta ou fechada, em qualquer caixa. Preencher o campo é apagar
# `<mark>...</mark>` inteiro, e apagar só metade é erro comum: qualquer metade que sobre
# tem de barrar, senão o placeholder atravessa a trava e chega ao documento assinado.
TAG_MARK = re.compile(r"</?mark\b", flags=re.IGNORECASE)
CAMPO_MARCADO = re.compile(r"<mark\b[^>]*>.*?</mark\s*>", flags=re.IGNORECASE | re.DOTALL)

# Dentro de citação literal, `[...]` ou `[…]` marca supressão, `[sic]` preserva erro da fonte
# e um acréscimo gramatical pode esclarecer concordância, como `[o acusado]`. O terceiro caso é
# deliberadamente estreito: começa por determinante ou pronome fechado e continua só com
# palavras minúsculas. Assim, não transforma a citação inteira em área livre e deixa visíveis
# campos como `[NOME]`, `[ID da prova]`, `[Num.]` e `[__]`.
_INICIO_DE_ACRESCIMO = r"(?:o|a|os|as|um|uma|ele|ela|este|esta|esse|essa|aquele|aquela|do|da|no|na)"
_PALAVRA_MINUSCULA = r"[a-záàâãéêíóôõúüç][a-záàâãéêíóôõúüç-]*"
COLCHETE_LEGITIMO_EM_CITACAO = re.compile(
    rf"\[(?:\.\.\.|…|sic|{_INICIO_DE_ACRESCIMO}(?:\s+{_PALAVRA_MINUSCULA})+)\]"
)
COLCHETE_RESIDUAL = re.compile(r"\[[^\]\n]+\]")
TRECHO_ENTRE_ASPAS = re.compile(r'"[^"\n]*"|“[^”\n]*”')

# As três construções abaixo são de alternativa: o modelo oferece mais de um desfecho e a
# escolha do assessor apaga os demais. A trava anterior só conhecia as formas de mandado de
# segurança — colchete e rótulo `Hipótese A` —, e era cega às do previdenciário, que é metade
# do acervo. Sem elas, `INCAPACIDADE - PROCEDENTE (PADRÃO)` preenchido saía com dois
# benefícios mutuamente excludentes concedidos na mesma alínea, e `APOSENTADORIA ESPECIAL -
# BASE` com os três dispositivos alternativos inteiros.
#
# Cabeçalho de cenário: bloqueio, porque nunca é texto final. Em caixa alta, ou seguido do
# número do cenário (`### Cenário 1 – …`, como na aposentadoria especial); `## Cenários
# possíveis` é título legítimo de análise, e a análise passa por este mesmo script.
CABECALHO_DE_CENARIO = re.compile(r"^#{1,6}\s*(?:CEN[AÁ]RIO\b|Cen[aá]rio\s+\d)", flags=re.MULTILINE)

# Condicional editorial em itálico: bloqueio pelo mesmo motivo, e agravado por `runs()`, que
# só interpreta `**negrito**` — o asterisco do condicional chega ao Word como texto literal.
#
# O asterisco tem de ser SIMPLES: nem precedido nem seguido de outro. Casando asterisco único
# o padrão também casava negrito, e `**Se o juízo entender pela procedência:** a consequência
# é a implantação.` saía bloqueado. Análise e parecer passam por este mesmo script e usam
# lead-in em negrito como estrutura prescrita — a `gabinete-parecer/SKILL.md` escreve
# `**Próximo ato.**` —, de modo que o falso positivo barraria peça correta.
CONDICIONAL_EDITORIAL = re.compile(r"(?<!\*)\*(?!\*)se [^*\n]+:|(?:^|\s)\*(?!\*)ou\s*:",
                                   flags=re.MULTILINE | re.IGNORECASE)

# O DOCX é produto jurídico. Estes padrões alcançam referências ao trabalho interno que não
# podem atravessar a conversão: a passagem deve expor o dado jurídico, sua fonte nos autos ou
# a consequência da lacuna, sem narrar como o assessor trabalhou. Os recortes são contextuais
# para não barrar usos jurídicos legítimos de palavras como "execução", "inventário" ou
# "modelo".
METADISCURSO_INTERNO = (
    ("referência ao vault", re.compile(r"\bvault\b", flags=re.IGNORECASE)),
    ("referência à biblioteca de trabalho", re.compile(
        r"\bbiblioteca(?:\s+de\s+trabalho)?\s+(?:foi\s+)?consultad[oa]\b",
        flags=re.IGNORECASE)),
    ("referência a prompt ou skill", re.compile(r"\b(?:prompt(?:s)?|skill(?:s)?)\b",
                                                  flags=re.IGNORECASE)),
    ("referência a template", re.compile(r"\btemplates?\b", flags=re.IGNORECASE)),
    ("referência a modelo de redação", re.compile(
        r"\bmodelos?\s+(?:selecionad[oa]s?|consultad[oa]s?|aprovad[oa]s?|utilizad[oa]s?|"
        r"orientou\s+(?:a\s+)?(?:conclus[aã]o|desfecho|reda[çc][aã]o)|"
        r"de\s+(?:minuta|senten[çc]a|despacho|reda[çc][aã]o))\b",
        flags=re.IGNORECASE)),
    # "pdf" só conta fora de URL: o inteiro teor oficial do STF sai em `...&ext=.pdf`, e o link
    # da fonte conferida não é relato de arquivo fornecido. Desde o início da palavra, nenhum
    # caractere consumido pode abrir um `http(s)://`, de modo que o "pdf" só casa antes de
    # qualquer URL no mesmo trecho sem espaço — `laudo.pdf` solto continua bloqueando.
    ("referência a PDF ou arquivo fornecido", re.compile(
        r"(?<!\S)(?:(?!https?://)\S)*?\bpdfs?\b|\barquivos?\s+(?:fornecid[oa]s?|recebid[oa]s?|disponibilizad[oa]s?)\s+"
        r"(?:para\s+(?:esta|a)\s+an[aá]lise|na\s+tarefa|pelo\s+usu[aá]rio)\b",
        flags=re.IGNORECASE)),
    ("referência ao inventário de trabalho", re.compile(
        r"\binvent[aá]rio\s+(?:de\s+trabalho|dos?\s+autos|auxiliar\s+de\s+processamento\s+"
        r"dos?\s+autos)\b",
        flags=re.IGNORECASE)),
    ("relato de busca ou conferência interna", re.compile(
        r"\b(?:ap[oó]s|mediante|por\s+meio\s+d[ae]|durante)\s+(?:a\s+)?"
        r"(?:busca|pesquisa|confer[eê]ncia|verifica[çc][aã]o)\s+(?:interna|"
        r"(?:no|nas?|do|dos?)\s+(?:vault|invent[aá]rio|"
        r"arquivos?|documentos?))\b|"
        r"\b(?:busca|pesquisa|confer[eê]ncia|verifica[çc][aã]o)\s+(?:dos?|nas?)\s+"
        r"(?:autos|arquivos|documentos)\b", flags=re.IGNORECASE)),
    ("relato de execução de ferramenta", re.compile(
        r"\b(?:o|a)\s+(?:script|comando|conversor)\s+(?:gerou|executou|rodou|"
        r"foi\s+(?:executad[oa]|utilizad[oa]))\b|\b(?:script|comando|conversor)\s+"
        r"(?:utilizad[oa]|executad[oa]|rodad[oa])\b|\b(?:executou|rodou|utilizou)\s+"
        r"(?:o\s+)?(?:script|comando|conversor)\b|\b(?:o|a|este|esta)\s+gerador(?:a)?\s+"
        r"(?:do|da|de)\s+(?:docx|arquivo|documento|plugin|sistema)\s+"
        r"(?:gerou|executou|rodou|produziu)\b|\b(?:o|a)\s+gerador(?:a)?\s+"
        r"(?:gerou|executou|rodou|produziu)\b|\bferramenta\s+(?:confirmou|indicou|"
        r"foi\s+(?:utilizad[oa]|executad[oa]))\b", flags=re.IGNORECASE)),
    ("instrução para redigir futura minuta", re.compile(
        r"\bfutura\s+minuta\b", flags=re.IGNORECASE)),
)

# Alternativa em barra entre trechos em caixa alta: aviso, não bloqueio, porque prosa legítima
# usa barra. É o espaço nos dois lados da barra somado à exigência de duas palavras em caixa
# alta de um dos lados que separa `AUXÍLIO POR INCAPACIDADE TEMPORÁRIA / APOSENTADORIA POR
# INCAPACIDADE PERMANENTE` de `[CIDADE/UF]`, `CREA/CRM`, `IN PRES/INSS` e `SB-40/DSS-8030`.
# Contra os 109 modelos reais das duas matérias o recorte devolve 11 ocorrências, todas
# alternativas de verdade, e nenhuma no acervo de mandado de segurança.
_PALAVRA_ALTA = r"[A-ZÁÀÂÃÉÊÍÓÔÕÚÜÇ0-9][A-ZÁÀÂÃÉÊÍÓÔÕÚÜÇ0-9\-]*"
_FRASE_ALTA = rf"{_PALAVRA_ALTA}(?: {_PALAVRA_ALTA})+"
ALTERNATIVA_EM_BARRA = re.compile(
    rf"{_FRASE_ALTA}\s+/\s+{_PALAVRA_ALTA}|{_PALAVRA_ALTA}\s+/\s+{_FRASE_ALTA}")

# Largura útil da página A4 com as margens do gabinete: 11906 - 1134 - 1134.
LARGURA_UTIL = 9638
SEPARADOR_DE_TABELA = re.compile(r"^:?-{2,}:?$")


def esc(text: str) -> str:
    return html.escape(text, quote=False)


def segmentos(text: str) -> list[tuple[str, bool]]:
    """Quebra a linha em trechos `(texto, negrito)`, sem interpretar outro Markdown.

    É a leitura única de `**negrito**` no plugin. O DOCX a transforma em run e o HTML em
    `<strong>`; nenhum dos dois refaz a divisão por conta própria.
    """
    partes = re.split(r"(\*\*.+?\*\*)", text)
    saida: list[tuple[str, bool]] = []
    for parte in partes:
        if not parte:
            continue
        negrito = parte.startswith("**") and parte.endswith("**")
        saida.append((parte[2:-2] if negrito else parte, negrito))
    return saida


TAMANHO_DO_CORPO = "24"
# Corpo 10 na tabela, e só nela. Decisão do magistrado de 06/08/2026: o quadro comparativo cabe
# na largura útil quando o texto encolhe, e encolher só ali não altera a medida da prosa.
TAMANHO_DA_TABELA = "20"

# O parágrafo de corpo do gabinete, e é ele que o título repete. A ordem dos filhos de
# `<w:pPr>` é a do esquema, e não é livre: `w:spacing`, depois `w:ind`, depois `w:jc`. Fora de
# sequência é o candidato concreto para o Word pedir reparo do arquivo.
PPR_DO_CORPO = ('<w:pPr><w:spacing w:line="276" w:lineRule="auto" w:after="160"/>'
                '<w:ind w:firstLine="850"/><w:jc w:val="both"/></w:pPr>')
PPR_DA_CITACAO = ('<w:pPr><w:spacing w:line="276" w:lineRule="auto" w:after="160"/>'
                  '<w:ind w:left="2268" w:firstLine="0"/><w:jc w:val="both"/></w:pPr>')


def runs(text: str, negrito: bool = False, tamanho: str = TAMANHO_DO_CORPO,
         italico: bool = False) -> str:
    """Converte **negrito**, <u> e <i> em runs do Word.

    `negrito` é o negrito de base do parágrafo inteiro, e é o que o título usa: ele espelha o
    `baseBold` de `runs()` em `biblioteca-modelos/…/_gerador/base.js`, de onde vem a forma dos
    modelos. `tamanho` só desce de 24 para 20 dentro da tabela.
    """
    out: list[str] = []
    for value, bold in segmentos(text):
        # `<u>…</u>` é o sublinhado que os modelos publicam no fecho ("autorizados e
        # delegados"); sem esta leitura, a tag saía como texto literal no Word.
        for pedaco in re.split(r"(<u>.+?</u>|<i>.+?</i>)", value):
            if not pedaco:
                continue
            sublinhado = pedaco.startswith("<u>") and pedaco.endswith("</u>")
            italico_local = pedaco.startswith("<i>") and pedaco.endswith("</i>")
            conteudo = pedaco[3:-4] if sublinhado or italico_local else pedaco
            # Ordem do esquema CT_RPr: rFonts, b, i, sz, u. Com `w:b`/`w:i` depois de `w:sz`, o
            # Word recusa o arquivo como conteúdo ilegível (15/09/2026), embora outros leitores
            # o abram.
            props = ("<w:rPr><w:rFonts w:ascii=\"Arial\" w:hAnsi=\"Arial\"/>"
                     + ("<w:b/>" if bold or negrito else "")
                     + ("<w:i/>" if italico or italico_local else "")
                     + f"<w:sz w:val=\"{tamanho}\"/>"
                     + ("<w:u w:val=\"single\"/>" if sublinhado else "") + "</w:rPr>")
            out.append(f'<w:r>{props}<w:t xml:space="preserve">{esc(conteudo)}</w:t></w:r>')
    return "".join(out) or "<w:r><w:t></w:t></w:r>"


def paragraph(text: str, level: int | None = None) -> str:
    """Um parágrafo do corpo, ou — com `level` — um título.

    O título é o parágrafo de corpo mais o negrito, e nada além disso: Arial 12, recuo de
    primeira linha de 1,5 cm, justificado e entrelinha 1,15. A fonte da verdade é
    `biblioteca-modelos/mandados-de-seguranca/_gerador/base.js`, nas funções `H()` e `subH()`,
    que emitem parágrafo comum com negrito e sem tamanho próprio, e
    `biblioteca-modelos/mandados-de-seguranca/AGENTS.md`, que é expresso: tudo Arial 12, e não
    se usa estilo de título do Word. O conversor emitia 16pt e 14pt alinhados à esquerda e sem
    recuo, e era o conversor que estava fora da sistemática, não o gerador.

    A maiúscula de `I – RELATÓRIO` vem do texto do modelo. Nada aqui transforma caixa: o que o
    autor escreveu é o que sai.
    """
    return f"<w:p>{PPR_DO_CORPO}{runs(text, negrito=level is not None)}</w:p>"


def citation(text: str) -> str:
    """Citação direta em Arial 12, justificada, recuada 4 cm, sem primeira linha e em itálico.

    O itálico é decisão do magistrado de 10/08/2026 e vale no run, não por marcação de Markdown:
    o dialeto não interpreta `*texto*`, e o asterisco sairia literal dentro da citação. Espelha
    `q()` de `biblioteca-modelos/civel/_gerador/base.js`, de onde vem a forma dos modelos.
    """
    return f"<w:p>{PPR_DA_CITACAO}{runs(text, italico=True)}</w:p>"


def _celulas(linha: str) -> list[str]:
    """Quebra uma linha de tabela Markdown nas suas células, sem os pipes de borda."""
    corpo = linha.strip()
    if corpo.startswith("|"):
        corpo = corpo[1:]
    if corpo.endswith("|"):
        corpo = corpo[:-1]
    return [celula.strip() for celula in corpo.split("|")]


def _e_separador(celulas: list[str]) -> bool:
    """Reconhece a linha `| --- | --- |` que só separa o cabeçalho do corpo."""
    return bool(celulas) and all(SEPARADOR_DE_TABELA.match(c or "") for c in celulas)


def grade_de_tabela(linhas: list[str]) -> list[list[str]]:
    """Devolve a grade retangular de um bloco em pipe: linhas por células, já normalizada.

    Descarta a linha separadora `| --- |` e completa as linhas curtas com célula vazia, de
    modo que toda linha tenha o mesmo número de colunas. Devolve lista vazia quando não sobra
    conteúdo. É daqui que o DOCX e o HTML tiram a mesma tabela.
    """
    grades = [_celulas(linha) for linha in linhas]
    grades = [celulas for celulas in grades if not _e_separador(celulas)]
    if not grades:
        return []
    colunas = max(len(celulas) for celulas in grades)
    return [celulas + [""] * (colunas - len(celulas)) for celulas in grades]


def tabela(grade: list[list[str]]) -> str:
    """Converte a grade de `grade_de_tabela` numa tabela do Word.

    Uma `<w:tr>` por linha e uma `<w:tc>` por célula. As células usam os mesmos runs do
    corpo, para o negrito continuar valendo, e o único ajuste é o corpo 10 do quadro.
    """
    if not grade:
        return ""
    colunas = len(grade[0])
    largura = LARGURA_UTIL // colunas
    bordas = ("<w:tblBorders>"
              + "".join(f'<w:{lado} w:val="single" w:sz="4" w:space="0" w:color="auto"/>'
                        for lado in ("top", "left", "bottom", "right", "insideH", "insideV"))
              + "</w:tblBorders>")
    grid = "".join(f'<w:gridCol w:w="{largura}"/>' for _ in range(colunas))
    # Mesma sequência do esquema do parágrafo de corpo: `w:spacing` antes de `w:jc`.
    ppr = ('<w:pPr><w:spacing w:line="276" w:lineRule="auto" w:after="0"/>'
           '<w:jc w:val="left"/></w:pPr>')
    linhas_xml: list[str] = []
    for celulas in grade:
        celulas_xml = "".join(
            f'<w:tc><w:tcPr><w:tcW w:w="{largura}" w:type="dxa"/></w:tcPr>'
            f"<w:p>{ppr}{runs(celula, tamanho=TAMANHO_DA_TABELA)}</w:p></w:tc>"
            for celula in celulas)
        linhas_xml.append(f"<w:tr>{celulas_xml}</w:tr>")
    return ('<w:tbl><w:tblPr><w:tblW w:w="0" w:type="auto"/>'
            f'{bordas}</w:tblPr><w:tblGrid>{grid}</w:tblGrid>'
            + "".join(linhas_xml) + "</w:tbl>")


def _e_bloco_de_tabela(linhas: list[str]) -> bool:
    """Bloco de tabela é aquele cujas linhas começam todas por pipe."""
    return len(linhas) >= 2 and all(linha.startswith("|") for linha in linhas)


class Bloco(NamedTuple):
    """Um bloco do dialeto do gabinete, já lido e independente do formato de saída.

    `tipo` é "paragrafo", "citacao", "titulo" ou "tabela". `texto` vale para parágrafo,
    citação e título; `nivel` é 2 ou 3 no título e 0 nos demais; `grade` só é preenchida
    na tabela.
    """

    tipo: str
    texto: str = ""
    nivel: int = 0
    grade: tuple[tuple[str, ...], ...] = ()


def blocos(markdown: str) -> list[Bloco]:
    """Lê a minuta e devolve os blocos do dialeto, na ordem em que aparecem.

    Esta é a única interpretação do Markdown do gabinete: parágrafo, citação direta `>`,
    título `##` e `###`, e tabela em pipe. O que não estiver aqui não é formatação em lugar
    nenhum — nem no DOCX nem na pré-visualização —, e por isso o negrito de cada trecho fica
    para `segmentos()`, que os dois formatos também compartilham.
    """
    saida: list[Bloco] = []
    for block in re.split(r"\r?\n\s*\r?\n", markdown.strip()):
        linhas = [parte.strip() for parte in block.splitlines() if parte.strip()]
        if not linhas:
            continue
        if _e_bloco_de_tabela(linhas):
            grade = grade_de_tabela(linhas)
            if grade:
                saida.append(Bloco("tabela",
                                   grade=tuple(tuple(linha) for linha in grade)))
            continue
        if all(linha.startswith(">") for linha in linhas):
            texto = " ".join(linha[1:].lstrip() for linha in linhas).strip()
            saida.append(Bloco("citacao", texto))
            continue
        line = " ".join(linhas).strip()
        if line.startswith("### "):
            saida.append(Bloco("titulo", line[4:], 3))
        elif line.startswith("## "):
            saida.append(Bloco("titulo", line[3:], 2))
        else:
            saida.append(Bloco("paragrafo", line))
    return saida


# Padrão de espaçamento do magistrado (15/09/2026), o mesmo dos modelos da biblioteca: uma linha
# em branco antes de cada capítulo a partir do II, antes de "É o relatório." e depois de
# "Passo a decidir.". O Markdown não guarda linha em branco, então ela nasce aqui.
CAPITULO_A_PARTIR_DO_II = re.compile(r"^(?:II|III|IV|V|VI|VII|VIII|IX|X)\s*[–—-]\s")
FECHO_DO_RELATORIO = re.compile(r"^(?:\d+\.\s*)?É o relatório\.$")
ABERTURA_DA_DECISAO = re.compile(r"^(?:\d+\.\s*)?Passo a decidir\.$")


def document_xml(markdown: str) -> str:
    elements: list[str] = []
    vazios: list[bool] = []

    def incluir(xml: str, vazio: bool = False) -> None:
        elements.append(xml)
        vazios.append(vazio)

    def linha_em_branco() -> None:
        if elements and not vazios[-1]:
            incluir(paragraph(""), vazio=True)

    linha_pendente = False
    for bloco in blocos(markdown):
        texto = bloco.texto.strip() if bloco.tipo != "tabela" else ""
        if linha_pendente or (bloco.tipo == "titulo" and bloco.nivel == 2
                              and CAPITULO_A_PARTIR_DO_II.match(texto)) \
                or (bloco.tipo == "paragrafo" and FECHO_DO_RELATORIO.match(texto)):
            linha_em_branco()
        linha_pendente = False
        if bloco.tipo == "tabela":
            incluir(tabela([list(linha) for linha in bloco.grade]))
            # O Word exige um parágrafo depois da tabela para fechar o corpo.
            incluir(paragraph(""), vazio=True)
        elif bloco.tipo == "titulo":
            incluir(paragraph(bloco.texto, bloco.nivel))
        elif bloco.tipo == "citacao":
            incluir(citation(bloco.texto))
        else:
            incluir(paragraph(bloco.texto))
            linha_pendente = bool(ABERTURA_DA_DECISAO.match(texto))
    sect = ('<w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
            '<w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134" '
            'w:header="708" w:footer="708" w:gutter="0"/>'
            '</w:sectPr>')
    return (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            f'<w:document xmlns:w="{NS}" xmlns:r="{RNS}"><w:body>'
            + "".join(elements) + sect + "</w:body></w:document>")


def ha_colchete_residual(markdown: str) -> bool:
    """Indica campo entre colchetes sem apagar anotações estritas de citação literal.

    A citação pode ser um bloco `>` ou trecho entre aspas retas ou tipográficas balanceadas.
    Só o conteúdo fechado pelas aspas recebe a exceção; o restante da linha continua sujeito
    à trava.
    """
    linhas_para_conferencia = []
    for linha in markdown.splitlines():
        if linha.lstrip().startswith(">"):
            linha = COLCHETE_LEGITIMO_EM_CITACAO.sub("", linha)
        else:
            linha = TRECHO_ENTRE_ASPAS.sub(
                lambda trecho: COLCHETE_LEGITIMO_EM_CITACAO.sub("", trecho.group(0)),
                linha,
            )
        linhas_para_conferencia.append(linha)
    return COLCHETE_RESIDUAL.search("\n".join(linhas_para_conferencia)) is not None


def sem_nomes_pdf_documentados(markdown: str) -> str:
    """Preserva a distinção entre arquivo dos autos e relato do processamento interno.

    Nome literal entre aspas, no mesmo parágrafo de um Num., pode identificar anexo
    que o próprio ato manda juntar. A exceção não alcança PDF genérico nem arquivo
    sem referência documental; a conferência do Num. continua no inventário.
    """
    nome_literal = re.compile(r'"[^"\n]+\.pdf"|“[^”\n]+\.pdf”', re.IGNORECASE)
    return "\n\n".join(
        nome_literal.sub("ANEXO_DOCUMENTADO", paragrafo)
        if NUM_CITADO.search(paragrafo) else paragrafo
        for paragrafo in re.split(r"\n\s*\n", markdown)
    )


def validar(markdown: str) -> tuple[list[str], list[str]]:
    """Devolve (bloqueios, avisos). Clichê é aviso: há transcrição conferida que o contém."""
    bloqueios: list[str] = []
    avisos: list[str] = []
    if TAG_MARK.search(markdown):
        bloqueios.append("há campo <mark> não preenchido")
    if any(chave in markdown for chave in CHAVES_PJE):
        bloqueios.append("há chave automática do PJe não substituída")
    if ha_colchete_residual(markdown):
        bloqueios.append("há colchete residual — campo ou alternativa não resolvida")
    if re.search(r"Hipótese\s+[A-Z]\b", markdown):
        bloqueios.append("há rótulo de Hipótese não eliminado — só uma deve restar")
    if CABECALHO_DE_CENARIO.search(markdown):
        bloqueios.append("há cabeçalho de CENÁRIO — só o dispositivo escolhido deve restar")
    if CONDICIONAL_EDITORIAL.search(markdown):
        bloqueios.append("há condicional editorial em itálico — *se …:* e *ou:* nunca são texto final")
    if re.search(r"breve\s+relatório", markdown, flags=re.IGNORECASE):
        bloqueios.append('use "É o relatório.", nunca "breve relatório"')
    for descricao, padrao in METADISCURSO_INTERNO:
        texto = (sem_nomes_pdf_documentados(markdown)
                 if descricao == "referência a PDF ou arquivo fornecido" else markdown)
        if padrao.search(texto):
            bloqueios.append(f"há metadiscurso interno ({descricao}) — reformule como conteúdo "
                              "jurídico direto, com a fonte correspondente")
    # Fora de `<mark>`: barra dentro de campo por preencher é do rótulo, não do texto — e campo
    # por preencher já tem bloqueio próprio.
    if ALTERNATIVA_EM_BARRA.search(CAMPO_MARCADO.sub(" ", markdown)):
        avisos.append("há alternativa em barra entre trechos em caixa alta — "
                      "confira se sobrou mais de um desfecho")
    for cliche in CLICHES:
        if re.search(rf"\b{re.escape(cliche)}\b", markdown, flags=re.IGNORECASE):
            avisos.append(f'clichê "{cliche}" — confira se está dentro de transcrição conferida')
    return bloqueios, avisos


class ErroDeEntrada(Exception):
    """Arquivo de entrada ausente ou ilegível.

    Não descende de `ValueError`: bloqueio de minuta e erro de arquivo são coisas distintas e
    quem trata um não pode capturar o outro por acidente.
    """


def conferir_inventario(markdown: str, inventario: Path) -> list[str]:
    """Devolve os bloqueios por `Num.` citado fora do inventário dos autos.

    A conferência prova somente membership: o identificador citado consta da lista. Ela não
    lê o documento, não confirma teor, fato, página ou localização e não substitui a
    conferência da fonte.
    Inventário ausente ou malformado não é bloqueio da minuta: levanta `ErroDeEntrada`.
    """
    caminho = Path(inventario)
    try:
        bruto = caminho.read_bytes()
    except OSError as erro:
        raise ErroDeEntrada(
            f"não foi possível ler o inventário {caminho}: {erro.strerror or erro}") from erro
    try:
        dados = json.loads(bruto.decode("utf-8"))
    except ValueError as erro:
        # Captura a base, não cada subclasse: `json.JSONDecodeError` e `UnicodeDecodeError`
        # descendem as duas de `ValueError`, e listar uma por uma deixou a segunda vazar. A base
        # fecha também qualquer subclasse futura.
        raise ErroDeEntrada(
            f"o inventário {caminho} não é JSON válido em UTF-8: {erro}") from erro
    try:
        conhecidos = {str(item["num"]) for item in dados}
    except Exception as erro:  # noqa: BLE001
        # Captura larga de propósito. JSON válido com a forma errada — objeto no lugar de
        # lista, item sem a chave `num`, item que não é objeto — vazava `TypeError` e
        # `KeyError` crus, fora do `except` acima. Enumerar as exceções uma a uma foi o que
        # já deixou `UnicodeDecodeError` escapar depois de `json.JSONDecodeError`: aqui o
        # critério é a forma do inventário, não a árvore de exceções do Python.
        raise ErroDeEntrada(
            f"o inventário {caminho} não tem a forma esperada, que é uma lista de objetos com "
            f"a chave 'num': {type(erro).__name__}: {erro}") from erro
    ausentes = sorted({n for n in NUM_CITADO.findall(markdown) if n not in conhecidos})
    return [f"Num. {n} citado e ausente do inventário dos autos" for n in ausentes]


def conferir(markdown: str, inventario: Path | None = None) -> tuple[list[str], list[str]]:
    """Junta a trava da minuta com a conferência do inventário e devolve (bloqueios, avisos).

    É o caminho único dos dois ramos da CLI, para `--validar` e a gravação decidirem pelo mesmo
    cálculo e tratarem inventário ilegível do mesmo jeito.
    """
    bloqueios, avisos = validar(markdown)
    if inventario is not None:
        bloqueios = bloqueios + conferir_inventario(markdown, inventario)
    return bloqueios, avisos


def escrever_docx(markdown: str, saida: Path, inventario: Path | None = None) -> None:
    """Grava o DOCX. Levanta ValueError só nos bloqueios; avisos vão para stderr.

    Inventário ausente ou ilegível levanta `ErroDeEntrada`, nunca `ValueError`.
    """
    saida = Path(saida)
    bloqueios, avisos = conferir(markdown, inventario)
    if bloqueios:
        raise ValueError("; ".join(bloqueios))
    for aviso in avisos:
        print(f"aviso: {aviso}", file=sys.stderr)
    saida.parent.mkdir(parents=True, exist_ok=True)
    arquivos = {
        "[Content_Types].xml": """<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?><Types xmlns=\"http://schemas.openxmlformats.org/package/2006/content-types\"><Default Extension=\"rels\" ContentType=\"application/vnd.openxmlformats-package.relationships+xml\"/><Default Extension=\"xml\" ContentType=\"application/xml\"/><Override PartName=\"/word/document.xml\" ContentType=\"application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml\"/></Types>""",
        "_rels/.rels": """<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?><Relationships xmlns=\"http://schemas.openxmlformats.org/package/2006/relationships\"><Relationship Id=\"rId1\" Type=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument\" Target=\"word/document.xml\"/></Relationships>""",
        "word/document.xml": document_xml(markdown),
    }
    with zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as pacote:
        for nome, conteudo in arquivos.items():
            pacote.writestr(nome, conteudo.encode("utf-8"))
    with zipfile.ZipFile(saida) as pacote:
        if "word/document.xml" not in pacote.namelist() or pacote.testzip() is not None:
            raise RuntimeError("o DOCX gerado é inválido")


def _ler(entrada: str) -> str:
    """Lê a minuta e converte qualquer falha de leitura em `ErroDeEntrada`.

    Arquivo ausente, caminho que é diretório, permissão negada e byte fora de UTF-8 chegavam
    à saída como traceback cru, nos dois ramos da CLI. As duas bases cobrem a família inteira:
    `FileNotFoundError`, `IsADirectoryError` e `PermissionError` descendem de `OSError`, e
    `UnicodeDecodeError` descende de `ValueError`.
    """
    alvo = "a entrada padrão" if entrada == "-" else f"a minuta {entrada}"
    try:
        return sys.stdin.read() if entrada == "-" else Path(entrada).read_text(encoding="utf-8")
    except OSError as erro:
        raise ErroDeEntrada(f"não foi possível ler {alvo}: {erro.strerror or erro}") from erro
    except ValueError as erro:
        raise ErroDeEntrada(f"{alvo} não é texto em UTF-8: {erro}") from erro


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Gera DOCX de minuta a partir de Markdown preenchido.")
    parser.add_argument("entrada", help="arquivo Markdown da minuta, ou - para a entrada padrão")
    parser.add_argument("saida", nargs="?", type=Path, help="arquivo DOCX a gerar")
    parser.add_argument("--validar", action="store_true",
                        help="só confere a minuta e imprime um problema por linha")
    parser.add_argument("--inventario", type=Path,
                        help="JSON do inventário dos autos, para conferir os Num. citados")
    args = parser.parse_args()
    if not args.validar and args.saida is None:
        parser.error("informe o arquivo DOCX de saída, ou use --validar")
    # Os dois ramos leem e conferem antes de agir, pelo mesmo cálculo. Erro de entrada sai
    # igual nos dois, em stderr, e nunca se disfarça de bloqueio da minuta nem de traceback.
    # A leitura da minuta entrou no `try` porque estava fora dele: minuta em Latin-1 e minuta
    # inexistente estouravam antes de qualquer tratamento.
    try:
        markdown = _ler(args.entrada)
        bloqueios, avisos = conferir(markdown, args.inventario)
        if args.validar:
            for bloqueio in bloqueios:
                print(f"BLOQUEIO: {bloqueio}")
            for aviso in avisos:
                print(f"AVISO: {aviso}")
            if not bloqueios and not avisos:
                print("Minuta sem bloqueio nem aviso.")
            return 1 if bloqueios else 0
        if bloqueios:
            # A orquestração lê stderr: traceback vira ruído, e o formato tem de ser o mesmo
            # do --validar, uma linha por bloqueio.
            for bloqueio in bloqueios:
                print(f"BLOQUEIO: {bloqueio}", file=sys.stderr)
            return 1
        escrever_docx(markdown, args.saida, args.inventario)
    except ErroDeEntrada as erro:
        print(f"ERRO DE ENTRADA: {erro}", file=sys.stderr)
        return 1
    print(args.saida.resolve())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
