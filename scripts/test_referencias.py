"""Coerência das referências e das rotas entre skills.

As asserções prendem decisões de produto que vivem em prosa: fonte inacessível, corte entre
modalidades, execução na mesma tarefa, bloqueios consolidados e entrega direta no formato útil.
"""

import re
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
REFERENCIAS = RAIZ / "referencias"
SKILLS = RAIZ / "skills"
ORIENTACOES = SKILLS / "orientacoes-judiciais"
REGRAS_MODELOS = ORIENTACOES / "referencias" / "regras-dos-modelos.md"
PERICIA = ORIENTACOES / "referencias" / "pericia-medica.md"

FONTES = REFERENCIAS / "fontes-do-vault.md"
VOZ = REFERENCIAS / "voz-e-formato.md"
FASE_FINAL = REFERENCIAS / "fase-final-de-prosa.md"
NUCLEO = REFERENCIAS / "nucleo-do-gabinete.md"
JULGAMENTO_PROVA = REFERENCIAS / "julgamento-prova-e-onus.md"
METODO_GRILL = REFERENCIAS / "metodo-de-grill.md"
COLETAR = SKILLS / "coletar-norma" / "SKILL.md"
ANALISAR = SKILLS / "analisar-processo" / "SKILL.md"
MINUTAR = SKILLS / "minutar" / "SKILL.md"
PARECER = SKILLS / "parecer" / "SKILL.md"
RELATORIO = SKILLS / "relatorio-processual" / "SKILL.md"
REVISAR = SKILLS / "revisar-minuta" / "SKILL.md"
ASSESSOR = SKILLS / "assessor" / "SKILL.md"
CRIAR = SKILLS / "criar-modelo" / "SKILL.md"
PESQUISAR = SKILLS / "pesquisar-tema" / "SKILL.md"
AUDIENCIA = SKILLS / "preparar-audiencia" / "SKILL.md"
AUDIENCIA_RURAL = SKILLS / "preparar-audiencia-rural" / "SKILL.md"
AUDITAR = SKILLS / "auditar-modelos" / "SKILL.md"
PROSA = SKILLS / "escrever-prosa" / "SKILL.md"
CRIMINAL = SKILLS / "minutar-criminal" / "SKILL.md"
GRILL_MINUTA = SKILLS / "minutar" / "referencias" / "grill-pontos-controvertidos.md"
CONTRATO = REFERENCIAS / "contrato-caso.md"
FONTES_MODELOS = REFERENCIAS / "fontes-de-modelos.md"
FRACIONAMENTO = REFERENCIAS / "fracionamento-de-autos.md"
DOSIMETRIA = SKILLS / "minutar-criminal" / "referencias" / "dosimetria.md"
ARGUMENTO = SKILLS / "escrever-prosa" / "referencias" / "argumento.md"
CITACAO = SKILLS / "escrever-prosa" / "referencias" / "citacao-de-prova.md"
FRASE = SKILLS / "escrever-prosa" / "referencias" / "frase.md"
ORQUESTRACAO = REFERENCIAS / "orquestracao.md"
MAPA_MATERIAS = REFERENCIAS / "mapa-de-materias.md"
README = RAIZ / "README.md"
EXECUTOR = RAIZ / "agents" / "executor.md"
ADVISOR_AGENT = RAIZ / "agents" / "advisor.md"


def ler(caminho):
    assert caminho.is_file(), caminho
    return caminho.read_text(encoding="utf-8")


def secao(caminho, titulo):
    """Devolve o corpo da seção até o próximo cabeçalho de mesmo nível ou superior."""
    texto = ler(caminho)
    nivel = len(titulo) - len(titulo.lstrip("#"))
    abertura = re.search(rf"^{re.escape(titulo)}[ \t]*$", texto, flags=re.MULTILINE)
    assert abertura, f"{caminho.name}: seção ausente -> {titulo}"
    resto = texto[abertura.end():]
    corte = re.search(rf"^#{{1,{nivel}}} ", resto, flags=re.MULTILINE)
    return resto[:corte.start()] if corte else resto


def frontmatter(caminho):
    texto = ler(caminho)
    assert texto.startswith("---"), caminho
    return texto[3:texto.index("\n---", 3)]


def _corpo_sem_frontmatter(caminho):
    texto = ler(caminho)
    return texto[texto.index("\n---", 3) + 4:]


# ─────────────────────── autos em PDF ───────────────────────

def test_minutar_e_revisar_fracionam_autos_pela_regra_unica():
    for skill in (MINUTAR, REVISAR):
        corpo = ler(skill)
        assert "../../referencias/fracionamento-de-autos.md" in corpo
        assert "sem perguntar" in corpo
    assert "../minutar/SKILL.md" in ler(CRIMINAL)
    assert "./fracionamento-de-autos.md" in secao(ORQUESTRACAO, "## Leitura e atualização dos autos")


