"""Abre matéria nova na biblioteca de modelos: só pastas e estrutura preparatória.

Uso:
    python3 bootstrap_materia.py <slug> "<NOME DO ASSESSOR>" [raiz-do-vault]

Cria `02 - Magistratura/biblioteca-modelos/<slug>/` e
`02 - Magistratura/assessores-ia/<NOME DO ASSESSOR>/`, com o gerador Node já apontado
para a matéria certa. Nenhum modelo, nenhum esqueleto de fundamentação, nenhuma prosa
jurídica: decisão do magistrado em 05/08/2026. Ele constrói os arquivos internos conforme
trabalha.

O gerador nasce parametrizado em seis pontos — quatro em `sync-assessores.sh`, um em
`sync-gabinete.sh` e um em `base.js`. Errar qualquer deles faz a matéria nova publicar
dentro da pasta de outra matéria: os modelos de uma vão parar no espelho da outra. O
espelhamento não apaga por padrão — apagar exige `MODELOS_ESPELHO_APAGA=1` —, mas com a
flag ligada e o destino errado o que se apaga é o espelho da matéria alheia.
"""

from __future__ import annotations

import re
import sys
import unicodedata
from datetime import date
from pathlib import Path

SLUG_VALIDO = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

# O nome do assessor entra literalmente em string JavaScript entre aspas simples e em string
# de shell entre aspas duplas, sem escape. Por isso a validação é lista de permissão, e não
# de proibição: letra (com acento), número, espaço e hífen. Apóstrofo quebraria o `base.js`
# na sintaxe; crase e cifrão virariam substituição de comando dentro do `resolver_gabinete`
# na hora do sync, com o destino resolvido a partir do que o subcomando devolvesse.
ASSESSOR_VALIDO = re.compile(
    r"^[0-9A-Za-zÀ-ÖØ-öø-ÿ]+(?:[ \-][0-9A-Za-zÀ-ÖØ-öø-ÿ]+)*$")

# Siglas já em uso pelas duas matérias com acervo. Elas não derivam do nome da pasta do
# assessor — foram escolhidas à mão —, então nenhuma varredura de diretório as encontra.
# `MODELOS_MS_DEST` e `MODELOS_PREV_DEST` são lidas pelos sync daquelas matérias; matéria
# nova que gerasse a mesma sigla passaria a responder ao override alheio, e `resolver_gabinete`
# aceita override sem guarda de vault (ver `biblioteca-modelos/_comum/gabinete.sh`).
SIGLAS_RESERVADAS = {
    "MS": "mandados-de-seguranca",
    "PREV": "previdenciario",
}

SUBPASTAS_MATERIA = ("SENTENÇAS", "DECISÕES", "pesquisas", "_gerador", "_originais")
SUBPASTAS_ASSESSOR = ("SENTENÇAS", "DECISÕES")


def sigla_de(nome_assessor: str) -> str:
    """Converte o nome da pasta do assessor em sigla usável como variável de ambiente.

    A sigla entra em `MODELOS_<SIGLA>_DEST` e `MODELOS_<SIGLA>_ASSESSORES_DEST`, que são
    nomes de variável de ambiente: acento e espaço não passam em shell portátil.
    """
    sem_acento = unicodedata.normalize("NFD", nome_assessor)
    sem_acento = "".join(c for c in sem_acento if unicodedata.category(c) != "Mn")
    sigla = re.sub(r"[^0-9A-Za-z]+", "_", sem_acento).strip("_").upper()
    if not sigla or sigla[0].isdigit():
        raise ValueError(f"nome de assessor sem sigla utilizável: {nome_assessor!r}")
    return sigla


# ─────────────────────────── templates ───────────────────────────
# A substituição é literal, por `str.replace`, e não por `format`: os templates de shell
# e de JavaScript trazem chaves próprias (`${VAR:-}`, `#{...}`, corpo de função) que um
# `format` interpretaria como campo.

