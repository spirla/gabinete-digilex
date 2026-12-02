# Fontes do vault

Onde o gabinete procura material jurídico, em que ordem, como consulta sem estourar a sessão e como grava o que conferiu. A regra que governa tudo isto é a regra 8 de `./nucleo-do-gabinete.md`: sem fonte localizada, o ponto fica `#a-verificar` e não vira afirmação.

## Ordem de consulta

Procure primeiro no acervo pertinente, confirme a fonte encontrada e complemente na fonte oficial quando faltar texto, atualidade ou contexto. Use esta prioridade sem ler arquivos enormes de ponta a ponta:

1. **Catálogos conferidos da matéria.** As pastas `biblioteca-modelos/<matéria>/pesquisas/` reúnem catálogos de julgados e arquivos de súmulas conferidas. Confira a entrada pertinente e seu registro de fonte; texto já conferido pode ser reutilizado, mas sua aplicação e atualidade exigem avaliação própria. Autorização de citação segue apenas a regra 8 de `./nucleo-do-gabinete.md`.
2. **Pesquisas por tema.** Arquivos `pesquisa-*.md` registram fundamentos, divergências e pendências. Não trate `#a-verificar` ou hipótese de pesquisa como orientação validada.
3. **Legislação.** `legislacao/` contém os diplomas coletados. Verifique redação aplicável e alterações; se faltar a norma necessária, confira a fonte oficial pela regra 2 do núcleo. `gabinete-coletar-norma` atende à coleta ou manutenção do acervo abrangida pelo pedido.
4. **Jurisprudência.** `jurisprudencia/` é o acervo de referência do gabinete, incluindo fichas curadas e corpus DoD. `03 - Cartórios/jurisprudencia/` é acervo de estudo e só complementa a pesquisa quando pertinente ao tema; a natureza da nota deve ficar clara.
5. **Doutrina pessoal.** `doutrina-pessoal/` registra posição do magistrado e remissões; não substitui texto normativo ou judicial.
6. **Fonte externa oficial.** Portal do tribunal, texto legal, Diário Oficial ou órgão emissor competente. Consulte para suprir lacunas e verificar questões atuais, sem refazer pesquisa já suficiente no acervo.

O corpus do DoD ajuda a localizar decisões e compreender a controvérsia. Campos `tese`, `resumo` e `citacao` são dados de busca cuja origem e exatidão precisam ser conferidas no registro; não presuma que os três sejam verbatim judicial. Abra o arquivo indicado para distinguir transcrição, resumo editorial e comentário. Só atribua palavras ao tribunal se o trecho tiver sido identificado e conferido como texto dele. Para transcrever ementa integral, localize a ementa integral; resumo não a substitui. Preserve a distinção entre acórdão, enunciado, tese qualificada e comentário.

Ausência de trecho no resultado da busca não prova ausência de tema no vault. A localização estruturada do corpus é `jurisprudencia/_metadados-jurisprudencia.jsonl`, com os caminhos exatos das fichas.

## Fonte inacessível

Se a busca pertinente não chegar ao texto, o trabalho não para: ele passa a declarar o buraco. Isto vale para os dois casos que se parecem e são distintos — o portal oficial fora do ar, indisponível ou respondendo erro, e a norma que simplesmente não foi localizada na fonte, seja porque a URL mudou, seja porque o diploma não está onde se supunha.

O ponto que dependia daquele texto recebe `#a-verificar`, e o `#a-verificar` vem acompanhado de duas coisas: a URL oficial tentada, escrita por extenso, e o próximo passo concreto — repetir a consulta ao portal, pedir o texto ao magistrado, ou, quando o pedido abranger coleta, corrigir a URL oficial no manifesto do parser. Marca sem URL e sem próximo passo vira dívida anônima: seis meses depois ninguém sabe se a fonte caiu naquele dia ou se o dispositivo não existe.

Na análise, explicite a limitação daquele dispositivo. Em minuta, fonte decisiva não conferida impede apresentar como final o ponto dependente; conclua os pontos independentes e informe o impedimento no chat, pela regra 7 do núcleo. Não coloque marcadores de pesquisa na peça nem entregue fundamento sem lastro como validado. O aviso é do dispositivo, não do documento inteiro: dizer que a peça toda está sem lastro esconde qual parágrafo confere e qual não, e é justamente essa distinção que o magistrado precisa para decidir se assina.