def test_regra_de_fracionamento_preserva_original_e_fixa_teto_de_dez_partes():
    corpo = ler(FRACIONAMENTO)
    assert "../scripts/fracionar_pdfs.py" in corpo
    assert "--manter-original" in corpo
    assert "no máximo 10 partes" in corpo
    assert "menos de 100 páginas" in corpo
    assert "10 MB" in corpo
    assert "Lacuna ou sobreposição" in corpo
    assert "parte vizinha" in corpo
    assert "numeração do original" in corpo
    assert "onze partes" not in corpo and "11 partes" not in corpo
    assert ".venv" in corpo  # proíbe ambiente dentro do plugin


def test_calculos_e_fontes_de_modelos_vivem_nas_referencias_comuns():
    assert "## Cálculos anexados e providência pós-assinatura" in ler(CONTRATO)
    assert "## Disponibilidade e leitura de DOCX" in ler(FONTES_MODELOS)
    assert "Biblioteca do PJe" not in ler(FONTES_MODELOS)
    assert "Autorizações no PJe" not in ler(ORIENTACOES / "SKILL.md")


def test_conversa_contextualiza_processo_minuta_e_refino_nessa_ordem():
    corpo = ler(CONTRATO)
    processo = corpo.index("Primeiro explique do que trata o processo")
    assessor = corpo.index("exponha o que o assessor propôs na minuta")
    avaliacao = corpo.index("Só depois apresente a avaliação")
    assert processo < assessor < avaliacao
    for trecho in ("preserva", "corrige", "completa", "resultado refinado"):
        assert trecho in corpo
    assert "permanece desconhecida" in corpo


# ────────────── julgamento com prova produzida e ônus ──────────────

def test_prova_insuficiente_do_autor_resolve_pelo_onus_sem_reabrir_instrucao():
    corpo = ler(JULGAMENTO_PROVA)
    assert "ao autor cabe o fato constitutivo" in corpo
    assert "consequência para quem tinha o encargo" in corpo
    assert "não recomende reabertura ou diligência apenas para suprir o encargo" in corpo
    assert "formule a solução e siga" in corpo


def test_prova_insuficiente_do_reu_nao_vira_prova_do_contrario():
    corpo = ler(JULGAMENTO_PROVA)
    assert "ao réu, o fato impeditivo, modificativo ou extintivo" in corpo
    assert "não equivale a prova do fato contrário" in corpo
    assert "não se converte em reforço probatório autônomo do fato constitutivo" in corpo


def test_documento_ilegivel_ao_agente_e_falha_de_acesso_nao_nova_instrucao():
    corpo = secao(JULGAMENTO_PROVA, "## Insuficiência dos autos não é falha de acesso")
    assert "documento existente, mas inacessível ao assistente" in corpo
    assert "Obtenha acesso ou leitura confiável do próprio documento" in corpo
    assert "não é reabertura da instrução nem produção de prova nova" in corpo
    assert "Distinga documento não localizado" in ler(EXECUTOR)
    assert "não conseguiu abrir, ler ou extrair" in ler(EXECUTOR)


def test_distribuicao_dinamica_na_sentenca_nao_surpreende_a_parte():
    corpo = ler(JULGAMENTO_PROVA)
    assert "art. 373, § 1º" in corpo
    assert "oportunidade de a parte cumprir o novo encargo" in corpo
    assert "Não imponha ônus novo de surpresa" in corpo


def test_pedidos_probatorios_pendentes_sao_decididos_sem_diligencia_automatica():
    corpo = ler(JULGAMENTO_PROVA) + ler(METODO_GRILL)
    assert "pedido de prova ou impugnação ainda pendente" in corpo.lower()
    assert "não obriga automaticamente nova produção" in corpo
    assert "não vira, só por existir, pergunta nem proposta de reabrir a instrução" in corpo


def test_grill_distingue_valoracao_de_defeito_do_laudo():
    grill = ler(GRILL_MINUTA)
    assert "pergunte sobre valoração e mérito" in grill
    assert "defeito do laudo" in grill
    assert "julgamento-prova-e-onus.md" in ler(CONTRATO)
    assert "pericia-medica.md" in ler(JULGAMENTO_PROVA)
    pericia = ler(PERICIA)
    assert "Respondidos os quesitos aplicáveis" in pericia
    assert "Não repita grill" in pericia
    assert "não faça da reabertura" in pericia.lower()


def test_achado_nao_forca_grill_e_pergunta_so_existe_se_depender_do_magistrado():
    metodo = ler(METODO_GRILL)
    prova = ler(JULGAMENTO_PROVA)
    grill = ler(GRILL_MINUTA)
    assert "alimenta primeiro a análise, não automaticamente perguntas" in metodo
    assert "ainda dependa de decisão do magistrado" in metodo
    assert "O grill não é obrigatório" in prova
    assert "não gatilhos automáticos" in prova
    assert "cria candidato à análise, não pergunta automática" in grill
    assert "resolva-o e siga" in grill


def test_regra_tem_escopo_civil_e_nao_e_importada_para_o_criminal():
    corpo = secao(JULGAMENTO_PROVA, "## Limites")
    assert "julgamento civil" in corpo
    assert "processo penal" in corpo
    assert "minutar-criminal" in corpo