BASE_JS = r"""'use strict';
// Base do gerador de {ASSESSOR} — só o estrutural: helpers de parágrafo, layout DOCX e
// renderização Markdown. Nasce sem conteúdo jurídico de propósito: nada aqui presume
// tema, rito, estrutura de seções ou desfecho, porque essas três decisões são do magistrado
// e ficam registradas em ../AGENTS.md conforme ele as toma.
const {
  Document, Packer, Paragraph, TextRun, AlignmentType,
} = require('docx');
const fs = require('fs');
const path = require('path');

const OUT = path.join(__dirname, '..', 'SENTENÇAS') + '/';
const OUT_DECISOES = path.join(__dirname, '..', 'DECISÕES') + '/';
// Base Markdown consumida pelos assessores de IA. Publicar na pasta de outra matéria
// faz o sync daquela matéria apagar estes .md como órfãos — este par de nomes é o que
// separa a publicação desta matéria da das demais.
const DEFAULT_ASSESSORES_ROOT = path.resolve(
  __dirname,
  '..', '..', '..',
  'assessores-ia',
  '{ASSESSOR}',
);
function resolveAssessoresRoot(env = process.env) {
  return env.MODELOS_{SIGLA}_ASSESSORES_DEST || DEFAULT_ASSESSORES_ROOT;
}
const ASSESSORES_ROOT = resolveAssessoresRoot();

const MD_META = new WeakMap();
const MARGIN = 1134;  // 2 cm
const FL = 850;       // recuo de 1ª linha, 1,5 cm
const SP = { after: 160, line: 276, lineRule: 'auto' };  // entrelinha 1,15

// Duas classes visuais, ambas em formatação de caractere (sobrevivem ao colar no PJe):
//  - [ ... ]  → campo a preencher: rótulo MAIÚSCULO, sem colchete, marca-texto amarelo;
//  - #{ ... } → chave de mesclagem do PJe: preservada literalmente, em negrito.
const TOKEN = /(\[[^\]]*\])|(#\{[^}]*\})/g;
function fieldLabel(raw) {
  return raw.slice(1, -1).replace(/\s+/g, ' ').trim().toUpperCase();
}
function tokenParts(text) {
  const parts = [];
  let last = 0, m;
  TOKEN.lastIndex = 0;
  while ((m = TOKEN.exec(text)) !== null) {
    if (m.index > last) parts.push({ text: text.slice(last, m.index), type: 'plain' });
    parts.push(m[1]
      ? { text: fieldLabel(m[0]), type: 'field' }
      : { text: m[0], type: 'bold' });
    last = TOKEN.lastIndex;
  }
  if (last < text.length) parts.push({ text: text.slice(last), type: 'plain' });
  if (parts.length === 0) parts.push({ text: '', type: 'plain' });
  return parts;
}
function runs(text, baseBold = false) {
  return tokenParts(text).map(part => new TextRun({
    text: part.text,
    font: 'Arial',
    size: 24,
    bold: part.type === 'bold' || (part.type === 'plain' && baseBold),
    highlight: part.type === 'field' ? 'yellow' : undefined,
  }));
}
function tag(node, kind, text = '') {
  MD_META.set(node, { kind, text });
  return node;
}
// Linha em branco é parágrafo vazio, nunca break interno: o break tiraria o recuo de
// primeira linha do parágrafo seguinte.
function bl() {
  return tag(new Paragraph({
    children: [new TextRun({ text: '', font: 'Arial', size: 24 })],
    spacing: { line: 276, lineRule: 'auto' },
    alignment: AlignmentType.JUSTIFIED,
  }), 'blank');
}
function blank() { return bl(); }
function p(text) {
  return tag(new Paragraph({
    children: runs(text), spacing: SP,
    alignment: AlignmentType.JUSTIFIED, indent: { firstLine: FL },
  }), 'paragraph', text);
}
// Hipótese: negrito e marca-texto amarelo. Marca a alternativa que o assessor escolhe e
// que some da minuta final.
function hyp(text) {
  return [bl(), tag(new Paragraph({
    children: [new TextRun({ text, font: 'Arial', size: 24, bold: true, highlight: 'yellow' })],
    spacing: { after: 80, line: 276, lineRule: 'auto' },
    alignment: AlignmentType.JUSTIFIED, indent: { firstLine: FL },
  }), 'hypothesis', text)];
}
// Negrito por formatação de caractere, sem estilo de título do Word: estilo registrado
// desformata ao colar no PJe.
function H(text) {
  return [bl(), tag(new Paragraph({
    children: runs(text, true),
    spacing: { after: 120, line: 276, lineRule: 'auto' },
    alignment: AlignmentType.JUSTIFIED, indent: { firstLine: FL },
  }), 'heading', text)];
}
function subH(text) {
  return [bl(), tag(new Paragraph({
    children: runs(text, true),
    spacing: { after: 120, line: 276, lineRule: 'auto' },
    alignment: AlignmentType.JUSTIFIED, indent: { firstLine: FL },
  }), 'subheading', text)];
}
function makeDoc(children) {
  return new Document({
    // Padrão do documento inteiro: A4, Arial 12, margens 2 cm, justificado, recuo de
    // 1ª linha 1,5 cm, entrelinha 1,15 — herdado inclusive pelo que se digitar depois
    // no Word. Sem paragraphStyles, pelo mesmo motivo de H() e subH().
    styles: {
      default: {
        document: {
          run: { font: 'Arial', size: 24 },
          paragraph: {
            alignment: AlignmentType.JUSTIFIED,
            spacing: { line: 276, lineRule: 'auto' },
            indent: { firstLine: FL },
          },
        },
      },
    },
    sections: [{
      properties: {
        page: {
          size: { width: 11906, height: 16838 },
          margin: { top: MARGIN, right: MARGIN, bottom: MARGIN, left: MARGIN },
        },
      },
      children: children.flat(Infinity),
    }],
  });
}
function markdownInline(text) {
  return tokenParts(text).map(part => {
    if (part.type === 'field') return `<mark>${part.text}</mark>`;
    if (part.type === 'bold') return `**${part.text}**`;
    return part.text;
  }).join('');
}
// Frontmatter de proveniência. `origem` e `aprovado` são escritos na entrada de `const docs`
// e precisam chegar ao .md da base dos assessores: é esse campo que a skill gabinete-minutar
// lê para recusar como candidato o modelo ainda não aprovado. Entrada que não declara nenhum
// dos dois gera arquivo sem frontmatter.
function frontmatter(meta) {
  if (!meta) return '';
  const linhas = [];
  if (meta.origem !== undefined && meta.origem !== null) linhas.push('origem: ' + meta.origem);
  if (meta.aprovado !== undefined && meta.aprovado !== null) linhas.push('aprovado: ' + (meta.aprovado === true));
  if (linhas.length === 0) return '';
  return ['---', ...linhas, '---', ''].join('\n');
}
function renderMarkdown(children, marca) {
  const blocks = children.flat(Infinity).map(node => {
    const meta = MD_META.get(node);
    if (!meta) throw new Error('Nó sem representação Markdown: use os helpers desta base.');
    const content = markdownInline(meta.text || '');
    switch (meta.kind) {
      case 'blank': return '';
      case 'heading': return `## ${content}`;
      case 'subheading': return `### ${content}`;
      case 'hypothesis': return `### <mark>${content}</mark>`;
      case 'paragraph': return content;
      default: throw new Error(`Tipo Markdown desconhecido: ${meta.kind}`);
    }
  }).filter(block => block !== '');
  const corpo = blocks.join('\n\n').trim() + '\n';
  const fm = frontmatter(marca);
  return fm ? fm + '\n' + corpo : corpo;
}
function saveMarkdown(filename, children, subdir, marca) {
  const outDir = path.join(ASSESSORES_ROOT, subdir);
  fs.mkdirSync(outDir, { recursive: true });
  const mdPath = path.join(outDir, filename.replace(/\.docx$/i, '.md'));
  fs.writeFileSync(mdPath, renderMarkdown(children, marca), 'utf8');
  return mdPath;
}
async function saveArtifacts(filename, children, docxDir, mdSubdir, marca) {
  const markdownOnly = process.env.MODELOS_MARKDOWN_ONLY === '1';
  if (!markdownOnly) {
    fs.mkdirSync(docxDir, { recursive: true });
    fs.writeFileSync(path.join(docxDir, filename), await Packer.toBuffer(makeDoc(children)));
  }
  saveMarkdown(filename, children, mdSubdir, marca);
  console.log('OK', filename, markdownOnly ? '(MD)' : '(DOCX + MD)', marca && marca.aprovado === false ? '[aprovado: false]' : '');
}
async function save(filename, children, marca) {
  return saveArtifacts(filename, children, OUT, 'SENTENÇAS', marca);
}
async function saveDecision(filename, children, marca) {
  return saveArtifacts(filename, children, OUT_DECISOES, 'DECISÕES', marca);
}

// OUT e OUT_DECISOES saem exportados para que o destino de cada gênero possa ser conferido
// por teste sem gerar arquivo: caminho embutido em constante interna não tem como ser
// verificado de fora, e é justamente aí que a matéria nova publica na pasta de outra.
module.exports = {
  p, bl, blank, hyp, H, subH, runs,
  makeDoc, renderMarkdown, frontmatter, saveMarkdown, save, saveDecision,
  resolveAssessoresRoot, DEFAULT_ASSESSORES_ROOT, ASSESSORES_ROOT,
  OUT, OUT_DECISOES,
  AlignmentType,
};
"""

