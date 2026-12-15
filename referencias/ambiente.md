# Ambiente de execução

Este arquivo é o contrato portátil de entrega e delegação do plugin. A distribuição substitui seu conteúdo pelo adaptador do host escolhido, mantendo este caminho estável para todas as skills.

## Entrega

Entregue cada artefato somente por uma operação local oferecida pelo host atual. Preserve o arquivo no diretório pedido pelo fluxo e anexe-o à própria conversa, de modo que apareça na interface sem que o magistrado peça, sem copiar dados processuais para serviço externo.

Se o host não oferecer uma operação local de entrega, informe o caminho absoluto do arquivo e registre a limitação. Se nem isso for possível, trate a entrega como impedimento real; não declare sucesso sem disponibilizar o artefato.

## Delegação

Sem adaptador do host, não delegue: a conversa principal faz o trabalho do redator, do advisor e do mecânico descritos em `./orquestracao.md`, `## Delegação`, e a dúvida que o redator não resolver pelas fontes vai ao magistrado. Instrução do usuário no ambiente prevalece sobre este padrão.

## Extensão do PJe e entraves operacionais

Em host local com a extensão do PJe e o serviço local do Digilex ativos, opere e verifique salvamento, etiqueta e encaminhamento no PJe diretamente pela ponte local (`scripts/pje-cli.ts` ou ferramentas `digilex_*`), seguindo `./orquestracao.md`, `## Resolução autônoma de entraves operacionais`. Em ambiente em nuvem (sem PJe autenticado), conclua a entrega localmente em `Entregas/<CNJ>/` e registre a limitação caso o fluxo peça envio ao PJe.
