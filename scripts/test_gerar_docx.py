import io
import json
import os
import re
import sys
import unicodedata
import zipfile
from pathlib import Path

import pytest

from gerar_docx import (CHAVES_PJE, ErroDeEntrada, conferir_inventario, escrever_docx, main,
                        validar)

LIMPO = """## I – RELATÓRIO

Trata-se de mandado de segurança impetrado por Fulano de Tal contra o Delegado da Receita Federal em Cidade Exemplo, em que se discute a mora administrativa (Num. 12345678, p. 2).

Vieram os autos conclusos.

É o relatório.

Passo a decidir.
"""


def test_texto_limpo_sem_bloqueio_nem_aviso():
    assert validar(LIMPO) == ([], [])


@pytest.mark.parametrize("sujo,marca", [
    ("\nO documento <mark>IDPROVA</mark> comprova.\n", "mark"),
    ("\nTrata-se de #{processoTrfHome.instance.classeJudicial}.\n", "PJe"),
    ("\nJuntou o documento [ID da prova].\n", "colchete"),
    ("\nHipótese A — Pessoa natural com renda inferior.\n", "Hipótese"),
])
def test_bloqueios(sujo, marca):
    bloqueios, _ = validar(LIMPO + sujo)
    assert any(marca in b for b in bloqueios)


@pytest.mark.parametrize("citacao", [
    "> O laudo registra: \"[...] há incapacidade total\".\n",
    "> A testemunha declarou que o réu \"saiu depois [sic] do fato\".\n",
    "> \"[...] trecho preservado [sic].\"\n",
    "> A testemunha declarou que \"[o acusado] saiu depois do fato\".\n",
    "> O laudo registra: \"[…] há incapacidade total\".\n",
    "O laudo registra: “Não se demonstrou [...] relação causal.” (Num. 12345678).\n",
    "O laudo registra: “Não se demonstrou […] relação causal.” (Num. 12345678).\n",
    "A testemunha declarou: \"[o acusado] saiu depois [sic] do fato\".\n",
])
def test_anotacoes_e_acrescimos_entre_colchetes_sao_legitimos_em_citacao(citacao):
    """Supressão, `sic` e acréscimo gramatical podem pertencer à citação literal."""
    bloqueios, _ = validar(LIMPO + "\n" + citacao)
    assert bloqueios == [], bloqueios


@pytest.mark.parametrize("residuo", [
    "> [NOME] afirmou que presenciou o fato.\n",
    "> O laudo de [DATA] concluiu pela incapacidade.\n",
    "> A testemunha mencionou \"[ID da prova]\" no depoimento.\n",
    "O laudo registra: “Consultei [ID da prova] antes da conclusão.”\n",
    "> \"[...] trecho\", conforme [NUMERO].\n",
    "O laudo registra [sic] fora de citação direta.\n",
    "O laudo registra […] fora de citação literal.\n",
    "O campo [X] não foi preenchido.\n",
    "> O depoente referido como [X] confirmou o fato.\n",
])
def test_excecao_de_citacao_nao_disfarca_campo_residual(residuo):
    bloqueios, _ = validar(LIMPO + "\n" + residuo)
    assert any("colchete residual" in bloqueio for bloqueio in bloqueios), bloqueios


@pytest.mark.parametrize("sujo", [
    "\nJuntou o documento <mark>IDPROVA.\n",
    "\nJuntou o documento IDPROVA</mark>.\n",
    "\nJuntou o documento <MARK>IDPROVA</MARK>.\n",
    "\nJuntou o documento <mark >IDPROVA.\n",
])
def test_marca_pela_metade_ou_em_caixa_alta_bloqueia(sujo):
    """Preencher é apagar <mark>...</mark> inteiro; meia tag apagada não pode passar."""
    bloqueios, _ = validar(LIMPO + sujo)
    assert any("mark" in b for b in bloqueios)


@pytest.mark.parametrize("sujo", [
    "\n*se procedente: implanta o benefício desde a DER*\n",
    "\nDois desfechos, *ou: extingue sem resolução de mérito*.\n",
])
def test_condicional_em_italico_bloqueia(sujo):
    """Asterisco simples é a marca do condicional que sobrou do modelo por resolver."""
    bloqueios, _ = validar(LIMPO + sujo)
    assert any("condicional editorial" in b for b in bloqueios), bloqueios


@pytest.mark.parametrize("negrito", [
    "\n**Se o juízo entender pela procedência:** a consequência é a implantação.\n",
    "\n**Próximo ato.** Voltem conclusos para sentença.\n",
    "\n**ou:** o parecer aponta a via do art. 20.\n",
])
def test_lead_in_em_negrito_nao_vira_condicional_editorial(negrito):
    """Casando asterisco único, o padrão também casava negrito. Análise e parecer passam por
    este mesmo script e usam lead-in em negrito como estrutura prescrita — a própria
    `gabinete-parecer/SKILL.md` escreve `**Próximo ato.**` —, de modo que o falso positivo
    barraria peça correta."""
    bloqueios, _ = validar(LIMPO + negrito)
    assert bloqueios == [], bloqueios


def test_breve_relatorio_bloqueia():
    bloqueios, _ = validar(LIMPO.replace("É o relatório.", "É o breve relatório."))
    assert any("breve relatório" in b for b in bloqueios)


@pytest.mark.parametrize(("sujo", "marca"), [
    ("\nO vault foi consultado antes da análise.\n", "vault"),
    ("\nA biblioteca foi consultada antes da análise.\n", "biblioteca de trabalho"),
    ("\nA biblioteca de trabalho foi consultada.\n", "biblioteca de trabalho"),
    ("\nO prompt da tarefa determinou esta abordagem.\n", "prompt ou skill"),
    ("\nO template adotado prevê esta conclusão.\n", "template"),
    ("\nO modelo selecionado orienta o desfecho.\n", "modelo de redação"),
    ("\nO modelo orientou a conclusão.\n", "modelo de redação"),
    ("\nOs PDFs fornecidos sustentam a alegação.\n", "PDF ou arquivo fornecido"),
    ("\nO PDF confirma a alegação.\n", "PDF ou arquivo fornecido"),
    ("\nOs arquivos fornecidos para esta análise sustentam a conclusão.\n",
     "PDF ou arquivo fornecido"),
    ("\nO inventário dos autos registra a petição inicial.\n", "inventário de trabalho"),
    ("\nApós a conferência dos documentos, a pretensão foi acolhida.\n",
     "busca ou conferência interna"),
    ("\nO conversor gerou o arquivo final.\n", "execução de ferramenta"),
    ("\nO gerador do sistema produziu o DOCX.\n", "execução de ferramenta"),
    ("\nA ferramenta confirmou a referência.\n", "execução de ferramenta"),
    ("\nPara redigir a futura minuta, deve-se seguir esta orientação.\n",
     "instrução para redigir futura minuta"),
    ("\nNa futura minuta, inclua a preliminar.\n", "instrução para redigir futura minuta"),
])
def test_metadiscurso_interno_bloqueia(sujo, marca):
    bloqueios, _ = validar(LIMPO + sujo)
    assert any(marca in bloqueio for bloqueio in bloqueios), bloqueios
    assert all("reformule como conteúdo jurídico direto" in bloqueio for bloqueio in bloqueios)


