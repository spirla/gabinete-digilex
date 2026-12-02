"""Converte uma minuta Markdown já preenchida em HTML de pré-visualização.

Uso:
    python3 gerar_html.py <entrada|-> <saida.html>
    python3 gerar_html.py <entrada|-> <saida.html> --revisao <achados.json>

Este é o irmão de `gerar_docx.py`, e não um segundo conversor. A entrada é a mesma minuta,
o dialeto é o mesmo — parágrafo, citação direta `>`, título `##` e `###`, `**negrito**` e
tabela em pipe —, e a leitura vem de `blocos()` e `segmentos()` daquele módulo. Nada de
Markdown que o DOCX ignora vira formatação aqui: duas saídas divergentes a partir do mesmo
`.md` seriam pior que uma só,
porque a conferência feita na tela deixaria de valer para o arquivo colado no PJe.

O HTML é uma pré-visualização opcional e imita a peça: coluna na proporção de uma página A4,
Arial, corpo 12, justificado, entrelinha 1,15, recuo de primeira linha de 1,5 cm e a mesma ordem
de seções. A revisão padrão de minuta de assessor entrega o Word diretamente e não chama este
script; o modo de revisão permanece para compatibilidade e diagnóstico. Título e subtítulo são
o mesmo parágrafo de corpo com negrito — a semântica de `h2` e `h3` fica, a escala do navegador
é zerada —, como no gerador dos modelos; só o quadro desce para corpo 10.

Duas diferenças deliberadas em relação ao DOCX:

- ele não bloqueia. O DOCX recusa a minuta com bloqueio; o HTML sempre renderiza e põe cada
  bloqueio e cada aviso num painel no topo, fora da peça. Preview que esconde resíduo é pior
  que preview nenhum: é justamente o `<mark>` esquecido que precisa aparecer antes de o Word
  ser gerado.
- ele é autocontido. Todo o CSS vai embutido e não há imagem, fonte remota nem qualquer
  endereço de rede. Peça judicial não busca recurso na internet. Script inline é permitido
  desde 06/08/2026, com a condição dura de não tocar a rede: copiar para a área de
  transferência um texto que já está na página não busca recurso nenhum, e a razão escrita
  da proibição anterior alcançava a busca, não o script. A trava está nos testes, que recusam
  endereço de rede e também `fetch`, `XMLHttpRequest`, importação dinâmica, `WebSocket`,
  `EventSource` e `sendBeacon`.

O arquivo vai ao magistrado por `SendUserFile` com `display: render`, nunca pela ferramenta
`Artifact` — a regra e o motivo estão em `../referencias/voz-e-formato.md`.

MODO DE REVISÃO (`--revisao`)
----------------------------
Com a flag, muda o envelope e só ele: barra fixa, painel lateral com o fechamento e o índice,
e uma nota ancorada ao lado de cada trecho apontado. A função que produz o corpo da peça é a
mesma, e o dialeto continua sendo lido uma vez só.

O script não descobre achado: ele recebe os achados prontos, no JSON de `--revisao`, com o
mesmo número que a prosa do chat usou. A âncora de cada achado é o trecho literal de abertura
do bloco, nunca o índice do parágrafo — índice muda quando um parágrafo entra ou sai, e a nota
migraria em silêncio para o bloco vizinho. Âncora que não casa com bloco algum, ou que casa
com mais de um, é erro alto e nenhum arquivo é gravado: nota que desaparece é pior que nota
errada, porque a página continua parecendo completa.

O modo padrão é o aplicado: a folha mostra a peça já corrigida e marca no próprio texto o que
saiu e o que entrou. A trava que acompanha é o coração do modo — pendência não se aplica. O
que depende de juízo do magistrado, de documento dos autos ou de conferência de fonte fica na
margem como alternativa, com a redação substituta por extenso, e o texto da folha continua
como estava. A trava é estrutural: só achado em `neutro` aceita o par `antes`/`depois`, e
achado em `pendencia` que traga `depois` é recusado na leitura do JSON.

O desenho da margem é o de duas colunas irmãs, e não o de uma grade por bloco. A peça corre
numa coluna contínua, do primeiro ao último parágrafo; as notas ocupam uma coluna própria à
direita, de um terço da largura da peça, e cada uma se alinha à altura da sua âncora por
deslocamento medido depois do layout. Nota nenhuma participa do fluxo da peça, e é isso que
impede a nota longa de empurrar o parágrafo seguinte e abrir buraco na minuta.

O deslocamento é fora de fluxo também dentro da própria coluna de notas: a nota deslocada não
move a nota seguinte, porque é a posição da seguinte que a medida do alinhamento vai ler. Todas
as âncoras se medem antes de qualquer nota ser posicionada. A prova desse alinhamento não é
teste estático — ela se faz no navegador, medindo o desvio de cada nota com
`getBoundingClientRect`, em mais de uma largura e depois de redimensionar a janela.
"""

from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
from pathlib import Path
from typing import NamedTuple

# `_ler` entra junto de propósito: a leitura da minuta, com a conversão de arquivo ausente,
# diretório, permissão negada e byte fora de UTF-8 em `ErroDeEntrada`, é a mesma nos dois
# conversores, e reescrevê-la aqui seria recriar os quatro caminhos que já vazaram traceback.
from gerar_docx import ErroDeEntrada, _ler, blocos, esc, segmentos, validar

TITULO = "Minuta — pré-visualização"
TITULO_REVISAO = "Minuta — revisão"

