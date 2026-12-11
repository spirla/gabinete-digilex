# Ambiente de execução — Antigravity

Este adaptador trata da entrega local de artefatos e da delegação no Antigravity. As regras jurídicas permanecem nas referências comuns.

## Entrega

Grave e confira o arquivo no destino pedido. Apresente seu caminho absoluto e abra o arquivo no workspace, sem esperar pedido, quando houver essa operação disponível. Se a abertura não estiver disponível, informe essa limitação sem confundi-la com falha de geração.

## Delegação

Os papéis e quando delegar estão em `./orquestracao.md`, `## Delegação`. Neste ambiente, o padrão é:

| Papel | Onde roda | Modelo |
|---|---|---|
| redator | conversa principal | Gemini 4 Hydrogen, esforço médio |
| advisor | worker do `swarm`, somente leitura | `Gemini 4 Neon (Medium)` |
| mecânico | worker do `swarm` | `Gemini 4 Hydrogen (Low)` |
| prosa final | worker do `swarm`, que segue a skill `humanizer` | `Gemini 4 Hydrogen (Low)` |

Crie o worker com `swarm`, `action: "add"`, passando o nome completo do modelo da tabela. O pedido manda o worker ler e seguir o corpo de `agents/advisor.md` ou `agents/executor.md` do plugin, depois do frontmatter, e traz o que `./orquestracao.md` exige do pedido. Ao advisor, diga também que ele não grava arquivo. Confira o modelo do worker pelo `status` do `swarm`, não pelo que o worker diz de si. Leia o retorno pelo `read_board` e encerre o worker com `kill` assim que o receber.

Não use `invoke_subagent` para esses papéis: ele só aceita `inherit`, `flash_lite`, `flash` e `pro`, sem esforço. Instrução do usuário no ambiente prevalece sobre esta tabela.

A fase final de prosa de `./fase-final-de-prosa.md` vai ao agente da linha "prosa final": o pedido leva o texto delimitado e a regra do gênero, e o agente devolve só o texto final. O texto do modelo aprovado não entra no pedido. Sem o agente ou sem o modelo, a conversa principal faz a fase.