def test_termos_juridicos_homonimos_nao_viram_metadiscurso():
    texto = (LIMPO + "\nO inventário do falecido e a execução fiscal são questões jurídicas "
             "distintas. O modelo de negócio da parte não altera a conclusão. O Comando do "
             "Exército determinou a medida. Após verificação da incapacidade, o laudo apontou "
             "restrição funcional.\n")
    bloqueios, _ = validar(texto)
    assert bloqueios == []


@pytest.mark.parametrize("texto", [
    "Os documentos anexados à inicial demonstram o vínculo.",
    "Após a pesquisa realizada pelo SISBAJUD, localizou-se saldo.",
    "A sentença deve conter relatório, fundamentação e dispositivo.",
    "O inventário dos documentos digitais apreendidos descreve os arquivos.",
    "O modelo de decisão automatizada adotado pela Administração é discriminatório.",
    "Os arquivos disponibilizados pelo acusado em rede P2P continham as imagens.",
    "O arquivo recebido pela autoridade policial teve o hash preservado.",
    "O modelo orientou a decisão automatizada da Administração.",
    "O fato gerador do sistema tributário ocorreu em janeiro.",
])
def test_redacao_juridica_direta_nao_vira_metadiscurso(texto):
    bloqueios, _ = validar(LIMPO + "\n" + texto + "\n")
    assert bloqueios == []


LINHA_TEMA_393 = (
    "RE 628.624 ED/MG. STF, Tribunal Pleno, rel. Min. Edson Fachin, julgamento em 18/08/2020 "
    "(sessão virtual de 07 a 17/08/2020), DJe 11/09/2020, Tema 393 da repercussão geral. "
    "Fonte oficial conferida: https://portal.stf.jus.br/processos/detalhe.asp?incidente=3935933 "
    "(inteiro teor oficial: "
    "https://portal.stf.jus.br/processos/downloadPeca.asp?id=15344363264&ext=.pdf)")


@pytest.mark.parametrize("texto", [
    LINHA_TEMA_393,
    "Inteiro teor: <https://portal.stf.jus.br/processos/downloadPeca.asp?id=1&ext=.pdf>.",
    "Disponível em: https://www.stf.jus.br/arquivo/cms/acordao.pdf. Acesso em: 15 set. 2026.",
    "Nota técnica em http://www.cjf.jus.br/pdf/nota.PDF, item 3.",
])
def test_pdf_dentro_de_url_nao_vira_metadiscurso(texto):
    """Os quatro modelos ECA citam o Tema 393 com o link do inteiro teor do STF, que termina em
    `ext=.pdf`; casando o "pdf" da URL, a trava recusava toda minuta feita a partir deles. O
    link é ponteiro para a fonte oficial, não relato de arquivo fornecido."""
    bloqueios, _ = validar(LIMPO + "\n" + texto + "\n")
    assert bloqueios == [], bloqueios


@pytest.mark.parametrize("sujo", [
    "O PDF confirma a alegação, conforme https://portal.stf.jus.br/a.asp?id=1&ext=.pdf.",
    "Conforme https://portal.stf.jus.br/a.asp?id=1&ext=.pdf, o PDF confirma a alegação.",
    "O arquivo laudo.pdf confirma a alegação.",
])
def test_pdf_fora_da_url_continua_bloqueando(sujo):
    """A isenção é da URL, não da linha nem da extensão: "PDF" em prosa ao lado do link, antes ou
    depois dele, e o nome de arquivo solto seguem sendo referência ao arquivo fornecido."""
    bloqueios, _ = validar(LIMPO + "\n" + sujo + "\n")
    assert any("PDF ou arquivo fornecido" in b for b in bloqueios), bloqueios


@pytest.mark.parametrize("texto", [
    'O e-mail relaciona o anexo “Resposta.pdf” (Num. 597558179, p. 1).',
    'JUNTE-SE o arquivo "Resposta.pdf" mencionado no e-mail (Num. 597558179).',
])
def test_nome_literal_de_anexo_com_fonte_processual_nao_bloqueia(texto):
    bloqueios, _ = validar(LIMPO + "\n\n" + texto)
    assert bloqueios == [], bloqueios


@pytest.mark.parametrize("texto", [
    'O arquivo “Resposta.pdf” confirma a alegação.',
    'O e-mail menciona “Resposta.pdf”.\n\nA defesa peticionou (Num. 597558179).',
    'O PDF confirma a alegação e cita “Resposta.pdf” (Num. 597558179).',
    'Os arquivos fornecidos para esta análise incluem “Resposta.pdf” (Num. 597558179).',
])
def test_excecao_de_nome_documentado_preserva_bloqueio_de_metadiscurso(texto):
    bloqueios, _ = validar(LIMPO + "\n\n" + texto)
    assert any("PDF ou arquivo fornecido" in b for b in bloqueios), bloqueios


@pytest.mark.parametrize("cliche", ["crucial", "Em conclusão", "em síntese"])
def test_cliche_e_aviso_nao_bloqueio(cliche):
    """Três modelos aprovados trazem esses termos dentro de transcrição do STJ."""
    bloqueios, avisos = validar(LIMPO + f"\nDecidiu-se, {cliche}: o pedido procede.\n")
    assert bloqueios == []
    assert any(cliche.lower() in a.lower() for a in avisos)


def test_escrever_docx_recusa_bloqueio(tmp_path):
    with pytest.raises(ValueError):
        escrever_docx(LIMPO + "\n<mark>IDPROVA</mark>\n", tmp_path / "s.docx")


def test_escrever_docx_aceita_aviso(tmp_path):
    saida = tmp_path / "s.docx"
    escrever_docx(LIMPO + "\nDecidiu-se, em síntese: procede.\n", saida)
    assert saida.is_file()


def test_aviso_sai_em_stderr_e_nao_em_stdout(tmp_path, capsys):
    """Aviso silencioso passa despercebido: é o mecanismo do clichê em transcrição."""
    escrever_docx(LIMPO + "\nDecidiu-se, em síntese: procede.\n", tmp_path / "s.docx")
    capturado = capsys.readouterr()
    assert "em síntese" in capturado.err
    assert "aviso" in capturado.err.lower()
    assert capturado.out == ""


def test_sem_aviso_nada_sai_em_stderr(tmp_path, capsys):
    escrever_docx(LIMPO, tmp_path / "s.docx")
    assert capsys.readouterr().err == ""


def test_pacote_valido_e_formatado(tmp_path):
    saida = tmp_path / "sentenca.docx"
    escrever_docx(LIMPO, saida)
    with zipfile.ZipFile(saida) as pacote:
        assert "word/document.xml" in pacote.namelist()
        assert pacote.testzip() is None
        xml = pacote.read("word/document.xml").decode("utf-8")
    for marca in ('w:ascii="Arial"', 'w:sz w:val="24"', 'w:jc w:val="both"',
                  'w:ind w:firstLine="850"', 'w:line="276"', 'w:w="11906"', 'w:top="1134"'):
        assert marca in xml, marca


def test_negrito_vira_run(tmp_path):
    saida = tmp_path / "s.docx"
    escrever_docx(LIMPO + "\nO pedido é **procedente**.\n", saida)
    with zipfile.ZipFile(saida) as pacote:
        xml = pacote.read("word/document.xml").decode("utf-8")
    assert "<w:b/>" in xml and "**" not in xml