def test_minutar_revisar_nucleo_e_advisor_apontam_para_a_referencia_canonica():
    for caminho in (NUCLEO, MINUTAR, REVISAR, ADVISOR_AGENT):
        assert "julgamento-prova-e-onus.md" in ler(caminho), caminho


# ───────────────────────── fonte inacessível ─────────────────────────

def test_fonte_inacessivel_tem_secao_propria():
    corpo = secao(FONTES, "## Fonte inacessível")
    assert "portal" in corpo
    assert re.search(r"não (foi )?localizada", corpo)
    assert "#a-verificar" in corpo
    assert "URL" in corpo
    assert "próximo passo" in corpo
    assert "regra 7 do núcleo" in corpo
    assert "memória" in corpo


def test_a_proibicao_de_memoria_alcanca_a_parafrase():
    corpo = secao(FONTES, "## Fonte inacessível")
    assert "paráfrase" in corpo
    assert "sítio de notícias jurídicas" in corpo


# ─────────────────── corte entre minutar e parecer ───────────────────

def test_descriptions_distinguem_peca_decisoria_e_nao_decisoria():
    assert "peça coberta por modelo" in frontmatter(MINUTAR)
    assert "peça não decisória sem modelo" in frontmatter(PARECER)


def test_o_despacho_de_mero_expediente_tem_dono_nas_duas_pontas():
    assert "Peça não decisória sem modelo vai para parecer" in frontmatter(MINUTAR)
    assert "peça não decisória sem modelo" in frontmatter(PARECER)


def test_a_peca_que_julga_continua_na_minutar_mesmo_sem_modelo():
    assert "sentença, decisão, despacho decisório" in frontmatter(MINUTAR)
    assert "com ou sem modelo exato" in frontmatter(MINUTAR)
    assert "sentença, decisão e despacho decisório vão para minutar" in frontmatter(PARECER).lower()
    assert "sem modelo" in frontmatter(PARECER)


def test_parecer_nao_devolve_despacho_inteiro_para_a_minutar():
    assert "Pedido de sentença, decisão ou despacho: remeter" not in ler(PARECER)


# ───────────────────────── conversor e formato ─────────────────────────

CONFERENCIA = "### A entrega do Word"
CONVERSOR = "### O que o conversor entende"


def test_a_regra_de_conversao_mora_no_formato_de_entrega():
    corpo = secao(VOZ, CONVERSOR)
    assert "gerar_docx.py" in corpo
    assert "linha em branco" in corpo
    assert "tabela em pipe" in corpo
    assert "marcador de lista" in corpo.lower()


def test_a_skill_de_analise_aponta_em_vez_de_reescrever():
    corpo = ler(ANALISAR)
    assert "`../../referencias/voz-e-formato.md`" in corpo
    assert "DOCX de análise apenas quando pedido" in corpo
    assert "junta num só parágrafo as linhas" not in corpo


def test_o_ponteiro_do_formato_continua_resolvendo():
    assert CONFERENCIA in ler(VOZ)
    assert CONVERSOR in ler(VOZ)


def test_o_docx_e_o_arquivo_final_para_uso_no_pje():
    corpo = secao(VOZ, "## Formato da entrega")
    assert "e a peça não decisória de `parecer` saem sempre em Word, anexado na interface do host sem que o magistrado peça" in corpo
    assert "A peça inteira não vai para o chat" in corpo
    assert "Relatório processual, análise e roteiro de audiência saem no chat, prontos para ler, com Word só a pedido" in corpo
    assert "O Word sai só quando o magistrado pedir" not in corpo
    assert "pronto já na primeira resposta" not in corpo
    assert "pacote Word válido" in corpo
    for parametro in ("A4", "Arial 12", "2 cm", "justificado", "1,15", "1,5 cm"):
        assert parametro in corpo, parametro


def test_o_arquivo_final_contem_somente_a_peca():
    corpo = secao(VOZ, "## Formato da entrega")
    assert "O arquivo contém somente a peça" in corpo
    for residuo in ("saudação", "nota de revisão", "instrução editorial", "metalinguagem"):
        assert residuo in corpo, residuo


# ───────────────── revisão direta da minuta do assessor ─────────────────

