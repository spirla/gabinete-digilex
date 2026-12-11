---
name: revisar-minuta
description: >-
  Revise minuta pronta de processo, em geral produzida por assessor, com fidelidade ao modelo padrão atual do magistrado e aos documentos dos autos. Entrega a peça revisada sempre em Word, anexado na conversa; respeita pedido expresso de somente leitura ou de revisão limitada.
---

# Revisar minuta

Ao organizar as ordens e conferir a peça final, aplique `../../referencias/voz-e-formato.md`, `## Determinações autônomas`.

O objetivo é entregar a peça correta com as adaptações mínimas necessárias ao caso. O pedido de revisão autoriza corrigir a minuta; se o magistrado limitar o trabalho a comentários, somente leitura ou trecho específico, respeite esse alcance.

Aplique `../../referencias/nucleo-do-gabinete.md`. Faça o trabalho nesta conversa; o advisor só entra em dúvida técnica decisiva, conforme `../../referencias/orquestracao.md`, `## Delegação`.

## Localizar e conferir

Use a minuta, os autos e o modelo já disponíveis na tarefa ou na pasta do processo. Autos em PDF se fracionam antes da leitura, sem perguntar, pela regra de `../../referencias/fracionamento-de-autos.md`. Na revisão integral, leia os autos relevantes por inteiro; na retomada, aproveite a leitura válida, examine o que mudou e reconfira as premissas decisivas. Extraia texto e estrutura do DOCX recebido antes de compará-lo.

Leia o Markdown integral do modelo padrão atual do magistrado aplicável ao caso, incluindo seus metadados, antes do cotejo da minuta. Use `hipotese`, `origem`, `aprovado`, `relatorio`, `caso_concreto` e, quando presente, `modelo` para conferir hipótese fática, rito, regime temporal, provas necessárias, variantes e limites de composição. Se partir do Word, leia as propriedades do modelo pelo procedimento `## Disponibilidade e leitura de DOCX` em `../../referencias/fontes-de-modelos.md` e confira o Markdown correspondente. Para confirmar a seleção e a origem, siga `../../referencias/fontes-de-modelos.md`, `## Seleção e busca suficientes`. A conclusão sobre o modelo e a contextualização no chat seguem `../../referencias/contrato-caso.md`.

Se faltar material indispensável, procure-o localmente e reúna apenas as faltas restantes numa solicitação. Se o magistrado autorizar seguir só com a minuta, delimite a revisão e informe que fatos, documentos e `Num.` não foram conferidos nos autos.

## Adaptar ao caso

Use a minuta recebida para o cotejo e aplique a precedência do modelo padrão atual, o refinamento pontual de minuta já aderente, o aproveitamento dos acréscimos do assessor e a exceção por peculiaridade do caso definidos em `../../referencias/contrato-caso.md`, `## Aproveitamento da minuta do assessor`. Compare os fundamentos determinantes, além do resultado, e confira os documentos e fontes que sustentam cada dado ou conclusão. Corrija o demonstrável dentro dos limites de `../../referencias/voz-e-formato.md`, `## Preservação do texto do modelo`, que define preservação, adaptação da fundamentação e composição entre modelos. Uma peça já aderente ao padrão atual e correta pode permanecer como está.

Enfrente no caso concreto as teses materiais não resolvidas pelo modelo. Ao começar a redação ou a conferência do caso concreto, abra `../escrever-prosa/SKILL.md`, `## Redigir e conferir o caso concreto`. O relatório segue `../../referencias/relatorio-descritivo.md`, `## Cobertura e concisão proporcionais`. Confira fontes jurídicas relevantes por `../../referencias/fontes-do-vault.md`. Se faltar modelo ou trecho suficiente, aplique `../../referencias/contrato-caso.md`, `## Sem modelo suficiente`, inclusive a trava de ausência de base temática.

Nos acréscimos próprios do assessor que forem aproveitados, aplique a alteração mínima de `../../referencias/contrato-caso.md`, `## Aproveitamento da minuta do assessor`. Antes de alterar, identifique para si o trecho, o defeito e o prejuízo à decisão. Repetição, monotonia e demais questões de estilo ficam como o assessor escreveu, salvo quando deixarem a passagem errada, ambígua ou incompreensível. Os blocos padrão seguem a precedência e as condições de adaptação das referências já indicadas.