TABELA = ("\n| Espécie | **Prazo** |\n| --- | --- |\n"
          "| Aposentadoria | 90 dias |\n| Auxílio-doença | 45 dias |\n")
CITACAO = "\n> Trecho literal da ementa.\n"


def _corpo_da_tabela(tmp_path, markdown):
    saida = tmp_path / "s.docx"
    escrever_docx(markdown, saida)
    with zipfile.ZipFile(saida) as pacote:
        return pacote.read("word/document.xml").decode("utf-8")


# A ordem dos filhos de `<w:pPr>` é sequência fixa no esquema do WordprocessingML, e não
# lista livre. `<w:jc>` vem depois de `<w:spacing>` e de `<w:ind>`; emitido antes, o arquivo
# fica fora do esquema e o Word pode pedir reparo. Só os filhos que este conversor emite.
ORDEM_DE_PPR = ["w:spacing", "w:ind", "w:jc"]
FILHOS_DE_PPR = re.compile(r"<(w:[a-zA-Z]+)\b")


def _blocos_de_ppr(xml):
    return re.findall(r"<w:pPr>(.*?)</w:pPr>", xml, flags=re.DOTALL)


def _xml_do_docx(tmp_path, markdown, nome="s.docx"):
    saida = tmp_path / nome
    escrever_docx(markdown, saida)
    with zipfile.ZipFile(saida) as pacote:
        return pacote.read("word/document.xml").decode("utf-8")


@pytest.mark.parametrize("markdown", [
    LIMPO,
    LIMPO + "\n## II – FUNDAMENTAÇÃO\n\nO pedido procede.\n",
    LIMPO + "\n### DO CASO CONCRETO\n\nA perícia é conclusiva.\n",
    LIMPO + TABELA,
    LIMPO + CITACAO,
])
def test_ordem_dos_filhos_de_ppr_segue_o_esquema(tmp_path, markdown):
    """Vale para parágrafo de corpo, título e célula de tabela — todo `<w:pPr>` que sai."""
    blocos = _blocos_de_ppr(_xml_do_docx(tmp_path, markdown))
    assert blocos, "nenhum <w:pPr> no documento"
    for bloco in blocos:
        emitidos = [t for t in FILHOS_DE_PPR.findall(bloco) if t in ORDEM_DE_PPR]
        esperado = [t for t in ORDEM_DE_PPR if t in emitidos]
        assert emitidos == esperado, f"<w:pPr> fora de sequência: {emitidos} em {bloco}"


def test_o_paragrafo_de_corpo_emite_os_tres_filhos(tmp_path):
    """Sem isto, a asserção de ordem passaria num documento que deixou de formatar o corpo."""
    blocos = _blocos_de_ppr(_xml_do_docx(tmp_path, LIMPO))
    corpo = [b for b in blocos if "w:firstLine" in b]
    assert corpo, "nenhum parágrafo de corpo com recuo de primeira linha"
    for bloco in corpo:
        assert [t for t in FILHOS_DE_PPR.findall(bloco) if t in ORDEM_DE_PPR] == ORDEM_DE_PPR


def test_citacao_direta_tem_recuo_de_quatro_centimetros_sem_primeira_linha(tmp_path):
    xml = _xml_do_docx(tmp_path, LIMPO + CITACAO)
    bloco = next(b for b in _blocos_de_ppr(xml) if 'w:left="2268"' in b)
    assert 'w:firstLine="0"' in bloco
    assert '<w:jc w:val="both"/>' in bloco
    assert 'Trecho literal da ementa.' in xml
    assert '&gt; Trecho literal' not in xml


def test_celula_de_tabela_emite_spacing_antes_de_jc(tmp_path):
    quadro = _xml_do_docx(tmp_path, LIMPO + TABELA).split("<w:tbl>")[1].split("</w:tbl>")[0]
    blocos = _blocos_de_ppr(quadro)
    assert blocos, "nenhum <w:pPr> dentro da tabela"
    for bloco in blocos:
        assert bloco.index("<w:spacing") < bloco.index("<w:jc")


def test_tabela_markdown_vira_linhas_de_tabela(tmp_path):
    """MÉRITO - MORA DO INSS traz o quadro de prazos do Tema 1.066 em tabela."""
    xml = _corpo_da_tabela(tmp_path, LIMPO + TABELA)
    assert "<w:tbl>" in xml
    assert "|" not in xml.split("<w:body>")[1]


def test_tabela_tem_uma_linha_por_linha_de_conteudo(tmp_path):
    """Três linhas de conteúdo, três <w:tr>: nem colapso numa só, nem separadora virando linha."""
    xml = _corpo_da_tabela(tmp_path, LIMPO + TABELA)
    quadro = xml.split("<w:tbl>")[1].split("</w:tbl>")[0]
    assert quadro.count("<w:tr>") == 3
    assert quadro.count("<w:tc>") == 6


def test_tabela_descarta_a_linha_separadora(tmp_path):
    """A linha `| --- |` só separa cabeçalho de corpo e não pode virar uma linha de traços."""
    xml = _corpo_da_tabela(tmp_path, LIMPO + TABELA)
    quadro = xml.split("<w:tbl>")[1].split("</w:tbl>")[0]
    assert "---" not in quadro
    assert "Espécie" in quadro and "Aposentadoria" in quadro


def test_tabela_declara_grade_com_uma_coluna_por_celula(tmp_path):
    xml = _corpo_da_tabela(tmp_path, LIMPO + TABELA)
    grade = xml.split("<w:tblGrid>")[1].split("</w:tblGrid>")[0]
    assert grade.count("<w:gridCol") == 2


def test_tabela_preserva_negrito_na_celula(tmp_path):
    xml = _corpo_da_tabela(tmp_path, LIMPO + TABELA)
    quadro = xml.split("<w:tbl>")[1].split("</w:tbl>")[0]
    assert "<w:b/>" in quadro
    assert "**" not in quadro


def test_tabela_e_seguida_de_paragrafo_de_fechamento(tmp_path):
    """O Word exige um parágrafo depois da tabela para fechar o corpo."""
    xml = _corpo_da_tabela(tmp_path, LIMPO + TABELA)
    assert xml.split("</w:tbl>")[1].startswith("<w:p>")


def test_inventario_bloqueia_num_inexistente(tmp_path):
    inv = tmp_path / "inv.json"
    inv.write_text(json.dumps([{"num": "12345678", "tipo": "inicial",
                                "data": "2026-01-10", "arquivo": "a.pdf", "paginas": "1-8"}]),
                   encoding="utf-8")
    with pytest.raises(ValueError, match="99999999"):
        escrever_docx(LIMPO + "\nConforme Num. 99999999, p. 1.\n",
                      tmp_path / "s.docx", inventario=inv)


def test_inventario_aceita_num_existente(tmp_path):
    inv = tmp_path / "inv.json"
    inv.write_text(json.dumps([{"num": "12345678", "tipo": "inicial",
                                "data": "2026-01-10", "arquivo": "a.pdf", "paginas": "1-8"}]),
                   encoding="utf-8")
    escrever_docx(LIMPO, tmp_path / "s.docx", inventario=inv)
    assert (tmp_path / "s.docx").is_file()


def _minuta(tmp_path, texto=LIMPO):
    caminho = tmp_path / "minuta.md"
    caminho.write_text(texto, encoding="utf-8")
    return caminho


def _rodar(monkeypatch, *argv):
    monkeypatch.setattr(sys, "argv", ["gerar_docx.py", *[str(a) for a in argv]])
    return main()