# A folha tem a proporção da página A4 do gabinete: 21 cm por 29,7 cm, com margem de 2 cm.
# Não é papel, é tela, mas a coluna de texto precisa ter a largura que ela terá no Word, senão
# a quebra que o magistrado vê na conferência não é a quebra que ele vai colar.
CSS = """
:root {
  color-scheme: light dark;
  --fundo: #e7e7ec;
  --papel: #ffffff;
  --tinta: #14161a;
  --borda-papel: #d2d3d9;
  --borda-tabela: #9a9ca3;
  --painel-fundo: #fdf3e3;
  --painel-borda: #c8811a;
  --painel-tinta: #4a3208;
  --bloqueio-fundo: #b3261e;
  --aviso-fundo: #8a6100;
  --rotulo-tinta: #ffffff;
}
@media (prefers-color-scheme: dark) {
  :root {
    --fundo: #14161a;
    --papel: #1e2127;
    --tinta: #e8e9ec;
    --borda-papel: #333740;
    --borda-tabela: #5a5f6a;
    --painel-fundo: #33260d;
    --painel-borda: #d79b3c;
    --painel-tinta: #f5e3c2;
    --bloqueio-fundo: #f2634f;
    --aviso-fundo: #e0a63a;
    --rotulo-tinta: #14161a;
  }
}
* { box-sizing: border-box; }
body {
  margin: 0;
  padding: 1.5rem 1rem 3rem;
  background: var(--fundo);
  color: var(--tinta);
  font-family: Arial, Helvetica, sans-serif;
}
.painel {
  width: 21cm;
  max-width: 100%;
  margin: 0 auto 1.5rem;
  padding: 1rem 1.25rem;
  background: var(--painel-fundo);
  color: var(--painel-tinta);
  border: 1px solid var(--painel-borda);
  border-left: 6px solid var(--painel-borda);
  border-radius: 4px;
  font-size: 0.95rem;
  line-height: 1.45;
}
.painel h1 {
  margin: 0 0 0.35rem;
  font-size: 1rem;
  letter-spacing: 0.02em;
  text-transform: uppercase;
}
.painel p { margin: 0 0 0.75rem; }
.painel ul { margin: 0; padding-left: 1.1rem; }
.painel li { margin: 0.35rem 0; }
.rotulo {
  display: inline-block;
  margin-right: 0.45rem;
  padding: 0.05rem 0.4rem;
  border-radius: 3px;
  color: var(--rotulo-tinta);
  font-size: 0.72rem;
  font-weight: bold;
  letter-spacing: 0.06em;
  vertical-align: 0.05em;
}
.rotulo-bloqueio { background: var(--bloqueio-fundo); }
.rotulo-aviso { background: var(--aviso-fundo); }
.folha {
  width: 21cm;
  max-width: 100%;
  min-height: 29.7cm;
  margin: 0 auto;
  padding: 2cm;
  background: var(--papel);
  border: 1px solid var(--borda-papel);
}
.peca {
  font-family: Arial, Helvetica, sans-serif;
  font-size: 12pt;
  line-height: 1.15;
  text-align: justify;
}
.peca p { margin: 0; text-indent: 1.5cm; }
/* Citação direta: recuo esquerdo de 4 cm, sem recuo de primeira linha e em itálico. O
   itálico é decisão do magistrado de 10/08/2026 e espelha `q()` do gerador dos modelos e
   `citation()` de gerar_docx.py — aplicado à caixa, e não por marcação de Markdown, que o
   dialeto não interpreta. */
.peca blockquote {
  margin: 0;
  margin-left: 4cm;
  text-indent: 0;
  font-style: italic;
}
/* O título é o parágrafo de corpo com negrito, e nada além disso. Corpo maior e alinhamento
   à esquerda contrariavam o gerador dos modelos, onde `H()` e `subH()` emitem parágrafo comum
   em negrito, com o mesmo recuo e justificado. `font-size: inherit` zera o tamanho que o
   navegador dá a `h2` e `h3`; a semântica do elemento fica, a escala some. A caixa alta de
   `I – RELATÓRIO` vem do texto do modelo, e por isso não há `text-transform` aqui. */
.peca h2, .peca h3 {
  margin: 0;
  font-size: inherit;
  font-weight: bold;
  line-height: inherit;
  text-align: inherit;
  text-indent: 1.5cm;
}
.peca .quadro { margin: 0.6em 0; overflow-x: auto; }
/* Corpo 10 no quadro, e só nele: decisão do magistrado de 06/08/2026, espelhada no `w:sz` 20 que
   `gerar_docx.tabela()` emite. */
.peca table { border-collapse: collapse; width: 100%; font-size: 10pt; }
.peca td {
  border: 1px solid var(--borda-tabela);
  padding: 0.25em 0.45em;
  text-align: left;
  text-indent: 0;
  vertical-align: top;
}
@media (max-width: 23cm) {
  body { padding: 1rem 0.75rem 2rem; }
  .folha { padding: 1.25rem; min-height: 0; }
}
"""

