import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from bootstrap_materia import criar

PERIGOSAS = ("MANDADOS DE SEGURANÇA", "PREVIDENCIÁRIO", "MODELOS_MS_", "MODELOS_PREV_")


def montar_vault(tmp_path):
    (tmp_path / "02 - Magistratura" / "biblioteca-modelos").mkdir(parents=True)
    (tmp_path / "02 - Magistratura" / "assessores-ia").mkdir(parents=True)
    return tmp_path


def base(vault):
    return vault / "02 - Magistratura" / "biblioteca-modelos" / "criminal"


def test_cria_a_arvore(tmp_path):
    vault = montar_vault(tmp_path)
    criar(vault, "criminal", "CRIMINAL")
    for sub in ("SENTENÇAS", "DECISÕES", "pesquisas", "_gerador", "_originais"):
        assert (base(vault) / sub).is_dir(), sub
    assert (base(vault) / "AGENTS.md").is_file()
    assessor = vault / "02 - Magistratura" / "assessores-ia" / "CRIMINAL"
    for sub in ("SENTENÇAS", "DECISÕES"):
        assert (assessor / sub).is_dir(), sub
    assert not (assessor / "Output").exists(), "a saída é única, em Entregas/"
    assert (assessor / "AGENTS.md").is_file()
    assert (assessor / ".gitignore").is_file()


def test_gerador_nasce_com_os_arquivos(tmp_path):
    vault = montar_vault(tmp_path)
    criar(vault, "criminal", "CRIMINAL")
    for nome in ("base.js", "genall.js", "gen-decisoes.js",
                 "sync-gabinete.sh", "sync-assessores.sh", "README.md"):
        assert (base(vault) / "_gerador" / nome).is_file(), nome


def test_nao_gera_gerar_sh_que_regenera_tudo(tmp_path):
    """gerar.sh do MS regenera tudo — o próprio README proíbe isso quando o pedido é um modelo."""
    vault = montar_vault(tmp_path)
    criar(vault, "criminal", "CRIMINAL")
    ger = base(vault) / "_gerador" / "gerar.sh"
    if ger.is_file():
        assert 'informe o trecho do nome' in ger.read_text(encoding="utf-8")


@pytest.mark.parametrize("arquivo", ["sync-assessores.sh", "sync-gabinete.sh", "base.js"])
def test_destino_aponta_para_a_materia_certa(tmp_path, arquivo):
    """Seis substituições, não uma. Errar aqui joga os modelos da matéria nova no espelho de
    MS; o espelhamento não apaga por padrão, mas com MODELOS_ESPELHO_APAGA=1 apaga o de MS."""
    vault = montar_vault(tmp_path)
    criar(vault, "criminal", "CRIMINAL")
    texto = (base(vault) / "_gerador" / arquivo).read_text(encoding="utf-8")
    assert "CRIMINAL" in texto
    for perigosa in PERIGOSAS:
        assert perigosa not in texto, f"{arquivo} ainda cita {perigosa}"


def test_gitignore_protege_docx_e_pdf(tmp_path):
    vault = montar_vault(tmp_path)
    criar(vault, "criminal", "CRIMINAL")
    texto = (vault / "02 - Magistratura" / "assessores-ia" / "CRIMINAL"
             / ".gitignore").read_text(encoding="utf-8")
    for regra in ("/SENTENÇAS/*.docx", "/DECISÕES/*.docx", "*.pdf"):
        assert regra in texto, regra


def test_recusa_materia_existente(tmp_path):
    vault = montar_vault(tmp_path)
    criar(vault, "criminal", "CRIMINAL")
    with pytest.raises(FileExistsError):
        criar(vault, "criminal", "CRIMINAL")


def test_sobre_md_com_frontmatter_do_vault(tmp_path):
    vault = montar_vault(tmp_path)
    criar(vault, "criminal", "CRIMINAL")
    texto = (base(vault) / "AGENTS.md").read_text(encoding="utf-8")
    assert texto.startswith("---")
    for campo in ("tipo: indice", "autor: codex", "status: rascunho"):
        assert campo in texto, campo