GENALL_JS = r"""'use strict';
// Sentenças de {ASSESSOR}: DOCX em ../SENTENÇAS/ e Markdown em
// assessores-ia/{ASSESSOR}/SENTENÇAS/. Nasce sem modelo — a matéria abre com a
// estrutura, e cada modelo entra por decisão do magistrado, um de cada vez.
const { save } = require('./base.js');

const docs = [];

async function main() {
  // Regeneração seletiva: `node genall.js "TRECHO DO NOME"` gera só os modelos cujo nome
  // contém o trecho. É essa a forma normal de rodar, porque o magistrado edita .docx à mão e
  // a regeneração geral apagaria essas edições nos demais arquivos.
  const filtro = process.argv[2];
  const alvo = filtro
    ? docs.filter(d => d.file.toUpperCase().includes(filtro.toUpperCase()))
    : docs;
  if (filtro && alvo.length === 0) {
    console.error('Nenhuma sentença corresponde a "' + filtro + '". Abortado.');
    process.exit(1);
  }
  // `origem` e `aprovado` viajam da entrada para o frontmatter do .md: é a marca que a skill
  // gabinete-minutar lê para recusar candidato ainda não aprovado.
  for (const d of alvo) await save(d.file, d.children, { origem: d.origem, aprovado: d.aprovado });
  console.log(alvo.length + ' sentença(s) gerada(s).');
}

// Guard: só roda quando executado diretamente. Sem ele, um require() em teste dispararia
// a geração de tudo. Para conferir sintaxe, use `node --check genall.js`.
if (require.main === module) {
  main().catch(e => { console.error(e); process.exit(1); });
}
"""

GEN_DECISOES_JS = r"""'use strict';
// Decisões e despachos de {ASSESSOR}: DOCX em ../DECISÕES/ e Markdown em
// assessores-ia/{ASSESSOR}/DECISÕES/. Nasce sem modelo, como genall.js.
const { saveDecision } = require('./base.js');

const docs = [];

async function main() {
  // Mesmo filtro obrigatório na prática de genall.js, e pelo mesmo motivo.
  const filtro = process.argv[2];
  const alvo = filtro
    ? docs.filter(d => d.file.toUpperCase().includes(filtro.toUpperCase()))
    : docs;
  if (filtro && alvo.length === 0) {
    console.error('Nenhuma decisão corresponde a "' + filtro + '". Abortado.');
    process.exit(1);
  }
  for (const d of alvo) await saveDecision(d.file, d.children, { origem: d.origem, aprovado: d.aprovado });
  console.log(alvo.length + ' decisão(ões) gerada(s).');
}

if (require.main === module) {
  main().catch(e => { console.error(e); process.exit(1); });
}
"""