# O envelope da revisão. Ele não toca em nenhuma regra da folha acima: acrescenta a barra, o
# painel lateral e a coluna de notas.
#
# O desenho da margem é o ponto corrigido pelo magistrado em 06/08/2026, e a correção é estrutural.
# A montagem anterior punha peça e nota na mesma grade, uma linha por bloco: nota longa esticava
# a linha daquele bloco e empurrava o parágrafo seguinte, e a minuta ficava com buracos
# irregulares. Aqui a peça corre numa coluna contínua, com o fluxo intacto do primeiro ao último
# parágrafo, e as notas ocupam uma coluna própria, à direita, de um terço da largura da peça.
# Cada nota se alinha à altura da sua âncora por deslocamento medido depois do layout — é o
# `alinhar()` do script —, e nota nenhuma participa do fluxo da peça. Se uma nota mover um
# parágrafo, o desenho está errado.
#
# Abaixo de 900 px não há largura para coluna paralela, e só ali a nota desce para debaixo do
# trecho, em grade de uma coluna. A interrupção é aceitável nessa faixa porque a alternativa é
# não caber.
CSS_REVISAO = """
:root {
  --altura-barra: 3.25rem;
  --filete: #9a9ca3;
  --barra-fundo: #f4f4f7;
  --nota-fundo: #fbfbfc;
  --saiu-fundo: #f8ddd9;
  --saiu-tinta: #7a1d14;
  --entrou-fundo: #d8eddc;
  --entrou-tinta: #14532a;
}
@media (prefers-color-scheme: dark) {
  :root {
    --barra-fundo: #191c22;
    --nota-fundo: #23262d;
    --saiu-fundo: #4a221e;
    --saiu-tinta: #f3c0b9;
    --entrou-fundo: #1d3a26;
    --entrou-tinta: #bfe6c9;
  }
}
body.revisao { padding: 0 0 4rem; }
.barra {
  position: sticky;
  top: 0;
  z-index: 30;
  display: flex;
  align-items: center;
  gap: 0.75rem;
  height: var(--altura-barra);
  padding: 0 1rem;
  background: var(--barra-fundo);
  border-bottom: 1px solid var(--borda-papel);
}
.barra-id { font-size: 0.9rem; font-weight: bold; white-space: nowrap; overflow: hidden;
  text-overflow: ellipsis; }
.barra-id .modalidade { font-weight: normal; opacity: 0.75; }
.barra-controles { margin-left: auto; display: flex; align-items: center; gap: 0.5rem; }
.barra button {
  font: inherit;
  font-size: 0.82rem;
  padding: 0.3rem 0.7rem;
  color: inherit;
  background: transparent;
  border: 1px solid var(--filete);
  border-radius: 4px;
  cursor: pointer;
}
.barra button[aria-pressed="true"] { background: var(--tinta); color: var(--papel);
  border-color: var(--tinta); }
.barra .estado { font-size: 0.78rem; opacity: 0.8; white-space: nowrap; }
.revisao .painel { margin: 1rem auto; }
/* A ordem é a da leitura, e é decisão do magistrado de 07/08/2026: a minuta primeiro, na borda
   esquerda, e à direita dela tudo o que é comentário — a coluna das notas e, na ponta, o painel
   de fechamento e índice. Antes o painel abria a linha, e a peça começava no meio da tela com
   comentário dos dois lados. Quem lê está lendo a peça; o resto orbita. */
.area {
  display: flex;
  align-items: flex-start;
  justify-content: center;
  gap: 1.25rem;
  padding: 1.25rem 1rem 0;
}
.painel-lateral {
  flex: 0 1 20rem;
  position: sticky;
  top: calc(var(--altura-barra) + 1rem);
  max-height: calc(100vh - var(--altura-barra) - 2rem);
  overflow-y: auto;
  padding: 0.9rem 1rem;
  background: var(--papel);
  border: 1px solid var(--borda-papel);
  border-radius: 4px;
  font-size: 0.85rem;
  line-height: 1.4;
}
.painel-lateral > summary { display: none; }
.fechamento { margin: 0 0 0.9rem; padding: 0 0 0.9rem;
  border-bottom: 1px solid var(--borda-papel); }
.fechamento .veredito { margin: 0 0 0.4rem; font-size: 0.95rem; font-weight: bold; }
.fechamento .contagem { margin: 0 0 0.5rem; font-weight: bold; }
.fechamento.tem-pendencia .contagem { color: var(--painel-borda); }
.fechamento ul { margin: 0; padding-left: 1.05rem; }
.fechamento li { margin: 0.25rem 0; }
.indice h2 { margin: 0 0 0.5rem; font-size: 0.78rem; letter-spacing: 0.06em;
  text-transform: uppercase; opacity: 0.75; }
.indice ol { margin: 0; padding: 0; list-style: none; }
.indice li { margin: 0 0 0.3rem; }
.indice a {
  display: block;
  padding: 0.35rem 0.5rem;
  color: inherit;
  text-decoration: none;
  border-left: 3px solid var(--filete);
  border-radius: 0 3px 3px 0;
  background: var(--nota-fundo);
}
.indice a:hover, .indice a:focus { outline: 2px solid var(--filete); outline-offset: 1px; }
.indice .n { font-weight: bold; }
.indice .secao { display: block; font-size: 0.74rem; opacity: 0.75; }
.indice .estado-do-achado { font-size: 0.72rem; text-transform: uppercase;
  letter-spacing: 0.05em; opacity: 0.8; }
.indice li.pendencia a { border-left-color: var(--painel-borda);
  background: var(--painel-fundo); color: var(--painel-tinta); }
.indice li.sem-alteracao a { border-left-style: dashed; }
/* As duas colunas são irmãs e independentes: a da peça manda na medida de leitura, e a das
   notas se ajusta a um terço dela. Nada dentro da faixa de notas participa do fluxo da peça. */
.folha-anotada {
  flex: 0 1 auto;
  display: flex;
  align-items: flex-start;
  gap: 1.25rem;
  min-width: 0;
}
.revisao .folha { flex: 0 0 21cm; margin: 0; }
/* Coluna em flex, e não em fluxo comum: é nela que as notas são medidas, uma abaixo da outra e
   na largura definitiva, antes de saírem do fluxo. Item de flex também não cola margem com o
   irmão, e a colagem de margens foi o defeito de 06/08/2026 pela manhã. */
.faixa-notas {
  flex: 0 0 calc(21cm / 3);
  min-width: 0;
  display: flex;
  flex-direction: column;
  align-items: stretch;
}
/* O deslocamento da nota é FORA DE FLUXO, e essa é a correção da tarde de 06/08/2026. Margem
   escrita numa nota em fluxo empurra todas as irmãs seguintes: medida a nota 2 depois de a
   nota 1 já ter descido, ela aparecia abaixo da própria âncora, o deslocamento saía negativo e
   o erro se acumulava até a última nota parar meia tela abaixo do trecho. Com `com-medida`, que
   o script acrescenta só depois de medir todas as âncoras, cada nota passa a absoluta dentro da
   coluna e recebe o topo calculado; mover uma deixa de mover as outras. A altura da coluna vem
   escrita junto, porque filho fora de fluxo não sustenta a altura do pai. A classe sai da coluna
   sempre que a medida é refeita e nunca entra abaixo de 900 px, onde a nota volta para a grade
   de uma coluna e precisa do fluxo. Sem script, sem a classe: as notas ficam empilhadas no topo
   da coluna, na ordem da peça, que é a degradação aceitável. */
.faixa-notas.com-medida { position: relative; }
.faixa-notas.com-medida > .nota { position: absolute; left: 0; right: 0; margin: 0; }
.peca > * {
  border-left: 3px solid transparent;
  padding-left: 0.5rem;
  margin-left: -0.5rem;
  scroll-margin-top: var(--altura-barra);
}
.peca > [data-estado] { border-left-color: var(--filete); }
.peca > [data-estado="pendencia"] { border-left-color: var(--painel-borda); }
.peca > [data-estado="sem-alteracao"] { border-left-style: dashed; }
.nota {
  position: relative;
  flex: 0 0 auto;
  margin: 0 0 0.6rem;
  padding: 0.55rem 0.7rem;
  background: var(--nota-fundo);
  border-left: 3px solid var(--filete);
  border-radius: 0 3px 3px 0;
  font-size: 0.82rem;
  line-height: 1.4;
  scroll-margin-top: var(--altura-barra);
}
.nota.pendencia { background: var(--painel-fundo); color: var(--painel-tinta);
  border-left-color: var(--painel-borda); }
.nota.sem-alteracao { border-left-style: dashed; }
.nota p { margin: 0 0 0.4rem; }
.nota p:last-child { margin-bottom: 0; }
.nota .cabeca { font-weight: bold; }
.nota .n { display: inline-block; min-width: 1.4em; }
.nota .secao { font-size: 0.74rem; text-transform: uppercase; letter-spacing: 0.05em;
  opacity: 0.75; }
.nota .estado-do-achado { font-size: 0.72rem; text-transform: uppercase;
  letter-spacing: 0.05em; opacity: 0.8; }
.nota .alternativa { margin-top: 0.5rem; padding-top: 0.4rem;
  border-top: 1px dashed var(--painel-borda); }
.nota .alternativa .etiqueta { font-size: 0.72rem; text-transform: uppercase;
  letter-spacing: 0.05em; opacity: 0.8; }
.nota .alternativa .texto { font-style: normal; }
del { text-decoration: line-through; background: var(--saiu-fundo); color: var(--saiu-tinta); }
ins { text-decoration: none; background: var(--entrou-fundo); color: var(--entrou-tinta); }
body.sem-diff del { display: none; }
body.sem-diff ins { background: transparent; color: inherit; }
body.sem-notas .nota, body.sem-notas .painel-lateral, body.sem-notas .faixa-notas
  { display: none; }
@media (max-width: 1200px) {
  .area { flex-direction: column; align-items: center; }
  /* Empilhado, o painel sobe: lado a lado ele é a margem da direita, mas numa coluna só o
     fechamento é a primeira coisa que se lê, e ler a peça inteira antes do veredito seria
     inverter a ordem do trabalho. */
  .painel-lateral { order: -1; position: static; max-height: none; width: 100%; max-width: 21cm; }
  .painel-lateral > summary { display: list-item; cursor: pointer; font-weight: bold; }
  .folha-anotada { width: 100%; }
  .revisao .folha { flex: 1 1 0; min-width: 0; padding: 1.5rem; }
  .faixa-notas { flex: 0 0 33%; }
}
/* Sem largura para coluna paralela, a nota desce para debaixo do trecho. É a única faixa em
   que a nota interrompe a peça, e é a única em que a alternativa seria não caber. */
@media (max-width: 900px) {
  .folha-anotada {
    display: grid;
    grid-template-columns: minmax(0, 1fr);
    width: 100%;
    padding: 1.25rem;
    background: var(--papel);
    border: 1px solid var(--borda-papel);
  }
  .revisao .folha, .folha-anotada > .folha > .peca, .faixa-notas { display: contents; }
  .folha-anotada > .folha > .peca > * { grid-row: var(--rn); }
  .nota { grid-row: var(--rn); margin: 0.4rem 0 0.8rem; }
}
"""