def test_cli_validar_sai_1_com_bloqueio(tmp_path, monkeypatch, capsys):
    """O exit 1 é a trava mecânica de que a orquestração depende."""
    entrada = _minuta(tmp_path, LIMPO + "\nO documento <mark>IDPROVA</mark> comprova.\n")
    assert _rodar(monkeypatch, "--validar", entrada) == 1
    assert "BLOQUEIO:" in capsys.readouterr().out


def test_cli_validar_sai_0_sem_bloqueio(tmp_path, monkeypatch, capsys):
    assert _rodar(monkeypatch, "--validar", _minuta(tmp_path)) == 0
    assert "BLOQUEIO:" not in capsys.readouterr().out


def test_cli_validar_relata_aviso_sem_sair_1(tmp_path, monkeypatch, capsys):
    entrada = _minuta(tmp_path, LIMPO + "\nDecidiu-se, em síntese: procede.\n")
    assert _rodar(monkeypatch, "--validar", entrada) == 0
    assert "AVISO:" in capsys.readouterr().out


def test_cli_validar_com_inventario_sai_1(tmp_path, monkeypatch, capsys):
    inv = tmp_path / "inv.json"
    inv.write_text(json.dumps([{"num": "12345678", "tipo": "inicial",
                                "data": "2026-01-10", "arquivo": "a.pdf", "paginas": "1-8"}]),
                   encoding="utf-8")
    entrada = _minuta(tmp_path, LIMPO + "\nConforme Num. 99999999, p. 1.\n")
    assert _rodar(monkeypatch, "--validar", entrada, "--inventario", inv) == 1
    assert "99999999" in capsys.readouterr().out


def test_cli_grava_o_docx(tmp_path, monkeypatch):
    saida = tmp_path / "s.docx"
    assert _rodar(monkeypatch, _minuta(tmp_path), saida) == 0
    assert saida.is_file()


def test_cli_grava_recusa_bloqueio_sem_traceback(tmp_path, monkeypatch, capsys):
    """Morre se o ValueError voltar a subir cru: a orquestração lê stderr, e traceback é ruído."""
    entrada = _minuta(tmp_path, LIMPO + "\nO documento <mark>IDPROVA</mark> comprova.\n")
    saida = tmp_path / "s.docx"
    assert _rodar(monkeypatch, entrada, saida) == 1
    capturado = capsys.readouterr()
    assert capturado.err.splitlines() == ["BLOQUEIO: há campo <mark> não preenchido"]
    assert capturado.out == ""
    assert not saida.exists()


def test_cli_grava_repassa_o_inventario(tmp_path, monkeypatch, capsys):
    """Morre se a fiação da CLI passar None no terceiro argumento de escrever_docx.

    Sem o inventário, o Num. inexistente não é bloqueio, o DOCX é gravado e a saída vira 0.
    """
    inv = tmp_path / "inv.json"
    inv.write_text(json.dumps([{"num": "12345678", "tipo": "inicial",
                                "data": "2026-01-10", "arquivo": "a.pdf", "paginas": "1-8"}]),
                   encoding="utf-8")
    entrada = _minuta(tmp_path, LIMPO + "\nConforme Num. 99999999, p. 1.\n")
    saida = tmp_path / "s.docx"
    assert _rodar(monkeypatch, entrada, saida, "--inventario", inv) == 1
    assert "99999999" in capsys.readouterr().err
    assert not saida.exists()


def test_cli_le_da_entrada_padrao(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "stdin", io.StringIO(LIMPO))
    saida = tmp_path / "s.docx"
    assert _rodar(monkeypatch, "-", saida) == 0
    assert saida.is_file()


def test_cli_exige_saida_fora_do_validar(tmp_path, monkeypatch):
    with pytest.raises(SystemExit) as erro:
        _rodar(monkeypatch, _minuta(tmp_path))
    assert erro.value.code == 2


def _inventario_bom(tmp_path, nome="inv.json"):
    caminho = tmp_path / nome
    caminho.write_text(json.dumps([{"num": "12345678", "tipo": "inicial",
                                    "data": "2026-01-10", "arquivo": "a.pdf",
                                    "paginas": "1-8"}]), encoding="utf-8")
    return caminho


def _inventario_malformado(tmp_path, nome="inv.json"):
    caminho = tmp_path / nome
    caminho.write_text('[{"num" "12345678"}]', encoding="utf-8")
    return caminho


def _inventario_binario(tmp_path, nome="inv.json"):
    """Inventário gravado em Latin-1: JSON bem formado que não decodifica em UTF-8."""
    caminho = tmp_path / nome
    caminho.write_bytes('[{"num": "12345678", "tipo": "petição inicial"}]'.encode("latin-1"))
    return caminho


def test_erro_de_entrada_nao_e_value_error():
    """O invariante que o achado violava: quem captura bloqueio não pode capturar erro de arquivo.

    `json.JSONDecodeError` é subclasse de `ValueError`, e era por essa herança que o inventário
    ilegível chegava à saída rotulado como bloqueio da minuta.
    """
    assert not issubclass(ErroDeEntrada, ValueError)


def test_conferir_inventario_malformado_levanta_erro_de_entrada(tmp_path):
    inv = _inventario_malformado(tmp_path)
    with pytest.raises(ErroDeEntrada):
        conferir_inventario(LIMPO, inv)


def test_conferir_inventario_ausente_levanta_erro_de_entrada(tmp_path):
    with pytest.raises(ErroDeEntrada):
        conferir_inventario(LIMPO, tmp_path / "nao-existe.json")


def test_escrever_docx_com_inventario_malformado_nao_levanta_value_error(tmp_path):
    """Erro de arquivo não pode se disfarçar de bloqueio nem para quem chama a função direto."""
    saida = tmp_path / "s.docx"
    with pytest.raises(ErroDeEntrada):
        escrever_docx(LIMPO, saida, inventario=_inventario_malformado(tmp_path))
    assert not saida.exists()


def test_cli_validar_com_inventario_malformado_sai_1_sem_traceback(tmp_path, monkeypatch, capsys):
    """Chamar `main()` dentro do teste: se a exceção subisse, o traceback seria este erro."""
    inv = _inventario_malformado(tmp_path)
    assert _rodar(monkeypatch, "--validar", _minuta(tmp_path), "--inventario", inv) == 1
    capturado = capsys.readouterr()
    assert capturado.err.startswith("ERRO DE ENTRADA:")
    assert str(inv) in capturado.err
    assert "BLOQUEIO:" not in capturado.err + capturado.out


def test_cli_grava_com_inventario_malformado_sai_1_e_nao_grava(tmp_path, monkeypatch, capsys):
    inv = _inventario_malformado(tmp_path)
    saida = tmp_path / "s.docx"
    assert _rodar(monkeypatch, _minuta(tmp_path), saida, "--inventario", inv) == 1
    capturado = capsys.readouterr()
    assert capturado.err.startswith("ERRO DE ENTRADA:")
    assert str(inv) in capturado.err
    assert "BLOQUEIO:" not in capturado.err + capturado.out
    assert not saida.exists()