SYNC_ASSESSORES_SH = r"""#!/bin/bash
# Valida a publicação Markdown feita diretamente pelos geradores na pasta dos assessores.
# O vault/Gabinete conservam DOCX; 02 - Magistratura/assessores-ia recebe somente MD.
set -euo pipefail
GENERATOR_DIR="$(cd "$(dirname "$0")" && pwd)"
SRC="$(dirname "$GENERATOR_DIR")"   # = {SLUG} (pai de _gerador)
VAULT_ROOT="$(cd "$GENERATOR_DIR/../../../.." && pwd)"
EXPECTED_DEST="$VAULT_ROOT/02 - Magistratura/assessores-ia/{ASSESSOR}"
DEST_INPUT="${MODELOS_{SIGLA}_ASSESSORES_DEST:-$EXPECTED_DEST}"

canonical_existing_dir() {
  local candidate="$1"
  if command -v cygpath >/dev/null 2>&1; then
    candidate="$(cygpath -u "$candidate")"
  fi
  [[ -d "$candidate" ]] || {
    echo "Diretório ausente para validação: $1" >&2
    return 1
  }
  (cd "$candidate" && pwd -P)
}

VAULT_REAL="$(cd "$VAULT_ROOT" && pwd -P)"
EXPECTED_REAL="$(canonical_existing_dir "$EXPECTED_DEST")"
DEST_REAL="$(canonical_existing_dir "$DEST_INPUT")"
# Segunda ocorrência do mesmo caminho, de propósito: é a guarda que impede o destino de
# sair do vault. Ela precisa citar a pasta desta matéria, e não a de outra — comparar
# contra o caminho alheio faria a guarda abortar sempre, ou passar se alguém "corrigisse"
# a guarda em vez do destino.
[[ "$EXPECTED_REAL" == "$VAULT_REAL/02 - Magistratura/assessores-ia/{ASSESSOR}" ]] || {
  echo "Destino gerenciado fora do vault: $EXPECTED_REAL" >&2
  exit 1
}
[[ "$DEST_REAL" == "$EXPECTED_REAL" ]] || {
  echo "Destino fora do vault autorizado: $DEST_INPUT" >&2
  exit 1
}
DEST="$DEST_REAL"

shopt -s nullglob

# Fase 1: valida as duas pastas integralmente, sem remover nada.
for sub in SENTENÇAS DECISÕES; do
  sub_real="$(canonical_existing_dir "$DEST/$sub")"
  [[ "$sub_real" == "$DEST/$sub" ]] || {
    echo "Subpasta fora do destino autorizado: $DEST/$sub -> $sub_real" >&2
    exit 1
  }
  [[ -d "$SRC/$sub" ]] || { echo "Pasta-fonte ausente: $SRC/$sub; limpeza abortada." >&2; exit 1; }
  source_docs=("$SRC/$sub"/*.docx)
  # Gênero ainda sem modelo aborta aqui. Em matéria recém-aberta isso é o esperado, e não
  # falha de validação: sem DOCX-fonte, a fase 2 apagaria como órfão todo MD do destino.
  ((${#source_docs[@]} > 0)) || { echo "Nenhum DOCX-fonte encontrado em $SRC/$sub; limpeza abortada." >&2; exit 1; }
  for word in "${source_docs[@]}"; do
    base="$(basename "$word" .docx)"
    md="$DEST/$sub/$base.md"
    [[ -f "$md" ]] || { echo "Markdown ausente: $base.md" >&2; exit 1; }
    [[ -s "$md" ]] || { echo "Markdown vazio: $base.md" >&2; exit 1; }
  done
done

# Fase 2: só começa depois que SENTENÇAS e DECISÕES passaram pela validação.
for sub in SENTENÇAS DECISÕES; do
  source_docs=("$SRC/$sub"/*.docx)
  # Remove somente Markdown sem DOCX-fonte correspondente.
  for md in "$DEST/$sub"/*.md; do
    base="$(basename "$md" .md)"
    [[ -f "$SRC/$sub/$base.docx" ]] || rm -- "$md"
  done

  published_md=("$DEST/$sub"/*.md)
  [[ ${#source_docs[@]} -eq ${#published_md[@]} ]] || {
    echo "Publicação incompleta em $sub: ${#source_docs[@]} DOCX-fonte e ${#published_md[@]} MD" >&2
    exit 1
  }

  # A publicação inteira já foi validada: agora é seguro apagar apenas Word residual.
  for word in "$DEST/$sub"/*.docx; do rm -- "$word"; done
  echo "OK $sub: ${#published_md[@]} MD, 0 DOCX"
done
echo "Markdown validado para assessores: $(date '+%Y-%m-%d %H:%M')"
"""