Nada se cita de memória para compensar a falta, e isto alcança a paráfrase tanto quanto a transcrição entre aspas: o texto do artigo, o número do tema, a redação da súmula e os requisitos do instituto são todos afirmação jurídica sob a regra 8 de `./nucleo-do-gabinete.md`. A lembrança do dispositivo é o que mais se parece com o dispositivo, e por isso é a forma de fonte inventada que passa despercebida por quem já conhece o instituto. Também não se substitui a fonte oficial indisponível por sítio de notícias jurídicas, resumo de escritório ou compilação de terceiro achada na hora — o nível 6 da ordem acima é o portal oficial, e não "qualquer coisa que responda". O corpus DoD pode continuar servindo à localização e ao estudo, mas uma síntese editorial não se converte em fonte primária pela indisponibilidade do portal. Trecho judicial previamente conferido no acervo conserva seu valor, com sua proveniência identificada.

## Como consultar o catálogo

Nunca leitura integral: o catálogo de mandado de segurança tem 1.553 linhas e cerca de 303 KB, e uma leitura completa por rodada consome a sessão inteira sem devolver nada que a busca não devolvesse.

Cada seção `###` do catálogo é uma entrada. Procure com `rg` pelo número exato de processo, de súmula ou de tema, ou pelos termos da ementa e seus sinônimos. Localizada a entrada, lê-se o trecho em volta dela no arquivo e transcreve-se o verbatim que interessa: o hit da busca localiza, mas quem se cita é o texto do catálogo.

## Formato de gravação

No catálogo, entrada nova é uma seção `### <classe e número>` seguida de `**Dados:**` com relator, órgão julgador, datas de julgamento e publicação, `**Fonte:**` com o endereço oficial de onde o texto foi lido e `**Ementa integral:**` com o texto verbatim dentro de bloco cercado. Atualiza-se o campo `atualizado:` do frontmatter. Nos arquivos `sumulas-*-conferidas.md`, a gravação é uma linha de tabela: enunciado, verbatim oficial e uso no modelo.

O catálogo tem `autor: claude` no frontmatter, e acrescentar entrada não altera esse campo — a regra de autoria de `CONVENTIONS.md` §8 preserva `autor: claude` como proveniência do acervo histórico. Mudar o campo apagaria a informação de origem do arquivo inteiro por causa de um acréscimo.

## Busca dentro do vault

A busca do vault é textual, pelos arquivos e pelos MOCs: use a skill `buscar-vault` quando instalada, ou `rg` nos diretórios pertinentes. Não há índice nem busca semântica; não afirme cobertura que a busca não teve.

Faça busca progressiva pelo conceito e, quando útil, por sinônimos, dispositivo ou identificador. Consulta pontual pede poucos resultados pertinentes; levantamento amplo expande por cobertura enquanto surgirem fontes novas ou permanecer lacuna material, sem cota fixa. Um único resultado exato pode resolver a consulta; muitos semelhantes podem ser irrelevantes.

Abra os arquivos dos achados relevantes. Para identificador raro, nome próprio, expressão literal ou confirmação de ausência, complemente com `rg` nos diretórios pertinentes e no arquivo de metadados do corpus. Normalize Unicode NFC em comparação automatizada de nomes e caminhos no macOS. Resultados vazios não autorizam concluir que o vault não tem o assunto antes das buscas complementares.

Delimite a cobertura efetivamente consultada; ausência de resultado não prova ausência no acervo. Informe essa limitação apenas se afetar o resultado, fora do texto da peça.

Catálogos se consultam por entrada; comentários, pelo arquivo indicado no resultado. Evite impressão integral de corpus, PDFs ou catálogos enormes. Importação é operação de manutenção: use a rotina instalada e autorizada quando necessárias, sem disparar carga geral apenas porque uma consulta retornou vazia.

`/pesquisa-jurisprudencia` voltada a calendário de estudo de cartórios não substitui busca temática do gabinete. `/importar-jurisprudencia` importa arquivos já recebidos; não pesquisa decisões novas.

## Controle de qualidade que já existe

Use rotinas instaladas de conferência quando aplicáveis ao objeto e à matéria. `/conferir-modelo` pode ter escopo de mandado de segurança; confirme esse alcance antes de usá-la. `/blindar` e `/arguir` só entram se disponíveis e se o pedido comportar a revisão correspondente. Não transforme comando ausente em bloqueio nem acrescente painel de revisão por rotina. Na ausência de rotina compatível, confira diretamente fontes, estrutura, hipótese de uso e saídas conforme `gabinete-criar-modelo`.

## Manutenção da biblioteca de modelos