Abra as referências específicas quando incidirem:

- Pedido de dano moral: `../orientacoes-judiciais/referencias/composicao-danos-morais.md`.
- Instrução encerrada, julgamento no estado atual ou insuficiência probatória decisiva: `../../referencias/julgamento-prova-e-onus.md`.
- Minuta que valora prova controvertida: confira cada fato afirmado contra o mapa de `../mapa-de-provas/SKILL.md` (nos autos criminais, `../mapa-de-provas-criminal/SKILL.md`), montando-o se ainda não existir.
- Matéria previdenciária: `../orientacoes-judiciais/referencias/materia-previdenciario.md`.
- Cálculo anexado: `../../referencias/contrato-caso.md`, `## Cálculos anexados e providência pós-assinatura`, e a seção de cálculos da matéria.

Escolha judicial material ainda aberta segue `../../referencias/metodo-de-grill.md`; fonte ou documento essencial inacessível impede concluir apenas o ponto dependente. Resolva o restante e preserve as decisões já dadas. Oportunidade de melhorar a biblioteca segue o alcance definido em `../../referencias/refinamento-de-modelos.md`.

## Entregar

Concluídas as alterações, em sentença de mérito completa, execute a ordem separada de revisão de `../escrever-prosa/SKILL.md`, `### Ordem separada de revisão após a redação`. Leia também a peça resultante por inteiro para conferir aderência ao modelo padrão atual, justificativa concreta dos afastamentos e fidelidade às fontes. Os critérios pertinentes do núcleo integram essa conferência.

Concluídas essas conferências e antes de entregar, execute `../../referencias/fase-final-de-prosa.md` no alcance dela.

Com o texto final, gere sempre o Word da peça revisada com `../../scripts/gerar_docx.py`, por `../../referencias/voz-e-formato.md`, `### A entrega do Word`. Grave-o em `Entregas/<CNJ>/<CNJ>__<TIPO>.docx`, sem sufixo de revisão, porque a revisada passa a ser a vigente e a anterior vai para `historico/`, conforme `#### Saída única em Entregas`. Determine a matéria pelo material recebido e pelo modelo.

Confira o pacote e anexe o arquivo pela operação de `../../referencias/ambiente.md`, sem esperar pedido. No chat ficam só as alterações e limitações relevantes e o contrato do caso; a peça inteira não vai para o chat. Entregue na primeira resposta conclusiva quando não restar bloqueio material. Pedido expresso de somente leitura não gera Word.

## Aprendizados do fluxo com os assessores

- Identifique a dúvida concreta do assessor e responda com base nos autos, distinguindo o que está comprovado, o que foi alegado e o que permanece inconclusivo. Preserve pendências já resolvidas e decisões do magistrado.
- Coteje inicial, contestação, réplica, documentos administrativos, minuta e modelo; anote Num. e páginas. Em PDF escaneado ou com extração defeituosa, confira visualmente as páginas decisivas; o mapa automático de documentos pode confundir anexos e rodapés.
- Não deduza que documento ausente de cópia administrativa incompleta nunca foi apresentado, nem que contestação judicial com análise do mérito prove apreciação administrativa anterior. CNIS comprova dados cadastrais conforme seu conteúdo, não automaticamente condições ambientais.
- Em tempo especial, examine interesse de agir à luz dos Temas 350/STF e 1.124/STJ e das circunstâncias concretas antes de resolver pedidos de prova; distinga prova essencial nova, complemento e eventual falta de oportunidade administrativa. Confira pedidos de prova na réplica e a fonte oficial das teses; não decida a especialidade só pelo nome da profissão.
- Encaminhe as escolhas judiciais materiais por `../../referencias/metodo-de-grill.md`, `## Perguntas na minuta e na revisão`, respeitando a diretriz de ordens claras e cooperativas e evitando diligências complexas automáticas ou tarefas desnecessárias à Secretaria. Metadados destinam-se à IA, não substituem o texto visível ao assessor.
- Em alterações autorizadas de modelos, edite a fonte canônica, gere apenas os alvos e confira Word e Markdown; diferencie commit local, cópia nas pastas e leitura de volta na nuvem. Preserve edições concorrentes e não afirme salvamento ou assinatura no PJe sem comprovação.
