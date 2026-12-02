---
name: gabinete-auditar-modelos
description: >-
  Use para auditar a prosa da biblioteca de modelos de uma matéria contra os critérios de redação, trabalhando nos geradores; somente leitura, salvo pedido de correção. Um modelo ou trecho é gabinete-escrever-prosa dentro de gabinete-criar-modelo; minuta de processo é gabinete-revisar-minuta.
---

# Auditar a prosa dos modelos

Audite o recorte pedido, em somente leitura por padrão. Pedido de corrigir ou adequar autoriza as mudanças demonstráveis nesse recorte; aprovação de uso não equivale a autorização de edição. Aplique `../../referencias/nucleo-do-gabinete.md` e `../gabinete-escrever-prosa/SKILL.md`.

## Ler a fonte e localizar defeitos

Trabalhe nos geradores da matéria (`_gerador/`), começando pelos blocos comuns quando o alcance justificar. Leia cada bloco no contexto; o mesmo texto reutilizado não exige uma auditoria por saída. A cobertura acompanha o pedido e pode ser organizada por família, sem limite artificial de uma matéria por tarefa.

Use `../../scripts/auditar_prosa.py <diretório-do-gerador> [--json]` quando a varredura ajudar a localizar a prosa. `BLOQUEIO` sinaliza veto lexical; `EXAME` é candidato a leitura, não defeito comprovado. Código 1 pode sinalizar achado. Arquivo com prosa não extraída exige leitura direta; alcance zero de módulo comum pode significar uso por `require`.

A leitura material segue `./referencias/leitura-material.md`. O defeito geral de frase, léxico, cadência ou pontuação se confere pelo catálogo da skill `humanizer`; a regra do gênero, por `../gabinete-escrever-prosa/SKILL.md`. Confirme o defeito no texto, sem corrigir por contagem de palavras, preferência pessoal ou número de alertas. Transcrições ficam intactas; se o gerador as trata como prosa própria, a correção autorizada pode ajustar o emissor para `q()`, preservando o conteúdo.

## O que sobe ao magistrado

Entregue achado com localização, trecho, problema demonstrado, proposta concreta e alcance. Alteração equivalente já autorizada prossegue. Mudança de sentido jurídico ou divergência que exija escolha ainda aberta segue `../../referencias/metodo-de-grill.md`; não reabra decisões já dadas.

## Corrigir e entregar

Com edição autorizada, aplique `../gabinete-criar-modelo/SKILL.md`. Bloco compartilhado exige conferir o conjunto de modelos que ele afeta, inclusive edições manuais antes de regenerar; sincronização depende do alcance autorizado. Marca de aprovação não prova que o novo conteúdo foi revisado.

Confira os trechos e saídas afetados, com testes ou nova varredura quando houver alteração pertinente. Em somente leitura, entregue achados no chat ou no destino pedido. Registro em `_auditorias/` cabe quando servir à continuidade da manutenção, sem relatório paralelo obrigatório. Se nada material for encontrado, diga isso sem fabricar correções.

A redação proposta nos achados e a correção autorizada passam por `../../referencias/fase-final-de-prosa.md` antes da entrega.
