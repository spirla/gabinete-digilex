"""Testes do conversor de pré-visualização.

Duas exigências governam este arquivo. A primeira é a paridade: o HTML e o DOCX nascem do
mesmo `.md` e do mesmo dialeto, e o teste que compara os textos extraídos dos dois é o que
impede a pré-visualização de virar um segundo conversor com regras próprias. A segunda é a
assimetria deliberada: o DOCX recusa a minuta com bloqueio, o HTML sempre sai e mostra o
bloqueio num painel — preview que esconde resíduo é pior que preview nenhum.

`GABINETE_TEST_VAULT` permite que a suíte aponte explicitamente para o acervo real somente para
leitura quando roda no candidato. Sem a variável, permanece o caminho local legado calculado
por `parents[3]`; em ambos os casos, toda saída continua em diretório temporário.
"""

import html as html_lib
import io
import json
import os
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from gerar_docx import (CAMPO_MARCADO, CHAVES_PJE, document_xml, escrever_docx, validar)
from gerar_docx import blocos as blocos_do_dialeto
from gerar_html import (SCRIPT_REVISAO, ErroDeRevisao, corpo_da_peca, escrever_html,
                        html_da_minuta, html_da_revisao, main, revisao_de_dados)

LIMPO = """## I – RELATÓRIO

Trata-se de mandado de segurança impetrado por Fulano de Tal contra o Delegado da Receita Federal em Cidade Exemplo, em que se discute a mora administrativa (Num. 12345678, p. 2).

Vieram os autos conclusos.

É o relatório.

Passo a decidir.
"""

TABELA = ("\n| Espécie | **Prazo** |\n| --- | --- |\n"
          "| Aposentadoria | 90 dias |\n| Auxílio-doença | 45 dias |\n")

PECA = re.compile(r'<section class="peca">(.*?)</section>', flags=re.DOTALL)
BLOCO_HTML = re.compile(r"<(p|h2|h3|td)>(.*?)</\1>", flags=re.DOTALL)
TAG = re.compile(r"<[^>]+>")
PARAGRAFO_DOCX = re.compile(r"<w:p>(.*?)</w:p>", flags=re.DOTALL)
TEXTO_DOCX = re.compile(r"<w:t[^>]*>(.*?)</w:t>", flags=re.DOTALL)


def _html(markdown):
    return html_da_minuta(markdown)


def _secao_da_peca(documento):
    achado = PECA.search(documento)
    assert achado, "o HTML saiu sem a seção da peça"
    return achado.group(1)


def _texto_do_html(documento):
    """Texto de cada bloco da peça, na ordem: parágrafo, título e célula de tabela."""
    saida = []
    for _, interno in BLOCO_HTML.findall(_secao_da_peca(documento)):
        texto = html_lib.unescape(TAG.sub("", interno)).strip()
        if texto:
            saida.append(texto)
    return saida


def _texto_do_docx(markdown):
    """Texto de cada `<w:p>` do DOCX, na ordem. Célula de tabela também é `<w:p>`.

    Lê `document_xml`, que é o mesmo conteúdo que `escrever_docx` empacota, e não o arquivo
    gravado: a minuta com bloqueio nunca chega a virar arquivo, e é justamente ela que precisa
    entrar na comparação de paridade.
    """
    xml = document_xml(markdown)
    blocos = []
    for paragrafo in PARAGRAFO_DOCX.findall(xml):
        texto = html_lib.unescape("".join(TEXTO_DOCX.findall(paragrafo))).strip()
        if texto:
            blocos.append(texto)
    return blocos


# ─────────────────────────── a) minuta limpa não traz painel ───────────────────────────


def test_minuta_limpa_nao_traz_painel(tmp_path):
    """Sem bloqueio nem aviso, nenhum painel: painel que aparece sempre deixa de ser lido."""
    assert validar(LIMPO) == ([], [])
    saida = tmp_path / "minuta.html"
    bloqueios, avisos = escrever_html(LIMPO, saida)
    assert (bloqueios, avisos) == ([], [])
    documento = saida.read_text(encoding="utf-8")
    assert 'class="painel"' not in documento
    assert "BLOQUEIO" not in documento and "AVISO" not in documento
    assert "Conferência da minuta" not in documento


# ──────────────────── b) minuta com <mark> aberto: sai, e o painel lista ────────────────────


def test_mark_aberto_gera_o_html_e_lista_o_bloqueio(tmp_path):
    """A assimetria com o DOCX, provada nos dois sentidos no mesmo teste."""
    sujo = LIMPO + "\nO documento <mark>IDPROVA comprova o alegado.\n"
    with pytest.raises(ValueError):
        escrever_docx(sujo, tmp_path / "recusado.docx")
    saida = tmp_path / "minuta.html"
    bloqueios, _ = escrever_html(sujo, saida)
    assert any("mark" in b for b in bloqueios), bloqueios
    documento = saida.read_text(encoding="utf-8")
    assert 'class="painel"' in documento
    assert "há campo &lt;mark&gt; não preenchido" in documento


def test_o_residuo_de_mark_continua_visivel_no_corpo(tmp_path):
    """O motivo de o HTML não bloquear: a tag escapada aparece na tela em vez de virar marcação."""
    saida = tmp_path / "minuta.html"
    escrever_html(LIMPO + "\nO documento <mark>IDPROVA comprova.\n", saida)
    corpo = _secao_da_peca(saida.read_text(encoding="utf-8"))
    assert "&lt;mark&gt;IDPROVA" in corpo
    assert "<mark>" not in corpo


def test_o_painel_fica_fora_da_peca(tmp_path):
    """Painel dentro da peça seria conferência confundida com texto a colar no PJe."""
    saida = tmp_path / "minuta.html"
    escrever_html(LIMPO + "\nO documento <mark>IDPROVA comprova.\n", saida)
    documento = saida.read_text(encoding="utf-8")
    assert documento.index('class="painel"') < documento.index('class="peca"')
    assert "Conferência da minuta" not in _secao_da_peca(documento)


def test_o_aviso_sozinho_tambem_rende_painel(tmp_path):
    """Aviso não bloqueia o DOCX, e por isso é o que passa despercebido sem o painel."""
    sujo = LIMPO + "\nDecidiu-se, em síntese: procede.\n"
    escrever_docx(sujo, tmp_path / "aceito.docx")
    saida = tmp_path / "minuta.html"
    bloqueios, avisos = escrever_html(sujo, saida)
    assert bloqueios == [] and avisos
    documento = saida.read_text(encoding="utf-8")
    assert 'class="painel"' in documento and "AVISO" in documento
    assert "BLOQUEIO" not in documento


# ─────────────────── c) o mesmo .md rende DOCX e HTML com o mesmo texto ───────────────────


@pytest.mark.parametrize("markdown", [
    LIMPO,
    LIMPO + TABELA,
    LIMPO + "\n## II – FUNDAMENTAÇÃO\n\nO pedido é **procedente**, na forma do art. 5º.\n",
    LIMPO + "\nFicam <u>autorizados e delegados</u> à Secretaria todos os **atos ordinatórios**.\n",
], ids=["so-paragrafos", "com-tabela", "com-titulo-e-negrito", "com-sublinhado-do-fecho"])
def test_docx_e_html_dizem_o_mesmo_texto(tmp_path, markdown):
    """Duas saídas do mesmo `.md` com textos diferentes tornariam inútil conferir na tela.

    O DOCX vai ao disco e o HTML também: a comparação é entre dois arquivos gerados de fato,
    e não entre duas chamadas de função.
    """
    saida_docx = tmp_path / "paridade.docx"
    escrever_docx(markdown, saida_docx)
    assert saida_docx.is_file()
    saida_html = tmp_path / "paridade.html"
    escrever_html(markdown, saida_html)
    import zipfile

    with zipfile.ZipFile(saida_docx) as pacote:
        assert pacote.read("word/document.xml").decode("utf-8") == document_xml(markdown)
    assert (_texto_do_html(saida_html.read_text(encoding="utf-8"))
            == _texto_do_docx(markdown))


def test_a_paridade_de_texto_nao_e_vazia(tmp_path):
    """Sem isto, a comparação passaria com os dois extratores devolvendo lista vazia."""
    extraido = _texto_do_html(_html(LIMPO + TABELA))
    assert len(extraido) >= 7
    assert extraido[0] == "I – RELATÓRIO"
    assert "Aposentadoria" in extraido


# ─────────────────────── d) tabela em pipe vira <table>, não parágrafo ───────────────────────


def test_tabela_em_pipe_vira_tabela():
    documento = _html(LIMPO + TABELA)
    corpo = _secao_da_peca(documento)
    assert "<table>" in corpo and "<td>" in corpo
    assert "|" not in corpo
    assert corpo.count("<tr>") == 3
    assert corpo.count("<td>") == 6


def test_a_linha_separadora_nao_vira_celula():
    corpo = _secao_da_peca(_html(LIMPO + TABELA))
    assert "---" not in corpo
    assert "Espécie" in corpo and "Auxílio-doença" in corpo