@pytest.mark.parametrize("origem, destino", [
    (REVISAR, NUCLEO),
    (REVISAR, CONTRATO),
    (REVISAR, VOZ),
    (REVISAR, PROSA),
    (PROSA, ARGUMENTO),
    (REVISAR, FONTES),
    (REVISAR, METODO_GRILL),
    (REVISAR, FONTES_MODELOS),
    (MINUTAR, FONTES_MODELOS),
    (MINUTAR, FRACIONAMENTO),
    (REVISAR, FRACIONAMENTO),
    (MINUTAR, VOZ),
    (MINUTAR, CONTRATO),
    (CRIMINAL, MINUTAR),
    (ANALISAR, CONTRATO),
    (RELATORIO, REFERENCIAS / "relatorio-descritivo.md"),
    (PARECER, MINUTAR),
    (ASSESSOR, REVISAR),
    (PROSA, VOZ),
    (CRIAR, FONTES),
    (AUDITAR, CRIAR),
    (PESQUISAR, FONTES),
    (COLETAR, FONTES),
    (AUDIENCIA, VOZ),
    (CONTRATO, VOZ),
    (CONTRATO, FONTES),
    (CONTRATO, PROSA),
    (NUCLEO, CONTRATO),
    (NUCLEO, REFERENCIAS / "refinamento-de-modelos.md"),
    (METODO_GRILL, REFERENCIAS / "refinamento-de-modelos.md"),
])
def test_skills_alcancam_as_regras_canonicas(origem, destino):
    """Verifica a rota real; sem congelar títulos, frases ou uma sequência de lentes.

    A correção jurídica e os limites de edição exigem leitura do conteúdo. Este
    teste só prova que a rotina continua apontando para suas fontes canônicas.
    """
    referencias = {
        (origem.parent / nome).resolve()
        for nome in re.findall(r"`([^`\n]+\.md)`", ler(origem))
        if nome.startswith("./") or nome.startswith("../")
    }
    assert destino.resolve() in referencias, (origem, destino)
    assert destino.is_file(), destino


def test_o_readme_reflete_a_rotina_direta():
    corpo = ler(README)
    assert "O padrão é uma tarefa e uma entrega" in corpo
    assert "o Word formatado, a pedido" in corpo
    assert "A peça judicial permanece em Word" not in corpo
    assert "A conversa deve bastar para julgar o caso" in corpo
    assert "referencias/contrato-caso.md" in corpo
    assert "HTML só se gera a pedido expresso" in corpo
    assert "diagnóstico do conversor" not in corpo


# ───────────────────── contrato prático das dez rotinas ─────────────────────

def test_produto_no_chat_sem_word_passa_pela_trava_do_conversor():
    corpo = secao(VOZ, CONFERENCIA)
    assert "Produto que sai no chat sem Word passa antes pela trava do conversor" in corpo
    assert "`../scripts/gerar_docx.py --validar`" in corpo
    assert "Markdown não vira segunda entrega" in corpo
    assert "sai só em Word" not in corpo


def test_o_word_sai_do_gerador_com_inventario_e_fica_acessivel_na_conversa():
    corpo = secao(VOZ, CONFERENCIA)
    assert "`../scripts/gerar_docx.py`" in corpo
    assert "`--inventario` sempre que existir `Entregas/<CNJ>/material/_inventario-<CNJ>.json`" in corpo
    assert "`Entregas/<CNJ>/`" in corpo
    assert "`./ambiente.md`" in corpo
    assert "arquivo local acessível na conversa" in corpo
    assert "não suponha que todo host ofereça anexo nativo" in corpo
    assert "serviço externo" in corpo


def test_a_saida_do_gerador_e_a_conferencia_e_o_bloqueio_nao_se_contorna():
    corpo = secao(VOZ, CONFERENCIA)
    assert "`BLOQUEIO:`" in corpo and "`AVISO:`" in corpo
    assert "diagnóstico a investigar na minuta, no inventário e na ferramenta" in corpo
    assert "uma execução de `gerar_docx.py` basta" in corpo
    assert "O script nunca se contorna" in corpo


def test_o_html_so_sai_a_pedido_e_nao_toca_a_rede():
    corpo = secao(VOZ, "#### HTML só a pedido")
    assert "gerar_html.py" in corpo
    assert "só quando o magistrado pedir expressamente" in corpo
    assert "não dispensa a trava" in corpo
    assert "autocontido" in corpo
    assert "sem acesso à rede" in corpo
    assert "diagnóstico do conversor" not in ler(VOZ)


def test_o_nucleo_exige_uma_tarefa_e_uma_entrega():
    corpo = secao(NUCLEO, "## Padrão operacional — uma tarefa, uma entrega")
    nucleo = ler(NUCLEO)
    assert "aplique a skill correspondente e continue" in corpo
    assert "todos os arquivos ou dados ausentes numa só solicitação" in corpo
    assert "leve-os ao magistrado na forma de `./metodo-de-grill.md`" in corpo
    assert "uma pergunta por vez" not in corpo
    assert "não se acrescenta Word, HTML ou painel por rotina" in nucleo
    assert "diagnóstico do conversor" not in nucleo


def test_o_assessor_transfere_internamente_sem_devolver_comando():
    corpo = ler(ASSESSOR)
    assert "execute o pedido nela" in corpo
    assert "invocar outro comando" in corpo
    assert "encaminhe e pare" not in corpo.lower()


@pytest.mark.parametrize("caminho", [MINUTAR, RELATORIO, ANALISAR, REVISAR, AUDIENCIA])
def test_documentos_principais_nao_usam_html(caminho):
    corpo = ler(caminho)
    assert "gerar_html.py" not in corpo
    assert ".html" not in corpo
    assert "DOCX" in corpo or "Word" in corpo