def test_docs_nasce_vazio(tmp_path):
    """Nenhum modelo, nenhuma prosa jurídica gerada — decisão do magistrado."""
    vault = montar_vault(tmp_path)
    criar(vault, "criminal", "CRIMINAL")
    for nome in ("genall.js", "gen-decisoes.js"):
        assert "const docs = []" in (base(vault) / "_gerador" / nome).read_text(encoding="utf-8")


# ─── Acréscimos ao roteiro do brief ──────────────────────────────────────────
# Os testes acima vêm do brief. Os de baixo prendem o que o desafiante mostrou que
# um bootstrap pode errar sem que nenhum deles fique vermelho.


def gerador(vault):
    return base(vault) / "_gerador"


def test_sync_assessores_troca_as_duas_ocorrencias_do_destino(tmp_path):
    """A guarda de destino repete a string. Trocar só o EXPECTED_DEST faz a guarda abortar sempre."""
    vault = montar_vault(tmp_path)
    criar(vault, "criminal", "CRIMINAL")
    texto = (gerador(vault) / "sync-assessores.sh").read_text(encoding="utf-8")
    alvo = "02 - Magistratura/assessores-ia/CRIMINAL"
    assert texto.count(alvo) == 2, texto
    assert "MODELOS_CRIMINAL_ASSESSORES_DEST" in texto


def test_sync_gabinete_aponta_para_a_pasta_do_gabinete_da_materia(tmp_path):
    vault = montar_vault(tmp_path)
    criar(vault, "criminal", "CRIMINAL")
    texto = (gerador(vault) / "sync-gabinete.sh").read_text(encoding="utf-8")
    assert 'resolver_gabinete "${MODELOS_GABINETE_PASTA:-MODELOS}/CRIMINAL"' in texto
    assert "${MODELOS_CRIMINAL_DEST:-}" in texto


def test_base_js_nao_traz_conteudo_juridico_de_ms(tmp_path):
    """base.js nasce do zero: helper estrutural e layout, sem nada do acervo de MS."""
    vault = montar_vault(tmp_path)
    criar(vault, "criminal", "CRIMINAL")
    texto = (gerador(vault) / "base.js").read_text(encoding="utf-8")
    for herdado in ("relatorioMS", "RELATORIO_EXTINTIVO", "tailConc", "tailDeneg",
                    "HONOR", "SEC_I", "CASO_CONCRETO_EDITAVEL"):
        assert herdado not in texto, herdado
    for helper in ("function p(", "function hyp(", "function H(", "function subH(",
                   "function runs(", "resolveAssessoresRoot"):
        assert helper in texto, helper


def test_base_js_publica_em_assessores_ia_da_materia(tmp_path):
    vault = montar_vault(tmp_path)
    criar(vault, "criminal", "CRIMINAL")
    texto = (gerador(vault) / "base.js").read_text(encoding="utf-8")
    assert "'assessores-ia'," in texto
    assert "'CRIMINAL'," in texto


def test_geradores_tem_guard_de_require_main(tmp_path):
    """require() em teste não pode disparar geração — foi por isso que MS ganhou o guard."""
    vault = montar_vault(tmp_path)
    criar(vault, "criminal", "CRIMINAL")
    for nome in ("genall.js", "gen-decisoes.js"):
        texto = (gerador(vault) / nome).read_text(encoding="utf-8")
        assert "require.main === module" in texto, nome
        assert "process.argv[2]" in texto, nome


def test_sobre_md_registra_as_tres_decisoes_e_a_divida(tmp_path):
    vault = montar_vault(tmp_path)
    criar(vault, "criminal", "CRIMINAL")
    texto = (base(vault) / "AGENTS.md").read_text(encoding="utf-8")
    for marca in ("Estrutura de seções", "Convenção de nome", "Fecho processual",
                  "biblioteca-modelos/_tests/"):
        assert marca in texto, marca
    assert "tags: [modelo, criminal]" in texto