def test_a_tabela_larga_rola_dentro_do_proprio_quadro():
    """A folha não pode rolar na horizontal; a tabela rola dentro dela."""
    corpo = _secao_da_peca(_html(LIMPO + TABELA))
    assert '<div class="quadro">' in corpo
    assert "overflow-x: auto" in _html(LIMPO + TABELA)


# ─────────────────── e) **negrito** vira <strong>, sem asterisco sobrando ───────────────────


def test_negrito_vira_strong():
    corpo = _secao_da_peca(_html(LIMPO + "\nO pedido é **procedente**.\n"))
    assert "<strong>procedente</strong>" in corpo
    assert "*" not in corpo


def test_negrito_na_celula_de_tabela_tambem():
    corpo = _secao_da_peca(_html(LIMPO + TABELA))
    assert "<td><strong>Prazo</strong></td>" in corpo
    assert "*" not in corpo


# ──────────────────── f) caractere especial no nome da parte sai escapado ────────────────────


@pytest.mark.parametrize("nome,esperado", [
    ("Alfa & Beta Comércio Ltda.", "Alfa &amp; Beta Comércio Ltda."),
    ("Gama <Indústria> S.A.", "Gama &lt;Indústria&gt; S.A."),
    ("Delta & Cia. <ME>", "Delta &amp; Cia. &lt;ME&gt;"),
])
def test_nome_de_parte_com_caractere_especial_sai_escapado(nome, esperado):
    """Nome de parte não pode quebrar o documento nem virar marcação."""
    corpo = _secao_da_peca(_html(LIMPO + f"\nImpetrante: {nome}\n"))
    assert esperado in corpo
    assert nome not in corpo


def test_caractere_especial_tambem_escapa_em_titulo_e_em_tabela():
    markdown = (LIMPO + "\n## Da parte Alfa & Beta\n"
                + "\n| Parte | Situação |\n| --- | --- |\n| Gama <ME> | ativa |\n")
    corpo = _secao_da_peca(_html(markdown))
    assert "<h2>Da parte Alfa &amp; Beta</h2>" in corpo
    assert "<td>Gama &lt;ME&gt;</td>" in corpo


def test_caractere_especial_tambem_escapa_no_painel(tmp_path):
    """O painel repete texto da minuta; escapar só o corpo deixaria a metade de fora."""
    saida = tmp_path / "minuta.html"
    escrever_html(LIMPO + "\nO documento <mark>IDPROVA comprova.\n", saida)
    documento = saida.read_text(encoding="utf-8")
    painel = documento.split('<div class="folha">')[0]
    assert "<mark" not in painel
    assert "&lt;mark&gt;" in painel


# ────────────────────────── g) nenhuma requisição externa ──────────────────────────


# Decisão do magistrado, 06/08/2026: script inline passa a ser permitido nos dois modos, e a
# condição é dura — nenhum acesso à rede. A razão escrita da proibição anterior era que peça
# judicial não busca recurso na internet, e copiar texto que já está na página não busca nada.
# A trava, portanto, deixou de ser a tag `<script>` e passou a ser o conjunto abaixo: endereço
# de recurso externo na primeira linha, e as portas de rede do JavaScript na segunda.
CARGA_EXTERNA = ("<link", "<img", "<iframe", " src=", "@import", "url(", "srcset")
REDE_NO_SCRIPT = ("fetch(", "XMLHttpRequest", "import(", "WebSocket", "EventSource",
                  "sendBeacon", "navigator.sendBeacon")
AUTOCONTIDO = CARGA_EXTERNA + REDE_NO_SCRIPT


@pytest.mark.parametrize("markdown", [LIMPO, LIMPO + TABELA],
                         ids=["so-paragrafos", "com-tabela"])
def test_o_html_nao_faz_requisicao_externa(markdown):
    """Peça judicial não busca recurso na rede: nem folha, nem fonte, nem imagem, nem script."""
    documento = _html(markdown)
    for marca in AUTOCONTIDO:
        assert marca not in documento, marca
    assert "http://" not in documento and "https://" not in documento


def test_o_estilo_vai_embutido_e_sem_endereco():
    documento = _html(LIMPO)
    assert "<style>" in documento
    estilo = documento.split("<style>")[1].split("</style>")[0]
    assert "http" not in estilo
    assert "@import" not in estilo and "url(" not in estilo
    assert "Arial" in estilo


def test_endereco_no_texto_da_peca_nao_vira_recurso_nem_link():
    """URL citada nos autos é texto da peça; ela não pode virar `href` nem disparar carga."""
    documento = _html(LIMPO + "\nO ato consta de https://www.gov.br/inss/edital, conferido.\n")
    assert "https://www.gov.br/inss/edital" in _secao_da_peca(documento)
    for marca in AUTOCONTIDO:
        assert marca not in documento, marca
    assert "<a " not in documento and "href=" not in documento


# ─────────────────── a aparência da peça: A4, Arial 12, justificado, recuo ───────────────────


@pytest.mark.parametrize("marca", [
    "21cm", "29.7cm", "Arial", "12pt", "justify", "1.15", "1.5cm", "prefers-color-scheme",
])
def test_o_html_parece_a_peca(marca):
    """O HTML existe para conferir o que vai ser colado; a coluna tem de ser a mesma."""
    assert marca in _html(LIMPO), marca


def test_a_ordem_das_secoes_e_a_do_markdown():
    corpo = _secao_da_peca(_html(
        "## I – RELATÓRIO\n\nPrimeiro.\n\n## II – FUNDAMENTAÇÃO\n\nSegundo.\n\n"
        "### Do caso concreto\n\nTerceiro.\n"))
    assert corpo.index("I – RELATÓRIO") < corpo.index("Primeiro.")
    assert corpo.index("Primeiro.") < corpo.index("II – FUNDAMENTAÇÃO")
    assert corpo.index("II – FUNDAMENTAÇÃO") < corpo.index("Do caso concreto")
    assert "<h3>Do caso concreto</h3>" in corpo


def test_o_dialeto_e_so_o_do_docx():
    """O que o gerador de DOCX não entende, este também não inventa."""
    corpo = _secao_da_peca(_html(
        "- primeiro item\n\n*itálico*\n\n# Título de nível um\n"))
    assert "<ul>" not in corpo and "<li>" not in corpo
    assert "<em>" not in corpo and "<h1>" not in corpo
    assert "- primeiro item" in corpo and "*itálico*" in corpo


def test_citacao_direta_e_recuada_como_no_docx():
    corpo = _secao_da_peca(_html("> citação literal\n"))
    assert "<blockquote>citação literal</blockquote>" in corpo
    pagina = _html("> citação literal\n")
    assert "margin-left: 4cm" in pagina and "text-indent: 0" in pagina


# ────────────────────────────── a CLI ──────────────────────────────


def _minuta(tmp_path, texto=LIMPO):
    caminho = tmp_path / "minuta.md"
    caminho.write_text(texto, encoding="utf-8")
    return caminho


def _rodar(monkeypatch, *argv):
    monkeypatch.setattr(sys, "argv", ["gerar_html.py", *[str(a) for a in argv]])
    return main()


def test_cli_grava_e_imprime_o_caminho_absoluto(tmp_path, monkeypatch, capsys):
    saida = tmp_path / "sub" / "minuta.html"
    assert _rodar(monkeypatch, _minuta(tmp_path), saida) == 0
    impresso = capsys.readouterr().out.strip()
    assert impresso == str(saida.resolve())
    assert Path(impresso).is_absolute() and saida.is_file()


def test_cli_sai_0_mesmo_com_bloqueio(tmp_path, monkeypatch, capsys):
    """O HTML nunca bloqueia: é este exit 0 que separa a pré-visualização da geração do Word."""
    entrada = _minuta(tmp_path, LIMPO + "\nO documento <mark>IDPROVA comprova.\n")
    saida = tmp_path / "minuta.html"
    assert _rodar(monkeypatch, entrada, saida) == 0
    capturado = capsys.readouterr()
    assert capturado.out.strip() == str(saida.resolve())
    assert "painel:" in capturado.err
    assert saida.is_file()
    assert 'class="painel"' in saida.read_text(encoding="utf-8")


def test_cli_le_da_entrada_padrao(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "stdin", io.StringIO(LIMPO))
    saida = tmp_path / "minuta.html"
    assert _rodar(monkeypatch, "-", saida) == 0
    assert saida.is_file()


def test_cli_trata_minuta_inexistente_sem_traceback(tmp_path, monkeypatch, capsys):
    saida = tmp_path / "minuta.html"
    assert _rodar(monkeypatch, tmp_path / "nao-existe.md", saida) == 1
    capturado = capsys.readouterr()
    assert capturado.err.startswith("ERRO DE ENTRADA:")
    assert "Traceback" not in capturado.err
    assert not saida.exists()


# ──────────────── h) a prova contra os arquivos reais do acervo ────────────────
# Exemplo inventado prova o conversor contra o que quem o escreveu imaginou. Os dois modelos
# abaixo trazem o que o exemplo não tem: `###` em série, tabela de prazos, transcrição longa,
# aspas, travessão e — no previdenciário — os cenários alternativos que fazem o DOCX bloquear.