@pytest.mark.parametrize("caminho", [MINUTAR, RELATORIO, ANALISAR, REVISAR, AUDIENCIA, PARECER])
def test_a_entrega_de_word_aponta_para_o_adaptador_do_host(caminho):
    corpo = ler(caminho)
    assert "`../../referencias/ambiente.md`" in corpo


def test_peca_sai_em_word_e_relatorio_analise_e_audiencia_no_chat():
    assert "entrega a peça pronta para o PJe sempre em Word, anexado na conversa" in frontmatter(MINUTAR)
    assert "Entrega a peça revisada sempre em Word, anexado na conversa" in frontmatter(REVISAR)
    for caminho in (MINUTAR, REVISAR, PARECER):
        assert "Word só a pedido" not in ler(caminho), caminho
    assert "Relatório, cronologia e pendências saem no chat" in frontmatter(RELATORIO)
    assert "relatório prático e avaliação no chat" in frontmatter(ANALISAR)
    assert "DOCX de análise apenas quando pedido" in frontmatter(ANALISAR)
    assert "Entrega no chat a preparação concisa" in frontmatter(AUDIENCIA)
    for caminho in (MINUTAR, REVISAR, RELATORIO, AUDIENCIA, PARECER):
        assert "primeira resposta" not in frontmatter(caminho), caminho


def test_parecer_distingue_chat_de_peca_em_word():
    fm = frontmatter(PARECER)
    assert "Consulta sai diretamente no chat" in fm
    assert "peça sai sempre em Word, pronta para o PJe e anexada na conversa" in fm
    assert "gerar_html.py" not in ler(PARECER)


def test_pesquisa_e_coleta_retomam_o_fluxo_sem_novo_comando():
    assert "retoma automaticamente" in frontmatter(COLETAR)
    assert "retome automaticamente" in ler(COLETAR)
    assert "continua em criar-modelo na mesma tarefa" in frontmatter(PESQUISAR)
    assert "não gera entrega intermediária" in ler(PESQUISAR)


def test_a_auditoria_corta_com_as_tres_vizinhas_que_tambem_mexem_em_texto():
    """Sem esse corte, "melhora a prosa desse modelo" tem três candidatas e a rota vira sorteio."""
    descricao = frontmatter(AUDITAR)
    assert "escrever-prosa" in descricao and "criar-modelo" in descricao
    assert "revisar-minuta" in descricao


def test_a_auditoria_ataca_o_gerador_e_a_prosa_continua_sendo_a_regua():
    corpo = AUDITAR.read_text(encoding="utf-8")
    assert "_gerador" in corpo
    assert "../escrever-prosa/SKILL.md" in corpo
    assert "auditar_prosa.py" in corpo


def test_a_regua_de_prosa_nao_promete_auditar_a_biblioteca():
    """A skill de prosa escreve e refina; varrer o acervo inteiro é da auditoria."""
    assert "biblioteca" not in frontmatter(PROSA)


# ─────────────── proporcionalidade, autoria e modelos ───────────────

def test_a_instrucao_atual_e_a_autorizacao_do_magistrado_prevalecem():
    corpo = secao(NUCLEO, "## Hierarquia e autorização")
    assert "pedido atual do magistrado" in corpo
    assert "prevalece" in corpo
    assert "não cria autorização persistente" in corpo


def test_fluxo_curto_e_fluxo_integral_sao_exemplos_contratuais():
    corpo = secao(ORQUESTRACAO, "## Proporcionalidade por produto")
    corpo_minusculo = corpo.lower()
    assert "questão → fonte → chat" in corpo_minusculo
    assert "sem inventário" in corpo_minusculo
    assert "sem modelo" in corpo_minusculo
    assert "sem word" in corpo_minusculo
    assert "minuta" in corpo and "análise integral" in corpo
    assert "integralmente" in corpo


def test_fonte_exata_pode_ser_aberta_sem_busca_semantica_previa():
    corpo = ler(ASSESSOR)
    assert "fonte exata" in corpo
    assert "abra-a diretamente" in corpo
    assert "antes de qualquer leitura de arquivo" not in corpo


def test_revisao_fica_com_o_redator_e_advisor_nao_e_etapa_automatica():
    corpo = secao(ORQUESTRACAO, "## Proporcionalidade por produto")
    assert "contexto principal" in corpo and "pontos críticos" in corpo
    assert "não há etapa de revisão delegada" in corpo
    delegacao = secao(ORQUESTRACAO, "## Delegação")
    assert "não é etapa automática" in delegacao
    assert "no máximo dois delegados ativos" in delegacao
    assert "./ambiente.md" in delegacao


def test_releitura_posterior_e_incremental_com_reconfirmacao_decisiva():
    corpo = secao(ORQUESTRACAO, "## Leitura e atualização dos autos")
    assert "primeira" in corpo and "integral" in corpo
    assert "incremental" in corpo
    assert "reconfira" in corpo and "decisiv" in corpo