SYNC_GABINETE_SH = r"""#!/bin/bash
# Espelha os modelos (.docx) para a pasta do gabinete.
# Só SENTENÇAS/ e DECISÕES/ — NÃO sincroniza pesquisas/, _originais/ nem AGENTS.md.
set -e
GENERATOR_DIR="$(cd "$(dirname "$0")" && pwd)"
SRC="$(dirname "$GENERATOR_DIR")"   # = {SLUG} (pai de _gerador)

# Resolução do caminho do gabinete (Mac/Windows) e cópia: ver ../../_comum/gabinete.sh
. "$GENERATOR_DIR/../../_comum/gabinete.sh"

# A subpasta do gabinete e a variável de override são desta matéria. Espelhar sobre a
# pasta de outra matéria mistura os acervos; o espelhamento não apaga por padrão, mas com
# MODELOS_ESPELHO_APAGA=1 e o destino errado some o espelho que o magistrado abre na audiência.
DEST="$(resolver_gabinete "${MODELOS_GABINETE_PASTA:-MODELOS}/{ASSESSOR}" "${MODELOS_{SIGLA}_DEST:-}")" || exit 1

espelhar "$SRC" "$DEST" SENTENÇAS DECISÕES
echo "Espelhado para o gabinete: $DEST"
echo "$(date '+%Y-%m-%d %H:%M')"
"""

GERAR_SH = r"""#!/bin/bash
# Regenera SOMENTE os modelos cujo nome contém o trecho informado, e sincroniza.
# O filtro é argumento obrigatório de propósito: o magistrado edita os .docx à mão, e a
# regeneração geral apagaria essas edições nos demais arquivos. Regenerar tudo é decisão
# dele, e se faz chamando genall.js e gen-decisoes.js sem argumento.
# Pré-requisito (uma vez): Node.js + módulo docx global -> npm install -g docx
set -e
[ -n "$1" ] || { echo "informe o trecho do nome"; exit 1; }
DIR="$(cd "$(dirname "$0")" && pwd)"
export NODE_PATH="$(npm root -g)"   # resolve require('docx') no global

achou=0
if node "$DIR/genall.js" "$1"; then achou=1; fi
if node "$DIR/gen-decisoes.js" "$1"; then achou=1; fi
[ "$achou" = 1 ] || { echo "Nenhum modelo corresponde a \"$1\". Nada gerado." >&2; exit 1; }

# Os dois syncs abortam enquanto um dos gêneros estiver sem modelo. Em matéria recém-aberta
# isso é o esperado: os DOCX ficam gerados no vault e a sincronização espera o acervo.
if ! bash "$DIR/sync-gabinete.sh"; then
  echo "Espelho do gabinete não concluído — veja a mensagem acima." >&2
fi
if ! bash "$DIR/sync-assessores.sh"; then
  echo "Base dos assessores não validada — veja a mensagem acima." >&2
fi
echo "OK."
"""