VAULT = Path(os.environ.get("GABINETE_TEST_VAULT") or Path(__file__).resolve().parents[3])
ACERVO = VAULT / "02 - Magistratura" / "assessores-ia"


def _filho_nfc(pasta, nome):
    """Resolve componente em NFC contra nomes que o macOS pode gravar em NFD."""
    esperado = unicodedata.normalize("NFC", nome)
    candidatos = [item for item in Path(pasta).iterdir()
                  if unicodedata.normalize("NFC", item.name) == esperado]
    assert len(candidatos) == 1, f"esperado um filho NFC {nome!r} em {pasta}: {candidatos}"
    return candidatos[0]


_MS = _filho_nfc(ACERVO, "MANDADOS DE SEGURANÇA")
_PREV = _filho_nfc(ACERVO, "PREVIDENCIÁRIO")
MODELO_MS = _filho_nfc(_filho_nfc(_MS, "SENTENÇAS"), "MORA DO INSS - PROCEDENTE.md")
MODELO_PREV = _filho_nfc(_filho_nfc(_PREV, "SENTENÇAS"), "TEMPO ESPECIAL - BASE (PARA CONSULTA).md")


def preencher(modelo):
    """Preenche o modelo como o assessor preenche, e nada além disso.

    Apaga cada `<mark>…</mark>` inteiro, trocando-o por um dado dos autos, e substitui as três
    chaves do PJe. Não escolhe hipótese nem apaga cenário, que é justamente o resíduo que a
    pré-visualização precisa mostrar.
    """
    caminho = Path(modelo)
    assert caminho.is_file(), f"modelo real ausente do vault: {caminho}"
    # O frontmatter do modelo orienta o preenchimento e não integra a minuta.
    corpo = re.sub(r"\A---\r?\n.*?\r?\n---\r?\n", "",
                   caminho.read_text(encoding="utf-8"), count=1, flags=re.DOTALL)
    texto = CAMPO_MARCADO.sub("12345678", corpo)
    for chave in CHAVES_PJE:
        texto = texto.replace(chave, "dado dos autos")
    return texto


@pytest.mark.parametrize("modelo", [MODELO_MS, MODELO_PREV], ids=["ms", "previdenciario"])
def test_modelo_real_renderiza_com_o_mesmo_texto_do_docx(tmp_path, modelo):
    """Renderiza, e diz o mesmo que o Word diria — inclusive os `###` que o exemplo não tem."""
    minuta = preencher(modelo)
    saida = tmp_path / "real.html"
    escrever_html(minuta, saida)
    documento = saida.read_text(encoding="utf-8")
    do_html = _texto_do_html(documento)
    assert len(do_html) > 20, do_html[:5]
    assert do_html == _texto_do_docx(minuta)
    titulos = [b.texto for b in __import__("gerar_docx").blocos(minuta) if b.tipo == "titulo"]
    assert titulos, f"{Path(modelo).name}: modelo real sem título"
    for titulo in titulos:
        assert html_lib.escape(titulo, quote=False) in documento, titulo


def test_modelo_real_de_mandado_de_seguranca_sai_sem_painel(tmp_path):
    """Preenchido, ele passa na trava do DOCX; painel aqui seria ruído em minuta correta."""
    saida = tmp_path / "real.html"
    bloqueios, avisos = escrever_html(preencher(MODELO_MS), saida)
    assert (bloqueios, avisos) == ([], []), (bloqueios, avisos)
    documento = saida.read_text(encoding="utf-8")
    assert 'class="painel"' not in documento
    assert 'hipotese:' not in _texto_do_html(documento)


def test_modelo_real_previdenciario_renderiza_e_mostra_o_cenario(tmp_path):
    """O caso que o DOCX recusa: três dispositivos alternativos inteiros na mesma peça."""
    minuta = preencher(MODELO_PREV)
    with pytest.raises(ValueError):
        escrever_docx(minuta, tmp_path / "recusado.docx")
    saida = tmp_path / "real.html"
    bloqueios, _ = escrever_html(minuta, saida)
    assert any("CENÁRIO" in b for b in bloqueios), bloqueios
    documento = saida.read_text(encoding="utf-8")
    assert 'class="painel"' in documento
    assert "Cenário 1" in _secao_da_peca(documento)


@pytest.mark.parametrize("modelo", [MODELO_MS, MODELO_PREV], ids=["ms", "previdenciario"])
def test_modelo_real_nao_faz_requisicao_externa(modelo):
    documento = html_da_minuta(preencher(modelo))
    for marca in AUTOCONTIDO:
        assert marca not in documento, marca


def test_o_modelo_real_de_mandado_de_seguranca_traz_a_tabela_de_prazos(tmp_path):
    """`MÉRITO - MORA DO INSS` é o modelo com tabela em pipe; é ela que prova o `<table>` real."""
    corpo = _secao_da_peca(html_da_minuta(preencher(MODELO_MS)))
    assert "<table>" in corpo and "<td>" in corpo
    assert "|" not in corpo


def test_corpo_da_peca_do_modelo_real_nao_e_trivial():
    """Guarda contra a renderização que passa por não renderizar quase nada."""
    corpo = corpo_da_peca(preencher(MODELO_MS))
    assert corpo.count("<p>") > 20
    assert corpo.count("<h3>") >= 2


# ══════════════════════ i) o modo de revisão: `--revisao <achados.json>` ══════════════════════
# O envelope muda — barra fixa, painel lateral, margem —, a peça não. Os testes desta seção
# guardam, nesta ordem, o que a revisão não pode fazer com a peça, o que ela não pode esconder
# do magistrado e o que o botão Copiar entrega quando ele vai colar no PJe.

BLOCO_RELATORIO = (
    "Trata-se de mandado de segurança impetrado por Fulano de Tal contra o Delegado da "
    "Receita Federal em Cidade Exemplo, em que se discute a mora administrativa "
    "(Num. 12345678, p. 2).")
BLOCO_APLICADO = (
    "Trata-se de mandado de segurança impetrado por Fulano de Tal contra o Delegado da "
    "Receita Federal em Cidade Exemplo, em que se discute a demora no exame do requerimento "
    "administrativo (Num. 12345678, p. 2).")

ACHADO_NEUTRO = {
    "n": 1,
    "ancora": "Trata-se de mandado de segurança",
    "estado": "neutro",
    "secao": "Relatório",
    "rotulo": "resíduo de preenchimento",
    "nota": "O relatório dizia **mora administrativa** sem dizer de quê.",
    "antes": BLOCO_RELATORIO,
    "depois": BLOCO_APLICADO,
}
ACHADO_PENDENCIA = {
    "n": 2,
    "ancora": "Vieram os autos conclusos.",
    "estado": "pendencia",
    "secao": "Relatório",
    "rotulo": "conclusão sem data conferida",
    "nota": "A data da conclusão depende do andamento; confira nos autos antes de assinar.",
    "alternativa": "Vieram os autos conclusos em 3 de agosto de 2026.",
}
ACHADO_SEM_ALTERACAO = {
    "n": 3,
    "ancora": "É o relatório.",
    "estado": "sem-alteracao",
    "secao": "Relatório",
    "rotulo": "fórmula de encerramento correta",
    "nota": "Conferido: é a fórmula do gabinete, e fica como está.",
}
OS_TRES = [ACHADO_NEUTRO, ACHADO_PENDENCIA, ACHADO_SEM_ALTERACAO]


def _dados(achados=None, **extra):
    """O JSON da revisão, com o mínimo que a barra e o fechamento exigem."""
    dados = {
        "processo": "0000003-00.2026.4.03.0000",
        "modalidade": "Sentença",
        "veredito": "Assinável depois de resolvida a pendência.",
        "fechamento": ["A data da conclusão ainda não foi conferida nos autos."],
        "achados": list(OS_TRES if achados is None else achados),
    }
    dados.update(extra)
    return dados


def _revisao(achados=None, **extra):
    return revisao_de_dados(_dados(achados, **extra))


def _html_revisao(markdown=None, achados=None, **extra):
    return html_da_revisao(LIMPO if markdown is None else markdown, _revisao(achados, **extra))


def _arvore(documento):
    """A seção da peça como árvore.

    Ela é XML bem formado de propósito: só `p`, `h2`, `h3`, `div`, `table`, `tr`, `td`,
    `strong`, `del` e `ins`, todos fechados, e todo texto passado por `esc`. Ler com árvore, e
    não com expressão regular, é o que permite pular um `<del>` como o navegador pula.
    """
    return ET.fromstring("<raiz>" + _secao_da_peca(documento) + "</raiz>")


def _texto_do_no(no, pular=()):
    """Texto do nó, pulando as tags de `pular` e conservando o que vem depois delas.

    O `tail` é o que separa esta leitura de um apagador ingênuo de tags: sumir com um `<del>`
    no navegador apaga o que está dentro dele e conserva o texto seguinte, que na árvore do
    Python mora no próprio `<del>`.
    """
    partes = [no.text or ""]
    for filho in no:
        if filho.tag not in pular:
            partes.append(_texto_do_no(filho, pular))
        partes.append(filho.tail or "")
    return "".join(partes)


