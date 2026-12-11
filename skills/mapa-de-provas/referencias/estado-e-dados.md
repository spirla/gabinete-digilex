# Estado e dados do fato

O cálculo não dá grau a prova nenhuma. Para cada fato ele devolve um estado e os dados objetivos que a extração registrou, escritos por extenso. O que esses dados valem é juízo do magistrado.

## Estado do fato

- `sem_prova`: nenhum caminho de enunciado até o fato está de pé.
- `nao_contestado`: há caminho de pé e nada na base o contraria. O nome descreve a base; se o fato está provado para a decisão, quem diz é o magistrado.
- `controvertido`: há caminho de pé, e também há prova contrária de pé, contradição aberta em enunciado de que ele depende, exceção provada contra uma inferência de que ele depende ou premissa controvertida.
- `provado`: só aparece quando o magistrado valorou o ponto controvertido e o deu por provado. Fato que ele deu por não provado volta a `sem_prova`, com `valoradoPeloMagistrado`.

## Dados objetivos

| Dado | O que diz |
|---|---|
| `origens` | de quem a prova vem, na ponta: a pessoa de quem o declarante ouviu, a fonte original do que foi só reproduzido, o declarante, ou o próprio documento. Três peças que repetem a mesma testemunha são uma origem |
| `fonteUnica` | presente quando o fato fica sem prova se uma origem sair; traz o nome dela |
| `fases` e `soInquerito` | em que fase a prova foi colhida, e se o fato só se sustenta com elemento de investigação repetível e sem ressalva (dado do processo penal) |
| `passos` | quantas inferências separam o enunciado do fato |
| `objecao` | há objeção da leitura cética sem resposta no caminho |
| `motivos` | os mesmos dados em frases, para a resposta ao magistrado |

A vista mostra o estado no nó e os dados no detalhe, na forma "2 origens independentes · 1 inferência até o fato".

## Hipótese e desfecho

A hipótese está `sustentada` quando todos os fatos que exige têm prova de pé; o cálculo lista o que ela `tem`, o que `falta` e as `alternativas`, que são as versões do outro lado, sobre o mesmo elemento, que também têm prova.

O desfecho lista `exige`, `tem`, `falta` e `controvertidos`. O desfecho de `bastaFaltar` mostra se a hipótese contrária está ou não sustentada.

## Elo fraco

O elo fraco de um desfecho é cada fato de que ele depende e que tem um destes motivos, sempre dito junto: sem prova; controvertido; depende de uma origem só, com o nome; só se sustenta com elemento da investigação. Fato de que o desfecho depende é o exigido e aquele sem o qual um exigido fica sem prova.

`fontesUnicas` lista cada origem cuja retirada deixa sem prova um fato exigido, com o que cai junto.

## A valorar

`aValorar` traz, por desfecho, os fatos controvertidos do caminho dele e das versões concorrentes. São os pontos que vão ao magistrado em pergunta, um por vez, como está no passo 6 da skill. A resposta entra no fato em `valoracao` e muda o cálculo. O fato dado por provado deixa de ser controvertido, e o dado por não provado sai, com o que dependia dele.

## Padrão e pendências

O `padrao` do desfecho escolhe o que o cálculo lista como pendência. A saída é a lista; atender ou não ao padrão é juízo do magistrado.

| Padrão | Pendências listadas |
|---|---|
| `indicios` | fato exigido sem prova; fato que só se sustenta nas declarações de colaborador |
| `preponderancia` | fato exigido sem prova ou controvertido; versão concorrente com prova |
| `alem_da_duvida` | as anteriores; trava legal; objeção sem resposta em inferência do caminho; objeção à versão |

Os três nomes são rótulos internos da base. A lei brasileira não os usa, e a resposta ao magistrado descreve a pendência sem citar o rótulo como se fosse texto legal.

## E se

`--sem <id>` recalcula tudo sem uma fonte, um enunciado, um fato ou um passo. Serve para medir quanto do desfecho depende de uma prova cuja validade está em discussão. A base não muda.
