# Superfícies e artefatos locais

Leia esta referência quando abrir, entregar ou encerrar superfícies temporárias de aplicativos ou gerar arquivos do trabalho. Falha técnica concreta permanece no diagnóstico externo; não vira regra universal.

## Área temporária de execução

Execute scripts, conversões, builds e testes em uma pasta exclusiva fora do vault e de pastas sincronizadas. Use essa pasta como diretório de trabalho, passe caminhos absolutos para as entradas canônicas e direcione temporários, caches e saídas intermediárias para ela. Configure o temporário e o cache do processo nessa pasta; Python pode usar `-B` para evitar bytecode junto das fontes. Se o script grava em caminhos relativos à própria instalação ou exige a estrutura do projeto, use seus parâmetros de destino ou prepare no temporário uma cópia mínima dos fontes necessários e execute-a ali.

Use a pasta temporária indicada nas instruções do ambiente (`AGENTS.md` ou `CLAUDE.md`) ou o `TMPDIR` externo configurado, conferindo antes que o volume esteja montado; na ausência, use o temporário local do sistema (`%TEMP%`, `$TMPDIR` ou `tempfile.gettempdir()`) depois de validar seu caminho. Resolva links e junctions e rejeite destinos dentro do vault, de `OneDrive`, `OneDriveCommercial`, `OneDriveConsumer` ou de uma pasta sincronizada. Documentos/Downloads só servem de alternativa se o caminho real estiver fora desses locais. Na nuvem (clone de do acervo, sem SSD nem OneDrive), use o temporário do sistema (`tempfile.gettempdir()` / `$TMPDIR`) e resolva a raiz por `./raiz-do-gabinete.md` / `../scripts/gabinete_paths.py`; recursos só locais (PJe autenticado, SSD, OneDrive, PDFdivididor10) ficam indisponíveis e a skill declara a limitação sem inventar caminho.

Os endereços operacionais legados em `.scratch`, pastas de revisão, dossiê ou repositório de estudo referem-se à execução temporária, salvo quando o magistrado pedir expressamente que o próprio arquivo seja uma entrega. Enquanto houver trabalho ativo, mantenha ali somente o estado necessário à continuidade. Concluído e conferido o pedido, copie para `Entregas/<CNJ>/`, conforme `./voz-e-formato.md`, `#### Saída única em Entregas`, apenas os produtos e fontes necessários e apague a pasta dessa execução, com intermediários, relatórios de execução, logs, backups e resultados dos testes. Registros de execução e versões intermediárias não se tornam acervo permanente. Mantenha as skills, geradores, manuscritos e apostilas canônicas; relatório/auditoria pedido como produto final também é entrega. As pastas `Output/` antigas deixaram de existir e não se recriam. Esta regra prevalece sobre destinos operacionais antigos destas referências.

## Encerrar superfícies temporárias

Feche imediatamente cada aba ou janela do Chrome, caixa ou Área de Download, documento ou janela temporária de aplicativo aberta pela rotina quando o job terminar, sua função estiver cumprida e o resultado necessário estiver salvo e verificado. A coordenação pode abrir mais de uma janela do Chrome quando útil; identifique o job de cada superfície e não as acumule depois dele. Preserve editores com alterações não salvas, downloads ativos e a aba operacional que ainda será usada ou entregue ao operador único. Não feche abas pessoais, de outra tarefa ou de propriedade incerta, nem encerre indiscriminadamente o aplicativo. Ao receber a passagem de uma tarefa, confirme quais superfícies já podem ser fechadas. Os registros temporários seguem a regra de limpeza abaixo.


## Entrega e limites

Conversa de processo segue `./contrato-caso.md`: a explicação e a proposta ficam no chat; arquivos mantêm registro e o Word final serve à inserção autorizada. Documento autônomo expressamente pedido preserva o formato de sua skill e usa o adaptador `./ambiente.md`. Não publique autos ou peças em serviço externo. HTML só a pedido expresso, nunca no lugar do Word.

Para gerar Word, leia `./voz-e-formato.md`; para captura/transferência Word→Chrome, leia `../skills/gabinete-pje-preparar/referencias/registro-e-fila.md`. Byte/hash e ZIP íntegro não provam conteúdo completo, formatação visual, recebimento ou execução no PJe. Mantenha prova de cada estado separada.