def _paragrafos_picados(texto: str) -> list[int]:
    """Números das linhas de prosa coladas na anterior — o que hard wrap produz.

    Frontmatter, lista, tabela, título e bloco de código têm linhas contíguas por
    natureza e ficam de fora.
    """
    linhas = texto.splitlines()
    picadas: list[int] = []
    dentro_de_frontmatter = linhas[:1] == ["---"]
    dentro_de_codigo = False
    anterior_e_prosa = False
    for numero, linha in enumerate(linhas, 1):
        if linha.startswith("```"):
            dentro_de_codigo = not dentro_de_codigo
            anterior_e_prosa = False
            continue
        if dentro_de_frontmatter:
            if numero > 1 and linha == "---":
                dentro_de_frontmatter = False
            continue
        if dentro_de_codigo:
            continue
        e_prosa = bool(linha.strip()) and not linha.startswith(("#", "-", "*", "|", ">", "    "))
        if e_prosa and anterior_e_prosa:
            picadas.append(numero)
        anterior_e_prosa = e_prosa
    return picadas


def test_texto_do_vault_sem_hard_wrap(tmp_path):
    """Regra do vault: um parágrafo é uma linha. Só código escapa."""
    vault = montar_vault(tmp_path)
    criar(vault, "criminal", "CRIMINAL")
    for arquivo in (base(vault) / "AGENTS.md",
                    gerador(vault) / "README.md",
                    vault / "02 - Magistratura" / "assessores-ia" / "CRIMINAL" / "AGENTS.md"):
        picadas = _paragrafos_picados(arquivo.read_text(encoding="utf-8"))
        assert not picadas, f"{arquivo.name}: parágrafo picado nas linhas {picadas}"


def test_agents_md_roteia_para_as_skills_e_nao_repete_o_nucleo(tmp_path):
    vault = montar_vault(tmp_path)
    criar(vault, "criminal", "CRIMINAL")
    texto = (vault / "02 - Magistratura" / "assessores-ia" / "CRIMINAL"
             / "AGENTS.md").read_text(encoding="utf-8")
    assert "gabinete-minutar" in texto
    assert "gabinete-criar-modelo" in texto
    assert "../../plugin-gabinete/referencias/nucleo-do-gabinete.md" in texto


def test_agents_md_da_materia_nova_tem_fallback_fino_sem_duplicar_nucleo(tmp_path):
    vault = montar_vault(tmp_path)
    criar(vault, "criminal", "CRIMINAL")
    texto = (vault / "02 - Magistratura" / "assessores-ia" / "CRIMINAL"
             / "AGENTS.md").read_text(encoding="utf-8")
    assert "## Fallback sem plugin" in texto
    assert "../../plugin-gabinete/referencias/nucleo-do-gabinete.md" in texto
    assert "../../plugin-gabinete/skills/orientacoes-judiciais/referencias/materia-criminal.md" in texto
    assert "impedimento real" in texto and "inacessível" in texto
    assert "## O mínimo que vale mesmo sem skill" not in texto
    assert "consulta jurídica abstrata" in texto


def test_claude_md_so_importa_o_agents_md(tmp_path):
    """Uma instrução por pasta, sempre AGENTS.md; ao lado, um CLAUDE.md de uma linha que o importa (decisão de 06/10/2026)."""
    vault = montar_vault(tmp_path)
    caminhos = criar(vault, "criminal", "CRIMINAL")
    assert caminhos, "criar() devolve os caminhos que escreveu"
    claudes = list(vault.rglob("CLAUDE.md"))
    assert len(claudes) == 2
    for claude in claudes:
        assert claude.read_text(encoding="utf-8") == "@AGENTS.md\n"
        assert (claude.parent / "AGENTS.md").is_file()


def test_recusa_quando_so_a_pasta_do_assessor_existe(tmp_path):
    """Meia matéria já criada é conflito: seguir sobrescreveria a pasta do assessor."""
    vault = montar_vault(tmp_path)
    (vault / "02 - Magistratura" / "assessores-ia" / "CRIMINAL").mkdir()
    with pytest.raises(FileExistsError):
        criar(vault, "criminal", "CRIMINAL")


