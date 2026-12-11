# Leitura cética

Segunda leitura das cadeias, feita para derrubá-las. Faça-a depois de a base validar, de preferência em contexto limpo: quem lê recebe a base e os textos dos autos, sem a conversa em que as cadeias foram montadas. Ela registra o que achou nos campos da base, como estrutura. Qual das leituras prevalece é ponto a valorar pelo magistrado.

Percorra o caminho de cada desfecho condenatório ou de procedência, do desfecho para as fontes, e depois o das versões contrárias.

## Sobre cada fonte

- O declarante viu ou ouviu o que conta, ou soube por outro? Se soube por outro, preencha `ouviuDe`.
- A peça é prova ou reprodução de outra (relatório, denúncia, resumo)? Se reproduz, preencha `derivaDe` e confira se o resumo diz o mesmo que o original.
- Os autos registram relação do declarante com a parte, interesse no resultado ou acordo? Registre em `vinculo`, ou em `natureza: "colaboracao"`.
- A mesma pessoa falou duas vezes de modos incompatíveis? Abra a `contradicao`.
- Duas entidades podem ser a mesma pessoa? Junte se houver chave forte; sem chave, anote para a resposta final.

## Sobre cada enunciado

- O `diz` afirma mais do que o `trecho`? Reescreva o `diz` até caber no trecho.
- O trecho foi cortado de modo a mudar o sentido (a negação na frase seguinte, a ressalva no fim)? Amplie o trecho.
- A fonte diz que não sabe, não lembra ou não viu? Isso também é enunciado.

## Sobre cada passo

- A regra de experiência vale em geral, ou só foi escrita para chegar à conclusão? Reescreva-a de modo que se possa discordar dela; se não se sustentar, tire o passo.
- Há nos autos um fato que tira a regra deste caso (a conta era usada por terceiro, a testemunha viu a foto antes)? Crie o fato, com a prova dele, e ponha-o em `excecoes`.
- Há explicação inocente para as mesmas premissas que os autos não afastam? Escreva-a em `objecao`.
- O passo salta etapas? Desdobre em fatos intermediários, cada um com a sua regra.
- O passo mistura enunciado e fato nas premissas? Separe o fato que o enunciado afirma.

## Sobre cada versão

- A versão explica todos os fatos provados, ou deixa algum de fora? O que ela não explica vai para `objecao` da hipótese.
- Falta um fato sem o qual a história não fecha (como o réu soube, de onde veio o dinheiro)? Acrescente o fato a `exige`, mesmo sem prova, e ele aparecerá em "falta".
- Existe versão alternativa que as peças da defesa ou as próprias provas sugerem e que ainda não é hipótese? Crie-a, com os fatos que exige.
- Que prova a versão faria esperar e não está nos autos? Vai para a resposta final como prova ausente.

## Sobre o conjunto

- Os fatos de que o desfecho de fato depende são poucos. Identifique-os pelo elo fraco e por `fontesUnicas` e releia o lastro deles nos autos, página por página.
- Rode `base.py calcular --sem <id>` para a prova mais contestada e veja o que cai.
- Algum fato foi redigido já com a conclusão embutida ("o réu, ciente da fraude, sacou")? Divida em dois.

## Fechar

Grave `leituraCetica: true`, valide e recalcule. Objeção que os autos respondem sai da base, com a resposta transformada em fato e passo. Objeção sem resposta fica, e o cálculo a leva às pendências.