GERADOR_README = """# _gerador — fábrica dos modelos de {ASSESSOR}

Gera por código (Node e a biblioteca `docx`) os `.docx` de `../SENTENÇAS/` e `../DECISÕES/` e publica a mesma base em `.md` diretamente em `02 - Magistratura/assessores-ia/{ASSESSOR}/`.

Os invariantes da biblioteca — quem é fonte de verdade, o que fazer com DOCX editado à mão antes de regenerar, o alcance de uma regeneração e a variável que restringe a saída à base dos assessores — ficam em `../../../plugin-gabinete/referencias/fontes-do-vault.md`, seção `## Manutenção da biblioteca de modelos`. Valem aqui e não se repetem neste arquivo. O que segue é o que é próprio deste gerador.

A matéria nasceu com o gerador vazio: `const docs = []` nos dois arquivos. Nenhum modelo, nenhum esqueleto de fundamentação. Cada modelo entra por decisão do magistrado, um de cada vez, pela skill `gabinete-criar-modelo`.

## Pré-requisito, uma vez

```bash
npm install -g docx        # módulo docx no npm global, para não poluir o vault com node_modules
```

## Uso

O caminho normal é a **geração filtrada**, um modelo por vez, com a sincronização em passo separado:

```bash
export NODE_PATH="$(npm root -g)"
node "_gerador/genall.js" "TRECHO DO NOME"        # sentenças -> ../SENTENÇAS/
node "_gerador/gen-decisoes.js" "TRECHO DO NOME"  # decisões -> ../DECISÕES/
bash "_gerador/sync-gabinete.sh"                  # espelha SENTENÇAS/ e DECISÕES/ no gabinete
bash "_gerador/sync-assessores.sh"                # valida MD e remove DOCX residual dos assessores
node --check "_gerador/genall.js"                 # confere sintaxe sem gerar nada
```

### Por que `gerar.sh` não é o caminho padrão

`gerar.sh` exige o trecho do nome, e nisso já protege as edições feitas à mão. O que ele não protege é o portão seguinte: ele chama `sync-gabinete.sh` dentro do mesmo script, e o espelho do gabinete sai antes do veredito de conferência, definido em `../../../plugin-gabinete/skills/gabinete-criar-modelo/SKILL.md`, seção `## Gerar e conferir`. O que chega ao gabinete vale como pronto, porque é a pasta que o magistrado abre na audiência. Por isso aquela skill recusa `gerar.sh`, e este README não o recomenda.

Os dois destinos desta matéria aceitam override por variável de ambiente: `MODELOS_{SIGLA}_DEST` para o gabinete e `MODELOS_{SIGLA}_ASSESSORES_DEST` para os assessores. Os dois nomes são desta matéria e de nenhuma outra — exportar o de outra matéria move um dos publicadores e deixa o outro para trás. No `sync-assessores.sh`, que remove órfãos, o override só é aceito quando resolve ao destino gerenciado dentro do próprio vault; `sync-gabinete.sh` aceita qualquer pasta existente, e é por isso que o valor exportado precisa ser conferido antes.

## Limpar o espelho do gabinete

`sync-gabinete.sh` **não apaga** nada no gabinete. Ele copia por cima e deixa intacto o que estiver lá e não estiver na origem — inclusive o modelo que o magistrado tenha posto à mão na pasta que ele abre na audiência. Quem decide remover modelo de lá é ele, pela seção `## Manutenção da biblioteca de modelos` de `../../../plugin-gabinete/referencias/fontes-do-vault.md`.

Limpeza de verdade é ato consciente, pedido no próprio comando:

```bash
MODELOS_ESPELHO_APAGA=1 bash "_gerador/sync-gabinete.sh"
```

Com a flag, o `rsync` do Mac apaga do gabinete tudo o que não estiver na origem, e avisa em `stderr` antes de apagar. No Git Bash do Windows, que não traz `rsync`, a flag não apaga: o script diz que a ignorou e segue copiando, para ninguém dar por feita uma limpeza que não aconteceu. O padrão, nas duas máquinas, é não apagar.

## Por que o filtro é obrigatório

`genall.js` e `gen-decisoes.js` sem argumento regeneram a matéria inteira, por cima das edições feitas à mão. `gerar.sh` sai com erro sem argumento e nisso protege — mas o filtro é responsabilidade de quem gera, e não daquele script, que a seção acima explica por que não é o caminho padrão. A regra que o filtro implementa, e o que fazer quando o `.docx` foi editado à mão, estão na seção `## Manutenção da biblioteca de modelos` da referência citada acima.

## Enquanto a matéria estiver vazia

`sync-assessores.sh` aborta com `Nenhum DOCX-fonte encontrado em …; limpeza abortada` enquanto um dos dois gêneros não tiver modelo, e `sync-gabinete.sh` recusa espelhar origem sem DOCX. Os dois comportamentos são a proteção funcionando, não falha a investigar: sem eles, a matéria recém-aberta apagaria a publicação existente no destino.

## Arquivos

| Arquivo | O que é |
|---|---|
| `base.js` | Helpers estruturais (`p`, `hyp`, `H`, `subH`, `runs`), layout DOCX (A4, Arial 12, margens 2 cm, recuo 1,5 cm, entrelinha 1,15, justificado) e renderização Markdown, com campo em `<mark>` e chave PJe em negrito. Sem conteúdo jurídico. |
| `genall.js` | Monta as sentenças. Hoje `const docs = []`. |
| `gen-decisoes.js` | Monta as decisões e despachos. Hoje `const docs = []`. |
| `sync-gabinete.sh` | Espelha `SENTENÇAS/` e `DECISÕES/` para a pasta do gabinete. |
| `sync-assessores.sh` | Confere o destino gerenciado, valida a publicação e só então remove MD órfão e DOCX residual. |
| `gerar.sh` | Gera pelo filtro e sincroniza no mesmo passo. **Não é o caminho padrão** — ver a seção de uso. |

## Dívida conhecida

Os testes Node de `../../_tests/` enumeram as matérias à mão e não alcançam esta. Enquanto ninguém acrescentar as asserções de destino desta matéria lá, o único guardião dos seis pontos de destino é o teste do bootstrap, em `../../../plugin-gabinete/scripts/test_bootstrap_materia.py`, que roda sobre matéria de mentira.

## Convenções

A sistemática da matéria — estrutura de seções, convenção de nome de arquivo e fecho processual — fica em `../AGENTS.md` e manda sobre este gerador. As regras de trabalho do gabinete ficam em `../../../plugin-gabinete/referencias/nucleo-do-gabinete.md`, e os invariantes desta biblioteca em `../../../plugin-gabinete/referencias/fontes-do-vault.md`, seção `## Manutenção da biblioteca de modelos`.
"""

SOBRE_MD = """---
tipo: indice
titulo: "Modelos — {ASSESSOR}"
dominio: nucleo
tags: [modelo, {SLUG}]
criado: {DATA}
atualizado: {DATA}
status: rascunho
fontes: []
autor: codex
---

Matéria aberta em {DATA} pelo bootstrap do plugin do gabinete, que cria apenas pastas e estrutura preparatória. Não há modelo, esqueleto de fundamentação ou prosa jurídica gerada: essa foi a decisão do magistrado, e os arquivos internos nascem conforme ele trabalha.

## Estrutura da pasta

- `SENTENÇAS/` — modelos de sentença, em DOCX no vault e no Gabinete, e em Markdown na pasta do assessor.
- `DECISÕES/` — modelos de decisão e despacho, nos mesmos dois formatos e destinos.
- `pesquisas/` — notas `.md` de apoio: catálogo de julgados, pesquisa por tema, pendências.
- `_originais/` — peças de referência recebidas, antes de virarem modelo.
- `_gerador/` — o código que produz as duas saídas. Uso e limites em `_gerador/README.md`.

## As três decisões em aberto

Registrá-las aqui é o passo 4 de `## Para abrir matéria nova`, em `02 - Magistratura/plugin-gabinete/referencias/mapa-de-materias.md`; o bootstrap fez o passo 3, e os passos 5 e 6 — coleta da legislação faltante, referência `materia-<slug>.md` e linha no mapa — vêm depois delas. O que vale enquanto essa sequência não se fecha está no fim daquela seção, e não se repete aqui.

**Estrutura de seções.** Quais seções o modelo desta matéria terá, em que ordem e com que rótulo. Não copiar de outra matéria por analogia: o rito é outro.

**Convenção de nome.** Que prefixos existem, qual é a ordem das chaves no nome do arquivo e quando o desfecho entra no nome. A convenção precisa manter contíguos, na listagem da pasta, os modelos que são alternativa um do outro.

**Fecho processual.** O que o dispositivo desta matéria resolve por padrão: custas, honorários, recurso cabível, reexame necessário, comunicações e encerramento.

## Dívida registrada

Os testes Node de `02 - Magistratura/biblioteca-modelos/_tests/` enumeram as matérias à mão, e esta nasceu fora dessa cobertura. Nada ali confere que o gerador desta matéria publica na pasta certa. Ampliar aqueles testes é tarefa própria, ainda não feita; até lá, a única prova dos seis pontos de destino é o teste do bootstrap, que roda contra matéria de mentira.

## Onde ficam as regras

A sistemática dos modelos, quando decidida, fica neste arquivo e manda sobre o gerador. As regras de trabalho do gabinete ficam em `02 - Magistratura/plugin-gabinete/referencias/nucleo-do-gabinete.md`, e o estado desta matéria, na referência dela e em `02 - Magistratura/plugin-gabinete/referencias/mapa-de-materias.md`.
"""