def test_erro_de_entrada_tem_o_mesmo_texto_nos_dois_ramos(tmp_path, monkeypatch, capsys):
    """A assimetria que o achado registrou: um ramo estourava traceback, o outro rotulava bloqueio."""
    inv = _inventario_malformado(tmp_path)
    entrada = _minuta(tmp_path)
    assert _rodar(monkeypatch, "--validar", entrada, "--inventario", inv) == 1
    do_validar = capsys.readouterr().err
    assert _rodar(monkeypatch, entrada, tmp_path / "s.docx", "--inventario", inv) == 1
    assert capsys.readouterr().err == do_validar


def test_cli_grava_distingue_bloqueio_de_erro_de_entrada(tmp_path, monkeypatch, capsys):
    """Com inventário legível, minuta bloqueada continua saindo como bloqueio, não como erro de arquivo."""
    entrada = _minuta(tmp_path, LIMPO + "\nO documento <mark>IDPROVA</mark> comprova.\n")
    saida = tmp_path / "s.docx"
    assert _rodar(monkeypatch, entrada, saida, "--inventario", _inventario_bom(tmp_path)) == 1
    capturado = capsys.readouterr()
    assert capturado.err.splitlines() == ["BLOQUEIO: há campo <mark> não preenchido"]
    assert "ERRO DE ENTRADA" not in capturado.err
    assert not saida.exists()


def test_cli_grava_com_inventario_valido_continua_gravando(tmp_path, monkeypatch, capsys):
    """O caminho feliz: inventário legível e `Num.` conhecido, o DOCX sai e a saída é 0."""
    saida = tmp_path / "s.docx"
    assert _rodar(monkeypatch, _minuta(tmp_path), saida,
                  "--inventario", _inventario_bom(tmp_path)) == 0
    assert saida.is_file()
    capturado = capsys.readouterr()
    assert capturado.err == ""
    assert capturado.out.strip() == str(saida.resolve())


def test_cli_validar_com_inventario_nao_utf8_sai_1_sem_traceback(tmp_path, monkeypatch, capsys):
    """Byte inválido vazava `UnicodeDecodeError`, outra subclasse de `ValueError`, com a mensagem
    do codec no lugar da mensagem de erro de entrada."""
    inv = _inventario_binario(tmp_path)
    assert _rodar(monkeypatch, "--validar", _minuta(tmp_path), "--inventario", inv) == 1
    capturado = capsys.readouterr()
    assert capturado.err.startswith("ERRO DE ENTRADA:")
    assert str(inv) in capturado.err
    assert "BLOQUEIO:" not in capturado.err + capturado.out


def test_cli_grava_com_inventario_nao_utf8_sai_1_e_nao_grava(tmp_path, monkeypatch, capsys):
    inv = _inventario_binario(tmp_path)
    saida = tmp_path / "s.docx"
    assert _rodar(monkeypatch, _minuta(tmp_path), saida, "--inventario", inv) == 1
    capturado = capsys.readouterr()
    assert capturado.err.startswith("ERRO DE ENTRADA:")
    assert str(inv) in capturado.err
    assert "BLOQUEIO:" not in capturado.err + capturado.out
    assert not saida.exists()


def test_inventario_nao_utf8_tem_o_mesmo_texto_nos_dois_ramos(tmp_path, monkeypatch, capsys):
    inv = _inventario_binario(tmp_path)
    entrada = _minuta(tmp_path)
    assert _rodar(monkeypatch, "--validar", entrada, "--inventario", inv) == 1
    do_validar = capsys.readouterr().err
    assert _rodar(monkeypatch, entrada, tmp_path / "s.docx", "--inventario", inv) == 1
    assert capsys.readouterr().err == do_validar


@pytest.mark.parametrize("fabricar", [_inventario_malformado, _inventario_binario])
def test_handler_de_bloqueio_nao_captura_erro_de_entrada(tmp_path, fabricar):
    """O invariante provado por comportamento, não afirmado no docstring.

    Encena o handler de quem trata bloqueio — `except ValueError` — e exige que o erro de arquivo
    o atravesse. Foi por esse handler que `json.JSONDecodeError` e depois `UnicodeDecodeError`
    chegaram à saída rotuladas como bloqueio da minuta.
    """
    try:
        escrever_docx(LIMPO, tmp_path / "s.docx", inventario=fabricar(tmp_path))
    except ValueError as erro:  # a cláusula do bloqueio vem primeiro, como no handler real
        pytest.fail(f"handler de bloqueio capturou erro de entrada: {erro!r}")
    except ErroDeEntrada:
        pass
    else:
        pytest.fail("inventário ilegível passou sem erro")


# ───────────── Toda leitura e toda interpretação de inventário viram ErroDeEntrada ─────────────
# Quatro caminhos vazavam traceback cru nos dois ramos da CLI. Dois na leitura da minuta, que
# estava fora do `try`: `UnicodeDecodeError` com minuta em Latin-1 e `FileNotFoundError` com
# minuta inexistente. Dois na interpretação do inventário, fora do `except`: JSON válido com
# objeto no lugar de lista dava `TypeError`, e item sem a chave `num` dava `KeyError`.


def _minuta_latin1(tmp_path, nome="minuta.md"):
    """Minuta gravada em Latin-1: texto legítimo que não decodifica em UTF-8."""
    caminho = tmp_path / nome
    caminho.write_bytes("A perícia é conclusiva quanto à incapacidade.\n".encode("latin-1"))
    return caminho


def _inventario_objeto(tmp_path, nome="inv.json"):
    """JSON válido, forma errada: objeto no lugar da lista de documentos."""
    caminho = tmp_path / nome
    caminho.write_text(json.dumps({"num": "12345678"}), encoding="utf-8")
    return caminho


def _inventario_sem_num(tmp_path, nome="inv.json"):
    """Lista de objetos, mas sem a chave que o conferidor lê."""
    caminho = tmp_path / nome
    caminho.write_text(json.dumps([{"tipo": "inicial", "arquivo": "a.pdf"}]), encoding="utf-8")
    return caminho


@pytest.mark.parametrize("fabricar", [_inventario_objeto, _inventario_sem_num])
def test_inventario_com_forma_errada_levanta_erro_de_entrada(tmp_path, fabricar):
    with pytest.raises(ErroDeEntrada, match="forma esperada"):
        conferir_inventario(LIMPO, fabricar(tmp_path))


@pytest.mark.parametrize("fabricar", [_inventario_objeto, _inventario_sem_num])
def test_handler_de_bloqueio_nao_captura_inventario_com_forma_errada(tmp_path, fabricar):
    """`except ValueError` é o handler do bloqueio, e `TypeError`/`KeyError` não podem cair nele."""
    try:
        escrever_docx(LIMPO, tmp_path / "s.docx", inventario=fabricar(tmp_path))
    except ValueError as erro:
        pytest.fail(f"handler de bloqueio capturou erro de entrada: {erro!r}")
    except ErroDeEntrada:
        pass
    else:
        pytest.fail("inventário com forma errada passou sem erro")


def test_ler_minuta_em_latin1_levanta_erro_de_entrada(tmp_path):
    from gerar_docx import _ler
    with pytest.raises(ErroDeEntrada, match="UTF-8"):
        _ler(str(_minuta_latin1(tmp_path)))


def test_ler_minuta_inexistente_levanta_erro_de_entrada(tmp_path):
    from gerar_docx import _ler
    with pytest.raises(ErroDeEntrada):
        _ler(str(tmp_path / "nao-existe.md"))