# O script da revisão. Ele não toca a rede: alterna duas classes no `body`, escreve o estado
# corrente em texto, alinha cada nota à altura da sua âncora e copia para a área de
# transferência um texto que já está na página. A cópia percorre os blocos da própria peça e
# descarta o que saiu — as marcas de diff, as notas e o painel ficam de fora porque não são
# filhos da seção da peça.
#
# `alinhar()` é o que substitui a grade por bloco, e ele trabalha em três passadas separadas:
# mede todas as âncoras e todas as alturas, calcula todos os topos, e só então posiciona. A
# separação é a correção da tarde de 06/08/2026 e não é estilo: a versão anterior media e
# posicionava intercalado, descendo cada nota por `marginTop`, e margem escrita em item de flex
# EM FLUXO empurra todos os irmãos seguintes. Depois de a nota 1 descer 95 px, a nota 2 já era
# medida abaixo da própria âncora, o deslocamento saía negativo, a condição de descida não fazia
# nada e o erro se acumulava — com sete achados a 1470 px, a nota 7 parava 675 px abaixo do
# trecho e a nota de pendência do dispositivo caía meia tela adiante do que comentava.
#
# O deslocamento agora é fora de fluxo: a coluna ganha `com-medida`, cada nota vira absoluta
# dentro dela e recebe o topo já calculado. A resolução de colisão continua a mesma, e passou a
# operar sobre posições calculadas em vez de sobre o fluxo: a primeira nota não se move e a
# seguinte desce o mínimo para não sobrepor a anterior. A folga entre notas vizinhas é lida da
# margem que o CSS declara, para não haver dois números a manter. A coluna das notas é irmã da
# coluna da peça — nenhum parágrafo se desloca por causa de nota nenhuma.
#
# O alinhamento não se pendura direto em `resize`: passa por `agendar()`, que o adia até o
# quadro seguinte. Medir no próprio evento pega a largura de antes de o navegador terminar de
# reajustar a página, e a página abria com as notas empilhadas no topo quando a janela nascia
# estreita e alargava depois. Aba oculta não recebe quadro, e por isso o adiamento cai para o
# temporizador quando `document.hidden`, e o alinhamento é refeito ao voltar à vista: sem isso
# a página redimensionada em segundo plano voltava com as notas na altura antiga.
SCRIPT_REVISAO = """
(function () {
  var corpo = document.body;
  var peca = document.querySelector(".peca");
  var faixa = document.getElementById("faixa-notas");
  var estado = document.getElementById("estado-corrente");
  var gaveta = document.getElementById("painel-lateral");
  var ESTREITO = 900;
  var MEDIDA = "com-medida";

  function dizer(extra) {
    var partes = [];
    partes.push(corpo.classList.contains("sem-diff") ? "diff desligado" : "diff ligado");
    partes.push(corpo.classList.contains("sem-notas") ? "notas ocultas" : "notas \\u00e0 vista");
    estado.textContent = (extra ? extra + " \\u2014 " : "") + partes.join(" \\u00b7 ");
  }

  function alinhar() {
    if (!faixa) { return; }
    var notas = faixa.children;
    var i;
    /* Volta ao fluxo antes de qualquer medida: é em fluxo, uma abaixo da outra e na largura
       definitiva, que a altura de cada nota se lê sem depender do que já foi posicionado. */
    faixa.classList.remove(MEDIDA);
    faixa.style.height = "";
    for (i = 0; i < notas.length; i++) { notas[i].style.top = ""; }
    if (!notas.length) { return; }
    if (corpo.classList.contains("sem-notas")) { return; }
    if (document.documentElement.clientWidth <= ESTREITO) { return; }
    /* 1. Medir TODAS as âncoras e TODAS as alturas antes de posicionar qualquer nota. Medir e
          posicionar intercalados foi exatamente o defeito corrigido aqui. */
    var folga = parseFloat(window.getComputedStyle(notas[0]).marginBottom);
    if (!(folga >= 0)) { folga = 0; }
    var base = faixa.getBoundingClientRect().top;
    var alvos = [];
    var alturas = [];
    for (i = 0; i < notas.length; i++) {
      var alvo = document.getElementById(notas[i].getAttribute("data-ancora"));
      alvos.push(alvo ? alvo.getBoundingClientRect().top - base : -1);
      alturas.push(notas[i].getBoundingClientRect().height);
    }
    /* 2. Calcular. A primeira nota fica na altura da âncora; a seguinte desce o mínimo para
          não sobrepor a anterior, e nunca sobe. */
    var topos = [];
    var piso = 0;
    for (i = 0; i < notas.length; i++) {
      var topo = alvos[i] > piso ? alvos[i] : piso;
      topos.push(topo);
      piso = topo + alturas[i] + folga;
    }
    /* 3. Posicionar, com tudo já medido. A altura da coluna vai escrita porque nota fora de
          fluxo não a sustenta, e sem ela a última nota ficaria pendurada fora da página. */
    faixa.classList.add(MEDIDA);
    for (i = 0; i < notas.length; i++) { notas[i].style.top = topos[i] + "px"; }
    faixa.style.height = piso + "px";
  }

  var pendente = 0;

  function agendar() {
    if (pendente) { return; }
    if (window.requestAnimationFrame && !document.hidden) {
      pendente = window.requestAnimationFrame(function () { pendente = 0; alinhar(); });
      return;
    }
    pendente = window.setTimeout(function () { pendente = 0; alinhar(); }, 16);
  }

  function alternador(id, classe) {
    var botao = document.getElementById(id);
    if (!botao) { return; }
    botao.addEventListener("click", function () {
      var desligado = corpo.classList.toggle(classe);
      botao.setAttribute("aria-pressed", desligado ? "false" : "true");
      dizer("");
      agendar();
    });
  }

  function textoDoBloco(no) {
    var copia = no.cloneNode(true);
    var saiu = copia.querySelectorAll("del");
    var i;
    for (i = 0; i < saiu.length; i++) { saiu[i].parentNode.removeChild(saiu[i]); }
    var tabela = copia.querySelector("table");
    if (!tabela) { return copia.textContent.trim(); }
    var linhas = [];
    var tr = tabela.getElementsByTagName("tr");
    for (i = 0; i < tr.length; i++) {
      var celulas = tr[i].getElementsByTagName("td");
      var valores = [];
      for (var j = 0; j < celulas.length; j++) {
        valores.push(celulas[j].textContent.trim());
      }
      linhas.push(valores.join(" | "));
    }
    return linhas.join("\\n");
  }

  function pecaLimpa() {
    var partes = [];
    var filhos = peca.children;
    for (var i = 0; i < filhos.length; i++) {
      var texto = textoDoBloco(filhos[i]);
      if (texto) { partes.push(texto); }
    }
    return partes.join("\\n\\n");
  }

  function copiaAntiga(texto) {
    var area = document.createElement("textarea");
    area.value = texto;
    area.setAttribute("readonly", "readonly");
    area.style.position = "fixed";
    area.style.opacity = "0";
    corpo.appendChild(area);
    area.select();
    var deu = false;
    try { deu = document.execCommand("copy"); } catch (erro) { deu = false; }
    corpo.removeChild(area);
    dizer(deu ? "pe\\u00e7a copiada" : "n\\u00e3o foi poss\\u00edvel copiar");
  }

  alternador("alternar-diff", "sem-diff");
  alternador("alternar-notas", "sem-notas");

  var copiar = document.getElementById("copiar-peca");
  if (copiar) {
    copiar.addEventListener("click", function () {
      var texto = pecaLimpa();
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(texto).then(function () {
          dizer("pe\\u00e7a copiada");
        }, function () {
          copiaAntiga(texto);
        });
        return;
      }
      copiaAntiga(texto);
    });
  }

  if (gaveta && window.matchMedia) {
    var estreito = window.matchMedia("(max-width: 900px)");
    var ajustar = function (consulta) { gaveta.open = !consulta.matches; };
    ajustar(estreito);
    if (estreito.addEventListener) { estreito.addEventListener("change", ajustar); }
  }

  alinhar();
  window.addEventListener("load", agendar);
  window.addEventListener("resize", agendar);
  document.addEventListener("visibilitychange", agendar);
  if (gaveta) { gaveta.addEventListener("toggle", agendar); }
})();
"""

