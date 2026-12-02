---
name: gabinete-coletar-norma
description: >-
  Use para coletar, atualizar ou inventariar a base normativa quando o pedido abranger manutenção do acervo. Norma necessária a minuta ou consulta pode ser conferida diretamente na fonte oficial, sem acionar esta coleta por rotina. Coleta o texto da fonte oficial, valida a nota e retoma automaticamente a tarefa que originou a coleta.
---

# Coletar norma para o vault

Colete apenas o diploma ou lote abrangido pelo pedido. Reaproveite a autorização existente; a conferência de norma para uma peça, por si só, não exige arquivamento no acervo. Aplique `../../referencias/nucleo-do-gabinete.md` e `../../referencias/fontes-do-vault.md`.

## Conferir a necessidade

Verifique o diploma em `legislacao/`, por identificador ou busca disponível. Se o texto e a variante temporal já forem suficientes, retome automaticamente a tarefa original. Atualize somente quando houver necessidade demonstrada.

Para inventário amplo autorizado, use `legislacao/_parser/inventario.py --min 1 --sondar`, que sonda URLs sem gravar. Ele só encontra Lei, Lei Complementar, Decreto e Decreto-Lei citados nos geradores; não cobre normas apenas nos autos nem resoluções, portarias, provimentos ou medidas provisórias.

## Coletar e conferir

Leia `legislacao/_parser/README.md` para a fonte e o schema. Para diploma isolado, cadastre a URL oficial em `diplomas.json` e execute `python3 extrair.py <trecho-do-slug>` na pasta do parser. `inventario.py --adicionar` grava todas as faltantes resolvidas pela sondagem; use somente com autorização para esse lote.

Confira os campos da entrada antes da extração:

- `min_marcacoes: 1` conserva a guarda de histórico. Use `0` somente para ato de tribunal ainda não alterado ou fonte PDF sem marcação de riscado, registrando o motivo.
- `materia` recebe classificação válida; `a-classificar` cai em destino inadequado.
- `pasta` é opcional para agrupamento por origem ou uso, como `cnj-cjf/`; o inventariante não a preenche.

Na nota gerada, confira URL oficial em `fontes`, variante temporal, `marcacoes_historico`, `trechos_revogados_preservados` e a preservação de redação revogada como `~~riscado~~`. Corrija cadastro ou parser, nunca a saída gerada à mão. Fonte essencial inacessível segue a seção correspondente da referência de fontes, sem substituição por memória.

## Retomar ou entregar

Validada a nota, retome automaticamente o trabalho já autorizado. Se coleta for o pedido principal, entregue caminho e fonte oficial; se for apoio, integre essa informação à entrega principal, sem rodada intermediária. Análise ou comentário ficam em nota própria ligada ao diploma.
