# Ambiente de execução — Codex

Este adaptador trata da entrega local de artefatos e da delegação no Codex. Ele não contém regra jurídica.

## Entrega

Depois de gravar e conferir o arquivo no destino pedido pelo fluxo, anexe-o à conversa pelo recurso local de arquivo do Codex, sem esperar pedido. Quando a resposta aceitar links locais, use um link Markdown com caminho absoluto, como `[minuta.docx](/caminho/absoluto/minuta.docx)`, para que o magistrado possa abrir o artefato.

Não publique o arquivo em serviço externo. Se o recurso local estiver indisponível, informe o caminho absoluto e a limitação; se o magistrado não puder acessar esse caminho, registre impedimento real e não declare a entrega concluída.

## Delegação

Os papéis e quando delegar estão em `./orquestracao.md`, `## Delegação`. Neste ambiente, o padrão é:

| Papel | Onde roda | Modelo | Esforço |
|---|---|---|---|
| redator | conversa principal | GPT-6.3 Astra (`gpt-6.3-astra`) | `medium` |
| advisor | agente `gabinete-advisor`, `sandbox_mode = "read-only"` | GPT-6.2 Astra (`gpt-6.2-astra`) | `high` |
| mecânico | agente `gabinete-mecanico` | GPT-6.1 Terra (`gpt-6.1-terra`) | `medium` |
| prosa final | agente `revisor-de-prosa`, da skill `humanizer` | GPT-6.1 Sol (`gpt-6.1-sol`) | `medium` |

Os agentes vêm como exemplo em `codex-agents/` do pacote: copie `gabinete-advisor.toml` e `gabinete-mecanico.toml` para `~/.codex/agents/`. O `gabinete-redator.toml` registra o perfil do redator para quem quiser fixá-lo num agente. Se os agentes não estiverem instalados, faça tudo na conversa principal e leve a dúvida decisiva ao magistrado. Instrução do usuário no ambiente prevalece sobre esta tabela.

A fase final de prosa de `./fase-final-de-prosa.md` vai ao agente da linha "prosa final": o pedido leva o texto delimitado e a regra do gênero, e o agente devolve só o texto final. O texto do modelo aprovado não entra no pedido. Sem o agente ou sem o modelo, a conversa principal faz a fase.