ESTADOS = ("neutro", "pendencia", "sem-alteracao")
NOME_DO_ESTADO = {
    "neutro": "neutro",
    "pendencia": "pendência",
    "sem-alteracao": "sem alteração",
}


class ErroDeRevisao(Exception):
    """Achado que não se sustenta contra a minuta: âncora órfã, âncora ambígua, campo inválido.

    Não descende de `ValueError` nem de `ErroDeEntrada` pelo mesmo motivo que separa aquelas
    duas: bloqueio de minuta, erro de arquivo e achado malformado são coisas distintas, e quem
    trata uma não pode capturar a outra por acidente. Nenhum HTML é gravado quando ela sobe —
    página que sai com nota faltando continua parecendo completa, e é esse silêncio que a
    exceção existe para impedir.
    """


class Achado(NamedTuple):
    """Um achado da revisão, já lido do JSON e conferido contra a minuta.

    `n` é o número da prosa do chat, e é o que amarra a página à conversa. `ancora` é o trecho
    literal de abertura do bloco. `antes` e `depois` só existem no achado `neutro`, e são o par
    que o diff renderiza; `alternativa` é a redação substituta que fica na margem sem se
    aplicar, e é ela que carrega o texto do achado em pendência.
    """

    n: int
    ancora: str
    estado: str
    secao: str
    rotulo: str
    nota: str
    alternativa: str = ""
    antes: str = ""
    depois: str = ""


class Revisao(NamedTuple):
    """O envelope inteiro: o que a barra mostra, o que o painel fecha e os achados."""

    processo: str
    modalidade: str
    veredito: str
    fechamento: tuple[str, ...]
    achados: tuple[Achado, ...]
    modo: str = "aplicado"

    @property
    def aplicado(self) -> bool:
        return self.modo == "aplicado"

    @property
    def pendencias(self) -> int:
        return sum(1 for achado in self.achados if achado.estado == "pendencia")


SUBLINHADO_ESCAPADO = re.compile(r"&lt;u&gt;(.+?)&lt;/u&gt;")
ITALICO_ESCAPADO = re.compile(r"&lt;i&gt;(.+?)&lt;/i&gt;")


def inline(texto: str) -> str:
    """Converte um trecho de linha em HTML: `**negrito**` vira `<strong>`, o resto é escapado.

    O escape não é detalhe de robustez: nome de parte com `&` ou `<` quebraria o documento, e
    o `<mark>` que sobrou do modelo sumiria da tela justamente na conferência que existe para
    encontrá-lo.
    """
    html_ = "".join(f"<strong>{esc(valor)}</strong>" if negrito else esc(valor)
                    for valor, negrito in segmentos(texto))
    # `<u>…</u>` é o sublinhado do fecho dos modelos ("autorizados e delegados"); o DOCX o
    # converte em run sublinhado, e a tela o mostra igual em vez de exibir a tag escapada.
    return ITALICO_ESCAPADO.sub(r"<i>\1</i>", SUBLINHADO_ESCAPADO.sub(r"<u>\1</u>", html_))


def _tabela_html(grade: tuple[tuple[str, ...], ...]) -> str:
    """Monta a tabela a partir da mesma grade que o DOCX recebe.

    Toda célula sai como `<td>`: no Word não há distinção de cabeçalho, e o negrito da
    primeira linha, quando existe, já vem escrito com `**` no próprio Markdown.
    """
    linhas = "".join(
        "<tr>" + "".join(f"<td>{inline(celula)}</td>" for celula in linha) + "</tr>"
        for linha in grade)
    return f'<div class="quadro"><table>{linhas}</table></div>'


def _bloco_html(bloco, atributos: str = "", conteudo: str | None = None) -> str:
    """Renderiza um bloco. Sem atributos e sem conteúdo próprio, é o HTML da folha simples.

    `atributos` e `conteudo` existem para o envelope de revisão pendurar `id`, linha da grade e
    diff sem duplicar a montagem. Com os dois vazios a saída é caractere a caractere a mesma da
    pré-visualização, e é isso que o teste de paridade do modo revisão confere.
    """
    if bloco.tipo == "tabela":
        if atributos:
            return _tabela_html(bloco.grade).replace(
                '<div class="quadro">', f'<div class="quadro"{atributos}>', 1)
        return _tabela_html(bloco.grade)
    interno = inline(bloco.texto) if conteudo is None else conteudo
    if bloco.tipo == "titulo":
        nivel = 2 if bloco.nivel == 2 else 3
        return f"<h{nivel}{atributos}>{interno}</h{nivel}>"
    if bloco.tipo == "citacao":
        return f"<blockquote{atributos}>{interno}</blockquote>"
    return f"<p{atributos}>{interno}</p>"


def corpo_da_peca(markdown: str) -> str:
    """Renderiza os blocos da minuta, na ordem, e nada além deles."""
    return "".join(_bloco_html(bloco) for bloco in blocos(markdown))


