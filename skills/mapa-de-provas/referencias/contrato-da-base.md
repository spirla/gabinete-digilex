# Contrato da base de prova

A base é um arquivo JSON por processo. Os nomes de campo são os mesmos da base do Digilex, e os dois lados leem o mesmo arquivo. `../scripts/base.py validar` aplica este contrato: o item sem campo obrigatório, ou que aponta para o que não existe, sai da base, e o que dependia dele sai junto. O exemplo completo, sobre processo fictício, está em `../exemplo/base.json`.

## Topo

| Campo | Conteúdo |
|---|---|
| `versao` | `1` |
| `processo` | número CNJ |
| `area` | `criminal` ou `civel` |
| `leituraCetica` | `true` depois da leitura de `./leitura-cetica.md` |
| `montadaSobre` | opcional; identificação do conjunto de autos sobre o qual a base foi montada |
| `rural` | opcional, da camada rural: `{ "periodo": { "de", "ate" }, "segurado", "grupoFamiliar" }` |

Seguem as listas `documentos`, `fontes`, `enunciados`, `entidades`, `fatos`, `passos`, `elementos`, `hipoteses`, `desfechos` e `contradicoes`. Todo item tem `id` único na base inteira.

## Inventário: `documentos`

Um item por documento dos autos, sem exceção.

| Campo | Conteúdo |
|---|---|
| `id` | o Num. do documento |
| `arquivo`, `hash`, `paginas` | de onde o texto veio; o `hash` é o que `texto_dos_autos.py` imprime |
| `estado` | `lido`, `sem_conteudo` ou `nao_lido` |
| `motivo` | por que não tem conteúdo probatório ou por que não foi lido |
| `descartados` | quantos enunciados saíram por falta de lastro; preenchido pela conferência |
| `alegacoes` | em peça de parte: lista de `{ "lado", "texto" }` com as teses |

## Camada 1: `fontes`

Uma fonte é uma prova dentro de um documento. O termo de audiência com três depoimentos tem três fontes.

| Campo | Conteúdo |
|---|---|
| `documento` | `id` do documento |
| `descricao` | "Depoimento da testemunha Fulano em juízo" |
| `natureza` | `depoimento`, `vitima`, `interrogatorio`, `colaboracao`, `reconhecimento`, `pericia`, `documento`, `interceptacao`, `apreensao` ou `outro` |
| `fase` | `inquerito` ou `juizo` |
| `repetivel` | `true` ou `false`; perícia sobre vestígio que desaparece e apreensão são `false` |
| `ressalva` | opcional: `cautelar` ou `antecipada` |
| `declarante` | opcional: `id` da pessoa que fala |
| `ouviuDe` | opcional: `id` da pessoa de quem o declarante ouviu o que conta |
| `derivaDe` | opcional: ids das fontes ou dos documentos que esta fonte só reproduz (o relatório policial que resume um depoimento) |
| `forma226` | em reconhecimento de pessoa: `true` se os autos registram a forma do art. 226 do CPP, `false` se registram que ela faltou |
| `vinculo` | opcional, texto: a relação do declarante com a parte ou com o fato, como os autos a registram ("primo do réu") |
| `especie`, `anos`, `emNomeDe`, `contrario` | opcionais, da camada rural: ver `../../mapa-de-provas-rural/referencias/prova-material-e-pessoal.md` |

`declarante`, `ouviuDe` e `derivaDe` definem a origem da prova. Dois documentos que repetem a mesma pessoa contam como uma origem só, e é por origem que se mede a corroboração.

## Camada 2: `enunciados`

| Campo | Conteúdo |
|---|---|
| `fonte` | `id` da fonte |
| `pagina` | página do documento em que o trecho começa |
| `trecho` | cópia literal dos autos, com vinte caracteres ou mais |
| `diz` | o que o trecho afirma, em uma frase |
| `entidades` | ids das entidades mencionadas |
| `confissao` | `true` quando o réu admite o fato imputado |

## `entidades`

| Campo | Conteúdo |
|---|---|
| `tipo` | `pessoa`, `telefone`, `conta`, `cpf`, `cnpj`, `aparelho`, `endereco`, `data` ou `outro` |
| `nome` | a forma canônica |
| `grafias` | as formas encontradas nos autos |
| `papel` | opcional, texto: "réu", "vítima", "caixa do banco" |

Uma entidade por indivíduo. Junte dois nomes em uma pessoa quando houver chave forte nos autos (CPF, filiação, qualificação idêntica). Sem chave, mantenha as duas e deixe o aviso de possível mesma pessoa chegar ao magistrado: se forem a mesma, a corroboração entre elas não existe.

