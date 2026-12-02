# Fase final de prosa

As skills deste plugin que entregam texto encerram o trabalho por esta fase, separada da redação e das conferências. A regra geral de prosa está na skill `humanizer`; este plugin guarda a regra do gênero.

## Quando roda

Depois do trabalho da skill e das conferências próprias do gênero, antes de entregar o texto ou gerar o Word pedido. Na peça decisória, só a sentença de mérito completa passa por ela, depois da `### Ordem separada de revisão após a redação` de `../skills/gabinete-escrever-prosa/SKILL.md`; despacho, decisão e sentença homologatória ou extintiva, não.

## Sobre o quê

Só a prosa nova que a IA escreveu na tarefa. Ficam fora a citação literal, a transcrição de prova, norma ou julgado, o texto do modelo, inclusive complementar ou adaptado, o da minuta do assessor, ainda que corrigido, e as fórmulas e o fecho preservados conforme `./voz-e-formato.md`, `## Preservação do texto do modelo`.

## Como dispara

Acione a skill `humanizer` (ou `humanizer:humanizer`) no modo de etapa final de outra tarefa, sobre o texto delimitado acima. Se a skill não puder ser invocada, leia o `SKILL.md` instalado dela em `~/.claude/skills/humanizer/`, `~/.codex/skills/humanizer/` ou `~/.cursor/skills/humanizer/` e siga-o. A fase integra a entrega e não pede novo comando.

## Sem a humanizer

Se a skill não estiver instalada, pare e avise. Não entregue o texto como revisado.

## O que prevalece

A regra do gênero prevalece sobre a regra geral. Permanecem como estão a negativa que fixa falta de prova, ônus ou limite jurídico, o termo técnico e as escolhas já feitas pelo magistrado.