def _bloco_para_texto(bloco, pular=()):
    tabela = bloco.find(".//table")
    if tabela is None:
        return _texto_do_no(bloco, pular).strip()
    return "\n".join(
        " | ".join(_texto_do_no(celula, pular).strip() for celula in linha.findall("td"))
        for linha in tabela.iter("tr"))


def _texto_copiado(documento):
    """Percorre os blocos da peça como o copiador da página percorre, e descarta o que saiu.

    É a mesma travessia do `pecaLimpa()` embutido: filhos da seção da peça, `<del>` fora,
    célula separada por ` | `, bloco separado por linha em branco. Nada do painel e nada da
    margem entram, porque nenhum dos dois é filho da seção da peça.
    """
    partes = [_bloco_para_texto(bloco, pular=("del",)) for bloco in _arvore(documento)]
    return "\n\n".join(p for p in partes if p)


def _tags_escondidas(documento, classes):
    """Lê do próprio `<style>` quais tags o CSS esconde com aquelas classes no `body`.

    A leitura é do arquivo, e não da memória de quem escreveu o teste: apagada a regra que
    esconde o `<del>`, o conjunto volta vazio e o teste do alternador desligado cai junto.
    """
    estilo = documento.split("<style>")[1].split("</style>")[0]
    escondidas = set()
    for classe in classes:
        for seletores, corpo in re.findall(r"([^{}]+)\{([^{}]*)\}", estilo):
            if "display: none" not in corpo:
                continue
            for seletor in seletores.split(","):
                casamento = re.fullmatch(rf"body\.{re.escape(classe)}\s+([a-z0-9]+)",
                                         seletor.strip())
                if casamento:
                    escondidas.add(casamento.group(1))
    return escondidas


def _texto_visivel(documento, classes=()):
    """O texto que a folha mostra na tela com aquelas classes no `body`."""
    escondidas = tuple(_tags_escondidas(documento, classes))
    partes = [_bloco_para_texto(bloco, pular=escondidas) for bloco in _arvore(documento)]
    return "\n\n".join(p for p in partes if p)


def _blocos_da_peca(documento):
    """(tag, texto) de cada bloco da peça, com a célula de tabela contando como bloco.

    Espelha a ordem de `_texto_do_html`, que casa `<p>`, `<h2>`, `<h3>` e `<td>` sem atributo:
    no modo revisão os blocos levam `id` e a linha da grade, e aquela expressão não os alcança.
    """
    saida = []
    for bloco in _arvore(documento):
        celulas = bloco.findall(".//td")
        if celulas:
            saida.extend(("td", _texto_do_no(c).strip()) for c in celulas)
            continue
        saida.append((bloco.tag, _texto_do_no(bloco).strip()))
    return [(tag, texto) for tag, texto in saida if texto]


SEM_ENVELOPE = re.compile(r' (?:id|style|data-estado|aria-describedby)="[^"]*"')


def test_a_ancora_de_prova_e_mesmo_o_bloco_da_minuta():
    """Guarda dos próprios testes: mudada a minuta de exemplo, o par antes/depois cai junto."""
    assert blocos_do_dialeto(LIMPO)[1].texto == BLOCO_RELATORIO


# ─────────────────── 1. paridade: a revisão não altera uma palavra da peça ───────────────────


@pytest.mark.parametrize("markdown", [LIMPO, LIMPO + TABELA],
                         ids=["so-paragrafos", "com-tabela"])
def test_no_modo_achados_a_folha_e_a_mesma_da_pre_visualizacao(markdown):
    """Com nada aplicado, a folha da revisão é a da pré-visualização, caractere a caractere."""
    revisado = _html_revisao(markdown, modo="achados")
    simples = _html(markdown)
    assert _blocos_da_peca(revisado) == _blocos_da_peca(simples)
    assert _texto_do_html(simples) == [texto for _, texto in _blocos_da_peca(revisado)]
    assert SEM_ENVELOPE.sub("", _secao_da_peca(revisado)) == corpo_da_peca(markdown)


def test_no_modo_achados_nem_o_achado_com_par_de_textos_se_aplica():
    """O modo achados existe para ele ler a peça intacta: aplicar ali seria desobedecer ao pedido."""
    revisado = _html_revisao(modo="achados")
    assert "<del>" not in revisado and "<ins>" not in revisado
    assert BLOCO_RELATORIO in _texto_copiado(revisado)
    assert BLOCO_APLICADO not in _texto_copiado(revisado)


def test_no_modo_aplicado_so_o_bloco_do_achado_neutro_muda():
    """A folha aplicada continua sendo a mesma peça em todo o resto."""
    aplicado = _blocos_da_peca(_html_revisao())
    intacto = _blocos_da_peca(_html(LIMPO))
    assert len(aplicado) == len(intacto)
    assert [i for i, (a, b) in enumerate(zip(aplicado, intacto)) if a != b] == [1]


# ─────────────────── 2. nenhuma nota, nenhum número, nenhum rótulo na peça ───────────────────


def test_nenhuma_nota_entra_na_peca():
    """Nota dentro da peça é conferência confundida com o texto que vai ser colado no PJe."""
    documento = _html_revisao()
    dentro = _secao_da_peca(documento)
    for achado in OS_TRES:
        assert achado["nota"] not in dentro, achado["n"]
        assert achado["rotulo"] not in dentro, achado["n"]
        assert achado["secao"] not in dentro, achado["n"]
    assert ACHADO_PENDENCIA["alternativa"] not in dentro
    for marca in ("Redação substituta", "pendência", "sem alteração", "Achados",
                  "Fechamento", "Copiar", "Assinável"):
        assert marca not in dentro, marca
    # E o que ficou de fora está na página: sem isto o teste passaria com a nota sumida.
    for achado in OS_TRES:
        assert achado["nota"].replace("**", "") in documento.replace("<strong>", "").replace(
            "</strong>", ""), achado["n"]
        assert achado["rotulo"] in documento, achado["n"]


def test_o_numero_do_achado_nao_aparece_no_texto_da_peca():
    """O número amarra a página à prosa do chat, e mora na margem e no índice — nunca na peça."""
    texto = " ".join(t for _, t in _blocos_da_peca(_html_revisao()))
    for achado in OS_TRES:
        marca = achado["n"]
        assert re.search(rf"\[{marca}\]|\({marca}\)|#{marca}\b|achado {marca}", texto) is None


def test_a_margem_e_o_painel_ficam_fora_da_secao_da_peca():
    documento = _html_revisao()
    peca = documento.split('<section class="peca">')[1].split("</section>")[0]
    assert 'class="painel-lateral"' not in peca
    assert 'class="nota ' not in peca
    assert documento.index('class="nota ') > documento.index("</section>")


def test_a_minuta_abre_a_linha_e_o_comentario_fica_todo_a_direita():
    """Decisão do magistrado de 07/08/2026: a peça na borda esquerda, o comentário à direita dela.

    A ordem do HTML é a da tela e a do teclado, e por isso ela é o que se afere. O painel de
    fechamento fechava a linha pela esquerda e empurrava a peça para o meio, com comentário dos
    dois lados; agora a peça abre, as notas vêm ao lado e o painel fecha na ponta direita.
    """
    documento = _html_revisao()
    assert documento.index('class="folha-anotada"') < documento.index('class="painel-lateral"')
    assert documento.index('class="peca"') < documento.index('class="faixa-notas"')
    assert documento.index('class="faixa-notas"') < documento.index('class="painel-lateral"')
    # E empilhado o painel volta ao topo, porque numa coluna só o fechamento se lê antes da peça.
    estreito = _estilo(documento).split("@media (max-width: 1200px)")[1]
    regra = estreito.split(".painel-lateral {")[1].split("}")[0]
    assert "order: -1" in regra


# ─────────────────── 3. âncora órfã e âncora ambígua falham alto ───────────────────


def test_ancora_que_nao_casa_falha_alto():
    """Nota que desaparece é pior que nota errada: a página continua parecendo completa."""
    orfao = dict(ACHADO_NEUTRO, ancora="Trata-se de embargos à execução", antes="", depois="")
    with pytest.raises(ErroDeRevisao) as erro:
        _html_revisao(achados=[orfao])
    assert "não casa" in str(erro.value)
    assert "achado 1" in str(erro.value)


def test_ancora_ambigua_tambem_falha_alto():
    """Âncora que casa com dois blocos penduraria a nota no bloco errado, e em silêncio."""
    markdown = LIMPO + "\nVieram os autos conclusos de novo.\n"
    ambigua = dict(ACHADO_PENDENCIA, ancora="Vieram os autos")
    with pytest.raises(ErroDeRevisao) as erro:
        _html_revisao(markdown, achados=[ambigua])
    assert "ambígua" in str(erro.value)


def test_antes_que_nao_e_o_bloco_ancorado_falha_alto():
    """Aplicar com o `antes` errado trocaria o parágrafo por outro sem ninguém ver."""
    torto = dict(ACHADO_NEUTRO, antes="Trata-se de mandado de segurança impetrado.")
    with pytest.raises(ErroDeRevisao) as erro:
        _html_revisao(achados=[torto])
    assert "'antes' não é o do bloco ancorado" in str(erro.value)