def _entrada_quebrada(tmp_path, caso):
    """Devolve (argumentos extras da CLI, caminho da minuta) para cada um dos quatro casos."""
    if caso == "minuta-latin1":
        return [], _minuta_latin1(tmp_path)
    if caso == "minuta-inexistente":
        return [], tmp_path / "nao-existe.md"
    if caso == "inventario-objeto":
        return ["--inventario", _inventario_objeto(tmp_path)], _minuta(tmp_path)
    return ["--inventario", _inventario_sem_num(tmp_path)], _minuta(tmp_path)


CASOS_DE_ENTRADA = ["minuta-latin1", "minuta-inexistente",
                    "inventario-objeto", "inventario-sem-num"]


@pytest.mark.parametrize("caso", CASOS_DE_ENTRADA)
def test_cli_validar_trata_os_quatro_casos_sem_traceback(tmp_path, monkeypatch, capsys, caso):
    extras, minuta = _entrada_quebrada(tmp_path, caso)
    assert _rodar(monkeypatch, "--validar", minuta, *extras) == 1
    capturado = capsys.readouterr()
    assert capturado.err.startswith("ERRO DE ENTRADA:"), capturado.err
    assert "Traceback" not in capturado.err
    assert "BLOQUEIO:" not in capturado.err + capturado.out


@pytest.mark.parametrize("caso", CASOS_DE_ENTRADA)
def test_cli_grava_trata_os_quatro_casos_sem_traceback(tmp_path, monkeypatch, capsys, caso):
    extras, minuta = _entrada_quebrada(tmp_path, caso)
    saida = tmp_path / "s.docx"
    assert _rodar(monkeypatch, minuta, saida, *extras) == 1
    capturado = capsys.readouterr()
    assert capturado.err.startswith("ERRO DE ENTRADA:"), capturado.err
    assert "Traceback" not in capturado.err
    assert "BLOQUEIO:" not in capturado.err + capturado.out
    assert not saida.exists()


@pytest.mark.parametrize("caso", CASOS_DE_ENTRADA)
def test_os_quatro_casos_saem_iguais_nos_dois_ramos(tmp_path, monkeypatch, capsys, caso):
    """A assimetria que o achado registrou: um ramo estourava traceback, o outro não."""
    extras, minuta = _entrada_quebrada(tmp_path, caso)
    assert _rodar(monkeypatch, "--validar", minuta, *extras) == 1
    do_validar = capsys.readouterr().err
    assert _rodar(monkeypatch, minuta, tmp_path / "s.docx", *extras) == 1
    assert capsys.readouterr().err == do_validar


def test_handler_de_erro_de_entrada_nao_captura_bloqueio(tmp_path):
    """A recíproca: `except ErroDeEntrada` deixa passar o bloqueio da minuta."""
    try:
        escrever_docx(LIMPO + "\n<mark>IDPROVA</mark>\n", tmp_path / "s.docx",
                      inventario=_inventario_bom(tmp_path))
    except ErroDeEntrada as erro:
        pytest.fail(f"handler de erro de entrada capturou bloqueio: {erro!r}")
    except ValueError:
        pass
    else:
        pytest.fail("minuta bloqueada passou sem erro")


# ─────────────────── A trava contra os modelos reais do vault ────────────────────
# A trava anterior conhecia só as formas de alternativa do mandado de segurança — colchete e
# rótulo `Hipótese A` — e devolvia ([], []) para os modelos previdenciários preenchidos, que
# são metade do acervo. Ela foi declarada suficiente a partir de uma afirmação sobre os
# modelos reais feita sem conferir. Por isso estes testes leem os arquivos do acervo, e não
# exemplo inventado: é contra o arquivo real que a afirmação teria caído.

def _raiz_do_vault():
    """Usa o vault real de teste sem copiar modelos para o candidato distribuível."""
    configurada = os.environ.get("GABINETE_TEST_VAULT")
    if configurada:
        raiz = Path(configurada).expanduser().resolve()
        assert (raiz / "02 - Magistratura" / "assessores-ia").is_dir(), \
            f"GABINETE_TEST_VAULT não aponta para a raiz do vault: {raiz}"
        return raiz
    for ancestral in Path(__file__).resolve().parents:
        acervo = ancestral / "02 - Magistratura" / "assessores-ia"
        if acervo.is_dir():
            return ancestral
    raise AssertionError("não foi possível localizar a raiz do vault")


VAULT = _raiz_do_vault()
ACERVO = VAULT / "02 - Magistratura" / "assessores-ia"


def _filho_nfc(pasta, nome):
    """Resolve componente em NFC contra nomes que o macOS pode gravar em NFD."""
    esperado = unicodedata.normalize("NFC", nome)
    candidatos = [item for item in Path(pasta).iterdir()
                  if unicodedata.normalize("NFC", item.name) == esperado]
    assert len(candidatos) == 1, f"esperado um filho NFC {nome!r} em {pasta}: {candidatos}"
    return candidatos[0]


MODELOS_PREV = _filho_nfc(_filho_nfc(ACERVO, "PREVIDENCIÁRIO"), "SENTENÇAS")
MODELOS_CRIM = _filho_nfc(_filho_nfc(ACERVO, "CRIMINAL"), "SENTENÇAS")
# As duas pastas de mandado de segurança, e não só SENTENÇAS/: a guarda de não-regressão
# existe para ver o acervo inteiro da matéria, e DECISÕES/ — as providências iniciais e a
# liminar — passa pelo mesmo script e pelas mesmas travas.
_MS = _filho_nfc(ACERVO, "MANDADOS DE SEGURANÇA")
MODELOS_MS = _filho_nfc(_MS, "SENTENÇAS")
MODELOS_MS_DECISOES = _filho_nfc(_MS, "DECISÕES")

CAMPO_MARCADO = re.compile(r"<mark\b[^>]*>.*?</mark\s*>", flags=re.IGNORECASE | re.DOTALL)


def preencher(modelo):
    """Preenche o modelo como o assessor preenche, e nada além disso.

    Apaga cada `<mark>…</mark>` inteiro, trocando-o por um dado dos autos, e substitui as três
    chaves do PJe. É este preenchimento mecânico — sem escolher hipótese, sem apagar cenário —
    que atravessava a trava e produzia DOCX assinável com dois desfechos.
    """
    caminho = Path(modelo)
    if not caminho.is_file() and caminho.parent.is_dir():
        caminho = _filho_nfc(caminho.parent, caminho.name)
    assert caminho.is_file(), f"modelo real ausente do vault: {caminho}"
    # A hipótese de uso é metadado do modelo, não corpo da minuta enviada ao Word.
    corpo = re.sub(r"\A---\r?\n.*?\r?\n---\r?\n", "",
                   caminho.read_text(encoding="utf-8"), count=1, flags=re.DOTALL)
    texto = CAMPO_MARCADO.sub("12345678", corpo)
    for chave in CHAVES_PJE:
        texto = texto.replace(chave, "dado dos autos")
    return texto


def test_incapacidade_com_dois_beneficios_bloqueia_o_condicional_editorial():
    """Preserva a regressão do modelo genérico retirado, sem depender do acervo ativo."""
    minuta = (
        "III – DISPOSITIVO\n\n"
        "CONCEDER à parte autora AUXÍLIO POR INCAPACIDADE TEMPORÁRIA / "
        "APOSENTADORIA POR INCAPACIDADE PERMANENTE, "
        "*se temporária: com cessação estimada* *se permanente: sem reabilitação*."
    )
    bloqueios, avisos = validar(minuta)
    assert any("condicional editorial" in b for b in bloqueios), bloqueios
    assert any("barra" in a for a in avisos), avisos


