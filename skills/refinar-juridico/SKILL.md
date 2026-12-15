---
name: refinar-juridico
description: Corrija falha reproduzível ou demora recorrente de uma skill ou aplicação jurídica. Use também para pedidos de melhoria da rotina ou de RSI no Digilex.
---

# Refinar a rotina

Siga o escopo de escrita de `../../referencias/nucleo-do-gabinete.md`. Se uma regra existente resolver o caso, aplique-a e encerre o ajuste. Preserve a revisão contra os autos e o que ainda depende do magistrado. Continue as entregas independentes.

## Localizar a causa

Parta da falha observada. Se a pergunta já tinha resposta, por exemplo, confira o modelo aprovado, os metadados e as orientações. Descubra se a rotina deixou de localizar a fonte, ignorou a resposta ou perdeu a decisão ao delegar. Corrija o ponto onde a informação se perdeu. Uma escolha individual vale só no alcance definido pelo magistrado.

Para operação interrompida, confira o último estado confirmado antes de tentar de novo. A demora por si só nunca autoriza repetir uma gravação. Teste com dados fictícios e serviços simulados, sem operar o PJe real nem enviar autos a avaliadores externos.

## Comprovar a melhoria

1. Reproduza a falha na versão atual. Defina o resultado esperado antes de editar. Reserve um controle que exija conduta diferente. Se o modelo deixar a questão aberta e as outras fontes forem omissas, por exemplo, o caso deve continuar à espera do magistrado.
2. Faça a menor correção na fonte autorizada. Ponha regras determinísticas em código com teste e decisões contextuais na instrução que rege a etapa. Preserve o trabalho alheio, as versões publicadas e as orientações judiciais.
3. Compare o caso e o controle nas duas versões. Use o teste existente quando bastar. Para texto, mantenha modelo e esforço e confira contra referência do magistrado ou avaliação independente. Para demora, compare chamadas e tempos em condições equivalentes.
4. Conserve a mudança se resolver a falha sem regressão e passar nos testes do projeto. Incorpore o caso à suíte. Se o controle falhar, mantenha a versão anterior e reserve outro controle para a próxima avaliação. Pare se faltar autorização, decisão ou se duas tentativas não produzirem avanço.

Publique ou reinstale só com autorização. Quando o pedido for de manutenção, informe o ganho medido e o que falta verificar em produção. Na entrega jurídica, destaque apenas consequências para o caso ou impedimentos reais.

## Comparar vários casos

Use o comparador só quando precisar confrontar resultados em lote. Resolva os caminhos abaixo a partir desta skill e execute apenas código local confiável em diretório temporário.

- Para comparar uma base e até três propostas, consulte o formato com `node scripts/avaliar.mjs --help`.
- Para testar no Digilex a coordenação e a passagem à revisão, rode `bun scripts/digilex.ts --comparar /raiz/anterior /raiz/proposta`. Os exemplos de `casos.json` medem o fluxo. O mérito exige conferência própria.