Quando o pedido for alterar modelo ou gerador, e não minutar, valem os invariantes da biblioteca. Os arquivos `.js` do gerador são a fonte de verdade do texto; a saída do vault e do gabinete fica em `.docx` e a base `assessores-ia/` contém somente `.md` nas pastas de modelos. Antes de regenerar modelo que possa ter sido editado à mão no vault, lê-se o DOCX existente e incorporam-se ao código as alterações que devam sobreviver. Modelo novo não substitui nem renomeia modelo existente sem autorização expressa, e pedido que atinge um modelo regenera só aquele modelo — regeneração geral por conveniência apaga edição alheia. A sintaxe do gerador se valida antes de executar, e a regeneração restrita à base `assessores-ia/` usa `MODELOS_MARKDOWN_ONLY=1`, sem recriar DOCX dentro de `assessores-ia/`. Depois de alterar a biblioteca, atualize os índices atingidos como parte dessa manutenção, sem bloquear tarefa jurídica independente. O versionamento commita apenas os arquivos do pedido.

Depois de alterar os modelos publicados, reconcilie o MOC da matéria com `python3 plugin-gabinete/scripts/atualizar_mocs_modelos.py --materia <slug> --write`, a partir de `GABINETE_ROOT` (ver `./raiz-do-gabinete.md`), e confira novamente sem `--write`. O slug é o nome da pasta da biblioteca. O script lê os Markdown dos três gêneros, confere os pares DOCX pelos nomes normalizados em NFC e preserva literalmente as hipóteses e marcas publicadas. Falha de leitura, metadado ou par divergente impede a regravação dos MOCs solicitados; resolva o impedimento antes de declarar o índice atualizado. Mudança de família exige conferir também a distinção pertinente na referência de matéria e no `AGENTS.md`. Ao abrir matéria nova, acrescente sua associação em `MATERIAS` no script. O MOC é saída gerada; o texto do modelo e a aprovação continuam nas fontes e controles próprios.

### Sincronização do gerador e publicação dos modelos

O vault de trabalho do Mac e a cópia no OneDrive da Justiça são destinos separados. Antes de atualizar o gerador da nuvem, compare os fontes correspondentes e reconcilie alterações do Windows com a fonte local. Para sincronizar só o gerador, envie os fontes alterados e suas dependências do próprio gerador. Baixe e confira os arquivos na nuvem. Regenerar, publicar e retirar modelos são etapas separadas e seguem o escopo pedido.

Nas pastas de modelos usadas pelo Gabinete e pela Secretaria, publique somente os DOCX ativos previstos para cada destino. `AGENTS.md`, Markdown, arquivos de configuração e dados auxiliares ficam no vault. Use as propriedades internas dos DOCX para os metadados dos modelos. Ao limpar, confronte primeiro os arquivos com o catálogo atual. Minutas sem correspondente, inclusive contribuições manuais, vão para a área de revisão indicada pelo magistrado, fora das pastas ativas. Modelos substituídos ou retirados seguem a destinação já decidida por ele. Confira o resultado na nuvem depois de publicar ou limpar.

### Fallback de caminhos no Windows

Os caminhos das pastas do Gabinete e da Secretaria em cada sistema estão em `../skills/orientacoes-judiciais/SKILL.md`, `## Dados locais`. Confira as raízes existentes antes de copiar; não crie a árvore `Library/CloudStorage` no Windows.

Preserve as regras de matéria, gênero e nome dos publicadores: os caminhos relativos estão em `<matéria>/_gerador/alvos-sync.json`, derivados de `_comum/alvos-sync.js`. Sincronize somente os modelos abrangidos pelo pedido. Se o script de shell não estiver disponível ou executar uma sincronização mais ampla, copie os alvos identificados com Node.js ou PowerShell nativo, sem limpeza geral. Confira a igualdade dos bytes ou do SHA256 entre origem e cada destino. A gravação na pasta local do OneDrive confirma a cópia local; não prova que o serviço já concluiu o envio à nuvem.

O Git é uma etapa independente. Se o `.git` compartilhado apontar para diretório exclusivo do Mac, procure um repositório local válido e confira sua identidade antes de usá-lo. Sem repositório local, preserve o gitfile e os arquivos, conclua as demais etapas autorizadas e informe o commit pendente com o caminho indisponível. Não inicialize outro histórico nem altere o gitfile sincronizado para contornar a ausência. A indisponibilidade do Git não impede a sincronização autorizada das pastas existentes.