def test_recusa_slug_fora_da_convencao(tmp_path):
    vault = montar_vault(tmp_path)
    for ruim in ("Criminal", "execução extrajudicial", "../fuga", ""):
        with pytest.raises(ValueError):
            criar(vault, ruim, "CRIMINAL")


def test_recusa_nome_de_assessor_vazio_ou_com_separador(tmp_path):
    vault = montar_vault(tmp_path)
    for ruim in ("", "  ", "CRIMINAL/FUGA", ".."):
        with pytest.raises(ValueError):
            criar(vault, "criminal", ruim)


def test_sigla_ignora_acento_e_espaco(tmp_path):
    """A sigla vira nome de variável de ambiente: só maiúscula, número e sublinhado."""
    from bootstrap_materia import sigla_de

    assert sigla_de("CRIMINAL") == "CRIMINAL"
    assert sigla_de("EXECUÇÃO EXTRAJUDICIAL") == "EXECUCAO_EXTRAJUDICIAL"
    assert sigla_de("CUMPRIMENTO DE SENTENÇA") == "CUMPRIMENTO_DE_SENTENCA"


def test_recusa_sigla_reservada_de_materia_com_acervo(tmp_path):
    """`MS` e `PREV` já respondem por `MODELOS_MS_DEST` e `MODELOS_PREV_DEST`.

    `resolver_gabinete` aceita override sem guarda de vault: matéria nova com a mesma sigla
    escreveria na pasta de mandados de segurança dentro do gabinete.
    """
    vault = montar_vault(tmp_path)
    for reservada in ("MS", "PREV"):
        with pytest.raises(ValueError):
            criar(vault, "criminal", reservada)


def test_recusa_sigla_que_colide_com_assessor_existente(tmp_path):
    vault = montar_vault(tmp_path)
    (vault / "02 - Magistratura" / "assessores-ia" / "EXECUÇÃO EXTRAJUDICIAL").mkdir()
    with pytest.raises(ValueError):
        criar(vault, "execucao-extra", "EXECUCAO EXTRAJUDICIAL")


def test_recusa_nome_de_assessor_com_caractere_que_o_gerador_nao_escapa(tmp_path):
    """Aspas, crase e cifrão entram sem escape no `base.js` e no `sync-gabinete.sh`."""
    vault = montar_vault(tmp_path)
    for ruim in ("ACOES D'AGUA", 'CRIMINAL "X"', "CRIMINAL `id`", "CRIMINAL $HOME",
                 "CRIMINAL\nFUGA", "CRIMINAL;rm"):
        with pytest.raises(ValueError):
            criar(vault, "criminal", ruim)
        assert not (vault / "02 - Magistratura" / "biblioteca-modelos" / "criminal").exists()


# ─── O artefato gerado, exercitado ───────────────────────────────────────────
# Ler string prende o literal; não prende a profundidade do caminho que ela compõe. Trocar
# `'..', '..', '..'` por `'..', '..'` no `base.js` deixa todo teste de texto verde e passa a
# publicar dentro de `biblioteca-modelos/assessores-ia/`. Os testes abaixo carregam o módulo
# gerado no Node e conferem o caminho resolvido.

sem_node = pytest.mark.skipif(shutil.which("node") is None, reason="Node não instalado")

STUB_DOCX = """'use strict';
// Dublê de `docx` para o teste: registra o que recebeu, sem produzir arquivo.
class Paragraph { constructor(o) { this.o = o; } }
class TextRun { constructor(o) { this.o = o; } }
class Document { constructor(o) { this.o = o; } }
const Packer = { toBuffer: async () => Buffer.alloc(0) };
const AlignmentType = { JUSTIFIED: 'both' };
module.exports = { Document, Packer, Paragraph, TextRun, AlignmentType };
"""