def painel(bloqueios: list[str], avisos: list[str]) -> str:
    """Monta o painel de conferência. Sem bloqueio nem aviso, devolve vazio e nada é renderizado."""
    if not bloqueios and not avisos:
        return ""
    itens = "".join(
        f'<li><span class="rotulo rotulo-{classe}">{rotulo}</span>{esc(texto)}</li>'
        for classe, rotulo, texto in
        [("bloqueio", "BLOQUEIO", t) for t in bloqueios]
        + [("aviso", "AVISO", t) for t in avisos])
    return ('<aside class="painel">'
            "<h1>Conferência da minuta</h1>"
            "<p>Bloqueio impede a geração do DOCX; esta pré-visualização sai assim mesmo, "
            "para o resíduo ficar visível antes do Word.</p>"
            f"<ul>{itens}</ul></aside>")


def html_da_minuta(markdown: str) -> str:
    """Devolve o documento HTML inteiro, autocontido, com o painel quando houver o que relatar."""
    bloqueios, avisos = validar(markdown)
    return ("<!DOCTYPE html>\n"
            '<html lang="pt-BR">\n<head>\n'
            '<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f"<title>{esc(TITULO)}</title>\n"
            f"<style>{CSS}</style>\n"
            "</head>\n<body>\n"
            + painel(bloqueios, avisos)
            + f'<div class="folha"><section class="peca">{corpo_da_peca(markdown)}</section></div>\n'
            "</body>\n</html>\n")


# ────────────────────────────── o envelope de revisão ──────────────────────────────


def _texto_normal(texto: str) -> str:
    """Colapsa espaço em branco. `blocos()` já junta as linhas do bloco com um espaço."""
    return " ".join(str(texto).split())


def _texto_de_ancora(bloco) -> str:
    """O texto contra o qual a âncora de um achado é comparada."""
    if bloco.tipo == "tabela":
        return _texto_normal(" ".join(celula for linha in bloco.grade for celula in linha))
    return _texto_normal(bloco.texto)


def _campo(dados: dict, chave: str, achado: object = None, exigido: bool = True) -> str:
    onde = f"achado {achado}" if achado is not None else "revisão"
    valor = dados.get(chave, "")
    if valor is None:
        valor = ""
    if not isinstance(valor, str):
        raise ErroDeRevisao(f"{onde}: o campo '{chave}' precisa ser texto, e veio {type(valor).__name__}")
    valor = valor.strip()
    if exigido and not valor:
        raise ErroDeRevisao(f"{onde}: o campo '{chave}' está vazio ou ausente")
    return valor


def _achado_de_dados(dados: object) -> Achado:
    if not isinstance(dados, dict):
        raise ErroDeRevisao("cada achado precisa ser um objeto JSON com os campos do achado")
    numero = dados.get("n")
    if isinstance(numero, bool) or not isinstance(numero, int):
        raise ErroDeRevisao(f"achado sem número inteiro em 'n': {numero!r}")
    estado = _campo(dados, "estado", numero)
    if estado not in ESTADOS:
        raise ErroDeRevisao(
            f"achado {numero}: estado '{estado}' não existe — os três são "
            + ", ".join(ESTADOS))
    achado = Achado(
        n=numero,
        ancora=_campo(dados, "ancora", numero),
        estado=estado,
        secao=_campo(dados, "secao", numero),
        rotulo=_campo(dados, "rotulo", numero),
        nota=_campo(dados, "nota", numero),
        alternativa=_campo(dados, "alternativa", numero, exigido=False),
        antes=_campo(dados, "antes", numero, exigido=False),
        depois=_campo(dados, "depois", numero, exigido=False),
    )
    if achado.depois and achado.estado != "neutro":
        # A trava, e ela é estrutural de propósito. Pendência que trouxesse texto substituto
        # em 'depois' seria pendência aplicada sozinha — exatamente o que a revisão não pode
        # fazer. A redação substituta de quem depende de juízo, de documento ou de fonte vai
        # em 'alternativa', que só aparece na margem.
        raise ErroDeRevisao(
            f"achado {numero}: só o achado neutro se aplica. Estado '{achado.estado}' não "
            "aceita 'depois'; a redação substituta vai em 'alternativa'")
    if achado.depois and not achado.antes:
        raise ErroDeRevisao(f"achado {numero}: 'depois' sem 'antes' — o diff precisa do par")
    if achado.antes and not achado.depois:
        raise ErroDeRevisao(f"achado {numero}: 'antes' sem 'depois' — o diff precisa do par")
    return achado


def revisao_de_dados(dados: object) -> Revisao:
    """Converte o JSON já decodificado em `Revisao`, recusando alto o que não se sustenta."""
    if isinstance(dados, list):
        dados = {"achados": dados}
    if not isinstance(dados, dict):
        raise ErroDeRevisao(
            "o JSON da revisão precisa ser um objeto com 'achados', ou a lista de achados")
    bruto = dados.get("achados")
    if not isinstance(bruto, list) or not bruto:
        raise ErroDeRevisao("a revisão precisa trazer 'achados' como lista não vazia")
    achados = tuple(_achado_de_dados(item) for item in bruto)
    vistos: set[int] = set()
    for achado in achados:
        if achado.n in vistos:
            raise ErroDeRevisao(
                f"achado {achado.n}: número repetido — o número é o mesmo da prosa do chat")
        vistos.add(achado.n)
    modo = _campo(dados, "modo", exigido=False) or "aplicado"
    if modo not in ("aplicado", "achados"):
        raise ErroDeRevisao(f"modo '{modo}' não existe — use 'aplicado' ou 'achados'")
    fechamento = dados.get("fechamento") or []
    if not isinstance(fechamento, list) or any(not isinstance(l, str) for l in fechamento):
        raise ErroDeRevisao("'fechamento' precisa ser uma lista de linhas de texto")
    return Revisao(
        processo=_campo(dados, "processo"),
        modalidade=_campo(dados, "modalidade"),
        veredito=_campo(dados, "veredito"),
        fechamento=tuple(l.strip() for l in fechamento if l.strip()),
        achados=achados,
        modo=modo,
    )


def ler_revisao(caminho: Path) -> Revisao:
    """Lê o JSON dos achados. Arquivo ilegível é `ErroDeEntrada`; conteúdo torto, `ErroDeRevisao`."""
    alvo = Path(caminho)
    try:
        bruto = alvo.read_bytes()
    except OSError as erro:
        raise ErroDeEntrada(
            f"não foi possível ler a revisão {alvo}: {erro.strerror or erro}") from erro
    try:
        dados = json.loads(bruto.decode("utf-8"))
    except ValueError as erro:
        raise ErroDeEntrada(f"a revisão {alvo} não é JSON válido em UTF-8: {erro}") from erro
    return revisao_de_dados(dados)


