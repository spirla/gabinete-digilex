---
name: orientacoes-judiciais
description: >-
  Orientações de mérito e de forma do magistrado que usa o gabinete: posição por matéria, regras dos modelos (fórmulas de sucumbência F1 a F6, liberação de valores, fecho e local), composição de danos morais, iniciativa do credor na execução, bloco de seguro-desemprego, perícia médica, autorizações no PJe e dados locais. Leia quando a minuta, a revisão, o modelo ou a análise depender de posição do magistrado, de fórmula fixa ou de dado da vara.
---

# Orientações judiciais

Se existir `configuracao/orientacoes-judiciais/SKILL.md` na raiz do gabinete (`../../referencias/raiz-do-gabinete.md`), leia aquela pasta no lugar desta: é a do magistrado, prevalece e não se perde quando o plugin é atualizado. As que vêm no pacote são exemplo.

Estas orientações são do magistrado que usa o plugin; ele pode alterá-las ou apagá-las. O método do gabinete está em `../../referencias/nucleo-do-gabinete.md` e não depende delas. Quando uma orientação faltar, pergunte ao magistrado só o que faltar.

Ordem expressa mais recente do magistrado na conversa prevalece sobre o que está escrito aqui.

## Orientações gerais

- **Matéria tributária.** Cite sempre os dispositivos legais que estabelecem a hipótese de incidência de cada tributo discutido e explique sua aplicação à questão concreta. Distinga essas normas das de competência constitucional, base de cálculo, sujeito passivo e apuração; a indicação apenas da competência ou da base não supre a identificação da hipótese de incidência. A exigência vale para modelos, minutas, análises e explicações no chat.
- **Seguro-desemprego.** Componha a fundamentação com o bloco material autônomo de `./referencias/bloco-seguro-desemprego.md`.
- **Danos morais.** Pedido de dano moral aciona a composição obrigatória de `./referencias/composicao-danos-morais.md`.
- **Execução e cumprimento.** Pedido de pesquisa, diligência, constrição ou expropriação segue `./referencias/iniciativa-credor-execucao.md`.
- **Perícia médica.** Valoração do laudo, esclarecimentos e nova perícia seguem `./referencias/pericia-medica.md`.
- **Redação da razão de decidir.** Desenvolva a razão de decidir e retire redação defensiva que explique hipóteses fora da lide. Não acrescente ressalvas sobre o que a tese não decide, outros tributos ou marcos temporais alheios apenas para prevenir uma leitura abstrata. Conserve a distinção que responde a argumento efetivamente pertinente ou define o alcance necessário da decisão. Orientações de seleção e adaptação do modelo ficam nos metadados.
- **Razões antes da tese.** Exponha as razões antes da tese conclusiva. Na referência a técnica processual de outros julgados, uma menção breve, junto da aplicação ao caso, pode bastar; não crie capítulo autônomo para explicar providência acessória. Preserve o desenvolvimento dos fundamentos materiais e o texto literal das fontes.

## Autorizações no PJe

No fluxo de minuta aberta no PJe sob CNJ, tarefa e tipo confirmados: **pedir para refinar autoriza revisar, inserir e salvar o conteúdo validado no editor do PJe; aprovar a minuta autoriza marcá-la como conferida na página de Assinaturas**. Não peça confirmação adicional para esses atos já abrangidos. Aprovação de uma opção isolada no grill resolve somente aquele ponto; a marcação exige aprovação do conteúdo resultante. A autorização acompanha o processo e o conteúdo pertinentes, respeita ressalva expressa de somente leitura e não abrange assinatura, publicação, expedição ou movimentação processual.

- Não é necessário verificar a minuta no editor antes de pôr a aprovada: a substituição integral pelo conteúdo expressamente aprovado dispensa a extração e a comparação do texto anterior e seu backup, na forma de `../gabinete-pje-preparar/referencias/registro-e-fila.md`, `### Substituição integral expressamente aprovada`.
- Em todos os processos do perfil **Núcleo 4.0**, inclua **Cooperação Judiciária** junto com o conjunto completo dos demais movimentos concretos da decisão ou sentença.
- Havendo cálculos anexados, o magistrado pedirá ao assessor, quando necessário, o **cálculo novo após a assinatura**. Preserve orientação específica posterior que ele der ao caso.

## Dados locais

A skill `gabinete-configurar` preenche esta seção. Campo vazio se pergunta ao magistrado.

- Nome completo do magistrado:
- Cargo:
- Vara, subseção ou comarca:
- Tribunal:
- Local do fecho:
- Nome e cargo usados na apresentação das audiências:
- Pasta de origem dos modelos do magistrado:
- Pastas de modelos de terceiros, só para comparação:

As fontes externas de modelos que a busca percorre ficam em `configuracao/fontes-de-modelos.json`, na raiz do gabinete. Modelo de terceiro ou de autoria incerta não prova posição do magistrado; preserve essa distinção na ficha do candidato.

## Índice

| Assunto | Referência |
|---|---|
| Forma e conteúdo dos atos e dos modelos: metadados, um ato por etapa, abertura e relatório, classe e campos, caixa, dispositivo, fecho, nomeações, sucumbência (regra 13, F1 a F6), liberação de valores (regra 14) | `./referencias/regras-dos-modelos.md` |
| Composição obrigatória com pedido de danos morais | `./referencias/composicao-danos-morais.md` |
| Iniciativa do credor e medidas executivas | `./referencias/iniciativa-credor-execucao.md` |
| Bloco padrão do seguro-desemprego | `./referencias/bloco-seguro-desemprego.md` |
| Perícia médica: escopo, quesitos e julgamento | `./referencias/pericia-medica.md` |
| Atos comuns | `./referencias/materia-atos-comuns.md` |
| Cível | `./referencias/materia-civel.md` |
| Criminal | `./referencias/materia-criminal.md` |
| Cumprimento de sentença | `./referencias/materia-cumprimento-de-sentenca.md` |
| Execução extrajudicial | `./referencias/materia-execucao-extrajudicial.md` |
| Execução penal | `./referencias/materia-execucao-penal.md` |
| Mandado de segurança | `./referencias/materia-mandado-de-seguranca.md` |
| Previdenciário | `./referencias/materia-previdenciario.md` |