def test_a_ancora_orfa_nao_deixa_arquivo_pela_metade(tmp_path):
    saida = tmp_path / "revisao.html"
    orfao = dict(ACHADO_NEUTRO, ancora="Não está na minuta", antes="", depois="")
    with pytest.raises(ErroDeRevisao):
        escrever_html(LIMPO, saida, _revisao([orfao]))
    assert not saida.exists()


# O segundo achado aplicável no mesmo bloco: a folha aplica um `depois` por bloco, e o segundo
# ficava de fora sem que nada dissesse. Pior que nota errada, porque a margem sai afirmando que
# a correção foi aplicada e o texto da peça continua sem ela — o mesmo silêncio da âncora órfã.

SEGUNDO_APLICAVEL = {
    "n": 4,
    "ancora": "Trata-se de mandado de segurança impetrado por Fulano",
    "estado": "neutro",
    "secao": "Relatório",
    "rotulo": "segunda correção no mesmo parágrafo",
    "nota": "O mesmo parágrafo do achado 1, com outra correção.",
    "antes": BLOCO_RELATORIO,
    "depois": BLOCO_RELATORIO.replace("Cidade Exemplo", "Cidade Exemplo/UF"),
}


def test_dois_achados_aplicaveis_no_mesmo_bloco_falham_alto():
    """Um `depois` por bloco. O segundo não teria onde aparecer, e sumia calado."""
    with pytest.raises(ErroDeRevisao) as erro:
        _html_revisao(achados=[ACHADO_NEUTRO, SEGUNDO_APLICAVEL])
    assert "achados 1 e 4" in str(erro.value)
    assert "mesmo bloco" in str(erro.value)


def test_o_segundo_aplicavel_no_mesmo_bloco_nao_deixa_arquivo(tmp_path):
    saida = tmp_path / "revisao.html"
    with pytest.raises(ErroDeRevisao):
        escrever_html(LIMPO, saida, _revisao([ACHADO_NEUTRO, SEGUNDO_APLICAVEL]))
    assert not saida.exists()


def test_dois_achados_no_mesmo_bloco_valem_quando_so_um_se_aplica():
    """A recusa é do segundo texto substituto, e não da segunda nota: as duas margens ficam."""
    comentario = dict(SEGUNDO_APLICAVEL, antes="", depois="", estado="sem-alteracao")
    documento = _html_revisao(achados=[ACHADO_NEUTRO, comentario])
    assert 'id="achado-1"' in documento and 'id="achado-4"' in documento
    alvos = re.findall(r'data-ancora="([^"]+)"', documento)
    assert len(alvos) == 2 and alvos[0] == alvos[1], alvos
    assert "<del>" in documento, "o único aplicável deixou de se aplicar"


def test_a_recusa_do_segundo_aplicavel_nao_alcanca_blocos_diferentes():
    """Dois achados aplicáveis em parágrafos distintos são o caso comum, e continuam passando."""
    outro = dict(SEGUNDO_APLICAVEL,
                 ancora="Vieram os autos conclusos.",
                 antes="Vieram os autos conclusos.",
                 depois="Vieram os autos conclusos para sentença.")
    documento = _html_revisao(achados=[ACHADO_NEUTRO, outro])
    assert documento.count("<ins>") >= 2


# ─────────────────── 4. sem rede, endurecido: nem endereço, nem porta de rede ───────────────────


@pytest.mark.parametrize("markdown", [LIMPO, LIMPO + TABELA],
                         ids=["so-paragrafos", "com-tabela"])
def test_a_pagina_de_revisao_nao_toca_a_rede(markdown):
    """Script inline é permitido; buscar recurso, não. As duas listas separam uma coisa da outra."""
    documento = _html_revisao(markdown)
    for marca in AUTOCONTIDO:
        assert marca not in documento, marca
    fora_da_peca = documento.replace(_secao_da_peca(documento), "")
    assert "http" not in fora_da_peca
    assert "//" not in fora_da_peca


def test_o_script_da_revisao_nao_abre_porta_de_rede():
    for marca in REDE_NO_SCRIPT:
        assert marca not in SCRIPT_REVISAO, marca
    assert "http" not in SCRIPT_REVISAO
    assert "//" not in SCRIPT_REVISAO


def test_a_pagina_de_revisao_tem_script_e_ele_e_inline():
    """A permissão de 06/08/2026 é de script embutido: o arquivo continua abrindo sozinho."""
    documento = _html_revisao()
    assert "<script>" in documento
    assert "<script " not in documento


def test_endereco_citado_na_peca_revisada_continua_sendo_texto():
    markdown = LIMPO + "\nO ato consta de https://www.gov.br/inss/edital, conferido.\n"
    documento = _html_revisao(markdown)
    assert "https://www.gov.br/inss/edital" in _secao_da_peca(documento)
    for marca in AUTOCONTIDO:
        assert marca not in documento, marca
    assert '<a href="http' not in documento


# ─────────────────── 5. o que o botão copia é exatamente a peça ───────────────────


def test_o_que_o_botao_copia_e_a_peca_e_nada_mais():
    """A prova é contra o texto do Word: é ele que se cola no PJe."""
    documento = _html_revisao(modo="achados")
    assert _texto_copiado(documento).split("\n\n") == _texto_do_docx(LIMPO)


def test_o_copiado_nao_traz_nota_numero_rotulo_nem_marca_de_diff():
    copiado = _texto_copiado(_html_revisao())
    for achado in OS_TRES:
        assert achado["nota"] not in copiado
        assert achado["rotulo"] not in copiado
    assert ACHADO_PENDENCIA["alternativa"] not in copiado
    assert "Redação substituta" not in copiado
    assert "<" not in copiado and ">" not in copiado
    assert "Assinável" not in copiado and "pendência" not in copiado


def test_a_tabela_copiada_sai_como_linha_de_celulas():
    copiado = _texto_copiado(_html_revisao(LIMPO + TABELA, modo="achados"))
    assert "Espécie | Prazo" in copiado
    assert "Aposentadoria | 90 dias" in copiado
    assert "---" not in copiado and "|" in copiado


def test_o_copiador_da_pagina_percorre_os_mesmos_blocos_que_o_teste():
    """O teste simula uma travessia; esta asserção prende a travessia que a página faz."""
    assert 'document.querySelector(".peca")' in SCRIPT_REVISAO
    assert "peca.children" in SCRIPT_REVISAO
    assert 'querySelectorAll("del")' in SCRIPT_REVISAO
    assert 'valores.join(" | ")' in SCRIPT_REVISAO


# ─────────────────── 6. os três estados, e só os três ───────────────────


@pytest.mark.parametrize("estado,marca", [
    ("neutro", "neutro"),
    ("pendencia", "pendência"),
    ("sem-alteracao", "sem alteração"),
])
def test_cada_estado_renderiza_na_margem_e_no_indice(estado, marca):
    documento = _html_revisao(achados=[dict(ACHADO_SEM_ALTERACAO, estado=estado)])
    assert f'class="nota {estado}"' in documento
    assert f'<li class="{estado}">' in documento
    assert marca in documento


def test_um_quarto_estado_e_recusado():
    """Achado corrigido, adiado e discordado se distinguem pelo texto da nota, não por mais cor."""
    with pytest.raises(ErroDeRevisao) as erro:
        _revisao([dict(ACHADO_SEM_ALTERACAO, estado="discordado")])
    assert "não existe" in str(erro.value)
    assert "neutro" in str(erro.value) and "pendencia" in str(erro.value)


def test_o_ocre_da_pendencia_alcanca_a_linha_do_indice():
    """Ele varre a lista sem abrir a peça; linha em pendência sem o ocre esconde o que segura."""
    estilo = _html_revisao().split("<style>")[1].split("</style>")[0]
    regra = estilo.split(".indice li.pendencia a")[1].split("}")[0]
    assert "var(--painel-borda)" in regra and "var(--painel-fundo)" in regra


# ─────────────────── 7. pendência não se aplica — o teste central ───────────────────


def test_pendencia_deixa_o_bloco_intacto_no_modo_aplicado():
    """O coração da mudança: o que depende dos autos ou do juízo dele nunca se aplica sozinho."""
    documento = _html_revisao()
    assert ("p", "Vieram os autos conclusos.") in _blocos_da_peca(documento)
    assert ACHADO_PENDENCIA["alternativa"] not in _secao_da_peca(documento)
    assert ACHADO_PENDENCIA["alternativa"] in documento
    copiado = _texto_copiado(documento)
    assert copiado.count("Vieram os autos conclusos.") == 1
    assert "Vieram os autos conclusos em 3 de agosto de 2026." not in copiado


def test_a_redacao_substituta_da_pendencia_aparece_so_na_margem():
    nota = _html_revisao().split('id="achado-2"')[1].split("</aside>")[0]
    assert "Redação substituta" in nota
    assert ACHADO_PENDENCIA["alternativa"] in nota