def casar_achados(lista, achados) -> dict[int, list[Achado]]:
    """Casa cada achado com o bloco que ele abre e devolve {índice do bloco: achados}.

    Âncora é trecho literal de abertura do bloco, e nunca índice de parágrafo: índice muda
    quando um parágrafo entra ou sai, e a nota migraria em silêncio para o vizinho. Âncora que
    não casa, e âncora que casa com mais de um bloco, sobem como erro. Nota que desaparece é
    pior que nota errada, porque a página continua parecendo completa.

    Pelo mesmo motivo sobe como erro o segundo achado aplicável ancorado no bloco que já tem um:
    a folha aplica um `depois` por bloco, e o segundo não teria onde aparecer. Silêncio ali é o
    pior dos três desfechos — a nota sai na margem dizendo que a correção foi aplicada, e o
    texto da peça continua sem ela.
    """
    textos = [_texto_de_ancora(bloco) for bloco in lista]
    mapa: dict[int, list[Achado]] = {}
    for achado in achados:
        alvo = _texto_normal(achado.ancora)
        casos = [i for i, texto in enumerate(textos) if texto.startswith(alvo)]
        if not casos:
            raise ErroDeRevisao(
                f"achado {achado.n}: a âncora não casa com bloco algum da minuta — "
                f"{achado.ancora[:60]!r}")
        if len(casos) > 1:
            raise ErroDeRevisao(
                f"achado {achado.n}: a âncora casa com {len(casos)} blocos e é ambígua — "
                f"estenda-a até o trecho ficar único: {achado.ancora[:60]!r}")
        indice = casos[0]
        if achado.antes:
            if lista[indice].tipo == "tabela":
                raise ErroDeRevisao(
                    f"achado {achado.n}: tabela não se aplica pelo par 'antes'/'depois'")
            if _texto_normal(achado.antes) != textos[indice]:
                raise ErroDeRevisao(
                    f"achado {achado.n}: o texto de 'antes' não é o do bloco ancorado — "
                    "aplicar assim trocaria o parágrafo por outro")
            anterior = next((a for a in mapa.get(indice, []) if a.depois), None)
            if anterior is not None:
                raise ErroDeRevisao(
                    f"achados {anterior.n} e {achado.n}: dois textos substitutos para o mesmo "
                    "bloco. A folha aplica um por bloco, e o segundo sumiria em silêncio, com a "
                    "margem dizendo que foi aplicado — junte os dois num achado só, com um "
                    "'depois' que traga as duas correções")
        mapa.setdefault(indice, []).append(achado)
    return mapa


def _fatias(texto: str) -> list[tuple[str, bool]]:
    """Quebra o texto em palavras e espaços, cada um com o negrito que o cobre.

    O negrito viaja junto para o diff não partir `**…**` ao meio: `segmentos()` continua sendo
    a única leitura do negrito, e aqui ela só é fatiada mais fino.
    """
    saida: list[tuple[str, bool]] = []
    for valor, negrito in segmentos(texto):
        for parte in re.split(r"(\s+)", valor):
            if parte:
                saida.append((parte, negrito))
    return saida


def _render_fatias(fatias: list[tuple[str, bool]]) -> str:
    """Devolve o HTML das fatias, juntando as vizinhas de mesmo negrito num `<strong>` só."""
    partes: list[str] = []
    atual: list[str] = []
    negrito_atual = False
    for valor, negrito in fatias:
        if atual and negrito != negrito_atual:
            partes.append(f"<strong>{esc(''.join(atual))}</strong>" if negrito_atual
                          else esc("".join(atual)))
            atual = []
        negrito_atual = negrito
        atual.append(valor)
    if atual:
        partes.append(f"<strong>{esc(''.join(atual))}</strong>" if negrito_atual
                      else esc("".join(atual)))
    return "".join(partes)


def diff_html(antes: str, depois: str) -> str:
    """Renderiza o bloco aplicado com o que saiu em `<del>` e o que entrou em `<ins>`.

    O que fica de fora do `<del>` é exatamente `depois`: é essa identidade que faz o botão
    Copiar entregar a peça aplicada limpa apagando só os `<del>`, e faz o texto visível com o
    diff desligado ser o mesmo texto que ele copia.
    """
    a, b = _fatias(antes), _fatias(depois)
    comparador = difflib.SequenceMatcher(
        a=[valor for valor, _ in a], b=[valor for valor, _ in b], autojunk=False)
    saida: list[str] = []
    for op, i1, i2, j1, j2 in comparador.get_opcodes():
        if op in ("delete", "replace"):
            saida.append(f"<del>{_render_fatias(a[i1:i2])}</del>")
        if op in ("insert", "replace"):
            saida.append(f"<ins>{_render_fatias(b[j1:j2])}</ins>")
        if op == "equal":
            saida.append(_render_fatias(b[j1:j2]))
    return "".join(saida)


def _nota_html(achado: Achado, linha: int) -> str:
    """A nota da margem. Ela mora na coluna de notas, que é irmã da coluna da peça.

    `data-ancora` é o que o `alinhar()` do script lê para medir o topo do bloco e descer a nota
    até ele. `--rn` é a linha da grade de uma coluna só, e vale abaixo de 900 px, onde a nota
    passa a ficar debaixo do trecho.
    """
    corpo = [f'<p class="cabeca"><span class="n">{achado.n}</span> '
             f"{esc(achado.rotulo)}</p>",
             f'<p class="secao">{esc(achado.secao)} · '
             f'<span class="estado-do-achado">{NOME_DO_ESTADO[achado.estado]}</span></p>',
             f"<p>{inline(achado.nota)}</p>"]
    if achado.alternativa:
        corpo.append('<div class="alternativa">'
                     '<p class="etiqueta">Redação substituta</p>'
                     f'<p class="texto">{inline(achado.alternativa)}</p></div>')
    return (f'<aside class="nota {achado.estado}" id="achado-{achado.n}" '
            f'data-ancora="bloco-{linha}" style="--rn:{linha * 2}">'
            + "".join(corpo) + "</aside>")


def _fechamento_html(revisao: Revisao) -> str:
    """O fechamento no topo do painel: veredito, contagem de pendências e o que segura a assinatura."""
    total = revisao.pendencias
    if total == 0:
        contagem = "Nenhuma pendência segura a assinatura."
    elif total == 1:
        contagem = "1 pendência segura a assinatura."
    else:
        contagem = f"{total} pendências seguram a assinatura."
    linhas = "".join(f"<li>{inline(l)}</li>" for l in revisao.fechamento)
    lista = f"<ul>{linhas}</ul>" if linhas else ""
    classe = "fechamento tem-pendencia" if total else "fechamento"
    return (f'<div class="{classe}">'
            f'<p class="veredito">{inline(revisao.veredito)}</p>'
            f'<p class="contagem">{esc(contagem)}</p>{lista}</div>')


def _indice_html(revisao: Revisao, linha_do_achado: dict[int, int]) -> str:
    """O índice navegável: número, seção, rótulo e estado, na ordem em que os achados chegaram."""
    itens = "".join(
        f'<li class="{achado.estado}"><a href="#bloco-{linha_do_achado[achado.n]}">'
        f'<span class="n">{achado.n}.</span> {esc(achado.rotulo)}'
        f'<span class="secao">{esc(achado.secao)} · '
        f'<span class="estado-do-achado">{NOME_DO_ESTADO[achado.estado]}</span></span>'
        "</a></li>"
        for achado in revisao.achados)
    return ('<div class="indice"><h2>Achados</h2>'
            f"<ol>{itens}</ol></div>")


