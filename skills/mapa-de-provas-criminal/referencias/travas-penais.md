# Travas penais

Regras que a lei põe sobre a prova penal e que o cálculo aplica sozinho. Só entram as conferidas no texto compilado do Planalto, em 11/12/2026. A trava marca o desfecho condenatório e entra nas pendências; ela aponta o problema ao magistrado e não invalida prova nenhuma.

## Travas

| Regra | Texto conferido | O que o cálculo faz |
|---|---|---|
| CPP, art. 155 | o juiz não pode "fundamentar sua decisão exclusivamente nos elementos informativos colhidos na investigação, ressalvadas as provas cautelares, não repetíveis e antecipadas" | retira as fontes de `fase: "inquerito"` que são repetíveis e não têm `ressalva`; marca o fato exigido que fica sem prova |
| CPP, art. 197 | para apreciar a confissão, "o juiz deverá confrontá-la com as demais provas do processo, verificando se entre ela e estas existe compatibilidade ou concordância" | retira os enunciados com `confissao: true`; marca o fato exigido que fica sem prova, porque não há outra prova com que confrontar a confissão |
| CPP, art. 158 | deixando vestígios a infração, é "indispensável o exame de corpo de delito, direto ou indireto, não podendo supri-lo a confissão do acusado" | marca o fato de materialidade de elemento com `vestigios: true` que cai sem a confissão |
| Lei 12.850/2013, art. 4º, § 16 | "Nenhuma das seguintes medidas será decretada ou proferida com fundamento apenas nas declarações do colaborador": medidas cautelares, recebimento de denúncia ou queixa e sentença condenatória | retira as fontes de `natureza: "colaboracao"`; marca o fato exigido que fica sem prova. Na condenação é trava; no desfecho de `padrao: "indicios"` entra nas pendências |

Registre `fase`, `repetivel`, `ressalva`, `confissao`, `natureza` e `vestigios` exatamente como os autos mostram. As travas dependem desses campos.

## Aviso

| Regra | Texto conferido | O que o cálculo faz |
|---|---|---|
| CPP, art. 226 | a forma do reconhecimento de pessoa, em quatro incisos | avisa quando fato exigido cai sem o reconhecimento que tem `forma226: false` |

É aviso porque o artigo dá a forma e não diz a consequência de descumpri-la. A consequência vem de jurisprudência que esta referência não conferiu. `#a-verificar`.

## Regras que orientam a montagem

| Regra | Texto conferido | Uso |
|---|---|---|
| CPP, art. 156 | "A prova da alegação incumbirá a quem a fizer" | a exceção e a versão alternativa precisam dos próprios fatos na base |
| CPP, art. 167 | desaparecidos os vestígios, "a prova testemunhal poderá suprir-lhe a falta" | o art. 158 não trava quando a materialidade tem prova testemunhal além da confissão; registre o desaparecimento como fato |
| CPP, art. 200 | "A confissão será divisível e retratável" | a retratação entra em `contradicoes` |
| CPP, art. 239 | indício é "a circunstância conhecida e provada, que, tendo relação com o fato, autorize, por indução, concluir-se a existência de outra ou outras circunstâncias" | a inferência de fato a fato; a premissa precisa estar provada |
| CPP, art. 386 | os sete incisos da absolvição | incisos II, V e VII: desfecho com `bastaFaltar`; incisos I e IV: desfecho que `exige` a versão da defesa |

## Fora desta referência

Jurisprudência sobre o art. 226 do CPP, sobre a palavra do colaborador e sobre os nomes dos padrões de prova não foi conferida e não entra no cálculo. Quando a peça depender de uma delas, a pesquisa é de `pesquisar-tema`, com `../../../referencias/fontes-do-vault.md`.
