# Ambiente de execução — Claude Code

Este adaptador trata da entrega local de artefatos e da delegação no Claude Code. Ele não contém regra jurídica.

## Entrega

Depois de gravar e conferir o arquivo no destino pedido pelo fluxo, anexe-o com `SendUserFile`, passando o caminho absoluto em `files`, `display: "attach"` e `status: "normal"`. O arquivo aparece na interface sem que o magistrado peça. Se a sessão não expuser `SendUserFile`, informe o caminho absoluto do arquivo para abertura local.

Não publique o arquivo em serviço externo. Se o magistrado não puder acessar o caminho local, registre impedimento real e não declare a entrega concluída.

## Delegação

Os papéis e quando delegar estão em `./orquestracao.md`, `## Delegação`. Neste ambiente, o padrão é:

| Papel | Onde roda | Modelo | Esforço |
|---|---|---|---|
| redator | conversa principal | Claude Opus 5.5 (`claude-opus-5-5`) | médio |
| advisor | agente `gabinete-digilex:advisor`, somente leitura | Claude Opus 5.5 (`claude-opus-5-5`) | alto |
| mecânico | agente `gabinete-digilex:executor` | Claude Haiku 5.5 (`claude-haiku-5-5`) | alto |
| prosa final | agente `humanizar-digilex:revisor-de-prosa`, da skill `humanizer` | Claude Opus 5.5 (`claude-opus-5-5`) | baixo |

Chame o agente pelo nome e passe o modelo na chamada; o esforço vem da definição do agente em `agents/`. Instrução do usuário no ambiente prevalece sobre esta tabela.

A fase final de prosa de `./fase-final-de-prosa.md` vai ao agente da linha "prosa final": o pedido leva o texto delimitado e a regra do gênero, e o agente devolve só o texto final. O texto do modelo aprovado não entra no pedido. Sem o agente ou sem o modelo, a conversa principal faz a fase.