GITIGNORE = """# DOCX é saída do gerador e vive no vault e no Gabinete, não aqui: esta pasta é a base
# Markdown dos assessores. PDF de autos nunca entra no Git.
/SENTENÇAS/*.docx
/DECISÕES/*.docx
*.pdf
"""

AGENTS_MD = """# Assessoria — {ASSESSOR}

Workspace do assessor de {ASSESSOR}. As regras de trabalho moram no plugin do gabinete, em `../../plugin-gabinete/`, e não aqui.

## Roteamento

| Pedido | Skill |
|---|---|
| Norma citada que não está no vault | `gabinete-coletar-norma` |
| Autos na mão: qual modelo cabe e a peça pronta | `gabinete-minutar` |
| Minuta criminal e dosimetria | `gabinete-minutar-criminal` |
| Radiografia do que aconteceu, pendências | `gabinete-relatorio-processual` |
| Analisar o processo sem sentenciar: o que está em jogo | `gabinete-analisar-processo` |
| Revisar minuta pronta | `gabinete-revisar-minuta` |
| Consulta pontual sobre uma tese ou um cenário | `gabinete-parecer` |
| Pesquisar um tema e fichar em `pesquisas/` | `gabinete-pesquisar-tema` |
| Criar, alterar ou regenerar modelo | `gabinete-criar-modelo` |
| Escrever ou revisar a prosa da peça | `gabinete-escrever-prosa` |
| Auditar a prosa dos modelos | `gabinete-auditar-modelos` |
| Preparar audiência | `gabinete-preparar-audiencia` |
| Triar pedido ainda sem produto definido | `gabinete-assessor` |

## Fallback sem plugin

Leia integralmente `../../plugin-gabinete/referencias/nucleo-do-gabinete.md`. Leia também `../../plugin-gabinete/skills/orientacoes-judiciais/referencias/materia-{SLUG}.md` quando o pedido depender de modelo, rito ou regra própria da matéria. A ausência de referência de matéria irrelevante não bloqueia consulta jurídica abstrata que o núcleo permita responder. Se uma dependência necessária estiver inacessível, registre o impedimento real e não prossiga por suposição.

## Escopo local

- Matéria aberta pelo bootstrap: existem as pastas e o gerador, mas ainda não existe modelo.
- A sistemática da matéria — estrutura de seções, convenção de nome e fecho processual — está em `../../biblioteca-modelos/{SLUG}/AGENTS.md`, com as três decisões ainda em aberto. Ela manda sobre qualquer modelo que venha a nascer aqui.
- `SENTENÇAS/` e `DECISÕES/` são saída gerenciada pelo gerador de `../../biblioteca-modelos/{SLUG}/_gerador/`. Para alterar um modelo, use `gabinete-criar-modelo`; editar o `.md` direto é trabalho que a próxima geração apaga.
- Os PDFs dos autos ficam fora do Git, pelo `.gitignore` desta pasta. Peças e produtos de processo saem só em `../../Entregas/<CNJ>/`, conforme `../../plugin-gabinete/referencias/voz-e-formato.md`; não há `Output/` por matéria.

A tese, o juízo e a assinatura são do magistrado.
"""


def _validar_slug(slug: str) -> None:
    if not SLUG_VALIDO.match(slug or ""):
        raise ValueError(
            f"slug fora da convenção: {slug!r}. Use minúscula, número e hífen, sem acento."
        )


def _validar_assessor(nome_assessor: str) -> None:
    nome = (nome_assessor or "").strip()
    if not nome or nome != nome_assessor:
        raise ValueError(f"nome de assessor vazio ou com espaço nas bordas: {nome_assessor!r}")
    if nome in (".", "..") or any(sep in nome for sep in ("/", "\\")):
        raise ValueError(f"nome de assessor não pode conter separador de caminho: {nome!r}")
    if not ASSESSOR_VALIDO.match(nome):
        raise ValueError(
            f"nome de assessor com caractere que o gerador não escapa: {nome!r}. "
            "Use letra, número, espaço e hífen — como MANDADOS DE SEGURANÇA."
        )


