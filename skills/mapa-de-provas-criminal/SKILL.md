---
name: mapa-de-provas-criminal
description: >-
  Use em autos criminais quando o magistrado pedir o mapa de provas ou quando a prova de materialidade, autoria ou dolo estiver em confronto; autos simples seguem sem mapa. Camada sobre mapa-de-provas: fato, inferência e desdobramentos, com as travas da lei penal. O ponto controvertido vai ao magistrado em pergunta, com explicação detalhada e recomendação. Insumo de minutar-criminal e da audiência de instrução.
---

# Mapa de provas criminal

Camada sobre `../mapa-de-provas/SKILL.md`: siga os seis passos de lá, com os scripts de `../mapa-de-provas/scripts/`, e aplique aqui o que é próprio do processo penal. Grave a base com `area: "criminal"`.

O mapa criminal estrutura três coisas. O **fato** é o que uma prova afirma, com lastro. A **inferência** é a passagem de fatos provados a outro fato por regra de experiência, que o art. 239 do CPP chama de indício. Os **desdobramentos** são os desfechos que cada conjunto de fatos comporta. A **zona cinzenta** é todo ponto em que há prova de pé nos dois sentidos, ou em que o fato depende de dar crédito a alguém, e quem a valora é o magistrado.

## Montar os desfechos

Tire os elementos da denúncia e da resposta à acusação: `materialidade`, `autoria`, `dolo` e `qualificadora`, um por réu e por fato imputado. A versão da defesa entra como hipótese própria com os fatos que exige. O álibi, a autoria de terceiro e a excludente são hipóteses, e o que as nega é passo com `sentido: "contraria"`.

Os desfechos seguem o art. 386 do CPP. Condenação tem `condenatorio: true` e exige as hipóteses da acusação. Absolvição por insuficiência (incisos II, V e VII) usa `bastaFaltar`. Absolvição por inexistência do fato ou por negativa de autoria provada (incisos I e IV) exige a hipótese da defesa. Recebimento de denúncia e medida cautelar são desfechos com `padrao: "indicios"`.

Em cada fonte, registre a `fase` e se a prova é repetível, com a `ressalva` de cautelar ou antecipada quando houver. Na materialidade de infração que deixa vestígios, marque `vestigios: true` no elemento. No réu que admite o fato, marque `confissao: true` no enunciado; a retratação entra em `contradicoes`. No reconhecimento de pessoa, registre `forma226` como os autos mostram.

## Travas

O cálculo aplica sozinho as regras de `./referencias/travas-penais.md` e as lista em cada desfecho condenatório. A trava informa que um fato exigido fica sem prova quando retirado o que a lei manda não bastar. Ela entra na entrega como dado, com o dispositivo, e a consequência fica para a decisão.

## Leitura cética

Aplique `../mapa-de-provas/referencias/leitura-cetica.md` ao caminho da condenação e, com o mesmo rigor, ao da versão da defesa.

## Zona cinzenta

Os pontos de `aValorar` vão ao magistrado pelo passo 6 da skill comum, um por mensagem. Na explicação de cada ponto criminal, diga também a fase em que cada prova foi colhida, se foi repetida em juízo e que trava incide sobre o fato. Crédito de testemunha, sinceridade de retratação, peso de álibi e suficiência do conjunto para condenar são matéria dessa pergunta; a opinião do assistente aparece só na recomendação, identificada como proposta.

## Entregar

No chat: os fatos com lastro que ninguém contesta; as inferências que partem deles, cada uma com a sua regra; as travas; a prova ausente; os desdobramentos possíveis, cada um com o que exige; e a lista dos pontos a valorar, que seguem em pergunta. Fechada a rodada, entregue o quadro recalculado com as valorações do magistrado. Antes de entregar, execute `../../referencias/fase-final-de-prosa.md`.

Processo sob sigilo fica no ambiente em que o magistrado o abriu: a leitura, a base e a vista permanecem na máquina e no modelo já autorizados para o caso, sem serviço externo e sem busca na web com dado dos autos.
