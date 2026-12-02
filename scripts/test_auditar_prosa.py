"""A varredura de prosa dos geradores: o que ela acusa e o que ela deixa passar.

Dois riscos, e os dois têm testes aqui. Acusar transcrição seria mandar corrigir o
texto do legislador, que a régua manda preservar. E deixar de ler é pior do que
acusar errado, porque o arquivo que o extrator não alcança sai como se estivesse
limpo: os geradores compõem blocos com spread, aspas duplas, concatenação e campo
`texto:`, e cada uma dessas formas já escondeu prosa de uma versão anterior.
"""

import auditar_prosa as ap


def regras(texto):
    return {a[0] for a in ap.auditar_texto(texto)}


def test_veto_bloqueia():
    achados = ap.auditar_texto("O ponto é crucial para a solução.")
    assert achados and achados[0][0] == "veto"
    assert achados[0][1] == ap.BLOQUEIO


def test_trecho_entre_aspas_nao_vira_achado():
    texto = ('A testemunha declarou que “com efeito, o material era crucial '
             'para o grupo”, e essa fala consta do termo.')
    assert regras(texto) == set()


def test_campo_de_preenchimento_nao_vira_achado():
    assert regras("A perícia apurou [VALOR CRUCIAL APURADO] no laudo.") == set()


def test_rebuscamento_e_contraste_sao_exame_e_nao_bloqueio():
    achados = ap.auditar_texto("Cumpre registrar que a prova é documental, e não testemunhal.")
    assert {a[0] for a in achados} == {"rebuscamento", "contraste"}
    assert {a[1] for a in achados} == {ap.EXAME}


def test_enumeracao_de_dispositivo_nao_conta_como_periodo_longo():
    dispositivo = ("CONDENO a parte ré a pagar as parcelas vencidas; a implantar o "
                   "benefício no prazo de trinta dias; a recolher as custas processuais; "
                   "e a suportar os honorários advocatícios fixados nesta sentença, "
                   "observados os parâmetros legais de cada uma dessas obrigações.")
    assert "periodo-longo" not in regras(dispositivo)


def test_periodo_longo_em_prosa_corrida_vira_exame():
    texto = " ".join(["palavra"] * 45) + "."
    assert "periodo-longo" in regras(texto)


def test_extrai_prosa_de_p_e_ignora_transcricao_de_q():
    codigo = ("module.exports = [\n"
              "  p('O laudo confirma a materialidade.'),\n"
              "  q('Art. 1o Com efeito, esta lei entra em vigor.', { literal: true }),\n"
              "  subH('II - FUNDAMENTACAO'),\n"
              "];\n")
    prosa = ap.extrair_prosa(codigo)
    assert [t[1] for t in prosa] == ["p", "subH"]
    assert prosa[0][0] == 2


def test_alcance_conta_so_o_que_o_arquivo_declara_em_file():
    codigo = "const docs = [{ file: 'A.docx' }, { file: 'B.docx' }];\nsaveArtifacts(docs);\n"
    assert ap._alcance(codigo) == 2


def test_modulo_comum_tem_alcance_zero_que_significa_por_require():
    assert ap._alcance("module.exports = { bloco: [p('Texto.')] };\n") == 0


def test_extrai_prosa_composta_com_spread_aspas_duplas_e_concatenacao():
    codigo = ("const bloco = [\n"
              "  ...H('II - FUNDAMENTACAO'),\n"
              '  p("A prova documental sustenta o pedido."),\n'
              "  p('A parte alega ' + nome + ' e nada comprova.'),\n"
              "];\n")
    textos = [t[2] for t in ap.extrair_prosa(codigo)]
    assert "II - FUNDAMENTACAO" in textos
    assert "A prova documental sustenta o pedido." in textos
    assert "A parte alega " in textos and " e nada comprova." in textos


def test_extrai_prosa_guardada_em_campo_texto():
    codigo = "const roteiro = [{ texto: 'O feito comporta julgamento imediato.' }];\n"
    prosa = ap.extrair_prosa(codigo)
    assert prosa and prosa[0][1] == "texto:"


def test_periodo_longo_com_ponto_e_virgula_no_meio_ainda_e_periodo():
    texto = ("A parte alega vicio; " + " ".join(["palavra"] * 45) + ".")
    assert "periodo-longo" in regras(texto)


def test_arquivo_com_emissor_e_sem_prosa_lida_e_declarado(tmp_path):
    alvo = tmp_path / "gerador.js"
    alvo.write_text("const bloco = [p(montarTexto(dados))];\n", encoding="utf-8")
    resultado = ap.auditar_arquivo(alvo)
    assert resultado["paragrafos"] == 0
    assert resultado["prosa_nao_extraida"] is True
    assert "Prosa não extraída" in ap.relatorio([resultado])


def test_saida_json_lista_arquivo_e_achados(tmp_path):
    alvo = tmp_path / "gerador.js"
    alvo.write_text("p('Este ponto é crucial.')\n", encoding="utf-8")
    resultado = ap.auditar_arquivo(alvo)
    assert resultado["paragrafos"] == 1
    assert resultado["achados"][0]["regra"] == "veto"
    assert resultado["achados"][0]["linha"] == 1


def test_main_sai_com_1_quando_ha_bloqueio(tmp_path, capsys):
    alvo = tmp_path / "gerador.js"
    alvo.write_text("p('Em síntese, o pedido procede.')\n", encoding="utf-8")
    assert ap.main([str(alvo)]) == 1
    assert "BLOQUEIO" in capsys.readouterr().out


def test_main_sai_com_0_quando_so_ha_exame(tmp_path):
    alvo = tmp_path / "gerador.js"
    alvo.write_text("p('Com efeito, o pedido procede.')\n", encoding="utf-8")
    assert ap.main([str(alvo)]) == 0


def test_le_prosa_composta_fora_dos_emissores():
    """Roteiros e âncoras guardam o texto em constante e em array — 3 de 4 ficavam de fora."""
    codigo = ("const inicio = 'Trata-se de impugnacao ao cumprimento de sentenca contra o INSS, "
              "que aponta excesso na conta apresentada pela parte exequente.';\n"
              "add('MODELO', [inicio, 'Cumprida a emenda ou decorrido o prazo, venham conclusos "
              "para exame da admissibilidade do pedido.'], { texto: 'Bloco curto.' });\n"
              "q('Art. 1o Com efeito, esta lei entra em vigor na data da sua publicacao oficial.');\n")
    textos = [t[2] for t in ap.extrair_prosa(codigo)]
    assert any(t.startswith("Trata-se de impugnacao") for t in textos)
    assert any(t.startswith("Cumprida a emenda") for t in textos)
    assert "Bloco curto." in textos
    assert not any("entra em vigor" in t for t in textos)


def test_nome_de_arquivo_de_modelo_nao_vira_prosa():
    codigo = "add('CÍVEL - ROTEIRO INICIAL - GRATUIDADE - COMPROVAÇÃO PELA PESSOA NATURAL.docx');\n"
    assert ap.extrair_prosa(codigo) == []