## Camada 3: `fatos` e `passos`

O fato tem `id`, `texto` e, opcional, `valoracao`: `{ "estado": "provado" | "nao_provado", "razao": texto }`, que só registra o que o magistrado decidiu sobre ponto controvertido. Fato valorado como provado deixa de ser controvertido; valorado como não provado, sai do cálculo com o que dependia dele. O texto afirma ("O réu sacou o valor"), sem "teria" nem "possivelmente". A dúvida aparece no estado calculado.

O passo liga premissas a um fato.

| Campo | Conteúdo |
|---|---|
| `conclui` | `id` do fato |
| `de` | ids das premissas: enunciados ou fatos |
| `regra` | a regra de experiência que autoriza passar das premissas à conclusão, por extenso |
| `sentido` | `apoia` ou `contraria` |
| `objecao` | opcional, texto: a pergunta da leitura cética que ficou sem resposta nos autos |
| `excecoes` | opcional: ids de fatos que, provados, tiram o valor desta inferência sem negar a conclusão |

Regra de montagem: o enunciado sustenta só o fato que ele afirma, e a inferência seguinte parte desse fato. "O extrato registra crédito de oito mil" sustenta "houve crédito de oito mil na conta". "O réu recebeu o valor" sai desse fato e de "a conta é do réu", em outro passo, com outra regra. O validador avisa quando um passo mistura enunciado e fato nas premissas. O exemplo conserva dois passos assim (`p10` e `p11`), para o aviso aparecer.

Use `sentido: "contraria"` para a prova que nega o fato (o álibi). Use `excecoes` para o fato que enfraquece uma inferência específica (a testemunha viu a foto do réu antes do reconhecimento). Use `objecao` para a dúvida que os autos não respondem.

## Camada 4: `elementos`, `hipoteses` e `desfechos`

O elemento é a questão a decidir.

| Campo | Conteúdo |
|---|---|
| `nome` | "Autoria de Fulano" |
| `tipo` | `materialidade`, `autoria`, `dolo`, `qualificadora`, `constitutivo`, `impeditivo`, `modificativo`, `extintivo` ou `outro` |
| `vestigios` | `true` na materialidade de infração que deixa vestígios |

A hipótese é a versão de um lado sobre um elemento.

| Campo | Conteúdo |
|---|---|
| `lado` | `acusacao`, `defesa`, `autor` ou `reu` |
| `elemento` | `id` do elemento |
| `texto` | a versão, em uma frase |
| `exige` | ids dos fatos sem os quais a versão não se sustenta |
| `objecao` | opcional, texto: o defeito da versão como história (lacuna, incoerência) |

O desfecho é uma decisão possível.

| Campo | Conteúdo |
|---|---|
| `nome` | "Condenação de Fulano" |
| `exige` | ids das hipóteses que precisam estar provadas |
| `bastaFaltar` | ids das hipóteses cuja falta de prova basta ao desfecho (absolvição por insuficiência) |
| `condenatorio` | `true` na condenação criminal; liga as travas penais |
| `padrao` | opcional: `indicios` (recebimento de denúncia, cautelar), `preponderancia` (cível) ou `alem_da_duvida` (condenação); ausente em desfecho condenatório, vale o último |

## `contradicoes`

| Campo | Conteúdo |
|---|---|
| `entre` | dois ids de enunciados incompatíveis |
| `sobre` | o ponto em que divergem |
| `resolvida` | opcional, texto: como os autos resolvem a divergência |

Contradição sem `resolvida` torna controvertido o fato que depende de qualquer dos dois enunciados. A retratação do réu é uma contradição entre o interrogatório policial e o judicial.

## O que o cálculo devolve

`base.py calcular` imprime, por fato, `estado` (`nao_contestado`, `controvertido`, `sem_prova` ou, depois da valoração, `provado`), `origens`, `fases`, `passos`, `soInquerito`, `objecao` e os `motivos`, sem grau; a leitura está em `./estado-e-dados.md`. Por hipótese, se está sustentada, o que tem, o que falta e as versões concorrentes com prova. Por desfecho, `exige`, `tem`, `falta`, `controvertidos`, `eloFraco`, `fontesUnicas`, `travas`, `avisos`, `pendencias`, `caminho` e `aValorar`. O `eloFraco` é lista de `{ "fato", "motivos" }`. Traz ainda o quadro de `versoes` e as `lacunas`, que são a matéria das perguntas de audiência.