def _barra_html(revisao: Revisao) -> str:
    return ('<header class="barra">'
            f'<div class="barra-id">{esc(revisao.processo)} '
            f'<span class="modalidade">· {esc(revisao.modalidade)}</span></div>'
            '<div class="barra-controles">'
            '<button type="button" id="alternar-diff" aria-pressed="true">Diff</button>'
            '<button type="button" id="alternar-notas" aria-pressed="true">Notas</button>'
            '<button type="button" id="copiar-peca">Copiar</button>'
            '<span class="estado" id="estado-corrente" role="status" aria-live="polite">'
            "diff ligado · notas à vista</span>"
            "</div></header>")


def corpo_revisado(markdown: str, revisao: Revisao) -> tuple[str, str, dict[int, int]]:
    """Devolve (HTML da peça, HTML das notas, número do achado -> linha da grade).

    A peça sai da mesma montagem da pré-visualização, bloco a bloco. O que muda é o que se
    pendura em cada bloco: a linha da grade, o `id` do salto e, quando o achado é neutro e o
    modo é o aplicado, o diff no lugar do texto original. Pendência e sem-alteração nunca
    mudam o texto do bloco, e no modo achados nada muda.
    """
    lista = blocos(markdown)
    mapa = casar_achados(lista, revisao.achados)
    linha_do_achado = {achado.n: indice + 1
                       for indice, achados in mapa.items() for achado in achados}
    peca: list[str] = []
    notas: list[str] = []
    for indice, bloco in enumerate(lista):
        linha = indice + 1
        aqui = mapa.get(indice, [])
        atributos = f' id="bloco-{linha}" style="--rn:{linha * 2 - 1}"'
        if aqui:
            atributos += f' data-estado="{aqui[0].estado}"'
            atributos += f' aria-describedby="{" ".join(f"achado-{a.n}" for a in aqui)}"'
        conteudo = None
        # `casar_achados` já garantiu que há no máximo um aplicável por bloco: o segundo é erro
        # alto na leitura, e não uma nota que a folha ignora em silêncio.
        aplicaveis = [a for a in aqui if a.depois and a.estado == "neutro"]
        if revisao.aplicado and aplicaveis:
            conteudo = diff_html(aplicaveis[0].antes, aplicaveis[0].depois)
        peca.append(_bloco_html(bloco, atributos, conteudo))
        notas.extend(_nota_html(achado, linha) for achado in aqui)
    return "".join(peca), "".join(notas), linha_do_achado


def html_da_revisao(markdown: str, revisao: Revisao) -> str:
    """O documento inteiro do modo revisão: barra fixa, painel lateral, folha e margem."""
    bloqueios, avisos = validar(markdown)
    peca, notas, linha_do_achado = corpo_revisado(markdown, revisao)
    lateral = ('<details class="painel-lateral" id="painel-lateral" open>'
               f"<summary>Fechamento e achados ({revisao.pendencias} em pendência)</summary>"
               + _fechamento_html(revisao)
               + _indice_html(revisao, linha_do_achado)
               + "</details>")
    return ("<!DOCTYPE html>\n"
            '<html lang="pt-BR">\n<head>\n'
            '<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f"<title>{esc(TITULO_REVISAO)}</title>\n"
            f"<style>{CSS}{CSS_REVISAO}</style>\n"
            '</head>\n<body class="revisao">\n'
            + _barra_html(revisao)
            + painel(bloqueios, avisos)
            # A minuta vem primeiro, e o painel de fechamento vai por último: a ordem do HTML é a
            # ordem da tela e a do teclado, e é a peça que se lê. `order` só entra abaixo de
            # 1200 px, onde a coluna única sobe o painel de volta para o topo.
            + '<div class="area">'
            + '<div class="folha-anotada">'
            + f'<div class="folha"><section class="peca">{peca}</section></div>'
            + f'<div class="faixa-notas" id="faixa-notas">{notas}</div>'
            + "</div>"
            + lateral
            + "</div>\n"
            f"<script>{SCRIPT_REVISAO}</script>\n"
            "</body>\n</html>\n")


def escrever_html(markdown: str, saida: Path, revisao: Revisao | None = None) -> tuple[list[str], list[str]]:
    """Grava o HTML e devolve (bloqueios, avisos). Nunca recusa a minuta.

    A assimetria com `escrever_docx` é o ponto: lá o bloqueio impede o arquivo, aqui ele vira
    painel. Quem chama recebe as duas listas para dizer no chat o que o painel já mostra.

    A única recusa é a do modo revisão, e ela não é da minuta: âncora órfã, âncora ambígua ou
    achado malformado sobem como `ErroDeRevisao` antes de qualquer escrita, para não sobrar
    página parecendo completa com nota faltando.
    """
    saida = Path(saida)
    bloqueios, avisos = validar(markdown)
    documento = html_da_minuta(markdown) if revisao is None else html_da_revisao(markdown, revisao)
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(documento, encoding="utf-8")
    return bloqueios, avisos


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Gera o HTML de pré-visualização da minuta a partir do Markdown preenchido.")
    parser.add_argument("entrada", help="arquivo Markdown da minuta, ou - para a entrada padrão")
    parser.add_argument("saida", type=Path, help="arquivo HTML a gerar")
    parser.add_argument("--revisao", type=Path,
                        help="JSON dos achados da revisão; presente, gera o painel de revisão")
    args = parser.parse_args()
    try:
        markdown = _ler(args.entrada)
        revisao = ler_revisao(args.revisao) if args.revisao else None
    except ErroDeEntrada as erro:
        print(f"ERRO DE ENTRADA: {erro}", file=sys.stderr)
        return 1
    except ErroDeRevisao as erro:
        print(f"ERRO DE REVISÃO: {erro}", file=sys.stderr)
        return 1
    try:
        bloqueios, avisos = escrever_html(markdown, args.saida, revisao)
    except ErroDeRevisao as erro:
        print(f"ERRO DE REVISÃO: {erro}", file=sys.stderr)
        return 1
    if bloqueios or avisos:
        # Uma linha de resumo, e não o formato `BLOQUEIO:` do gerador de DOCX: ali a linha é a
        # recusa do arquivo, aqui o arquivo saiu e o detalhe está no painel. Confundir os dois
        # formatos faria a orquestração ler uma pré-visualização gerada como geração falhada.
        print(f"painel: {len(bloqueios)} bloqueio(s) e {len(avisos)} aviso(s) — "
              "o HTML foi gerado assim mesmo.", file=sys.stderr)
    if revisao is not None:
        # O fechamento sai também aqui para a orquestração repeti-lo no chat: o painel é onde
        # se lê, e o chat é onde ele já está olhando quando o arquivo chega.
        print(f"revisão: {revisao.veredito}", file=sys.stderr)
        print(f"revisão: {revisao.pendencias} pendência(s) de {len(revisao.achados)} achado(s).",
              file=sys.stderr)
        for linha in revisao.fechamento:
            print(f"revisão: {linha}", file=sys.stderr)
    print(args.saida.resolve())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
