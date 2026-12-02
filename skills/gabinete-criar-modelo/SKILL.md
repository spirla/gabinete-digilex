---
name: gabinete-criar-modelo
description: >-
  Use para criar, alterar, renomear, regenerar ou sincronizar modelo reusável, ou abrir matéria nova. Trabalha no gerador, gera só o alvo e confere as saídas. Pesquisa temática prévia é gabinete-pesquisar-tema, que continua aqui na mesma tarefa.
---

# Criar e manter modelo

Altere somente o modelo e o conteúdo abrangidos pelo pedido. Esta modalidade pode modificar blocos padrão quando isso estiver autorizado; a adaptação de uma peça concreta não concede essa autorização. Aplique `../../referencias/nucleo-do-gabinete.md` e `../../referencias/fontes-do-vault.md`, `## Manutenção da biblioteca de modelos`.

## Preparar a alteração

Leia a peça fornecida, se houver, o `AGENTS.md`, a referência da matéria e a parte pertinente do gerador. Localize blocos reutilizáveis e confirme nome, hipótese e destino pela convenção existente. Preserve alterações manuais e concorrentes antes de regenerar. Na manutenção cível, previdenciária e de mandado de segurança, aplique também `../orientacoes-judiciais/referencias/regras-dos-modelos.md`.

Use `../gabinete-escrever-prosa/SKILL.md` para prosa própria e `../../referencias/voz-e-formato.md` para campos e formato. Pedido de dano moral aciona `../orientacoes-judiciais/referencias/composicao-danos-morais.md`. Resolva as lacunas de fonte por `../../referencias/fontes-do-vault.md`; dúvida judicial ou estrutural que ainda altere o modelo aciona `./referencias/grill-de-modelo.md`. Autorização já suficiente é executada, sem nova aprovação.

## Modo sem documento

Antes de redigir, confira fontes que sustentem o tema, a condição de uso e as consequências jurídicas. `AGENTS.md` e pastas vazias fornecem estrutura, não fundamento. Se faltar lastro, complete a pesquisa necessária por `../gabinete-pesquisar-tema/SKILL.md` e prossiga no mesmo pedido.

Mantenha cada afirmação decisiva ligada ao arquivo e trecho que a sustenta, inclusive paráfrases e fecho processual. Use mapa interno somente quando o volume dificultar essa conferência. Afirmação ainda sem fonte fica pendente, sem parágrafo genérico substitutivo.

## A marca de origem

Ao redigir o caso concreto do modelo, abra `../gabinete-escrever-prosa/SKILL.md`, `## Redigir e conferir o caso concreto`. A função do modelo e a distribuição entre corpo e metadados seguem `../../referencias/caso-concreto-modelos.md`, `## Extensão proporcional e função do modelo`.

Todo modelo publicado leva `hipotese`, `origem`, `aprovado` e `relatorio` na fonte de geração e no Markdown efetivo. `hipotese` define gatilho, alternativas, exclusões e modelo vizinho, com remissão às fórmulas do núcleo pertinentes. `relatorio` segue `../../referencias/relatorio-descritivo.md`, `## Cobertura e concisão proporcionais`. O gerador também grava esses campos e os aplicáveis à família em propriedades internas dos DOCX de modelo. Confira-os com `scripts/buscar_modelos.py --inspect`, conforme `## Disponibilidade e leitura de DOCX` em `../gabinete-pje-preparar/referencias/fontes-de-modelos.md`. Eles orientam o preenchimento e ficam fora da peça final.

Sem documento, use `origem: 'sem-documento'` e `aprovado: false`, salvo decisão expressa aplicável. Registre autorização de uso e aprovação editorial pelo mecanismo da matéria; nenhuma delas prova revisão técnica. Aprovação de conjunto identifica os arquivos atuais, sem abranger modelos futuros. A próxima regeneração deve conservar o estado e a origem, inclusive nos geradores legados com controle separado.

## Gerar e conferir

Antes de gerar os alvos, execute `../../referencias/fase-final-de-prosa.md` sobre a prosa nova ou alterada do modelo.

Edite a fonte de geração e confira a sintaxe (`node --check` nos geradores JavaScript). Leia as opções do gerador e execute somente os alvos atingidos; `_gerador/gerar.sh` pode regenerar e sincronizar toda a base e não serve como atalho. Não suponha nomes ou filtros comuns a todas as matérias.

Confira as saídas DOCX e Markdown: conteúdo, estrutura, hipótese, dispositivo, campos e metadados. `MODELOS_MARKDOWN_ONLY=1` cabe quando só o Markdown precisa ser corrigido e o DOCX já foi conferido; não substitui a primeira conferência do Word. Em sincronização, ausência de DOCX-fonte que aborte limpeza é proteção contra remoção indevida, não motivo para forçar o script.

Sincronize somente destinos autorizados, após conferir os arquivos. Atualize o MOC e as rotas atingidas conforme a referência de manutenção. Repita apenas as verificações afetadas por correção ou falha concreta.

## Renomear ou abrir matéria

Renomeação autorizada: reconcilie edições manuais, atualize a fonte, gere e confira o novo nome antes de retirar os antigos identificados, mantendo cópia recuperável. Sem limpeza geral de destinos.

Matéria nova segue `../../referencias/mapa-de-materias.md`, `## Para abrir matéria nova`. O `../../scripts/bootstrap_materia.py` cria apenas a estrutura; passe o caminho absoluto do vault como terceiro argumento, inclusive ao executar a cópia instalada do plugin; autorização para abri-la não fornece fundamento jurídico nem aprova modelos. Reaproveite a autorização atual e conclua o primeiro modelo quando incluído no pedido.

## Entregar

Entregue os caminhos efetivos, as alterações materiais, a conferência realizada e o estado de aprovação. Informe eventual destino ainda não sincronizado. Achados de melhoria fora do pedido seguem `../../referencias/refinamento-de-modelos.md`, sem ampliar a alteração em curso.

## Sincronização entre máquinas

- Antes de alterar ou sincronizar fontes, compare o gerador do Vault do Mac com a versão efetiva na nuvem da Justiça. Preserve edições concorrentes e reconcilie conflitos pelo conteúdo, sem decidir apenas pelo nome ou pela data.
- A cópia local do OneDrive não prova o envio. Confira a nuvem por leitura independente. Use `_comum/alvos-sync.js` e as rotinas de cada matéria para identificar os destinos do Gabinete e da Secretaria.
- Gere e valide no SSD, fora do Vault e do OneDrive. Confira o texto, a estrutura, as propriedades internas e o Markdown correspondente antes de publicar; para DOCX do SharePoint, compare as partes substantivas e os metadados de interesse, pois o serviço pode alterar o pacote.
- Nas pastas ativas dos assessores mantenha apenas modelos atuais destinados a cada setor. Encaminhe os documentos sem correspondente no gerador à área de revisão combinada; preserve fora das pastas ativas o que depender de decisão. Exclusões de arquivos do magistrado dependem do sim dele. Não infira exclusão a partir de nome semelhante.
- A sincronização do código do gerador, a publicação dos Word e a atualização das instalações do plugin são etapas distintas. Respeite a pausa de publicação e informe resultados parciais. Os metadados internos não aparecem no corpo, mas só são lidos por ferramentas que inspecionem as propriedades.
- Confirme a versão e as edições antes de reinstalar o plugin; valide os pacotes de cada host e confira a nuvem e as instalações. Uma sessão aberta pode exigir recarga.