def test_aposentadoria_especial_preenchida_bloqueia_o_cabecalho_de_cenario():
    """Três dispositivos alternativos inteiros: o cabeçalho `### Cenário N` não pode restar."""
    minuta = preencher(MODELOS_PREV / "TEMPO ESPECIAL - BASE (PARA CONSULTA).md")
    assert "### Cenário 1" in minuta and "### Cenário 3" in minuta
    bloqueios, _ = validar(minuta)
    assert any("CENÁRIO" in b for b in bloqueios), bloqueios


@pytest.mark.parametrize("desfecho", ["PROCEDENTE", "IMPROCEDENTE"])
def test_perda_parcial_do_objeto_tem_um_desfecho_por_arquivo(desfecho):
    """O desfecho da aposentadoria fica no nome do arquivo, sem a barra `PROCEDENTE / IMPROCEDENTE`."""
    nome = f"INCAPACIDADE - AUXÍLIO CONCEDIDO PELO INSS - PERDA PARCIAL DO OBJETO - APOSENTADORIA {desfecho}.md"
    minuta = preencher(MODELOS_PREV / nome)
    assert re.findall(r"JULGO (PROCEDENTE|IMPROCEDENTE) o pedido remanescente", minuta) == [desfecho]
    assert "PROCEDENTE / IMPROCEDENTE" not in minuta


def _modelos_reais(pasta):
    assert pasta.is_dir(), f"pasta de modelos ausente do vault: {pasta}"
    caminhos = sorted(pasta.glob("*.md"))
    assert caminhos, f"nenhum modelo em {pasta}"
    return caminhos


def _modelos_de_mandado_de_seguranca():
    return _modelos_reais(MODELOS_MS) + _modelos_reais(MODELOS_MS_DECISOES)


def _id(caminho):
    """`SENTENÇAS/…` e `DECISÕES/…`: o nome sozinho não diz de qual pasta veio o modelo."""
    return f"{caminho.parent.name}/{caminho.name}"


MODELOS_MS_TODOS = _modelos_de_mandado_de_seguranca()
MODELOS_CRIM_TODOS = _modelos_reais(MODELOS_CRIM)


@pytest.mark.parametrize("modelo", MODELOS_MS_TODOS, ids=_id)
def test_nenhum_modelo_de_mandado_de_seguranca_passa_a_bloquear(modelo):
    """A outra metade do acervo não pode ter sido pega de arrasto pelas travas novas."""
    bloqueios, _ = validar(preencher(modelo))
    assert bloqueios == [], f"{_id(modelo)}: {bloqueios}"


@pytest.mark.parametrize("modelo", MODELOS_CRIM_TODOS, ids=_id)
def test_nenhum_modelo_criminal_passa_a_bloquear(modelo):
    """A trava não pode confundir termos materiais das sentenças criminais com metadiscurso."""
    bloqueios, _ = validar(preencher(modelo))
    assert bloqueios == [], f"{_id(modelo)}: {bloqueios}"


@pytest.mark.parametrize("modelo", MODELOS_MS_TODOS, ids=_id)
def test_nenhum_modelo_de_mandado_de_seguranca_avisa_barra(modelo):
    """A barra é aviso, e aviso que dispara no acervo inteiro vira ruído e passa a ser ignorado."""
    _, avisos = validar(preencher(modelo))
    assert not any("barra" in a for a in avisos), f"{_id(modelo)}: {avisos}"


@pytest.mark.parametrize("prosa", [
    "[CIDADE/UF], na data registrada em assinatura eletrônica.",
    "sob a responsabilidade técnica do engenheiro (CREA/CRM 12345).",
    "conforme o art. 274 da IN PRES/INSS nº 128/2022, aplicável ao período.",
    "pelos formulários SB-40/DSS-8030/DIRBEN-8030 exigidos à época.",
    "nos termos do Tema 1.124/STJ e da Súmula 111/STJ.",
    "a exposição é de natureza física / química, apurada em juízo.",
])
def test_barra_de_prosa_legitima_nao_vira_aviso(prosa):
    """O recorte da barra: espaço nos dois lados e duas palavras em caixa alta de um dos lados.

    Sem esta lista, afrouxar o padrão passa despercebido — e um aviso que dispara em toda
    minuta é indistinguível de aviso nenhum.
    """
    _, avisos = validar(LIMPO + "\n" + prosa + "\n")
    assert not any("barra" in a for a in avisos), avisos


@pytest.mark.parametrize("titulo", [
    "## Cenários possíveis",
    "### Cenário provável no estado atual dos autos",
    "## Cenário",
])
def test_cenario_em_minuscula_nao_bloqueia_analise(titulo):
    """A análise passa por este mesmo script, e título assim é dela, não alternativa de modelo.

    O bloqueio é do cabeçalho em caixa alta, que é como o gerador previdenciário o escreve.
    Morre se alguém acrescentar `re.IGNORECASE` ao padrão.
    """
    bloqueios, _ = validar(f"{LIMPO}\n{titulo}\n\nO primeiro depende da perícia.\n")
    assert bloqueios == [], bloqueios


# ══════════ o título é o parágrafo de corpo com negrito, e nada além disso ══════════
# Defeito achado pelo magistrado em 06/08/2026 e confirmado no código: `paragraph()` emitia `sz`
# 32 para `##` e 28 para `###`, sem recuo e alinhado à esquerda. A fonte da verdade é
# `biblioteca-modelos/mandados-de-seguranca/_gerador/base.js`, nas funções `H()` e `subH()`,
# que emitem parágrafo comum com negrito — sem tamanho próprio, com `firstLine` igual ao do
# corpo e justificado —, e `.../AGENTS.md`, que é expresso: tudo Arial 12, e não se usam
# estilos de título do Word. Eram os conversores que estavam fora da sistemática.

TITULOS = (LIMPO + "\n## II – FUNDAMENTAÇÃO\n\nO pedido procede.\n"
           "\n### Do caso concreto\n\nA perícia é conclusiva.\n")

PARAGRAFO_INTEIRO = re.compile(r"<w:p>.*?</w:p>", flags=re.DOTALL)
RPR = re.compile(r"<w:rPr>(.*?)</w:rPr>", flags=re.DOTALL)
SZ = re.compile(r'<w:sz w:val="(\d+)"/>')


def _paragrafo_com(xml, texto):
    """O `<w:p>` cujo texto é aquele. Falha alto quando não há: teste cego é pior que teste vermelho."""
    achados = [p for p in PARAGRAFO_INTEIRO.findall(xml) if f">{texto}</w:t>" in p]
    assert len(achados) == 1, f"{texto!r}: {len(achados)} parágrafos"
    return achados[0]


