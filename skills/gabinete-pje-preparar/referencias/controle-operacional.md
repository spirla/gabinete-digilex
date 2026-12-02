# Controle operacional

## Natureza dos gates

Há duas camadas diferentes. `scripts/pje_guard.py` cria intertravamento técnico cooperativo no filesystem: uma sessão de operador, um download ativo, uma mutação em andamento, identidades de processos, orçamento de itens, checkpoints de uso e circuit breaker. Ele não acessa o PJe e não guarda CNJ, partes, cookies, tokens ou conteúdo dos autos.

Os limites da interface continuam sendo instruções: o helper não remove do perfil do magistrado a permissão de assinar, encaminhar ou movimentar. Outro operador que ignore o lock ainda consegue usar o navegador. Por isso designe um único operador e uma única sessão operacional. Esse operador pode usar mais de uma janela do Chrome no perfil autenticado quando útil, mantendo os mesmos gates, um download e uma mutação por vez. Janela adicional não cria outro operador nem permite contornar circuito. As conversas Codex dos processos e os subagentes de organização trabalham nos arquivos locais, sem controle do navegador. A limpeza das superfícies, inclusive caixas de download, segue `../../../referencias/nucleo-do-gabinete.md`, `## Encerrar superfícies temporárias`.

## Cadência de elaboração do lote

Mantenha cinco frentes de elaboração somente quando houver cinco tarefas substantivas aptas, com material e no escopo autorizado; reponha vagas com itens aptos, sem ampliar o lote. Conte trabalho corrente comprovado de leitura decisiva, análise, redação ou conferência da minuta; conversa apenas aberta, setup pendente ou aguardando coleta, aprovação, inserção ou outra dependência não conta. Trabalho útil com material parcial conta enquanto estiver realmente avançando, preservadas suas limitações; quando parar por falta de material, sai da contagem.

A coordenação acompanha estados e retornos atuais, distingue elaboração de espera e alimenta as mesmas conversas com os novos artefatos. Antes de abrir outra, procura a conversa já vinculada e retoma-a, evitando duplicatas. Priorize disponibilizar material suficiente e despachar o próximo item autorizado assim que surgir vaga, sem aguardar a inserção dos anteriores. Respeite teto do lote, uso e gates: se faltarem cinco itens aptos ou uma admissão estiver bloqueada, registre a insuficiência concreta e avance no trabalho local disponível, sem ampliar a fila por conta própria nem contar espera como elaboração. O apoio organizacional segue `../../../referencias/orquestracao.md`, `## Delegação`.

## Coordenação com contexto enxuto

Economize transporte e repetição, não a base da decisão. Modelo ou esforço histórico não altera o roteamento autorizado nem configurações globais.