def test_auditoria_e_read_only_por_padrao_e_edicao_exige_autorizacao():
    corpo = ler(AUDITAR)
    assert "somente leitura" in corpo
    assert "edição" in corpo and "autoriz" in corpo
    assert "aprovado" not in frontmatter(AUDITAR).lower()


def test_busca_e_progressiva_por_cobertura_sem_cota_fixa():
    textos = ler(PESQUISAR) + ler(MINUTAR) + ler(FONTES)
    assert "busca progressiva" in textos
    assert "cobertura" in textos
    assert "30 a 50" not in textos


def test_mapa_declara_oito_materias_e_tres_generos_sem_fotografia_historica():
    corpo = ler(MAPA_MATERIAS)
    assert "Oito matérias" in corpo
    for genero in ("`SENTENÇAS/`", "`DECISÕES/`", "`DESPACHOS/`"):
        assert genero in corpo
    assert "sentenças e uma decisão" not in corpo
    assert "exceção herdada" not in corpo


# ───────────────────── prosa e citação ─────────────────────

def test_negacao_probatoria_que_fixa_onus_e_preservada():
    corpo = ler(ARGUMENTO)
    assert "ônus da prova" in corpo
    assert "falta de prova" in corpo
    assert "não se converte" in corpo and "prova positiva" in corpo
    prevalece = secao(FASE_FINAL, "## O que prevalece")
    assert "negativa que fixa falta de prova, ônus ou limite jurídico" in prevalece


def test_a_regra_geral_de_prosa_saiu_da_skill_e_ficou_a_regra_do_genero():
    assert not (PROSA.parent / "referencias" / "cliches.md").exists()
    argumento = ler(ARGUMENTO)
    for rotulo in ("**A2.", "**A3.", "**A6."):
        assert rotulo not in argumento, rotulo
    for rotulo in ("**A1. Argumento lateral.**", "**A4. Resposta à tese da parte.**"):
        assert rotulo in argumento, rotulo
    frase = ler(FRASE)
    assert "## Calibração da voz" in frase
    assert "## Construção" not in frase and "## Proibições objetivas" not in frase
    ordem = secao(PROSA, "### Ordem separada de revisão após a redação")
    assert "monotonia" not in ordem
    for criterio in ("precisão jurídica", "ônus", "dependência entre as questões", "dispositivo"):
        assert criterio in ordem, criterio


def test_nenhum_markdown_do_pacote_aponta_para_referencia_retirada():
    arquivos = [README, RAIZ / "docs" / "ARQUITETURA.md", RAIZ / "docs" / "INSTALACAO.md",
                *REFERENCIAS.glob("*.md"), *SKILLS.rglob("*.md"), *(RAIZ / "agents").glob("*.md")]
    for arquivo in arquivos:
        corpo = ler(arquivo)
        assert "cliches.md" not in corpo, arquivo
        assert not re.search(r"(?:argumento|frase)\.md`?,\s*`?(?:A[236]|[BC]\d)\b", corpo), arquivo


# ───────────────────── fase final de prosa ─────────────────────

SECOES_DA_FASE_FINAL = ("## Quando roda", "## Sobre o quê", "## Como dispara",
                        "## Sem a humanizer", "## O que prevalece")
ENTREGAM_TEXTO = [MINUTAR, CRIMINAL, PARECER, ANALISAR, RELATORIO, AUDIENCIA, AUDIENCIA_RURAL,
                  REVISAR, CRIAR, PESQUISAR, ASSESSOR, PROSA, AUDITAR]


def test_a_fase_final_tem_as_cinco_secoes_e_fica_curta():
    for titulo in SECOES_DA_FASE_FINAL:
        assert secao(FASE_FINAL, titulo).strip(), titulo
    assert len(ler(FASE_FINAL).split()) <= 260


def test_a_fase_final_roda_depois_do_genero_e_antes_da_entrega():
    quando = secao(FASE_FINAL, "## Quando roda")
    assert "conferências próprias do gênero" in quando
    assert "antes de entregar o texto ou gerar o Word pedido" in quando
    assert "só a sentença de mérito completa passa por ela" in quando
    assert "despacho, decisão e sentença homologatória ou extintiva, não" in quando
    assert "### Ordem separada de revisão após a redação" in quando


def test_a_fase_final_alcanca_so_a_prosa_propria():
    sobre = secao(FASE_FINAL, "## Sobre o quê")
    assert "Só a prosa nova que a IA escreveu na tarefa" in sobre
    for protegido in ("citação literal", "transcrição", "texto do modelo", "minuta do assessor", "fecho"):
        assert protegido in sobre, protegido
    assert "`./voz-e-formato.md`, `## Preservação do texto do modelo`" in sobre


def test_a_fase_final_aciona_a_humanizer_e_para_quando_ela_falta():
    dispara = secao(FASE_FINAL, "## Como dispara")
    assert "`humanizer`" in dispara and "etapa final de outra tarefa" in dispara
    for caminho in ("~/.claude/skills/humanizer/", "~/.codex/skills/humanizer/",
                    "~/.cursor/skills/humanizer/"):
        assert caminho in dispara, caminho
    assert "não pede novo comando" in dispara
    sem = secao(FASE_FINAL, "## Sem a humanizer")
    assert "pare e avise" in sem
    assert "Não entregue o texto como revisado" in sem