def test_o_titulo_traz_o_mesmo_sz_e_o_mesmo_recuo_do_corpo(tmp_path):
    """O teste que o o magistrado pediu: título e corpo diferem pelo `<w:b/>`, e por mais nada."""
    xml = _xml_do_docx(tmp_path, TITULOS)
    corpo = _paragrafo_com(xml, "O pedido procede.")
    for texto in ("II – FUNDAMENTAÇÃO", "Do caso concreto", "I – RELATÓRIO"):
        titulo = _paragrafo_com(xml, texto)
        assert SZ.findall(titulo) == SZ.findall(corpo) == ["24"], texto
        assert _blocos_de_ppr(titulo) == _blocos_de_ppr(corpo), texto
        assert 'w:ind w:firstLine="850"' in titulo, texto
        assert 'w:jc w:val="both"' in titulo, texto
        assert 'w:line="276"' in titulo, texto
        # A única diferença entre os dois é o negrito: retirado dele, os runs coincidem.
        assert [r.replace("<w:b/>", "") for r in RPR.findall(titulo)] == RPR.findall(corpo), texto
        assert "<w:b/>" in titulo, texto
    assert "<w:b/>" not in corpo


def test_o_titulo_nao_tem_mais_tamanho_nem_alinhamento_proprios(tmp_path):
    """As três marcas do defeito: 16pt, 14pt e o alinhamento à esquerda do título."""
    xml = _xml_do_docx(tmp_path, TITULOS)
    for marca in ('w:sz w:val="32"', 'w:sz w:val="28"', 'w:jc w:val="left"'):
        assert marca not in xml, marca


def test_o_titulo_nao_transforma_a_caixa_do_texto_do_modelo(tmp_path):
    """`I – RELATÓRIO` vem em maiúsculas do modelo; a caixa é do autor, não do conversor."""
    xml = _xml_do_docx(tmp_path, TITULOS + "\n## Da parte minúscula\n")
    assert ">Da parte minúscula</w:t>" in xml
    assert "DA PARTE MINÚSCULA" not in xml


def test_a_celula_de_tabela_sai_em_corpo_10_e_so_ela(tmp_path):
    """Decisão do magistrado: corpo 10, e só na tabela. O corpo da peça continua em 12."""
    xml = _xml_do_docx(tmp_path, TITULOS + TABELA)
    quadro = xml.split("<w:tbl>")[1].split("</w:tbl>")[0]
    assert set(SZ.findall(quadro)) == {"20"}, set(SZ.findall(quadro))
    fora = xml.replace(quadro, "")
    assert set(SZ.findall(fora)) == {"24"}, set(SZ.findall(fora))
    assert "Aposentadoria" in quadro


def test_o_negrito_da_celula_sobrevive_ao_corpo_10(tmp_path):
    """`**Prazo**` continua negrito; o que mudou foi o tamanho, e não a leitura do dialeto."""
    quadro = _xml_do_docx(tmp_path, LIMPO + TABELA).split("<w:tbl>")[1].split("</w:tbl>")[0]
    negrito = [r for r in RPR.findall(quadro) if "<w:b/>" in r]
    assert negrito, "o negrito da célula sumiu"
    for run in negrito:
        assert 'w:sz w:val="20"' in run


# ══════════ ordem do esquema em <w:rPr> e sublinhado do fecho ══════════
# Em 15/09/2026 o Word recusou a sentença de uma ação penal: `<w:b/>` vinha depois
# de `<w:sz/>`, fora da sequência de CT_RPr. E o `<u>` da delegação saía como texto literal.

ORDEM_RPR = ("w:rFonts", "w:b", "w:i", "w:sz", "w:u")


def test_abertura_da_baixa_em_diligencia_preserva_caixa_e_italico(tmp_path):
    xml = _xml_do_docx(tmp_path, '1. <i>Converto o julgamento em diligência.</i>\n\n2. Texto regular.\n')
    abertura = _paragrafo_com(xml, 'Converto o julgamento em diligência.')
    assert '<w:i/>' in abertura and '<w:b/>' not in abertura
    assert '&lt;i&gt;' not in xml and 'CONVERTO' not in xml
    assert '<w:i/>' not in _paragrafo_com(xml, '2. Texto regular.')
    for rpr in RPR.findall(xml):
        filhos = re.findall(r'<(w:[A-Za-z]+)', rpr)
        assert [ORDEM_RPR.index(f) for f in filhos] == sorted(ORDEM_RPR.index(f) for f in filhos)


def test_italico_explicito_tem_mesmo_dialeto_no_html():
    from gerar_html import inline
    assert inline('1. <i>Converto o julgamento em diligência.</i>') == '1. <i>Converto o julgamento em diligência.</i>'
    assert inline('<outro> regular') == '&lt;outro&gt; regular'


def test_os_filhos_de_rpr_seguem_a_ordem_do_esquema(tmp_path):
    md = (TITULOS + "\nFicam <u>autorizados e delegados</u> à Secretaria todos os "
          "**atos ordinatórios** sem conteúdo decisório.\n\n> Citação em itálico.\n")
    xml = _xml_do_docx(tmp_path, md)
    for rpr in RPR.findall(xml):
        filhos = re.findall(r"<(w:[A-Za-z]+)", rpr)
        posicoes = [ORDEM_RPR.index(f) for f in filhos]
        assert posicoes == sorted(posicoes), filhos


def test_o_sublinhado_do_fecho_vira_run_sublinhado(tmp_path):
    md = TITULOS + "\nFicam <u>autorizados e delegados</u> à Secretaria.\n"
    xml = _xml_do_docx(tmp_path, md)
    assert "&lt;u&gt;" not in xml and "<u>" not in xml
    sublinhados = [p for p in PARAGRAFO_INTEIRO.findall(xml) if "autorizados e delegados" in p]
    assert len(sublinhados) == 1
    assert re.search(r'<w:u w:val="single"/></w:rPr><w:t xml:space="preserve">autorizados e delegados</w:t>',
                     sublinhados[0])


# ══════════ linha em branco antes dos capítulos e em volta do fecho do relatório ══════════
# Padrão do magistrado (15/09/2026), igual ao dos modelos: o Markdown não guarda linha em branco.

def _textos_dos_paragrafos(xml):
    return ["".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", p)) for p in PARAGRAFO_INTEIRO.findall(xml)]


def test_linha_em_branco_antes_do_capitulo_ii_e_em_volta_do_fecho(tmp_path):
    md = (LIMPO + "\n## II – FUNDAMENTAÇÃO\n\nO pedido procede.\n\n### Do caso concreto\n\nTexto.\n"
          "\n## III – DISPOSITIVO\n\nJULGO PROCEDENTE.\n")
    t = _textos_dos_paragrafos(_xml_do_docx(tmp_path, md))
    assert t[0] == "I – RELATÓRIO"
    i = t.index("É o relatório.")
    assert t[i - 1] == "" and t[i + 1] == "Passo a decidir." and t[i + 2] == ""
    assert t[i + 3] == "II – FUNDAMENTAÇÃO"  # a linha depois do fecho serve ao capítulo: sem duplicar
    assert t[t.index("III – DISPOSITIVO") - 1] == ""
    assert t[t.index("Do caso concreto") - 1] != ""  # subtítulo não recebe a linha


def test_incisos_numerados_em_romano_nao_recebem_linha(tmp_path):
    md = LIMPO + "\n> II – assegura, por qualquer meio, o acesso.\n\nII – texto corrido que começa com romano.\n"
    t = _textos_dos_paragrafos(_xml_do_docx(tmp_path, md))
    for alvo in ("II – assegura, por qualquer meio, o acesso.", "II – texto corrido que começa com romano."):
        assert t[t.index(alvo) - 1] != "" or t[t.index(alvo) - 2] == "Passo a decidir.", alvo