def test_pendencia_com_par_de_textos_e_recusada_na_leitura():
    """A trava é estrutural: não há JSON que faça uma pendência se aplicar."""
    with pytest.raises(ErroDeRevisao) as erro:
        _revisao([dict(ACHADO_NEUTRO, n=9, estado="pendencia")])
    assert "só o achado neutro se aplica" in str(erro.value)
    assert "alternativa" in str(erro.value)


def test_sem_alteracao_com_par_de_textos_tambem_e_recusada():
    with pytest.raises(ErroDeRevisao):
        _revisao([dict(ACHADO_NEUTRO, n=9, estado="sem-alteracao")])


def test_o_fechamento_conta_as_pendencias_e_elas_seguram_a_assinatura():
    documento = _html_revisao()
    assert "1 pendência segura a assinatura." in documento
    assert "Assinável depois de resolvida a pendência." in documento
    assert "A data da conclusão ainda não foi conferida nos autos." in documento
    assert "Nenhuma pendência segura a assinatura." in _html_revisao(achados=[ACHADO_SEM_ALTERACAO])


# ─────────────────── 8. o diff mostra o que saiu e o que entrou ───────────────────


def test_o_bloco_aplicado_mostra_o_que_saiu_e_o_que_entrou():
    bloco = _secao_da_peca(_html_revisao()).split('id="bloco-2"')[1].split("</p>")[0]
    saiu = re.findall(r"<del>(.*?)</del>", bloco)
    entrou = re.findall(r"<ins>(.*?)</ins>", bloco)
    assert saiu and entrou
    assert all(t in BLOCO_RELATORIO for t in saiu), saiu
    assert all(t in BLOCO_APLICADO for t in entrou), entrou


def test_o_botao_copia_so_o_que_entrou():
    copiado = _texto_copiado(_html_revisao())
    assert BLOCO_APLICADO in copiado
    assert BLOCO_RELATORIO not in copiado


def test_o_diff_preserva_o_negrito_em_vez_de_parti_lo():
    """`segmentos()` continua sendo a leitura única do negrito; o diff só a fatia mais fino."""
    markdown = "## II – FUNDAMENTAÇÃO\n\nO pedido é **procedente** em parte.\n"
    achado = dict(ACHADO_NEUTRO, ancora="O pedido é",
                  antes="O pedido é **procedente** em parte.",
                  depois="O pedido é **procedente**, na forma do art. 5º.")
    documento = _html_revisao(markdown, achados=[achado])
    assert "<strong>procedente</strong>" in _secao_da_peca(documento)
    assert "*" not in _secao_da_peca(documento)
    assert _texto_copiado(documento).endswith("O pedido é procedente, na forma do art. 5º.")


# ─────────────────── 9. diff desligado dá a peça limpa ───────────────────


def test_com_o_diff_desligado_o_texto_visivel_e_o_texto_copiado():
    """Comparados os dois, e não afirmados iguais.

    É essa igualdade que faz o botão dispensar o alternador: quem quiser só a peça não precisa
    desligar nada, porque o Copiar já entrega o que a folha mostraria com o diff desligado.
    """
    documento = _html_revisao()
    assert _tags_escondidas(documento, {"sem-diff"}) == {"del"}
    assert _texto_visivel(documento, {"sem-diff"}) == _texto_copiado(documento)


def test_com_o_diff_ligado_a_folha_mostra_mais_do_que_o_botao_copia():
    """Guarda contra a igualdade que passaria por o `<del>` não existir na página."""
    documento = _html_revisao()
    assert _tags_escondidas(documento, set()) == set()
    assert _texto_visivel(documento) != _texto_copiado(documento)


def test_o_alternador_de_diff_comeca_ligado():
    """A primeira leitura é para conferir o que mudou."""
    documento = _html_revisao()
    barra = documento.split('class="barra"')[1].split("</header>")[0]
    assert 'id="alternar-diff" aria-pressed="true"' in barra
    assert '<body class="revisao">' in documento


# ─────────────────── 10. os dois alternadores são independentes ───────────────────


COMBINACOES = [(), ("sem-diff",), ("sem-notas",), ("sem-diff", "sem-notas")]


def test_as_quatro_combinacoes_renderizam_e_copiam_o_mesmo_texto():
    documento = _html_revisao()
    estilo = documento.split("<style>")[1].split("</style>")[0]
    copias = set()
    for classes in COMBINACOES:
        for classe in classes:
            assert f"body.{classe}" in estilo, classe
        copias.add(_texto_copiado(documento))
        assert _texto_visivel(documento, set(classes))
    assert len(copias) == 1
    assert BLOCO_APLICADO in copias.pop()


def test_cada_alternador_mexe_na_sua_classe_e_so_nela():
    """Desligar o diff não esconde as notas, e desligar as notas não tira as marcas do texto."""
    estilo = _html_revisao().split("<style>")[1].split("</style>")[0]
    do_diff = [l for l in estilo.splitlines() if "body.sem-diff" in l]
    das_notas = [l for l in estilo.splitlines() if "body.sem-notas" in l]
    assert do_diff and das_notas
    for regra in do_diff:
        assert ".nota" not in regra and "painel-lateral" not in regra, regra
    for regra in das_notas:
        assert "del " not in regra and "ins " not in regra, regra


def test_o_copiador_nao_consulta_o_estado_dos_alternadores():
    """Se a cópia lesse o que está visível, desligar o diff mudaria o que vai para o PJe."""
    trecho = SCRIPT_REVISAO.split("function textoDoBloco")[1].split("function copiaAntiga")[0]
    for marca in ("classList", "getComputedStyle", "sem-diff", "sem-notas", "offsetParent"):
        assert marca not in trecho, marca


def test_os_dois_alternadores_declaram_aria_pressed_e_o_copiar_nao():
    barra = _html_revisao().split('class="barra"')[1].split("</header>")[0]
    assert barra.count("aria-pressed") == 2
    copiar = barra.split('id="copiar-peca"')[0].split("<button")[-1]
    assert "aria-pressed" not in copiar


# ─────────────────── a barra fixa, o painel lateral e as três faixas ───────────────────


def test_a_barra_e_fixa_fica_acima_da_folha_e_a_folha_a_desconta():
    """Sem o `scroll-margin-top`, a navegação do painel deposita o trecho debaixo da barra."""
    estilo = _html_revisao().split("<style>")[1].split("</style>")[0]
    barra = estilo.split(".barra {")[1].split("}")[0]
    assert "position: sticky" in barra and "top: 0" in barra
    assert "z-index: 30" in barra
    assert "height: var(--altura-barra)" in barra
    assert estilo.count("scroll-margin-top: var(--altura-barra)") >= 2


def test_a_barra_traz_processo_modalidade_e_estado_corrente():
    barra = _html_revisao().split('class="barra"')[1].split("</header>")[0]
    assert "0000003-00.2026.4.03.0000" in barra
    assert "Sentença" in barra
    assert 'role="status"' in barra
    assert "diff ligado" in barra and "notas à vista" in barra


def test_o_indice_leva_ao_trecho_e_o_trecho_tem_o_alvo():
    documento = _html_revisao()
    indice = documento.split('class="indice"')[1].split("</ol>")[0]
    alvos = re.findall(r'href="#([^"]+)"', indice)
    assert len(alvos) == len(OS_TRES)
    for alvo in alvos:
        assert f'id="{alvo}"' in _secao_da_peca(documento), alvo


def test_as_tres_faixas_e_a_gaveta_estao_no_estilo():
    documento = _html_revisao()
    estilo = documento.split("<style>")[1].split("</style>")[0]
    assert "max-width: 1200px" in estilo and "max-width: 900px" in estilo
    estreito = estilo.split("@media (max-width: 900px)")[1]
    assert "grid-row: var(--rn)" in estreito
    assert 'window.matchMedia("(max-width: 900px)")' in documento
    assert '<details class="painel-lateral"' in documento


def test_a_folha_da_revisao_continua_com_a_medida_da_peca():
    documento = _html_revisao()
    for marca in ("21cm", "Arial", "12pt", "justify", "1.15", "1.5cm", "2cm"):
        assert marca in documento, marca


# ─────────────────── a CLI do modo revisão ───────────────────


def _achados_no_disco(tmp_path, dados=None):
    caminho = tmp_path / "achados.json"
    caminho.write_text(json.dumps(dados or _dados(), ensure_ascii=False), encoding="utf-8")
    return caminho


def test_cli_com_revisao_grava_e_repete_o_fechamento(tmp_path, monkeypatch, capsys):
    saida = tmp_path / "revisao.html"
    codigo = _rodar(monkeypatch, _minuta(tmp_path), saida,
                    "--revisao", _achados_no_disco(tmp_path))
    assert codigo == 0
    capturado = capsys.readouterr()
    assert capturado.out.strip() == str(saida.resolve())
    assert "revisão: Assinável depois de resolvida a pendência." in capturado.err
    assert "revisão: 1 pendência(s) de 3 achado(s)." in capturado.err
    assert "A data da conclusão ainda não foi conferida nos autos." in capturado.err
    assert 'class="barra"' in saida.read_text(encoding="utf-8")