@pytest.mark.parametrize("skill", ENTREGAM_TEXTO)
def test_toda_skill_que_entrega_texto_dispara_a_fase_final(skill):
    assert "`../../referencias/fase-final-de-prosa.md`" in _corpo_sem_frontmatter(skill)


def test_a_fase_final_vem_depois_da_ordem_separada_de_revisao():
    for skill in (MINUTAR, REVISAR):
        corpo = ler(skill)
        assert corpo.index("### Ordem separada de revisão após a redação") \
            < corpo.index("fase-final-de-prosa.md"), skill
    ordem = secao(PROSA, "### Ordem separada de revisão após a redação")
    assert "vem depois desta ordem" in ordem


def test_parafrase_atribuida_e_permitida_e_aspas_exigem_verbatim():
    corpo = ler(CITACAO)
    assert "Paráfrase atribuída" in corpo
    assert "aspas" in corpo and "verbatim" in corpo
    assert "OCR" in corpo
    assert "não prova que a citação foi inventada" in corpo
    assert "apoio" in corpo and "prova semântica" in corpo


def test_anotacao_estreita_de_citacao_nao_se_confunde_com_campo_residual():
    corpo = ler(CITACAO)
    for trecho in ("`[...]`", "`[…]`", "`[sic]`", "`[o acusado]`"):
        assert trecho in corpo
    assert "`[NOME]`" in corpo and "`[ID da prova]`" in corpo
    assert "não atesta a fonte" in corpo


# ───────────────────── penal e entrega por host ─────────────────────

def test_cautelar_tem_requisito_proprio_e_dolo_so_quando_o_tipo_exige():
    corpo = secao(CRIMINAL, "## Quando a peça não é sentença")
    assert "art. 312 do CPP" in corpo
    assert "dolo" in corpo and "tipo" in corpo and "exigir" in corpo


def test_lei_no_tempo_distingue_material_e_processual():
    corpo = ler(CRIMINAL)
    assert "art. 2º do CPP" in corpo
    assert "art. 14 do CPC" in corpo
    assert "norma material" in corpo.lower() and "norma processual" in corpo.lower()


def test_confissao_reflete_tema_1194_e_sumula_545_revisada():
    corpo = ler(DOSIMETRIA)
    assert "Tema 1194" in corpo
    assert "Súmula 545" in corpo
    assert "https://processo.stj.jus.br/SCON/pesquisar.jsp?b=SUMU&sumula=545" in corpo
    assert "10/09/2025" in corpo
    assert "retratação" in corpo
    assert "menor proporção" in corpo
    assert "modulação" in corpo
    assert "https://processo.stj.jus.br/jurisprudencia/externo/informativo/?acao=pesquisarumaedicao&livre=%270863%27.cod." in corpo
    assert "1/8" in corpo and "1/6" in corpo


def test_entrega_escolhe_adaptador_do_host_e_documenta_sublinhado():
    corpo = ler(VOZ)
    assert "`./ambiente.md`" in corpo
    assert "host atual" in corpo
    assert "`<u>texto</u>`" in corpo
    docs = "\n".join(p.read_text(encoding="utf-8") for p in [*SKILLS.glob("*/SKILL.md"), *REFERENCIAS.glob("*.md")])
    assert "`SendUserFile`" not in docs


def test_preferencias_editoriais_da_biblioteca_estao_preservadas_sem_normalizar_modelos():
    corpo = ler(REGRAS_MODELOS)
    for trecho in ("Comunique-se. Cumpra-se.", "[CIDADE/UF], data e assinatura digitais.", "regra 14"):
        assert trecho in corpo
    for antigo in ("Ficam delegados", "ARQUIVEM-SE", "Cópia desta sentença servirá", "Publique-se. Registre-se"):
        assert antigo not in corpo
    assert "não normalize modelos" in corpo.lower()


def test_nucleo_fixa_formulas_de_sucumbencia_e_clausula_de_valores():
    nucleo = ler(REFERENCIAS / "nucleo-do-gabinete.md")
    assert "### 14. Contraditório antes da liberação de valores" in nucleo
    assert "`../skills/orientacoes-judiciais/referencias/regras-dos-modelos.md`" in nucleo
    corpo = ler(REGRAS_MODELOS)
    for rotulo in ("F1", "F2", "F3", "F4", "F5", "F6", "## Liberação de valores"):
        assert rotulo in corpo
    assert corpo.count("**documento que autorize pagamento**") == 3
    assert "manifestação em 5 dias" in corpo and "prazo de 5 dias" in corpo
    assert "15 dias" not in secao(REFERENCIAS / "nucleo-do-gabinete.md", "### 14. Contraditório antes da liberação de valores")


def test_minutar_le_hipotese_do_modelo():
    corpo = ler(SKILLS / "minutar" / "SKILL.md")
    assert "`hipotese`" in corpo


