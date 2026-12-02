# Mapa de matérias

Oito matérias, oito referências e três gêneros de publicação: `SENTENÇAS/`, `DECISÕES/` e `DESPACHOS/`. Este arquivo diz qual referência abrir; a existência e o conteúdo atual de cada gênero são lidos do diretório, sem fotografia histórica de quantidades.

Consulte a referência da matéria quando o pedido depender de seu rito, acervo ou modelo. Ela define as distinções locais; as referências transversais entram pelo problema concreto. Fonte exata já disponível pode ser aberta diretamente. O alcance da seleção e da busca está em `../skills/gabinete-pje-preparar/referencias/fontes-de-modelos.md`.

| Matéria | Referência | Pasta de modelos | Pasta do assessor |
|---|---|---|---|
| Mandado de segurança | `../skills/orientacoes-judiciais/referencias/materia-mandado-de-seguranca.md` | `biblioteca-modelos/mandados-de-seguranca/` | `assessores-ia/MANDADOS DE SEGURANÇA/` |
| Previdenciário (rito comum) | `../skills/orientacoes-judiciais/referencias/materia-previdenciario.md` | `biblioteca-modelos/previdenciario/` | `assessores-ia/PREVIDENCIÁRIO/` |
| Criminal | `../skills/orientacoes-judiciais/referencias/materia-criminal.md` | `biblioteca-modelos/criminal/` | `assessores-ia/CRIMINAL/` |
| Execução penal | `../skills/orientacoes-judiciais/referencias/materia-execucao-penal.md` | `biblioteca-modelos/execucao-penal/` | `assessores-ia/EXECUÇÃO PENAL/` |
| Execução extrajudicial | `../skills/orientacoes-judiciais/referencias/materia-execucao-extrajudicial.md` | `biblioteca-modelos/execucao-extrajudicial/` | `assessores-ia/EXECUÇÃO EXTRAJUDICIAL/` |
| Cumprimento de sentença | `../skills/orientacoes-judiciais/referencias/materia-cumprimento-de-sentenca.md` | `biblioteca-modelos/cumprimento-de-sentenca/` | `assessores-ia/CUMPRIMENTO DE SENTENÇA/` |
| Cível (procedimento comum) | `../skills/orientacoes-judiciais/referencias/materia-civel.md` | `biblioteca-modelos/civel/` | `assessores-ia/CÍVEL/` |
| Atos comuns (ritos cíveis) | `../skills/orientacoes-judiciais/referencias/materia-atos-comuns.md` | `biblioteca-modelos/atos-comuns/` | `assessores-ia/ATOS COMUNS/` |

Para contagem ou inventário, confira o diretório atual no recorte pedido. Para aplicar modelo conhecido, leia o arquivo e sua hipótese, sem levantamento geral.

## MOCs de roteamento

Cada matéria mantém `biblioteca-modelos/<pasta de modelos>/moc-roteamento-modelos.md`, ao lado do `AGENTS.md`. O MOC reúne os três gêneros e transcreve as hipóteses e marcas dos Markdown atuais, com link para cada arquivo. Consulte por tema e gênero, lendo as entradas pertinentes; a leitura integral do índice não é necessária. As referências de matéria explicam as distinções jurídicas; listas de famílias nelas são mapas de consulta, não inventários exaustivos.

Confira os arquivos e metadados dos candidatos usados na seleção. Se houver indício de índice desatualizado, ou pedido de conferir o próprio MOC, execute `python3 plugin-gabinete/scripts/atualizar_mocs_modelos.py --materia <slug>` a partir de `GABINETE_ROOT` (ver `./raiz-do-gabinete.md`). O slug é o nome da pasta na coluna “Pasta de modelos”. Saída 0: índice atual; 1: índice desatualizado; 2: leitura ou pareamento MD/DOCX impedido. Nos dois últimos casos, consulte diretamente os arquivos legíveis e registre o limite de acesso, sem inferir inexistência nem escolher por lista antiga. A leitura integral do candidato continua obrigatória.

A atualização após criação, renomeação, remoção ou mudança de metadados segue `./fontes-do-vault.md`, `## Manutenção da biblioteca de modelos`.

## Convenção de nome

Referência de matéria: `materia-<slug>.md`, em `../skills/orientacoes-judiciais/referencias/`, com a linha correspondente no índice de `../skills/orientacoes-judiciais/SKILL.md`. O slug é minúsculo, sem acento, com hífen no lugar do espaço. Os caminhos efetivos estão na tabela e não devem ser inferidos nem renomeados para uniformização; o gerador, os scripts de sincronização e o `AGENTS.md` apontam para eles.

A pasta do assessor usa o nome em MAIÚSCULAS, com acento e espaço, como já fazem `MANDADOS DE SEGURANÇA` e `PREVIDENCIÁRIO`. Os três nomes de uma matéria — slug da referência, slug da biblioteca e nome da pasta da matéria em `assessores-ia/` — aparecem na própria referência: nas matérias com pastas criadas, na tabela `## Onde ficam as coisas` ou no primeiro parágrafo de `## Estado`; e, nas demais referências, em `## Estado`.

## Cobertura e matéria nova

As oito matérias atuais têm pasta e gerador; cada um dos três gêneros de publicação pode estar vazio ou ter cobertura parcial. O bootstrap cria apenas pastas e estrutura preparatória: nenhum modelo, esqueleto de fundamentação ou texto jurídico nasce automaticamente. O conteúdo entra depois, por decisão do magistrado e pelo fluxo de `gabinete-criar-modelo`.

As oito matérias têm estrutura própria. O estado atual de cada modelo se lê nos arquivos e no controle de aprovação, sem presumir acervo vazio por registro histórico. No criminal, a aprovação expressa dos arquivos ativos está registrada na lista nominal da matéria, sem abranger modelos futuros. Novos conteúdos seguem `gabinete-criar-modelo`, sem repetir as decisões de abertura.

## Para abrir matéria nova

1. Verificar se o pedido já autoriza matéria própria; caso essa escolha ainda esteja aberta, confirmar com o magistrado que o tema merece matéria própria, e não uma família de modelos dentro de `../skills/orientacoes-judiciais/referencias/materia-civel.md`. A pergunta e a recomendação seguem `./metodo-de-grill.md`; quem decide é ele, pela regra 9 do núcleo.
2. Fixar os três nomes da convenção acima antes de criar qualquer pasta, porque renomear depois quebra os scripts de sincronização.
3. Rodar o bootstrap, que cria as pastas e a estrutura preparatória.
4. Preencher o `AGENTS.md` da matéria com estrutura de seções, convenção de nome de arquivo e particularidades de custas, honorários e reexame necessário da matéria; as fórmulas comuns de gratuidade e sucumbência estão na regra 13 do núcleo, e o fecho é comum. É o `AGENTS.md` que passa a mandar sobre a matéria; a referência do plugin descreve, não substitui.
5. Conferir a legislação necessária ao primeiro modelo pela regra 2 do núcleo; coletar ao vault quando a manutenção do acervo estiver no alcance pedido.
6. Criar a referência `materia-<slug>.md` em `skills/orientacoes-judiciais/referencias/`, acrescentar a linha nesta tabela e conferir com `python3 scripts/checar_plugin.py`.

Enquanto os passos 3 a 6 não se completarem, a matéria permanece sem acervo próprio. Isso não bloqueia a peça do caso: aplique `./contrato-caso.md`, `## Sem modelo suficiente`, sem abrir matéria ou criar modelo reutilizável por rotina.