- **Contexto por CNJ:** mantenha um resumo operacional curto derivado do último evento válido: identidade/tarefa/tipo, conversa vinculada, estado comprovado, decisão humana e referência, caminhos/hashes das versões, pendência, próxima ação e cursor de acompanhamento. Separe elaboração de espera pela cadência acima. Esse resumo não substitui autos, prova decisiva, avaliação da minuta ou explicação que permita ao magistrado julgar.
- **Acompanhamento incremental:** prefira snapshots compactos de `wait_threads` com `afterCursor`; use consulta imediata para uma atualização pontual ou espera limitada para evento necessário, sem polling repetido de estado igual. Leia histórico detalhado apenas para recuperar dado ausente, decisão ou divergência. Encaminhe à mesma conversa somente novidades, efeito sobre a tarefa e referências precisas, sem reenviar o pacote inteiro. Identidade, versão ou decisão conflitante exige reconciliar, não apenas atualizar o resumo.
- **Referências:** em sessão nova, após perda do conteúdo carregado ou mudança de versão, leia integralmente as instruções exigidas e as referências acionadas. Na mesma sessão e versão, reutilize a leitura ainda disponível; abra outra referência quando surgir sua necessidade, sem recarregar por rotina todo o catálogo. Preserve exigência superior de releitura e não trate um resumo como leitura integral de arquivo novo.
- **Verificação local:** execute comparações determinísticas sobre arquivos completos; devolva à coordenação resultado, divergências, método/limites e caminhos/hashes da prova. Evite despejar XML, JSONL, histórico ou DOM/AX inteiro quando bastarem campos relevantes; preserve o material íntegro no registro. Inspeção atual deve ainda expor todos os dados necessários à identidade, seleção, controle e efeito, com os gates existentes. Retorno compacto não autoriza usar prévia truncada como captura integral.
- **Reuso de evidência:** conserve conferências de artefatos imutáveis enquanto conteúdo/hash, identidade, estado e versão do método permanecerem iguais e o escopo da prova cobrir a ação. Mudança, conflito ou incerteza invalida esse reuso. A identidade e o alvo da interface continuam frescos antes de agir; coleta integral dos autos, comparação integral após reabertura, classificação completa/códigos/complementos e prova de Conferida seguem os portões próprios e não são dispensados por prova anterior.
- **Auxiliares:** quando a delegação estiver autorizada, atribua tarefa finita, escopo e critério verificável de término, com retorno curto de resultado/divergências/prova. Reutilize contexto útil para continuação delimitada; encerre trabalho concluído, sem ciclos vazios ou criação de agentes para monitorar estado invariável. Apoio não substitui as conversas em elaboração definidas acima. Preserve leitura integral das provas relevantes, questões materiais, fundamentação e grill; seleção não enviada continua sem decisão humana.

## Abrir a sessão

Na classificação de cada item, confirme e registre o perfil autenticado e o vínculo do processo; aplique a regra de `registro-e-fila.md`, `#### Cooperação Judiciária no Núcleo 4.0`, somente quando esse perfil estiver comprovado. Antes de arquivar a conversa como concluída, cumpra `### Conclusão e arquivamento da conversa` na mesma referência. Esses gates são instrucionais: o helper não comprova perfil, complementos ou persistência no PJe.

Use um diretório comum fora do Git, como `Entregas/_pje/controle/`. Gere identificadores opacos para sessão, processo, ação e mutação; não use número CNJ nem nome de parte. Antes de abrir o PJe:

```bash
python3 "plugin-gabinete/scripts/pje_guard.py" \
  --state-dir "Entregas/_pje/controle" \
  acquire --session-id <uuid> --item-cap <itens-observados-no-início> \
  --min-request-interval 2 --max-operations-per-item 300
```

`acquire` usa criação exclusiva. Lock de outra sessão, arquivo corrompido ou mutex remanescente bloqueia; não apague nem sobrescreva automaticamente. Se a sessão for retomada com mutação `in-progress`, o helper retorna `blocked-in-progress`: marque-a com `mark-uncertain` e reconcilie em somente leitura antes de qualquer continuação. Uma mutação nunca volta do crash como pronta.

O teto do lote é a quantidade observada no início e autorizada para aquela execução. Itens que aparecerem depois ficam para o lote seguinte; a sessão não expande a própria fila.

## Checkpoint de uso

Consulte os limites Codex pela ferramenta própria quando disponível e registre percentuais restantes, não usados. Valor indisponível fica ausente e nunca vira zero. Não inicie novo item nem mutação se qualquer janela disponível tiver 10% ou menos, ou se houver 429 de quota. Não compre nem resgate crédito.

```bash
python3 "plugin-gabinete/scripts/pje_guard.py" \
  --state-dir "Entregas/_pje/controle" \
  usage --session-id <uuid> --weekly-remaining <percentual>
```

Omitir `--five-hour-remaining` registra essa janela como indisponível. `--quota-429` fecha a admissão de trabalho novo. Um item já ativo pode somente chegar a checkpoint seguro ou reconciliar salvamento incerto.