def test_erro_de_ferramenta_nao_autoriza_mudar_dado_correto():
    corpo = secao(VOZ, "### A entrega do Word")
    assert "erro da ferramenta" in corpo.lower()
    assert "dado correto" in corpo


# Rotas editoriais: conferem acesso à regra, não qualidade da redação produzida.
SECAO_COMPOSICAO = "## Redigir e conferir o caso concreto"
LEITURA_MODELOS = SKILLS / "auditar-modelos" / "referencias" / "leitura-material.md"


@pytest.mark.parametrize("origem", [MINUTAR, REVISAR, CRIAR, LEITURA_MODELOS, VOZ, NUCLEO, CONTRATO])
def test_rota_editorial_chega_diretamente_a_secao_existente(origem):
    pares = re.findall(r"`([^`\n]+\.md)`,\s*`(#{1,6} [^`\n]+)`", ler(origem))
    destinos = [(origem.parent / caminho).resolve() for caminho, titulo in pares
                if titulo == SECAO_COMPOSICAO]
    assert PROSA.resolve() in destinos, f"{origem}: composição exige rota direta"
    assert secao(PROSA, SECAO_COMPOSICAO).strip()


def test_composicao_nao_depende_dos_diagnosticos_subordinados():
    caminhos = re.findall(r"`([^`\n]+\.md)`", secao(PROSA, SECAO_COMPOSICAO))
    destinos = {(PROSA.parent / caminho).resolve() for caminho in caminhos}
    assert destinos <= {NUCLEO.resolve(), VOZ.resolve(), FASE_FINAL.resolve()}
    for origem in (MINUTAR, REVISAR, CRIAR, LEITURA_MODELOS, VOZ, NUCLEO, CONTRATO):
        assert "### Primeira versão e critério de conclusão" not in ler(origem)


@pytest.mark.parametrize("caminho", [MINUTAR, REVISAR, PARECER])
def test_a_peca_gera_word_sempre_pelo_conversor_e_anexa_sem_pedido(caminho):
    corpo = secao(caminho, "## Entregar")
    assert "`../../scripts/gerar_docx.py`" in corpo
    assert "sem esperar pedido" in corpo
    assert "`../../referencias/ambiente.md`" in corpo
    assert "Pedido o Word" not in corpo


def test_minutar_criminal_herda_o_word_sempre_anexado():
    corpo = ler(CRIMINAL)
    assert "com o Word sempre gerado e anexado" in corpo


def test_a_entrega_do_word_e_sempre_para_a_peca_e_nunca_pelo_gerador_dos_modelos():
    corpo = secao(VOZ, "### A entrega do Word")
    assert "o Word sai sempre, ao concluir a minuta ou a revisão, sem esperar pedido" in corpo
    assert "o texto de entrada é o final" in corpo
    assert "Nos demais produtos, o Word sai só a pedido" in corpo
    assert "`genall.js`" in corpo and "serve só para criar e regenerar modelos" in corpo
    assert "Antes de anexar, inspeciona-se o pacote" in corpo
    assert "`word/document.xml`" in corpo and "`testzip()` sem erro" in corpo
    assert "sem que o magistrado peça" in corpo


def test_o_adaptador_do_claude_code_anexa_por_sendUserFile():
    corpo = (RAIZ / "adapters" / "claude.md").read_text(encoding="utf-8")
    assert "`SendUserFile`" in corpo and '`display: "attach"`' in corpo
    assert "sem que o magistrado peça" in corpo
    portatil = ler(REFERENCIAS / "ambiente.md")
    assert "sem que o magistrado peça" in portatil


@pytest.mark.parametrize("caminho", [RELATORIO, AUDIENCIA])
def test_produtos_nao_decisorios_continuam_com_word_a_pedido(caminho):
    assert "Word só a pedido" in frontmatter(caminho)


def test_rotinas_reaproveitam_o_nucleo_sem_chamar_avaliador_na_entrega():
    refinar = SKILLS / "refinar-juridico" / "SKILL.md"
    padrao = secao(NUCLEO, "## Padrão operacional — uma tarefa, uma entrega")
    assert "../skills/refinar-juridico/SKILL.md" in padrao
    assert "falha reproduzível" in padrao
    assert "mesma conferência" in padrao
    assert "../refinar-juridico/SKILL.md" in ler(ASSESSOR)
    assert "scripts/avaliar.mjs" in ler(refinar)
    assert "avaliar.mjs" not in ler(NUCLEO)
    for skill in SKILLS.glob("*/SKILL.md"):
        if skill == refinar:
            continue
        texto = ler(skill)
        assert "avaliar.mjs" not in texto and "digilex.ts" not in texto
        if "../../referencias/nucleo-do-gabinete.md" not in texto:
            bases = re.findall(r"`\.\./([a-z-]+)/SKILL.md`", texto)
            assert any("../../referencias/nucleo-do-gabinete.md" in ler(SKILLS / base / "SKILL.md")
                       for base in bases if base != "refinar-juridico"), skill
