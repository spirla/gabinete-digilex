# Entrada, briefing e entrega à canônica

Leia ao admitir, criar, retomar ou entregar material de um processo. O checkpoint vigente é a autoridade de escopo e estado: current_process_scope, current_drafting_directive e case_material_gate_current. Esta referência não mantém outro lote.

## Antes da criação

Reconcilie CNJ, tarefa e canônica. Exija proposta humana integral real validada e autos úteis identificados, com arquivos locais legíveis, identidade e limites de cobertura. Modelo, minuta de IA, resumo ou prévia não substituem proposta humana. Falta de arquivo/captura é providência do operador, não pergunta repetida ao magistrado. Disponibilidade não prova leitura decisiva; análise provisória declara limites.

Conversa existente recebe complemento, não uma nova análise duplicada. Se houver duas, a coordenação fixa a canônica, transfere escolhas humanas/artefatos/pendências e só depois arquiva a duplicata. Última escolha humana aplicável prevalece sobre grill antigo; dado operacional ausente não desfaz decisão comprovada.

## Briefing e recebimento

Briefing inicial contém CNJ/tarefa, proposta original identificada, caminhos absolutos e versões dos autos, cobertura/faltas, canônica, decisões com referências, produto pedido e limites de escrita. Aponte `../../../referencias/contrato-caso.md` para a entrega jurídica. Operador único continua responsável por coleta e PJe; conversa escreve só em `Entregas/<CNJ>/` do próprio processo.

A criação/envio antecede o recibo. Confirme no retorno da canônica identidade e versão dos artefatos efetivamente acessíveis; mensagem enviada ou threadId não provam recebimento/leitura. ClientThreadId pendente não é destinatário pronto. Registre resultado e referência no checkpoint/registro existente, sob responsabilidade da coordenação.

Chave de deduplicação: CNJ + threadId canônico + versão/fingerprint do pacote + decisão/ordem encaminhada. Mesmo destinatário, pacote e comando recebidos não são enviados de novo; novo arquivo, decisão ou divergência recebem complemento vinculado. Antes de perguntar, recupere respostas já dadas.

## Validação mecânica opcional

Use `../../../scripts/case_material.py` com `--checkpoint` e `--cnj` para obter divergências e briefing sem modificar registros, iniciar conversa, enviar mensagem ou consultar PJe/Qdrant. O helper confere escopo, unicidade, arquivos/hashes declarados, identidade, versão e recebimento declarado. Autos úteis exigem declaração específica e caminhos em autos_artifacts; campos ausentes permanecem desconhecidos, não inventados a partir de histórico. Proposal_available aceita proposta integral entregue pelo magistrado; capture_available aceita captura declarada da proposta real. Fonte e independent_pje_capture_verified ficam separados: não exigir captura PJe adicional de texto integral já fornecido pelo magistrado. Declaração sem arquivo íntegro não admite criação. Autos_useful não significa coverage_confirmed nem leitura.

O operador reconcilia a saída com a prova existente e atualiza o checkpoint, se necessário. A identidade conferida pelo helper é a declarada no registro: ele não lê semanticamente os autos para confirmar partes, CNJ interno ou cobertura. Recibo sem fingerprint exige verificar a versão recebida; não autoriza suprimir uma entrega nem reenviar às cegas. Nova decisão/ordem integra o fingerprint e exige reconciliação do recibo anterior.

O helper não aprova minuta/modelo, não resolve prova/perícia, não inventa autoria, não calcula direito e não autentica mensagens. Material, cobertura, análise, decisões, save e Conferida continuam independentes. Um recibo declara a versão recebida; não prova revisão jurídica. Operação incerta ou bloqueio organizacional vigente impede ação automática, ainda que o pacote exista.