## Processos independentes, um download e uma mutação

Antes de interagir com um processo, execute `begin-process` com uma chave SHA-256 opaca. Esse comando registra a identidade e consome uma vaga do teto; ele não torna o processo exclusivo nem impede registrar outro. Cada processo usa uma única conversa GPT-6.1 Sol medium, que recebe material conforme `./entrada-e-entrega.md`: nova conversa exige proposta humana integral e autos úteis; a canônica existente pode avançar provisoriamente sobre material parcial delimitado. `end-process` registra um checkpoint do processo, mas não libera nem bloqueia outro processo.

Imediatamente antes de iniciar geração, espera assíncrona, captura ou salvamento de um arquivo baixado do PJe, execute `begin-download`. O comando recusa outro processo enquanto esse download não receber `end-download`. A exclusão cobre o ciclo inteiro até o resultado ser reconciliado, inclusive popup ou Área de Download. Ela não impede leitura jurídica, pesquisa, conversa ou manipulação de artefatos locais de outros processos.

Encerre o portão com `end-download` assim que o PDF completo canônico estiver localmente identificado, aberto e reconciliado com o item. A eventual segmentação do PDF é processamento local posterior: não mantém o portão de download e não impede baixar outro processo. O item atual só recebe `download-completo`, porém, depois de validar também os segmentos quando a segmentação tiver sido necessária.

Antes de cada operação que efetivamente pode emitir nova requisição ao PJe, execute `begin-read`. Cada navegação, abertura ou reabertura de menu do PJe recebe admissão própria; uma admissão não cobre uma sequência de cliques. O retorno `allowed` consome uma operação do orçamento finito do item; `wait` informa segundos e não dorme internamente. A espera é interrompível: reavalie sessão, uso e circuito ao final. Comandos que apenas leem DOM/AX já carregado, capturam screenshot local ou manipulam o arquivo já copiado no TextEdit não consom nova operação remota. Na dúvida se a interação causará requisição, trate-a como operação PJe.

Não reutilize alvo AX depois de troca de foco, menu fechado ou mensagem de que o magistrado mudou a interface. Suspenda comandos enquanto o magistrado estiver alternando aba ou aplicativo; esse aviso não é erro do PJe. Leia estado e AX novamente e reconcilie o efeito anterior antes de agir. Se a ação anterior já tiver produzido o efeito ou o magistrado tiver concluído a etapa, registre o resultado e não repita. Reabrir menu transitório é nova operação de navegação e exige outro `begin-read`.

Na coleta da minuta, confira primeiro se o editor já está aberto para o item atual; troca de item não garante retorno ao modo de leitura. A área do editor serve somente como origem da seleção: `Cmd+A` e `Cmd+C` após confirmação da identidade. Não envie caracteres ou atalhos de edição, porque o editor pode persistir mudanças automaticamente. A colagem ocorre exclusivamente no documento local novo do receptor admitido em `registro-e-fila.md`, `## Captura integral por receptor local`; `Cmd+V` nunca é enviado ao PJe nessa etapa. Mensagem de salvamento já presente na tela não demonstra ação da rotina. Uma inserção futura no editor pertence ao fluxo de salvamento autorizado, exige `save_intent` e `begin-mutation` e não pode reutilizar a admissão de coleta.

Antes da primeira alteração do editor, grave o `save_intent` na fila e execute `begin-mutation`. Há uma única tentativa por `operation_id` e apenas uma mutação em curso. Depois da reabertura e comparação, execute `finish-mutation` com `salvo-verificado` ou `nao-aplicado`. Timeout, perda de foco, confirmação ausente ou efeito ambíguo usa `salvamento-incerto`; não há retry automático e o lock não pode ser liberado até `reconcile` em somente leitura.