def test_cli_com_ancora_orfa_sai_1_e_nao_grava(tmp_path, monkeypatch, capsys):
    orfao = dict(ACHADO_NEUTRO, ancora="Trata-se de execução fiscal", antes="", depois="")
    achados = _achados_no_disco(tmp_path, _dados([orfao]))
    saida = tmp_path / "revisao.html"
    assert _rodar(monkeypatch, _minuta(tmp_path), saida, "--revisao", achados) == 1
    capturado = capsys.readouterr()
    assert capturado.err.startswith("ERRO DE REVISÃO:")
    assert "Traceback" not in capturado.err
    assert not saida.exists()


def test_cli_com_revisao_ilegivel_sai_como_erro_de_entrada(tmp_path, monkeypatch, capsys):
    saida = tmp_path / "revisao.html"
    assert _rodar(monkeypatch, _minuta(tmp_path), saida,
                  "--revisao", tmp_path / "nao-existe.json") == 1
    assert capsys.readouterr().err.startswith("ERRO DE ENTRADA:")
    assert not saida.exists()


def test_cli_sem_revisao_continua_gerando_a_pre_visualizacao(tmp_path, monkeypatch, capsys):
    """A flag é opcional, e sem ela nada do envelope de revisão entra na página."""
    saida = tmp_path / "minuta.html"
    assert _rodar(monkeypatch, _minuta(tmp_path), saida) == 0
    documento = saida.read_text(encoding="utf-8")
    assert 'class="barra"' not in documento and "<script" not in documento


# ─────────────────── a revisão contra um modelo real do acervo ───────────────────


def test_o_modelo_real_aceita_o_envelope_de_revisao(tmp_path):
    """Modelo real tem `###` em série, tabela e transcrição longa: é ali que a âncora se prova."""
    minuta = preencher(MODELO_MS)
    longo = next(b for b in blocos_do_dialeto(minuta)
                 if b.tipo == "paragrafo" and len(b.texto.split()) > 12 and "**" not in b.texto)
    achado = dict(ACHADO_SEM_ALTERACAO, ancora=" ".join(longo.texto.split()[:8]))
    saida = tmp_path / "revisao-real.html"
    escrever_html(minuta, saida, _revisao([achado], modo="achados"))
    documento = saida.read_text(encoding="utf-8")
    assert [t for _, t in _blocos_da_peca(documento)] == _texto_do_html(html_da_minuta(minuta))
    assert _texto_copiado(documento).count(achado["ancora"]) == 1
    for marca in AUTOCONTIDO:
        assert marca not in documento, marca


# ══════════════ j) a formatação do título: parágrafo de corpo com negrito ══════════════
# Defeito achado pelo magistrado em 06/08/2026. O conversor emitia título em 16pt e 14pt, alinhado
# à esquerda e sem recuo, contra a sistemática do gabinete e contra o gerador que produz os
# modelos. A fonte da verdade é `biblioteca-modelos/mandados-de-seguranca/_gerador/base.js`,
# nas funções `H()` e `subH()` — parágrafo comum com negrito, sem tamanho próprio, com o mesmo
# recuo e justificado —, e `.../AGENTS.md`, que é expresso: tudo Arial 12, e não se usa estilo
# de título do Word. O que segue prende o conversor à forma do gerador.

COM_TITULOS = (LIMPO + "\n## II – FUNDAMENTAÇÃO\n\nO pedido procede.\n"
               "\n### Do caso concreto\n\nA perícia é conclusiva.\n")

REGRA_CSS = re.compile(r"([^{}]+)\{([^{}]*)\}")
COMENTARIO_CSS = re.compile(r"/\*.*?\*/", flags=re.DOTALL)


def _estilo(documento):
    return documento.split("<style>")[1].split("</style>")[0]


def _propriedade(estilo, seletor, propriedade):
    """A última declaração daquela propriedade para aquele seletor exato, ou None.

    Leitura do arquivo, e não da memória de quem escreveu o teste: apagada a declaração, o
    valor volta a ser None e o teste que a exige cai junto. O comentário sai antes da leitura:
    prosa entre regras entraria no seletor da regra seguinte, e a vírgula do português passaria
    por vírgula de lista de seletores.
    """
    valor = None
    for seletores, corpo in REGRA_CSS.findall(COMENTARIO_CSS.sub("", estilo)):
        if seletor not in [s.strip() for s in seletores.split(",")]:
            continue
        for declaracao in corpo.split(";"):
            nome, dois_pontos, bruto = declaracao.partition(":")
            if dois_pontos and nome.strip() == propriedade:
                valor = bruto.strip()
    return valor


def _tamanho_efetivo(estilo, cadeia):
    """O tamanho de fonte que sobra no elemento, descendo a cadeia de ancestrais.

    `inherit` não zera o que veio de cima: conserva. É por isso que `.peca h2` declarando
    `inherit` termina com o mesmo tamanho de `.peca p`, que não declara nada.
    """
    valor = None
    for seletor in cadeia:
        declarado = _propriedade(estilo, seletor, "font-size")
        if declarado and declarado != "inherit":
            valor = declarado
    return valor


def test_o_titulo_e_o_corpo_tem_o_mesmo_tamanho_de_fonte_efetivo_na_folha():
    """O teste que o o magistrado pediu: falha se o tamanho do título divergir do tamanho do corpo."""
    estilo = _estilo(_html(COM_TITULOS))
    do_corpo = _tamanho_efetivo(estilo, [".peca", ".peca p"])
    assert do_corpo == "12pt", do_corpo
    for seletor in (".peca h2", ".peca h3"):
        # A declaração tem de existir: sem ela o navegador aplica a escala própria de `h2` e
        # `h3`, e a folha volta a mostrar título maior que o corpo.
        assert _propriedade(estilo, seletor, "font-size") is not None, seletor
        assert _tamanho_efetivo(estilo, [".peca", seletor]) == do_corpo, seletor


def test_o_titulo_da_folha_repete_recuo_alinhamento_e_entrelinha_do_corpo():
    estilo = _estilo(_html(COM_TITULOS))
    for seletor in (".peca h2", ".peca h3"):
        assert _propriedade(estilo, seletor, "text-indent") == "1.5cm", seletor
        assert _propriedade(estilo, seletor, "text-align") == "inherit", seletor
        assert _propriedade(estilo, seletor, "line-height") == "inherit", seletor
        assert _propriedade(estilo, seletor, "font-weight") == "bold", seletor
    assert _propriedade(estilo, ".peca p", "text-indent") == "1.5cm"
    assert _propriedade(estilo, ".peca", "text-align") == "justify"
    assert _propriedade(estilo, ".peca", "line-height") == "1.15"


def test_a_folha_nao_transforma_a_caixa_do_rotulo_de_secao():
    """`I – RELATÓRIO` vem em maiúsculas do texto do modelo; transformar caixa alteraria o autor."""
    documento = _html(COM_TITULOS + "\n## Da parte minúscula\n")
    corpo = _secao_da_peca(documento)
    assert "<h2>I – RELATÓRIO</h2>" in corpo
    assert "<h2>Da parte minúscula</h2>" in corpo
    estilo = _estilo(documento)
    for seletor in (".peca", ".peca p", ".peca h2", ".peca h3"):
        assert _propriedade(estilo, seletor, "text-transform") is None, seletor


def test_o_quadro_desce_para_corpo_10_e_so_ele():
    """Decisão do magistrado: corpo 10 na tabela, e o `w:sz` 20 do DOCX é o mesmo número."""
    estilo = _estilo(_html(LIMPO + TABELA))
    assert _propriedade(estilo, ".peca table", "font-size") == "10pt"
    assert _tamanho_efetivo(estilo, [".peca", ".peca p"]) == "12pt"


def test_o_titulo_da_revisao_herda_a_mesma_formatacao():
    """O envelope de revisão não pode reintroduzir tamanho próprio de título por outra porta."""
    estilo = _estilo(_html_revisao(COM_TITULOS, achados=[ACHADO_SEM_ALTERACAO]))
    do_corpo = _tamanho_efetivo(estilo, [".peca", ".peca p"])
    for seletor in (".peca h2", ".peca h3"):
        assert _tamanho_efetivo(estilo, [".peca", seletor]) == do_corpo, seletor


# ═════════ 11. a nota não desloca a peça — o desenho da margem corrigido em 06/08/2026 ═════════
# A montagem anterior punha peça e nota na mesma grade, uma linha por bloco, e nota longa
# esticava a linha daquele bloco e empurrava o parágrafo seguinte. Foi isso que o magistrado viu
# quebrar. Os testes desta seção prendem o desenho novo: peça em coluna contínua, notas em
# coluna própria, e alinhamento por medida feita depois do layout.

NOTA_LONGA = (
    "A conferência deste trecho é longa de propósito. " * 6
    + "**Ela ocupa vários parágrafos** e fica ao lado de um bloco curto, que é o caso "
    "que quebrou o layout anterior: a nota esticava a linha da grade e empurrava o "
    "parágrafo seguinte da peça, deixando buraco irregular na minuta. " * 4)
ALTERNATIVA_LONGA = "Redação substituta igualmente longa, para a nota crescer ainda mais. " * 6


