---
name: minutar
description: >-
  Use quando o magistrado entregar os autos e quiser sentença, decisão, despacho decisório, com ou sem modelo exato, ou outra peça coberta por modelo do vault; entrega a peça pronta para o PJe sempre em Word, anexado na conversa, e, antes de redigir, pergunta de uma vez só as dúvidas que mudam o resultado e que os autos e o acervo não resolvem. Autos criminais somam minutar-criminal. Peça não decisória sem modelo vai para parecer; minuta já escrita, para revisar-minuta.
---

# Minutar a peça

Ao organizar as ordens e conferir a peça final, aplique `../../referencias/voz-e-formato.md`, `## Determinações autônomas`.

Produza a peça com os dados conferidos nos autos, aproveitando modelos e trechos compatíveis e suprindo as lacunas por pesquisa. Aplique `../../referencias/nucleo-do-gabinete.md` e os limites de adaptação de `../../referencias/voz-e-formato.md`, `## Preservação do texto do modelo`.

## Conferir autos e modelo

Localize o material disponível e leia os autos relevantes por inteiro na primeira elaboração. Autos em PDF se fracionam antes da leitura, sem perguntar, pela regra de `../../referencias/fracionamento-de-autos.md`. Na retomada, leia as alterações e reconfira as premissas decisivas, conforme `../../referencias/orquestracao.md`, `## Leitura e atualização dos autos`. Inventário e cronologia são auxiliares quando o volume os justificar.

Consulte a referência da matéria por `../../referencias/mapa-de-materias.md`. Leia o Markdown integral do modelo, incluindo seus metadados, antes de selecioná-lo e redigir. Use `hipotese`, `quando_nao_usar`, `origem`, `aprovado`, `relatorio`, `caso_concreto` e, quando presente, `modelo` para conferir hipótese fática, rito, regime temporal, provas necessárias, variantes e limites de composição. Se partir do Word, leia as propriedades do modelo pelo procedimento `## Disponibilidade e leitura de DOCX` em `../../referencias/fontes-de-modelos.md` e confira o Markdown correspondente. Antes de fixar o modelo, compare-o com os irmãos da mesma família pelos metadados, conforme `../../referencias/fontes-de-modelos.md`, `## Metadados e escolha na família`. A busca e seu ponto de parada seguem `../../referencias/fontes-de-modelos.md`. O nome do arquivo apenas localiza candidatos. Confira as fontes dos trechos aproveitados; a adaptação e composição para a peça estão autorizadas pela regra 1 do núcleo. Uso autorizado não equivale a revisão técnica ou aprovação da biblioteca.

Resolva o que os autos, o modelo e as fontes permitem. Dúvida jurídica concreta aciona `../../referencias/fontes-do-vault.md`; escolha judicial ainda indispensável, `./referencias/grill-pontos-controvertidos.md`, com as perguntas reunidas antes de redigir. Ausência de modelo suficiente segue `../../referencias/contrato-caso.md`, `## Sem modelo suficiente`; pesquise e redija na mesma tarefa, sem iniciar manutenção da biblioteca por rotina.

## Preencher e adaptar

Use `./referencias/preenchimento.md`. Para relatório, aplique `../../referencias/relatorio-descritivo.md`, `## Cobertura e concisão proporcionais`, e o metadado `relatorio` do modelo. Ao chegar à redação do caso concreto, depois da leitura dos autos, abra `../escrever-prosa/SKILL.md`, `## Redigir e conferir o caso concreto`, e escreva por essa seção.

Referências condicionais:

- Autos criminais: `../minutar-criminal/SKILL.md`.
- Pedido de dano moral: `../orientacoes-judiciais/referencias/composicao-danos-morais.md`.
- Instrução encerrada, julgamento no estado atual ou insuficiência probatória decisiva: `../../referencias/julgamento-prova-e-onus.md`.
- Prova extensa ou em confronto, ou mapa pedido pelo magistrado: `../mapa-de-provas/SKILL.md`; com modelo de tempo rural ou de segurado especial, `../mapa-de-provas-rural/SKILL.md`. Autos simples seguem sem mapa.
- Cálculo anexado: seção pertinente da matéria e `../../referencias/contrato-caso.md`, `## Cálculos anexados e providência pós-assinatura`.

## Entregar

Em sentença de mérito completa, depois de concluir a redação, execute a ordem separada de revisão de `../escrever-prosa/SKILL.md`, `### Ordem separada de revisão após a redação`. Confira também a peça inteira contra o modelo, as fontes e as escolhas efetivamente dadas. Os critérios do núcleo integram essa conferência.

Concluídas essas conferências e antes de entregar, execute `../../referencias/fase-final-de-prosa.md` no alcance dela.

Com o texto final, gere sempre o Word com `../../scripts/gerar_docx.py`, por `../../referencias/voz-e-formato.md`, `### A entrega do Word`. Grave-o em `Entregas/<CNJ>/<CNJ>__<TIPO>.docx` (`SENTENCA`, `DECISAO` ou `DESPACHO`), com a versão anterior movida para `historico/`, conforme `#### Saída única em Entregas`; confira o pacote e anexe-o pela operação de `../../referencias/ambiente.md`, sem esperar pedido. No chat ficam só as alterações e limitações relevantes e o resultado explicado por `../../referencias/contrato-caso.md`; a peça inteira não vai para o chat. Sem bloqueio material, conclua a entrega na própria tarefa.
