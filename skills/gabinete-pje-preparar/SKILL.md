---
name: gabinete-pje-preparar
description: >-
  Use no Codex para coletar e preparar minutas da fila autenticada do PJe, entregar material à conversa canônica e inserir/conferir a versão autorizada. Não assina, expede, publica nem executa movimentação processual.
---

# Preparar minutas no PJe

Aplique `../../referencias/nucleo-do-gabinete.md`. O operador único cuida da interface e da coordenação; a conversa canônica de cada processo faz a análise e as escolhas, pelo `../../referencias/contrato-caso.md`. A explicação fica **na conversa do processo**.

## Indisponível na nuvem

Esta skill depende de sessão autenticada do PJe no navegador local, de scratch fora do vault e, em alguns passos, do OneDrive ou do `PDFdivididor10`. No clone do repositório do acervo esses recursos não existem: declare a limitação, não simule login nem invente caminho, e ofereça apenas o que o material anexado à sessão permitir. Raiz do acervo: `../../referencias/raiz-do-gabinete.md`.

## Referência da ação

Abra somente o necessário à operação:

| Ação | Referência |
|---|---|
| Admissão, lock, quota, download, mutação ou falha | `./referencias/controle-operacional.md` |
| Início, retomada, pacote ou entrega | `./referencias/entrada-e-entrega.md` |
| Coleta de proposta e autos | `./referencias/coleta-material.md` |
| Inserção, tipo, movimentos, Conferida ou cálculos | Seção pertinente de `./referencias/registro-e-fila.md` |
| Dúvida de interface | `./referencias/mapa-pje.md`, observação datada |
| Descoberta a promover | `./referencias/aprendizado-e-promocao.md` |

Use CUA documentado, UI autenticada e alvo observado na sessão. Não acesse endpoints, cookies, tokens ou clipboard por mecanismo não documentado. Falta de transporte é impedimento operacional; não demonstra perda de autenticação.

## Retomar, coletar e entregar

Leia o checkpoint vigente, especialmente `current_process_scope`, `current_drafting_directive` e `case_material_gate_current`. Reconcilie a instrução atual, a canônica, as decisões e os bloqueios; registro antigo não reabre lote ou conversa excluídos.

Antes de criar conversa autorizada, confirme CNJ, proposta humana integral disponível e validada e autos úteis identificados. Falta de proposta impede criar nova frente; obtenha o material como operador. Texto fornecido pelo magistrado ou captura válida é reaproveitado. Converse na canônica existente e preserve decisões; não simule proposta nem duplique tarefa.

Só crie tarefa quando autorizado e não houver canônica. Consulte os projetos disponíveis e use identidade real, ambiente local e o roteamento de `../../referencias/orquestracao.md`; worktree exige pedido. Briefing contém caminhos, proposta, material/limites, decisões, produto e escopo. `clientThreadId` pendente não substitui `threadId`. Confirme recebimento efetivo e deduplique entregas pela referência de entrada, enviando apenas novidade ainda não reconciliada.

Confirme identidade fresca CNJ/tarefa/tipo antes da coleta. Obtenha o PDF completo canônico com downloads serializados. Material parcial permite análise provisória delimitada, mas não autoriza `pronto`, inserção ou alegação de revisão integral. Continue a coleta e entregue novidades à mesma conversa. Segmentação depende de utilidade concreta, conforme `../../docs/avaliacao-segmentacao-pdf.md`.

A conversa aplica a skill do produto; seleção e origem do modelo seguem `./referencias/fontes-de-modelos.md`. A elaboração ou revisão preserva os trechos compatíveis e aplica a adaptação e composição de `../../referencias/voz-e-formato.md`. Escolhas materiais seguem `../../referencias/metodo-de-grill.md`. Resposta efetivamente enviada precede a próxima pergunta; seleção não enviada, recomendação ou timeout não são decisão.

Mantenha apenas as frentes aptas dentro da cadência autorizada, sem ampliar lote para preencher vagas. Acompanhe com cursores e mensagens por mudança, sem polling ou reenvio do histórico.

## Inserir e conferir

Leia os portões de `./referencias/registro-e-fila.md` antes da mutação. A autorização é a do núcleo; não peça novamente aprovação já suficiente. O operador confirma identidade e alvo, insere a versão autorizada por cópia nativa do Word formatado, ajusta tipo e todos os movimentos aplicáveis, salva uma vez, reabre e compara integralmente. Conferida exige aprovação final e verificação do resultado.

Substituição integral expressamente aprovada dispensa captura e backup prévios do texto antigo, preservando provas existentes; não dispensa identidade, classificação, guard ou conferência posterior. Corpo, formatação, tipo, movimentos e Conferida têm evidências separadas. Badon e cooperação do Núcleo 4.0 seguem a referência operacional.

Efeito incerto ou identidade divergente interrompe mutação e exige reconciliação somente leitura. Não repita colar/salvar por timeout, troque circuito para contornar bloqueio ou use Enter/Tab genéricos para concluir. Assinatura, expedição, publicação, exclusão, seleção coletiva, execução de movimento e transição de tarefa ficam fora desta skill.

## Encerrar

Confira os requisitos pertinentes de conclusão em `./referencias/registro-e-fila.md`. Preparação local, persistência e Conferida são estados distintos. Cálculo derivado pendente conserva responsável e momento próprio, sem presumir assinatura; apuração indispensável ao direito permanece material.

Retorno e consolidado usam o canal autorizado e a deduplicação. A conversa do processo não altera checkpoint global nem opera PJe. Feche superfícies temporárias por `../../referencias/execucao-local.md` e relate resultado e limites autossuficientes, sem inferir estado remoto de arquivo ou hash.