def _validar_sigla_livre(vault: Path, sigla: str, nome_assessor: str) -> None:
    """Recusa sigla que já responde pelos destinos de outra matéria.

    A sigla é o miolo de `MODELOS_<SIGLA>_DEST` e `MODELOS_<SIGLA>_ASSESSORES_DEST`. Duas
    matérias com a mesma sigla compartilham as duas variáveis, e quem exportar uma delas
    move o sync das duas ao mesmo tempo.
    """
    if sigla in SIGLAS_RESERVADAS:
        raise ValueError(
            f"sigla {sigla} já é de {SIGLAS_RESERVADAS[sigla]}: escolha outro nome de assessor."
        )
    raiz_assessores = vault / "02 - Magistratura" / "assessores-ia"
    if not raiz_assessores.is_dir():
        return
    for existente in raiz_assessores.iterdir():
        if not existente.is_dir() or existente.name == nome_assessor:
            continue
        try:
            if sigla_de(existente.name) == sigla:
                raise ValueError(
                    f"sigla {sigla} já é de {existente.name}: escolha outro nome de assessor."
                )
        except ValueError as erro:
            # Pasta cujo nome não gera sigla nenhuma não disputa variável com ninguém.
            if str(erro).startswith("nome de assessor sem sigla"):
                continue
            raise


def _preencher(template: str, slug: str, nome_assessor: str, sigla: str) -> str:
    return (template
            .replace("{SLUG}", slug)
            .replace("{ASSESSOR}", nome_assessor)
            .replace("{SIGLA}", sigla)
            .replace("{DATA}", date.today().isoformat()))


def criar(vault: Path | str, slug: str, nome_assessor: str) -> list[Path]:
    """Cria a matéria nova e devolve, em ordem de escrita, os arquivos gravados.

    Levanta `ValueError` para slug ou nome de assessor fora da convenção, para nome cuja sigla
    já responda pelos destinos de outra matéria, e `FileExistsError`
    quando qualquer das duas pastas já existe — inclusive quando só uma delas existe, porque
    seguir adiante sobrescreveria o que já estiver lá.
    """
    _validar_slug(slug)
    _validar_assessor(nome_assessor)
    sigla = sigla_de(nome_assessor)

    vault = Path(vault)
    _validar_sigla_livre(vault, sigla, nome_assessor)
    materia = vault / "02 - Magistratura" / "biblioteca-modelos" / slug
    assessor = vault / "02 - Magistratura" / "assessores-ia" / nome_assessor
    for pasta in (materia, assessor):
        if pasta.exists():
            raise FileExistsError(f"já existe: {pasta}")

    arquivos: dict[Path, str] = {
        materia / "AGENTS.md": SOBRE_MD,
        materia / "CLAUDE.md": "@AGENTS.md\n",
        materia / "_gerador" / "base.js": BASE_JS,
        materia / "_gerador" / "genall.js": GENALL_JS,
        materia / "_gerador" / "gen-decisoes.js": GEN_DECISOES_JS,
        materia / "_gerador" / "sync-gabinete.sh": SYNC_GABINETE_SH,
        materia / "_gerador" / "sync-assessores.sh": SYNC_ASSESSORES_SH,
        materia / "_gerador" / "gerar.sh": GERAR_SH,
        materia / "_gerador" / "README.md": GERADOR_README,
        assessor / ".gitignore": GITIGNORE,
        assessor / "AGENTS.md": AGENTS_MD,
        assessor / "CLAUDE.md": "@AGENTS.md\n",
    }

    for sub in SUBPASTAS_MATERIA:
        (materia / sub).mkdir(parents=True)
    for sub in SUBPASTAS_ASSESSOR:
        (assessor / sub).mkdir(parents=True)

    escritos: list[Path] = []
    for caminho, template in arquivos.items():
        # newline='\n' em toda escrita: os .sh vão para o Git Bash do Windows e para o
        # shell do Mac, e CRLF em script quebra o shebang. `open` em vez de
        # `Path.write_text(newline=…)` porque esse parâmetro só existe a partir do 3.10, e o
        # python3 do sistema no Mac é o 3.9 — o que o README promete rodar.
        with open(caminho, "w", encoding="utf-8", newline="\n") as arquivo:
            arquivo.write(_preencher(template, slug, nome_assessor, sigla))
        escritos.append(caminho)
    return escritos


def main(argv: list[str] | None = None) -> int:
    """Roda o bootstrap pela linha de comando e devolve o código de saída."""
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) not in (2, 3):
        print('Uso: python3 bootstrap_materia.py <slug> "<NOME DO ASSESSOR>" [raiz-do-vault]',
              file=sys.stderr)
        return 2
    slug, nome_assessor = args[0], args[1]
    # scripts/ -> plugin-gabinete/ -> 02 - Magistratura/ -> vault.
    raiz = Path(args[2]).resolve() if len(args) == 3 else Path(__file__).resolve().parents[3]
    if len(args) == 2 and not (raiz / "CONVENTIONS.md").is_file():
        print("Informe a raiz do vault como terceiro argumento; a instalação do plugin não identifica essa raiz.", file=sys.stderr)
        return 2
    try:
        escritos = criar(raiz, slug, nome_assessor)
    except (ValueError, FileExistsError) as erro:
        print(erro, file=sys.stderr)
        return 1
    for caminho in escritos:
        print(caminho.relative_to(raiz).as_posix())
    print(f"\nMatéria {slug} aberta. Estrutura apenas — nenhum modelo foi criado.")
    print("Decida com o magistrado as três questões em aberto do AGENTS.md antes do primeiro modelo.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
