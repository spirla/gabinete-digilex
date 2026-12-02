---
name: gabinete-pesquisar-tema
description: >-
  Use para pesquisa jurídica temática que deva ficar gravada no acervo: parte do vault, completa em fonte oficial e grava nota citada na pasta de pesquisas da matéria. Se o pedido incluir modelo, continua em gabinete-criar-modelo na mesma tarefa.
---

# Pesquisar um tema

Responda ao recorte autorizado com fontes verificáveis e grave a pesquisa no acervo. Aplique `../../referencias/nucleo-do-gabinete.md` e `../../referencias/fontes-do-vault.md`.

## Conferir o acervo

Parta da fonte exata já disponível ou faça busca progressiva no acervo pertinente. Leia os achados úteis; amplie por lacuna material ou evidência nova. A busca instalada, seus parâmetros e o fallback local seguem a referência de fontes, sem leitura integral de catálogos ou quantidade fixa de resultados.

Reaproveite pesquisa suficiente e complete o que faltar de texto, aplicação, atualidade ou contexto. A cobertura existente não gera entrega intermediária. Norma necessária ausente do vault é conferida na fonte oficial pela regra 2 do núcleo; arquivamento do diploma, quando incluído no pedido, segue `../gabinete-coletar-norma/SKILL.md`.

## Fontes oficiais

Use a fonte primária competente: tribunal, Planalto, Diário Oficial, CNJ, CJF ou órgão emissor pertinente. Registre endereço exato, informação confirmada e data de consulta. O corpus DoD pode localizar e esclarecer; não substitui texto judicial atribuído ao tribunal.

Transcreva quando a redação literal importar; nos demais casos, faça paráfrase fiel com fonte. Questão essencial não conferida fica `#a-verificar`, delimitada no ponto afetado. Conclua os pontos independentes e não repita busca sem ganho.

## Gravar e entregar

Grave `biblioteca-modelos/<matéria>/pesquisas/pesquisa-<slug>.md`, usando matéria existente pertinente. Frontmatter conforme `CONVENTIONS.md`: `tipo: pesquisa`, `titulo`, `dominio: nucleo`, `tags`, `criado`, `atualizado`, `status: rascunho` e `fontes`. Não acrescente autoria em nota nova; preserve a histórica nas existentes.

Apresente pergunta, conclusão e análise por questões, com fontes junto das afirmações. Inclua divergências, limitações e efeito sobre modelo apenas quando pertinentes. Use `../gabinete-escrever-prosa/SKILL.md` e `../../referencias/voz-e-formato.md`, `## Escrita por produto`. Novas ementas e súmulas conferidas seguem `../../referencias/fontes-do-vault.md`, `## Formato de gravação`.

Pesquisa não exige abrir gerador ou biblioteca nova. Tema de gabinete pode exigir apenas a subpasta `pesquisas/`; matéria nova usa o destino autorizado. Tema de estudo em `03 - Cartórios/pesquisas/` segue o template `99 - Sistema/templates/pesquisa-deep.md` e a convenção daquele destino.

Antes de gravar a versão final da nota e de entregar, execute `../../referencias/fase-final-de-prosa.md`.

Entregue o caminho e a conclusão principal, com pendências materiais. Se o pedido também incluir modelo, continue em `../gabinete-criar-modelo/SKILL.md` na mesma tarefa, aproveitando a pesquisa.