def _base_js_carregado(vault, expressao: str):
    """Roda `expressao` com o `base.js` gerado carregado em `b`, e devolve o JSON impresso."""
    stub = vault / "node_modules" / "docx"
    stub.mkdir(parents=True, exist_ok=True)
    with open(stub / "index.js", "w", encoding="utf-8", newline="\n") as arquivo:
        arquivo.write(STUB_DOCX)
    alvo = json.dumps(str(gerador(vault) / "base.js"))
    script = f"const b = require({alvo}); console.log(JSON.stringify({expressao}));"
    saida = subprocess.run(
        ["node", "-e", script], capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(saida.stdout.strip())


@sem_node
def test_base_js_resolve_o_destino_dos_assessores_desta_materia(tmp_path):
    vault = montar_vault(tmp_path)
    criar(vault, "criminal", "CRIMINAL")
    resolvido = _base_js_carregado(vault, "b.resolveAssessoresRoot({})")
    esperado = vault / "02 - Magistratura" / "assessores-ia" / "CRIMINAL"
    assert Path(resolvido).resolve() == esperado.resolve()


@sem_node
def test_base_js_honra_o_override_com_o_nome_da_variavel_desta_materia(tmp_path):
    """A variável precisa ser a mesma que o `sync-assessores.sh` lê, ou um dos dois se move sozinho."""
    vault = montar_vault(tmp_path)
    criar(vault, "criminal", "CRIMINAL")
    escolhido = _base_js_carregado(
        vault, "b.resolveAssessoresRoot({ MODELOS_CRIMINAL_ASSESSORES_DEST: 'X:/destino' })")
    assert escolhido == "X:/destino"
    ignorado = _base_js_carregado(
        vault, "b.resolveAssessoresRoot({ MODELOS_MS_ASSESSORES_DEST: 'X:/destino' })")
    assert Path(ignorado).resolve() != Path("X:/destino")


@sem_node
def test_base_js_escreve_docx_nas_pastas_da_propria_materia(tmp_path):
    vault = montar_vault(tmp_path)
    criar(vault, "criminal", "CRIMINAL")
    destinos = _base_js_carregado(vault, "[b.OUT, b.OUT_DECISOES]")
    for saida, sub in zip(destinos, ("SENTENÇAS", "DECISÕES")):
        assert Path(saida).resolve() == (base(vault) / sub).resolve(), sub


@sem_node
def test_base_js_renderiza_campo_e_chave_do_pje_no_markdown(tmp_path):
    vault = montar_vault(tmp_path)
    criar(vault, "criminal", "CRIMINAL")
    markdown = _base_js_carregado(
        vault, "b.renderMarkdown([b.H('Titulo'), b.p('Prazo de [prazo] no #{processo.numero}')])")
    assert "## Titulo" in markdown
    assert "<mark>PRAZO</mark>" in markdown
    assert "**#{processo.numero}**" in markdown


@sem_node
def test_markdown_gerado_carrega_a_marca_de_origem_no_frontmatter(tmp_path):
    """Sem frontmatter no .md, a recusa de candidato `aprovado: false` da minuta nunca dispara."""
    vault = montar_vault(tmp_path)
    criar(vault, "criminal", "CRIMINAL")
    marcado = _base_js_carregado(
        vault,
        "b.renderMarkdown([b.p('Texto')], { origem: 'sem-documento', aprovado: false })")
    assert marcado.startswith("---\norigem: sem-documento\naprovado: false\n---\n")
    assert marcado.rstrip().endswith("Texto")


@sem_node
def test_markdown_sem_marca_declarada_nao_ganha_frontmatter(tmp_path):
    """Modelo nascido de peça não é marcado, e o arquivo dele não muda de forma."""
    vault = montar_vault(tmp_path)
    criar(vault, "criminal", "CRIMINAL")
    assert not _base_js_carregado(vault, "b.renderMarkdown([b.p('Texto')])").startswith("---")
    assert not _base_js_carregado(vault, "b.renderMarkdown([b.p('Texto')], {})").startswith("---")


def test_geradores_propagam_a_marca_da_entrada_para_o_markdown(tmp_path):
    """A marca é escrita em `const docs`; o laço precisa levá-la ao arquivo."""
    vault = montar_vault(tmp_path)
    criar(vault, "criminal", "CRIMINAL")
    for nome in ("genall.js", "gen-decisoes.js"):
        texto = (gerador(vault) / nome).read_text(encoding="utf-8")
        assert "origem: d.origem" in texto, nome
        assert "aprovado: d.aprovado" in texto, nome


@sem_node
def test_base_js_monta_pagina_a4_com_margem_de_2_cm(tmp_path):
    vault = montar_vault(tmp_path)
    criar(vault, "criminal", "CRIMINAL")
    pagina = _base_js_carregado(vault, "b.makeDoc([]).o.sections[0].properties.page")
    assert pagina["size"] == {"width": 11906, "height": 16838}
    assert pagina["margin"] == {"top": 1134, "right": 1134, "bottom": 1134, "left": 1134}


def _resolver_do_gerador(vault, relativo: str) -> Path:
    """Resolve, como o shell faria, um caminho relativo ao `_gerador/` da matéria."""
    return Path(os.path.normpath(gerador(vault) / relativo))


def test_sync_gabinete_carrega_o_helper_comum_da_biblioteca(tmp_path):
    """`. "$GENERATOR_DIR/../../_comum/gabinete.sh"` — um `..` a menos e o source falha."""
    vault = montar_vault(tmp_path)
    criar(vault, "criminal", "CRIMINAL")
    texto = (gerador(vault) / "sync-gabinete.sh").read_text(encoding="utf-8")
    relativo = re.search(r'^\. "\$GENERATOR_DIR/(.+?)"$', texto, re.M).group(1)
    esperado = base(vault).parent / "_comum" / "gabinete.sh"
    assert _resolver_do_gerador(vault, relativo) == esperado


def test_sync_assessores_resolve_a_raiz_do_vault(tmp_path):
    """VAULT_ROOT errado desloca o destino esperado e a guarda passa a validar outra árvore."""
    vault = montar_vault(tmp_path)
    criar(vault, "criminal", "CRIMINAL")
    texto = (gerador(vault) / "sync-assessores.sh").read_text(encoding="utf-8")
    relativo = re.search(r'^VAULT_ROOT="\$\(cd "\$GENERATOR_DIR/(.+?)"', texto, re.M).group(1)
    assert _resolver_do_gerador(vault, relativo) == Path(os.path.normpath(vault))


def test_readme_e_sobre_apontam_para_as_referencias_do_nucleo(tmp_path):
    """Regra do núcleo não se reescreve no arquivo gerado: cita-se a âncora dela."""
    vault = montar_vault(tmp_path)
    criar(vault, "criminal", "CRIMINAL")
    readme = (gerador(vault) / "README.md").read_text(encoding="utf-8")
    assert "referencias/fontes-do-vault.md" in readme
    assert "## Manutenção da biblioteca de modelos" in readme
    sobre = (base(vault) / "AGENTS.md").read_text(encoding="utf-8")
    assert "referencias/mapa-de-materias.md" in sobre
    agents = (vault / "02 - Magistratura" / "assessores-ia" / "CRIMINAL"
              / "AGENTS.md").read_text(encoding="utf-8")
    assert "../../plugin-gabinete/skills/orientacoes-judiciais/referencias/materia-criminal.md" in agents


def test_nada_escrito_fora_das_duas_arvores(tmp_path):
    vault = montar_vault(tmp_path)
    caminhos = criar(vault, "criminal", "CRIMINAL")
    permitidos = (
        vault / "02 - Magistratura" / "biblioteca-modelos" / "criminal",
        vault / "02 - Magistratura" / "assessores-ia" / "CRIMINAL",
    )
    for caminho in caminhos:
        assert any(raiz in caminho.parents or raiz == caminho for raiz in permitidos), caminho