def _achado_longo(**extra):
    return dict(ACHADO_SEM_ALTERACAO, nota=NOTA_LONGA, alternativa=ALTERNATIVA_LONGA, **extra)


def test_nota_longa_ao_lado_de_bloco_curto_nao_muda_a_peca():
    """`É o relatório.` é o bloco mais curto da minuta, e é ele que recebe a nota gigante."""
    curta = dict(ACHADO_SEM_ALTERACAO, nota="Conferido.")
    com_curta = _html_revisao(achados=[curta])
    com_longa = _html_revisao(achados=[_achado_longo()])
    assert _secao_da_peca(com_curta) == _secao_da_peca(com_longa)
    assert _blocos_da_peca(com_curta) == _blocos_da_peca(com_longa)
    assert len(com_longa) > len(com_curta), "a nota longa não chegou à página"
    assert NOTA_LONGA.replace("**", "") not in _secao_da_peca(com_longa)


def test_a_sequencia_de_paragrafos_e_a_mesma_com_e_sem_notas():
    """Com nota e sem nota, a peça é a mesma lista de blocos, na mesma ordem e na mesma posição."""
    sem_nota = _blocos_da_peca(_html(LIMPO))
    com_nota = _blocos_da_peca(_html_revisao(achados=[_achado_longo()], modo="achados"))
    assert com_nota == sem_nota
    assert [i for i, (a, b) in enumerate(zip(com_nota, sem_nota)) if a != b] == []


def test_a_nota_mora_em_coluna_propria_fora_da_coluna_da_peca():
    """Nota dentro da coluna da peça voltaria a empurrar parágrafo; ela é irmã, e não filha."""
    documento = _html_revisao(achados=[_achado_longo()])
    anotada = documento.split('<div class="folha-anotada">')[1].split("</div></div>")[0]
    coluna_da_peca, _, coluna_das_notas = anotada.partition('<div class="faixa-notas"')
    assert 'class="nota ' not in coluna_da_peca
    assert 'class="nota ' in coluna_das_notas
    assert coluna_da_peca.count('<section class="peca">') == 1
    assert "</section></div>" in coluna_da_peca


def test_a_peca_corre_continua_e_so_abaixo_de_900px_a_nota_a_interrompe():
    """A guarda contra a volta da grade por bloco, que é o defeito que esta versão corrige."""
    estilo = _estilo(_html_revisao())
    largo, faixa_estreita = estilo.split("@media (max-width: 900px)")
    assert "display: contents" not in largo
    assert "grid-row" not in largo
    assert "grid-template-columns" not in largo
    # E abaixo de 900 px a nota desce para debaixo do trecho, em grade de uma coluna só.
    assert "grid-template-columns: minmax(0, 1fr)" in faixa_estreita
    assert faixa_estreita.count("grid-row: var(--rn)") == 2


def test_a_coluna_de_notas_e_um_terco_da_coluna_da_peca():
    """A largura da peça é a que manda: ela guarda a medida de leitura, a nota se ajusta a ela."""
    estilo = _estilo(_html_revisao())
    folha = estilo.split(".revisao .folha {")[1].split("}")[0]
    faixa = estilo.split(".faixa-notas {")[1].split("}")[0]
    assert "flex: 0 0 21cm" in folha
    assert "calc(21cm / 3)" in faixa


def test_cada_nota_aponta_para_a_ancora_que_existe_na_peca():
    """Alinhamento por medida exige o alvo; nota sem âncora ficaria pendurada em lugar nenhum."""
    documento = _html_revisao()
    alvos = re.findall(r'data-ancora="([^"]+)"', documento)
    assert len(alvos) == len(OS_TRES)
    dentro = _secao_da_peca(documento)
    for alvo in alvos:
        assert f'id="{alvo}"' in dentro, alvo


def _trecho_do_alinhar():
    """O corpo de `alinhar()`, do cabeçalho da função até a declaração seguinte."""
    return SCRIPT_REVISAO.split("function alinhar")[1].split("var pendente")[0]


def test_o_script_alinha_a_nota_por_medida_feita_depois_do_layout():
    """Posição de nota é deslocamento medido, e não linha de grade: é o que separa os desenhos."""
    for marca in ("function alinhar", "getBoundingClientRect", "data-ancora", "style.top"):
        assert marca in SCRIPT_REVISAO, marca
    assert 'window.addEventListener("resize", alinhar)' not in SCRIPT_REVISAO
    assert 'window.addEventListener("resize", agendar)' in SCRIPT_REVISAO
    assert 'window.addEventListener("load", agendar)' in SCRIPT_REVISAO
    # `agendar()` adia a medida para o quadro seguinte. Medida tirada dentro do próprio evento
    # de `resize` lê a largura de antes do reajuste, e a página nascia com as notas no topo.
    assert "requestAnimationFrame" in SCRIPT_REVISAO


def test_o_deslocamento_da_nota_nao_e_margem_em_item_de_fluxo():
    """O defeito de 06/08/2026 à tarde, e a razão de ele existir.

    Margem escrita numa nota em fluxo empurra todas as irmãs seguintes: medida a nota 2 depois
    de a nota 1 já ter descido, ela aparece abaixo da própria âncora, o deslocamento sai
    negativo e a condição de descida não faz nada. Com sete achados o erro acumulava até 675 px.
    Teste estático não alcança o alinhamento — a prova é no navegador —, mas alcança isto: o
    alinhamento não escreve margem nenhuma, e só escreve o que não move irmão.
    """
    trecho = _trecho_do_alinhar()
    assert "marginTop" not in trecho, "a margem em fluxo voltou ao alinhamento"
    escritas = set(re.findall(r"\.style\.(\w+)\s*=", trecho))
    assert escritas == {"top", "height"}, escritas
    # `top` só desloca sem mover irmão em elemento fora de fluxo, e é a classe que o tira dele.
    assert 'classList.add("com-medida")' in trecho.replace("MEDIDA", '"com-medida"')
    assert 'classList.remove("com-medida")' in trecho.replace("MEDIDA", '"com-medida"')


def test_a_nota_deslocada_sai_do_fluxo_da_propria_coluna():
    """A contrapartida no estilo: sem `position: absolute`, `top` não desloca nada."""
    estilo = _estilo(_html_revisao())
    largo = estilo.split("@media (max-width: 900px)")[0]
    regra = largo.split(".faixa-notas.com-medida > .nota {")[1].split("}")[0]
    assert "position: absolute" in regra
    assert "margin: 0" in regra, "margem residual na nota fora de fluxo desalinha o topo"
    coluna = largo.split(".faixa-notas.com-medida {")[1].split("}")[0]
    assert "position: relative" in coluna, "sem contexto, o topo seria o da página"


def test_o_alinhamento_mede_todas_as_ancoras_antes_de_posicionar_qualquer_nota():
    """Medir e posicionar intercalados foi o defeito; a ordem das três passadas é a correção."""
    trecho = _trecho_do_alinhar()
    ultima_medida = trecho.rindex("getBoundingClientRect")
    primeira_posicao = trecho.index(".style.top = topos[i]")
    assert ultima_medida < primeira_posicao, \
        "a primeira nota foi posicionada antes de a última ser medida"


def test_a_colisao_desce_a_seguinte_e_nunca_sobe_a_primeira():
    """A resolução de colisão sobreviveu à mudança: ela passou a operar sobre posição calculada."""
    trecho = _trecho_do_alinhar()
    assert "var piso = 0" in trecho
    assert "alvos[i] > piso ? alvos[i] : piso" in trecho, "a nota deixou de descer o mínimo"
    assert "piso = topo + alturas[i] + folga" in trecho, "a nota seguinte pode sobrepor"


def test_a_folga_entre_notas_vem_do_estilo_e_nao_de_um_segundo_numero():
    """Dois números para a mesma folga envelhecem em um deles sem avisar no outro."""
    trecho = _trecho_do_alinhar()
    assert "getComputedStyle(notas[0]).marginBottom" in trecho
    estilo = _estilo(_html_revisao())
    nota = estilo.split("\n.nota {")[1].split("}")[0]
    assert re.search(r"margin: 0 0 [\d.]+rem", nota), nota


def test_a_coluna_de_notas_nao_cola_margem_entre_notas():
    """Margem colada faz a nota parar acima da própria âncora; item de flex não cola margem."""
    estilo = _estilo(_html_revisao())
    faixa = estilo.split(".faixa-notas {")[1].split("}")[0]
    assert "display: flex" in faixa and "flex-direction: column" in faixa


def test_o_alinhamento_nao_toca_em_nenhum_bloco_da_peca():
    """Se o alinhamento escrevesse no bloco ancorado, a nota voltaria a mover a peça."""
    trecho = SCRIPT_REVISAO.split("function alinhar")[1].split("function alternador")[0]
    assert "alvo.style" not in trecho
    assert "peca.style" not in trecho
    for marca in ("appendChild", "insertBefore", "removeChild", "innerHTML"):
        assert marca not in trecho, marca


def test_a_nota_longa_nao_faz_a_pagina_tocar_a_rede():
    documento = _html_revisao(achados=[_achado_longo()])
    for marca in AUTOCONTIDO:
        assert marca not in documento, marca