O circuito `salvamento-incerto` permite somente as leituras remotas necessárias à própria reconciliação. Use `begin-read --reconciliation-only --operation-id <op>` para o mesmo processo e operação; há uma reserva separada de dez leituras, ainda sujeita ao espaçamento. Esse modo não autoriza escrita nem outro download do PJe; conversas locais de outros processos podem continuar sem acessar a sessão bloqueada. Circuito posterior de autenticação ou taxa fecha também essa exceção: preserve o estado incerto e aguarde recuperação ou decisão humana.

Reconciliação aceita três resultados: `salvo-verificado`, `nao-aplicado` e `versao-divergente`. Versão divergente bloqueia nova escrita naquele processo durante a sessão. Resultado `nao-aplicado` permite nova operação somente com outro `operation_id`, autorização ainda válida e todos os portões refeitos.

## Falhas e backoff

Divergência de item ou versão no receptor segue `registro-e-fila.md`, `### Receptor com conteúdo de outro item ou versão`, inclusive a alternativa de cópia nativa ensaiada. Classifique a falha no transporte/captura, distinguindo-a de causa ainda desconhecida; ela não demonstra erro PJe, 429 ou autenticação. Preserve locks e checkpoints, sem admitir inserção com backup inválido. Exceção humana de quota limitada à sessão não resolve a captura nem altera o limite geral.

Falha técnica dentro do trabalho autorizado é resolvida autonomamente pelo operador: registrar, isolar a hipótese, testar alternativa segura e validar o resultado. Circuito bloqueia as ações remotas abrangidas e a escrita sem prova, não obriga encerrar o diagnóstico local nem perguntar de novo por autorização existente. Peça direção somente quando a solução realmente exigir nova autoridade ou escolha humana. A recuperação da captura não fecha automaticamente circuito de mutação ou valida inserção/save/Conferida.

Não use loop genérico de retry. Para erro 429 ou 503 apresentado durante ação comprovadamente de leitura, registre `read-failure --read-only`. O helper admite somente dois retries: 30 segundos depois da primeira falha e 60 segundos depois da segunda. Se a interface ou resposta observável trouxer `Retry-After` maior, passe `--retry-after` e honre esse prazo. O prazo fica persistido para a sessão inteira: trocar `action_id` não libera outra leitura nem mutação antes dele. O helper devolve a espera sem dormir; a espera deve poder ser interrompida. A terceira falha abre o circuito e encerra a sessão operacional. Após 429 de quota, registre também `usage --quota-429` e não recomece o laço em outra aba.

Falha de autenticação abre o circuito imediatamente e prevalece sobre o estado incerto de qualquer mutação: marcar a mutação incerta não reabre a leitura de reconciliação. Outro erro de leitura não recebe retry automático; repetição do mesmo erro abre o circuito na segunda ocorrência. Mutação nunca usa backoff nem retry. Depois de sucesso de leitura, `read-success` zera apenas o contador daquela ação.

Falha da camada de automação antes do clique PJe não é prova de falha no PJe e não autoriza repetir a ação. Siga o diagnóstico limitado de transporte em `mapa-pje.md`, descarte handles anteriores ao reset e faça um inventário fresco antes de concluir que o vínculo falhou. Depois de uma hipótese concreta testada, resultado refutado ou API diagnóstica ausente encerra aquela linha; não converta a investigação em loop de métodos equivalentes. Se bootstrap, inventário, vínculo pelo ID recém-observado ou interação inequívoca continuarem indisponíveis depois da tentativa limitada, abra circuito de transporte, grave o checkpoint e pare. Esse circuito é operacional e não remove nem substitui os circuitos de autenticação, taxa ou mutação incerta.

Circuito aberto significa: pare novas ações no PJe, grave o checkpoint possível, reconcilie qualquer mutação incerta e libere a sessão somente quando não houver download ou mutação pendente. As conversas podem continuar sobre os artefatos locais já disponíveis. Não troque de navegador, perfil, modelo ou operador para contornar o circuito.
