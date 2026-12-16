# Mudanças

## 3.17.1 — 2026-12-16

- O Codex passa a usar o GPT-6.3 Astra no perfil de redação, com o mesmo esforço médio.

## 3.17.0 — 2026-12-15

- As rotinas aproveitam cada correção na conferência da entrega. Para falhas reproduzíveis ou pedidos de melhoria, `refinar-juridico` compara a solução com a versão anterior em casos fictícios. O uso comum dispensa comandos, testes e relatos adicionais.

## 3.16.2 — 2026-12-14

- `skills/orientacoes-judiciais/referencias/regras-dos-modelos.md`, `## Caixa, títulos e numeração`: os nomes de ações, procedimentos e fases processuais no corpo ("cumprimento de sentença", "embargos à execução", "ação penal") passam a ficar em caixa normal, com inicial maiúscula só no início da frase, salvo em ementa, nome de modelo e campo a preencher (Rafael, 14/12/2026). A biblioteca de modelos aplica a regra na geração (`_comum/numeracao-paragrafos.js`).

## 3.16.1 — 2026-12-14

- `referencias/fontes-de-modelos.md` ganha `## Metadados e escolha na família`: onde ficam os metadados do modelo (frontmatter do Markdown e propriedades personalizadas do Word, com os campos longos fracionados), quais são, e a escolha entre modelos irmãos pela `hipotese` e pelo `quando_nao_usar` de cada um, inclusive nas pastas que servem a mais de uma matéria. `minutar`, `minutar-criminal`, `revisar-minuta` e `preparar-audiencia-rural` remetem a ela.
- `scripts/buscar_modelos.py --inspect` passa a ler a propriedade `quando_nao_usar` do Word, que antes descartava; o teste cobre o campo.
- A execução contra devedor privado passa a ter pasta única, `assessores-ia/EXECUÇÃO/`, comum à execução de título extrajudicial e ao cumprimento de sentença; `referencias/mapa-de-materias.md` e a referência da matéria apontam para ela.
- `referencias/metodo-de-grill.md`: na revisão, o grill começa automaticamente quando há ponto para o magistrado decidir, com template próprio (explicação, solução do assessor, recomendação); recomendação de manter a solução do assessor humano não vira pergunta; a resposta tem de chegar ao texto da peça antes de o grill terminar.

## 3.16.0 — 2026-12-11

- Entram três skills de mapa de provas, opcionais: usam-se a pedido do magistrado ou quando a prova é extensa ou está em confronto, e autos simples seguem sem mapa. `mapa-de-provas` é a comum; `mapa-de-provas-criminal` e `mapa-de-provas-rural` são camadas sobre ela, como `minutar-criminal` é de `minutar`.
- A comum monta a base de prova do processo em quatro camadas (fonte, enunciado, fato, versão e desfecho), com inventário de todos os documentos e trecho literal com página em cada enunciado, e entrega a vista em HTML e o quadro de desfechos: o que cada um exige, tem e falta, o elo fraco com o motivo e as pendências.
- O cálculo não dá grau a prova. Devolve o estado do fato (`sem_prova`, `nao_contestado`, `controvertido`) e os dados objetivos por extenso: origens independentes, fase em que a prova foi colhida, número de inferências, objeção pendente. A leitura está em `skills/mapa-de-provas/referencias/estado-e-dados.md`.
- O ponto controvertido vai ao magistrado em pergunta, um por vez, no cível e no criminal: o ponto, o que apoia, o que contraria, o que os autos não respondem, opções e recomendação identificada como proposta. A resposta entra no fato em `valoracao`, e o mapa é recalculado.
- A criminal traz as travas dos arts. 155, 158 e 197 do CPP e do art. 4º, § 16, da Lei 12.850/2013, o aviso do art. 226 do CPP e os desfechos pelo art. 386, em `referencias/travas-penais.md`.
- A rural segue o modelo de segurado especial do magistrado: cada fonte é classificada como prova material ou pessoal pelo conteúdo, com os anos que cobre e em nome de quem está, e `scripts/rural.py` gera a linha do tempo do período a comprovar (material da parte, de familiar, só pessoal, sem prova e o que contraria). As regras ficam em `referencias/prova-material-e-pessoal.md`, com a fonte que o modelo cita; nenhuma é aplicada por código.
- Os scripts são Python padrão, em `skills/mapa-de-provas/scripts/` (`base.py`, `conferir_trechos.py`, `texto_dos_autos.py`, `vista.py`) e `skills/mapa-de-provas-rural/scripts/rural.py`. `scripts/test_mapa_de_provas.py` e `scripts/test_mapa_de_provas_rural.py` rodam sobre processos fictícios; o primeiro confere a base contra o cálculo do Digilex no que os dois têm em comum.
- `analisar-processo`, `minutar`, `minutar-criminal`, `preparar-audiencia`, `preparar-audiencia-rural` e `revisar-minuta` ganham uma linha que chama o mapa na condição acima.
- `checar_plugin.py`, os manifests, o README e o inventário de distribuição passam a enumerar as skills. A versão do pacote não muda.

## 3.15.0 — 2026-12-07

- Toda peça de `minutar`, `minutar-criminal`, `revisar-minuta` e `parecer` sai sempre em Word, gerado por `scripts/gerar_docx.py` a partir do texto final e anexado na interface do host sem que o magistrado peça. Fica revogada a regra "peça no chat, Word só a pedido" da 3.6.0. O chat leva só as alterações e limitações relevantes e o contrato do caso; a peça inteira não vai para ele.
- O Word grava em `Entregas/<CNJ>/<CNJ>__<TIPO>.docx`, com a versão anterior em `historico/`, e o pacote é conferido antes do anexo (ZIP válido, `word/document.xml`, `testzip()` sem erro). O gerador da biblioteca de modelos (`_gerador`, `genall.js`) não produz o Word da peça.
- `referencias/ambiente.md` e os adaptadores passam a anexar sem esperar pedido; no Claude Code, por `SendUserFile` com `display: "attach"`.
- `preparar-audiencia`, `preparar-audiencia-rural`, `relatorio-processual` e `analisar-processo` continuam com Word só a pedido.

## 3.14.0 — 2026-12-04

- O repositório passa a publicar a apostila "IA no trabalho judicial e acadêmico" em `apostila/`, com `versao.json`. A pasta fica fora dos pacotes.
- O README ganha a seção `### Apostila`: ao instalar ou atualizar o plugin, o assistente compara a versão publicada com a cópia do usuário, baixa a nova para a pasta Documentos e avisa o que mudou. `configurar-gabinete` aplica o mesmo procedimento.

## 3.13.0 — 2026-12-03

- Sai a skill `pje-preparar`, e com ela `pje_guard.py` e `case_material.py`, que só serviam à fila do PJe. O plugin deixa de operar o sistema processual: as peças continuam saindo no chat, prontas para colar. Saem também as autorizações no PJe das orientações judiciais, a coordenação do lote PJe e as remissões ao registro da fila.
- A seleção e a busca de modelos passam a `referencias/fontes-de-modelos.md`, sem a seção da biblioteca do PJe. O tratamento dos cálculos anexados passa a `referencias/contrato-caso.md`, `## Cálculos anexados e providência pós-assinatura`; o momento da conta nova fica nas orientações gerais do magistrado.
- `minutar` e `revisar-minuta` fracionam automaticamente os autos recebidos em PDF, pela regra única de `referencias/fracionamento-de-autos.md`: no máximo 10 partes, menos de 10 MB cada, PDF com menos de 100 páginas inteiro, leitura de todas as partes em ordem, conferência de cobertura e citação pela página do original. `minutar-criminal` herda a regra.
- O divisor vem embutido em `scripts/fracionar_pdfs.py`, com teste, e ganha o modo `--manter-original`, que divide um só PDF sem mover a fonte. Roda com `uv run --with pypdf`, sem `.venv` no plugin.
- `docs/avaliacao-segmentacao-pdf.md` recebe nota sobre a decisão; `referencias/orquestracao.md` deixa de dizer que PDF único não se fatia nessas duas skills.
- `checar_plugin.py` volta a reconhecer os wrappers do vault, que conservam o prefixo `gabinete-`.

## 3.12.0 — 2026-12-03

- As skills perdem o prefixo `gabinete-`, que repetia o nome do plugin no menu (`gabinete-digilex:gabinete-minutar`). Passam a `analisar-processo`, `assessor`, `auditar-modelos`, `coletar-norma`, `criar-modelo`, `escrever-prosa`, `minutar`, `minutar-criminal`, `parecer`, `pesquisar-tema`, `pje-preparar`, `preparar-audiencia`, `preparar-audiencia-rural`, `relatorio-processual` e `revisar-minuta`. `orientacoes-judiciais` continua igual.
- `gabinete-configurar` passa a `configurar-gabinete`, para não colidir com a configuração de outros plugins nos ambientes que não mostram o nome do plugin.

## 3.11.0 — 2026-12-02

- O plugin passa a se chamar `gabinete-digilex`, no manifesto de cada ambiente, no marketplace e no repositório (`spirla/gabinete-digilex`). Os agentes do Claude Code passam a `gabinete-digilex:executor` e `gabinete-digilex:advisor`.
- As skills mantêm os nomes `gabinete-*`, a raiz continua em `~/.config/gabinete/raiz` e a pasta-fonte conserva o nome `plugin-gabinete`. Quem tinha `gabinete` instalado remove o antigo e instala o novo.

## 3.10.1 — 2026-12-02

- O construtor de pacotes roda a partir de um clone do Git: `.git/` e `.gitignore` deixam de ser recusados.

## 3.10.0 — 2026-12-02

- Licença própria: MIT com uso não comercial, em `LICENSE`, que acompanha os pacotes.
- A fase final de prosa roda em agente próprio, no modelo da linha "prosa final" de cada ambiente: Opus 5.5 low no Claude Code, GPT-6.1 Sol medium no Codex e Gemini 4 Hydrogen low no Antigravity.
- README com a tabela de modelos atualizada e a seção de licença.

## 3.9.1 — 2026-12-02

- O advisor do Claude Code passa a `claude-opus-5-5`, esforço alto, para funcionar também no plano de assinatura básico.
- Os testes deixam de trazer números de processo; usam números fictícios.

## 3.9.0 — 2026-12-02

- Nova skill `gabinete-configurar`: registra nome completo, cargo e vara nos dados locais das orientações judiciais, define a raiz e forma o acervo do gabinete, organiza os modelos por matéria com nomes padronizados, retira dados de partes, processos e documentos e, a pedido, revisa todos os modelos em grill. `checar_plugin.py`, README e `docs/runtime-inventory.json` acompanham. A skill pergunta por caixa de opções, procura sozinha a pasta de modelos na máquina e grava o MOC dos modelos ao fim da organização.
- O pacote sai sem nome, cargo, vara nem cidade: `## Dados locais` das orientações vira lista de campos que a configuração preenche, e os roteiros de audiência usam `[CARGO]`. As orientações do magistrado passam a morar em `configuracao/orientacoes-judiciais/`, na raiz do gabinete, que prevalece sobre a pasta do pacote e não se perde nas atualizações.
- `gabinete_paths.py` lê a raiz de `~/.config/gabinete/raiz` no lugar de um caminho fixo. `buscar_modelos.py` usa a raiz configurada, aceita raiz plana e lê as fontes externas de `configuracao/fontes-de-modelos.json` ou de `--fonte`; `--vault` e `--onedrive` ficam opcionais. `bootstrap_materia.py` gera texto neutro e espelha em `${MODELOS_GABINETE_PASTA:-MODELOS}`.
- `pje_guard.py` e `atualizar_mocs_modelos.py`, que estavam vazios na fonte, voltam com o conteúdo da 3.6.0. Saem do plugin os documentos históricos de orientações e de alterações.

## 3.8.0 — 2026-12-02

- Delegação em três papéis: o redator, que é a conversa principal e revisa o próprio produto; o mecânico, para volume verificável; e o advisor, consultado só quando o redator não resolve pelas fontes um ponto que muda o resultado. O advisor lê, não grava e devolve parecer; escolha do magistrado continua indo a ele pelo grill. Sai a revisão independente delegada. Limite padrão: só a conversa principal delega, com até dois delegados ativos e sem subdelegação.
- `referencias/orquestracao.md` fica com a parte comum a todos os harnesses e remete a `referencias/ambiente.md`. Modelo e esforço de cada papel passam a `adapters/claude.md`, `codex.md`, `antigravity.md` e `cursor.md`, que ganham a seção `## Delegação`; no Cursor não há delegação. O contrato portátil de `referencias/ambiente.md` manda não delegar sem adaptador.
- `agents/revisor.md` vira `agents/advisor.md` (`claude-fable-5-2`, esforço alto, somente leitura). `agents/executor.md` segue em `claude-haiku-5-5` alto.
- Novos exemplos de agente do Codex em `codex-agents/` (`gabinete-redator`, `gabinete-advisor`, `gabinete-mecanico`). Os pacotes do Codex e do Antigravity passam a levar `agents/`, e o do Codex, `codex-agents/`.
- `gabinete-revisar-minuta`, README, `docs/ARQUITETURA.md`, `test_referencias.py` e `docs/runtime-inventory.json` acompanham.

## 3.7.0 — 2026-12-02

- Nova skill `orientacoes-judiciais`, dentro do plugin: reúne as orientações de mérito e de forma do magistrado, separadas do método. Recebe as referências de matéria (`materia-*.md`), `regras-dos-modelos.md`, `composicao-danos-morais.md`, `iniciativa-credor-execucao.md`, `bloco-seguro-desemprego.md` e a nova `pericia-medica.md` (seção que saiu de `julgamento-prova-e-onus.md`); o `SKILL.md` traz as orientações gerais (tributário, redação), as autorizações no PJe e os dados locais. O texto fica só com a orientação vigente, sem datas nem atribuições; o conteúdo jurídico não muda. Quem instala o plugin pode editar ou apagar essas orientações.
- O método aponta para a skill de orientações onde dependia dela, com a instrução de perguntar ao magistrado só o que faltar quando ela não existir. `diretrizes-gerais-modelos-civeis.md` (só remissões) e `_mapa-claude-md-2026-08-05.md` saem, com `scripts/test_mapa_regras.py`.
- Papéis unificados no método: "o magistrado" para quem decide, imperativo para o agente, "o assessor" só para quem escreveu a minuta. Saem os blocos "Goal permanente" de `gabinete-criar-modelo` e `gabinete-revisar-minuta`, a menção à vara nos agentes, no README e nos manifestos, e a matriz de modelos de `orquestracao.md`, que passa a remeter às instruções do ambiente (`AGENTS.md` ou `CLAUDE.md`). `execucao-local.md` remete o temporário às mesmas instruções.
- Testes: `test_referencias.py`, `test_formulas_superadas.py`, `test_checar_plugin.py` e `test_bootstrap_materia.py` apontam para os novos caminhos; `checar_plugin.py` reconhece a skill nova e o novo caminho das matérias nos roteadores; `bootstrap_materia.py` gera o roteiro com esse caminho; `docs/runtime-inventory.json` acompanha.

## 3.6.1 — 2026-11-26

- `skills/gabinete-preparar-audiencia/SKILL.md` volta ao texto da 3.6.0 (preparação e roteiro no chat, Word só a pedido), que um conflito de sincronização do OneDrive em 25/11/2026 havia trocado pelo da 3.5.3 na fonte.
- Roteiro novo de audiência: `skills/gabinete-preparar-audiencia/references/previdenciario-reclamatoria-trabalhista.md`, para averbação ou revisão fundada em trabalho urbano discutido em reclamação trabalhista, aplicado junto ao roteiro cível; entra na tabela de roteiros da skill e no inventário da distribuição.

## 3.6.0 — 2026-11-25

- Plugin irmão das instruções do Digilex (determinação do magistrado de 25/11/2026): a fonte passa a dizer o que o Digilex trocava nas cópias por `fork/ajustes-das-skills.mjs`, e o comportamento fica o mesmo no Claude, no Codex e no Digilex.
- Prova e fundamentação: `referencias/caso-concreto-modelos.md`, `contrato-caso.md`, `relatorio-descritivo.md`, `voz-e-formato.md` e `julgamento-prova-e-onus.md` deixam de mandar aprofundar ou desenvolver; mandam conferir o exame e complementar só o que for insuficiente ou faltar.
- Numeração: parágrafo corrido sai sem número, inclusive o que a minuta do assessor numerou (`regras-dos-modelos.md`); a enumeração do relatório e as liminares do mandado de segurança saem sem número de parágrafo.
- Word só a pedido: sentença, decisão, despacho, peça não decisória, relatório, análise e roteiro de audiência saem no chat, conferidos pela trava `gerar_docx.py --validar`; o Word sai quando o magistrado pedir e no fluxo do PJe do Codex (`voz-e-formato.md`, `## Formato da entrega` e `### A entrega do Word`). Descrições e corpo de minutar, revisar, parecer, relatório e audiências acompanham.
- Prosa: a ordem separada de revisão (`gabinete-escrever-prosa`) e a fase final (`fase-final-de-prosa.md`) rodam só em sentença de mérito completa e só sobre o texto que a IA escreveu; ficam fora o texto do modelo, inclusive complementar, e o da minuta do assessor.
- Perguntas: a forma de perguntar mora só em `metodo-de-grill.md`; `nucleo-do-gabinete.md`, `contrato-caso.md` e `gabinete-revisar-minuta` apontam para ela.
- Busca do vault: `referencias/fontes-do-vault.md` deixa de citar `vault_search`, índice, Qdrant e notas de similaridade, que saíram do vault; a busca é textual, por `buscar-vault` ou `rg`.
- `scripts/test_referencias.py` passa a conferir as regras novas e a reprovar a volta das antigas.

- Revisão e minuta (determinação do magistrado de 25/11/2026): `referencias/contrato-caso.md` compara o modelo aprovado com a minuta do assessor trecho a trecho e faz a menor alteração necessária; parágrafo presente no modelo e na minuta sai como o assessor escreveu, salvo erro que o relato nomeia; o exame das provas é conferido contra os autos e complementado só se insuficiente. `referencias/fase-final-de-prosa.md` deixa fora o texto não alterado da minuta do assessor. Na minuta e na revisão de peça decisória, `referencias/metodo-de-grill.md` e `skills/gabinete-minutar/referencias/grill-pontos-controvertidos.md` reúnem numa lista curta, com a resposta recomendada, as dúvidas que mudam o resultado, antes de redigir; sem o magistrado na conversa, a dúvida vai ao relato. As demais rotinas seguem com uma pergunta por vez.

## 3.5.3 — 2026-11-23

- Alteração mínima na minuta do assessor (determinação do magistrado de 23/11/2026): `skills/gabinete-revisar-minuta/SKILL.md` e `referencias/contrato-caso.md` passam a limitar a mudança nos acréscimos do assessor ao necessário para corrigir erro, completar o que falta ou adequar ao modelo aprovado; questão de estilo fica como o assessor escreveu, e a fase final de prosa alcança só os trechos alterados.

## 3.5.2 — 2026-11-19

- Gratuidade da pessoa natural pelo critério da Justiça Federal: as fórmulas F1 e F6 de `referencias/regras-dos-modelos.md` passam a citar "art. 98 do CPC e art. 1º, §§ 6º e 8º, da Lei nº 9.289/1996", e a regra 13 ganha o parágrafo "Critério da Justiça Federal" (presunção para renda na faixa de redução máxima do imposto de renda, prova acima dela, presunção relativa; §§ 6º a 8º incluídos pela Lei 15.498/2026). `scripts/test_formulas_superadas.py` reprova a fórmula antiga "(arts. 98 e 99, § 3º, do CPC)".
- Entram as mudanças de 19/11/2026 nas referências: `referencias/materia-execucao-penal.md` (oitava matéria, no mapa de matérias); a gratuidade e o agravo passam a ter cópia única em atos comuns, e a referência do mandado de segurança deixa de listá-los; o bloco do seguro-desemprego, aprovado por magistrado, é publicado em `atos-comuns/SENTENÇAS/`.

## 3.5.1 — 2026-11-18

- `referencias/regras-dos-modelos.md` passa a dizer que nenhum modelo usa recurso automático do Word (estilo de título ou subtítulo, lista ou marcador automático, tabulação, quebra de página, tamanho de fonte próprio), porque o texto colado no PJe perde essa formatação; o título é parágrafo comum em negrito, e a numeração é digitada. `scripts/test_formulas_superadas.py` passa a conferir os Word da biblioteca.
- O auto de adjudicação deixa de listar quem o assina; a lista está no art. 877, § 1º, do CPC.

## 3.5.0 — 2026-11-18

- As regras de forma e conteúdo da sentença, da decisão, do despacho e dos modelos passam a ter fonte única em `referencias/regras-dos-modelos.md`: metadados e aprovação, um ato por etapa, abertura e relatório, classe, chaves e campos, caixa e numeração, dispositivo e ordens, fecho, cópia, dativo, perito, gratuidade e custas (F1 a F6) e liberação de valores. `voz-e-formato.md` fica com a voz, a preservação do texto e o formato do Word; as seções que moravam lá viram remissão, com o mesmo título. As regras 13 e 14 do núcleo e as diretrizes cíveis também viram remissão.
- Decisões do magistrado de 18/11/2026 incorporadas: o dativo é nomeado pela própria decisão; perito do JEF pela Tabela V e da Justiça Federal comum pela Tabela II da Resolução CJF 305/2014; custas da exequente vencida no cumprimento contra a Fazenda pela F2; o despacho de intimação do teor da minuta do requisitório já juntada é exceção à cláusula da regra 14; na execução frustrada convivem o ato único de suspensão e arquivamento e o arquivamento após a suspensão anual.
- O `_sobre.md` de cada matéria da biblioteca passa a ser o `AGENTS.md` da pasta, com `CLAUDE.md` de uma linha ao lado; `bootstrap_materia.py` cria os dois em matéria nova.
- Novo `scripts/test_formulas_superadas.py`: reprova a volta de fórmula aposentada às referências, às skills, aos `AGENTS.md` e aos geradores.

## 3.4.1 — 2026-11-13

- O vault passa a ter uma cópia só no Mac, a do OneDrive. O fallback de `scripts/gabinete_paths.py` e a tabela de `referencias/raiz-do-gabinete.md` apontam para `~/Library/CloudStorage/OneDrive/Rafa`s Second Brain/02 - Magistratura`.

## 3.4.0 — 2026-11-12

- A regra geral de prosa em português passa a ter fonte única fora do plugin, na skill `humanizer`. `referencias/fase-final-de-prosa.md` define a fase separada que a aciona ao fim do trabalho de cada skill que entrega texto, antes do Word ou da entrega.
- Recebem a fase final `gabinete-minutar`, `gabinete-minutar-criminal`, `gabinete-parecer`, `gabinete-analisar-processo`, `gabinete-relatorio-processual`, `gabinete-preparar-audiencia`, `gabinete-preparar-audiencia-rural`, `gabinete-revisar-minuta`, `gabinete-criar-modelo`, `gabinete-pesquisar-tema`, `gabinete-assessor`, `gabinete-escrever-prosa` e `gabinete-auditar-modelos`.
- `gabinete-escrever-prosa` fica só com a regra do gênero. Sai `referencias/cliches.md`; `referencias/frase.md` conserva o tom da frase e a calibração da voz; `referencias/argumento.md` perde os testes gerais de contraste, concessão e negação; a ordem separada de revisão perde os critérios gerais de cadência e monotonia.
- `gabinete-relatorio-processual` e `gabinete-preparar-audiencia` deixam de abrir `gabinete-escrever-prosa` para a prosa geral; o relatório aponta direto para a referência de citação.
- `auditar_prosa.py` segue como localizador de candidatos, sem mudança de lógica.
- A skill `humanizer` precisa estar instalada no host; sem ela, a fase final para e avisa.
- Entram as rotas de mandado de segurança de 10/11 em `referencias/materia-mandado-de-seguranca.md` e a redação revista de `gabinete-assessor`, `gabinete-coletar-norma`, `gabinete-parecer`, `gabinete-revisar-minuta`, `leitura-material.md`, `argumento.md` e `citacao-de-prova.md`. `gabinete-escrever-prosa` ganha o parágrafo “O texto avança”.

## 3.3.0 — 2026-11-09

- Raiz operacional única (`GABINETE_ROOT`) via `scripts/gabinete_paths.py` e `referencias/raiz-do-gabinete.md`: no clone do repositório do acervo a raiz do git já é o acervo; no Mac vault continua sendo `02 - Magistratura`, com esse caminho só como fallback.
- Skills e referências passam a citar caminhos relativos à raiz (`Entregas/<CNJ>/`, `biblioteca-modelos/`, `legislacao/`, …), prontos para Claude/Codex na nuvem.
- Documenta o que não existe na nuvem (PJe autenticado, SSD, OneDrive, PDFdivididor10, autos fora do git) e como degradar com limitação explícita.
- `docs/INSTALACAO.md` ganha seção Nuvem; `AGENTS.md` / `.claude/README-nuvem.md` orientam o carregamento do marketplace local no clone.
- `checar_plugin.py` aceita layout plano do clone (`assessores-ia/` na raiz) além do layout vault (`02 - Magistratura/assessores-ia/`).

## 3.2.0 — 2026-11-09

- Saída única em `02 - Magistratura/Entregas/<CNJ>/`: minuta, revisão, relatório, cronologia, parecer, análise, roteiro de audiência e peça não decisória gravam somente ali. Deixam de existir `assessores-ia/<MATÉRIA>/Output/`, `02 - Magistratura/Output/` e `Downloads/Análise PJE` como destino.
- Um único Word vigente por tipo na raiz da pasta do processo (`<CNJ>__<TIPO>.docx`, sem sufixos `revisada`, `final` ou `refinada`); `interno/` para análise, parecer, roteiro e relatório de uso interno; `material/` para autos, inventário e capturas; `historico/` recebe a versão anterior com prefixo `AAAAMMDD-HHMM-`. A regra mora em `referencias/voz-e-formato.md`, `#### Saída única em Entregas`.
- O controle do PJe passa a `Entregas/_pje/`: `preparo.jsonl` único com campo `materia`, `controle/` para o `pje_guard.py`, `aprendizado/` e o painel projetado. Inserção e Conferida continuam só nesses registros, nunca no nome do arquivo.
- `bootstrap_materia.py` não cria mais `Output/` na matéria nova nem o inclui no `.gitignore` do assessor.

## 3.1.3 — 2026-11-05

- Confere os roteadores de matéria e os wrappers no vault informado ao validador, inclusive quando o pacote está fora dele.
- Atualiza os testes de incapacidade e de prévia HTML para os modelos atuais e explicita a referência de redação do caso concreto.

## 3.1.2 — 2026-11-05

- Lê as propriedades internas dos modelos Word com o extrator de modelos, incluindo orientações específicas da família. Mantém o Markdown correspondente como referência quando o Word não tiver os metadados.
- Separa a sincronização do gerador da publicação dos Word. As pastas de modelos do Gabinete e da Secretaria recebem apenas os DOCX ativos destinados a cada uma.

## 3.1.1 — 2026-11-03

- Roteamento do Codex: o apoio mecânico verificável passa a GPT-6.1 Terra high; TokenEconomizer segue em Terra medium e o roteamento do Claude não muda.

## 3.1.0 — 2026-10-29

- Acrescenta a skill `gabinete-preparar-audiencia-rural`, com início de prova material, documentos de terceiros, categorias, benefícios e leitura dos modelos com metadados.
- Distingue tempo rural comum, segurado especial e atividade especial por nocividade; vincula perguntas aos documentos e preserva as questões técnicas pendentes.
- Centraliza o conteúdo rural na nova skill e mantém o caminho anterior como referência de compatibilidade. Refina a conferência documental, a individualização das perguntas e o encerramento condicionado da instrução.
- Distribui quinze skills em pacotes isolados para Codex, Claude Code, Cursor e Antigravity.

## 3.0.0 — 2026-10-23

- Distribui a execução fora do vault e a limpeza de temporários em pacotes isolados para Claude Code, Codex, Antigravity e Cursor.

## 2.1.6 — 2026-10-23

- Executa rotinas em temporário fora do vault e do OneDrive, com seleção local compatível com Windows e limpeza após a entrega conferida.

## 2.1.5 — 2026-10-22

- Mantém o modelo da matéria como base do mandado de segurança quando faltar prova pré-constituída do direito líquido e certo, com adequações pontuais; o modelo genérico de extinção fornece somente trechos processuais necessários.
- Exige uma ordem editorial separada após concluir a minuta e antes de gerar o Word, na mesma conversa, para conferir encadeamento, progressão dos argumentos, monotonia, precisão jurídica e cadência do caso concreto.
- Alinha os fluxos de elaboração, revisão e entrega à passagem editorial posterior, preservando os blocos compatíveis do modelo e o enfrentamento das teses relevantes.

## 2.1.4 — 2026-10-22

- Orienta o refinamento de minuta já aderente ao modelo atual por complementações e retificações concisas e pontuais, preservando a estrutura e a análise suficiente.
- Exige aprofundar provas e enfrentar as questões relevantes ainda não resolvidas; permite completar fundamentos com trechos compatíveis de outros modelos e fontes conferidas, aplicando ao caso concreto os critérios de redação e a conferência da skill de prosa.

## 2.1.3 — 2026-10-20

- Delimita o caso concreto pelas questões necessárias ao julgamento; providências simples de organização dos autos recebem comando suficiente no dispositivo, salvo controvérsia ou efeito que exija fundamento próprio.
- Aplica a cadência desde a primeira redação, com aberturas ligadas ao avanço do argumento e correção de séries nominais repetidas, sem troca mecânica de palavras ou proibição de artigos.

## 2.1.2 — 2026-10-20

- Na revisão de minutas, faz prevalecer o modelo padrão atual do magistrado, inclusive a redação dos blocos padrão, sobre versões antigas ou redação alternativa do assessor.
- Limita os afastamentos do padrão às peculiaridades demonstradas do caso, com justificativa, preservando acréscimos pertinentes e conferidos do assessor.

## 2.1.1 — 2026-10-20

- Define a redação do caso concreto como jurídica formal, tão simples e didática quanto possível, preservando termos técnicos, requisitos, exceções e limites probatórios.
- Explicita as relações entre provas, distingue o conteúdo da fonte da inferência judicial e exige a ligação compreensível entre fatos, requisitos jurídicos e solução.
- Harmoniza os critérios de frase, argumento e caso concreto com esse padrão, preservando comparações que esclareçam distinções jurídicas relevantes.

## 2.1.0 — 2026-10-20

- Centraliza composição, progressão e cadência na seção `Redigir e conferir o caso concreto` da skill de prosa, com acesso direto durante redação e revisão.
- Substitui instruções de abertura e conclusão por parágrafo pelo desenvolvimento completo de cada questão; retira critérios editoriais duplicados e conserva os diagnósticos e exemplos pertinentes.
- Orienta a revisão por defeito localizado, preservando texto adequado, blocos compatíveis, negativas necessárias, fontes, condições e decisões do magistrado.
- Acrescenta verificações das rotas editoriais. A reorganização não comprova, por si, melhora de prosa; os ensaios comportamentais permanecem distintos da validação mecânica.

## 2.0.7 — 2026-10-19

- Incorpora a regra de extensão proporcional do caso concreto aos pacotes distribuídos.
- Inclui a referência do bloco comum de seguro-desemprego na lista de distribuição.
- Gera também o pacote Antigravity a partir da fonte canônica.

## 2.0.6 — 2026-10-19

- Exige transcrição de jurisprudência e referência no mesmo parágrafo, sem quebras manuais internas, inclusive quando provenientes de modelos anteriores.
- Limita a dois os cortes de trechos absolutamente irrelevantes, com preservação da literalidade, das condições e do alcance do precedente; integra a conferência à entrega do Word.

## 2.0.5 — 2026-10-18

- Torna lógica, construção do caso concreto, prosa e cadência condições de entrega, aplicadas na leitura final já prevista e antes da geração do Word.
- Liga os pontos de entrega de minuta, revisão e prosa ao critério central, distinguindo aprovação editorial de validação mecânica e preservando blocos compatíveis do modelo, sem rodada adicional.

## 2.0.3 — 2026-10-16

- Explicita a conferência editorial da cadência entre parágrafos na leitura final do caso concreto, com critério central em `frase.md` e ponteiros nas referências de argumento e clichês.
- Corrige monotonia mecânica conforme a progressão do argumento, sem quotas, conectivos cosméticos, inversões artificiais ou reescrita de blocos padrão por estilo.

## 2.0.2 — 2026-10-16

- Revisão parte da minuta do assessor: preserva o núcleo e os blocos compatíveis do modelo e aproveita acréscimos pertinentes após conferência, com intervenção mínima.
- Norma pode ser conferida diretamente na fonte oficial; arquivamento, inventários amplos, transcrições e novas rodadas dependem da necessidade do pedido.
- Harmoniza composição de atos, fecho do caso concreto, fechamento do relatório, alcance do dispositivo e cláusula de valores com as regras centrais.
- Corrige gatilhos de grill e referências que recriavam entregas ou verificações redundantes; mantém prova documental, fontes, decisões humanas e controles operacionais do PJe.

## 2.0.1 — 16/10/2026

- Autoriza adaptar a fundamentação, aproveitar trechos de outros modelos e compor pedidos cumulados, com alterações mínimas e compatibilidade conferida.
- Falta de modelo suficiente aciona pesquisa e redação: legislação aplicável e jurisprudência atual do STF, STJ e TRF3, com fontes oficiais verificadas.
- Tese material não resolvida pelo modelo recebe desenvolvimento completo da fundamentação faltante no caso concreto; dispositivo é ajustado, quando necessário, para decidir cada pedido e distribuir corretamente as ordens. Mínima é a intervenção no modelo, sem omitir raciocínio decisivo.
- Bloqueios ficam restritos a documento, fonte decisiva ou escolha judicial material ainda indispensáveis; a biblioteca reutilizável permanece separada da peça do caso.

## 2.0.0 — 16/10/2026

- Simplificação das 14 skills: procedimento proporcional ao produto, consultas condicionais, reaproveitamento do material válido e conferência sem etapas duplicadas.
- Elaboração e revisão por modelo limitam a redação ao relatório e ao caso concreto; os demais blocos são preservados, com preenchimento e variantes autorizadas. Fontes documentais, decisões humanas e cobertura material continuam obrigatórias.
- Seleção encerra quando o modelo atual basta; inventário amplo, discussão de melhoria da biblioteca e registros auxiliares dependem de necessidade ou pedido.
- Criação de modelos conserva o escopo de edição autorizado; PJe conserva identidade, operador único, autorização e prova de persistência.

## 1.6.3 — 12/10/2026

- A redação própria do caso concreto consulta a referência de argumento antes da primeira escrita e conclui a conferência editorial antes do Word: prova, regra, resposta à tese contrária material e conclusão analítica explícita, com ressalvas apenas quando produzirem efeito no caso.
- Fundamentação explica a solução; comandos ficam no dispositivo. O fecho do caso concreto conserva literalmente o modelo selecionado, com preenchimento e variantes autorizados. Escolhas judiciais já respondidas permanecem aplicadas.

## 1.6.2 — 07/10/2026

- `checar_plugin.py` aceita, nos roteadores, o `CLAUDE.md` que só importa o `AGENTS.md` (`@AGENTS.md`); o que tiver outro conteúdo continua acusado como paralelo.

## 1.6.1 — 07/10/2026

- Regra 14 do núcleo: a cláusula de contraditório antes da liberação de valores fica no despacho ou na decisão que libera valores; nenhuma sentença a traz, nem a liquidação invertida ou a requisição dos honorários periciais.
- Aposentadoria especial (mérito): a minuta parte do modelo TEMPO ESPECIAL do perfil, da combinação de agentes ou do COMPLETO, com os parágrafos de TEMPO ESPECIAL - DESFECHOS (COMPLEMENTOS) no caso concreto e um dos cinco dispositivos; BASE e MODULOS (PARA CONSULTA) ficam como acervo de consulta.
- Decisões e despachos do previdenciário: inicial de tempo especial (TEMPO ESPECIAL - INICIAL) e falta de interesse de agir só para parte dos períodos.

## 1.6.0 — 06/10/2026

- Fecho comum de duas linhas: `Comunique-se. Cumpra-se.` e `[CIDADE/UF], data e assinatura digitais.`. Saem publicação e registro, delegação à Secretaria, rotina de apelação e retratação, cópia como documento de comunicação e arquivamento automático; providência do caso vai como comando direto.
- Regra 13 do núcleo: fórmulas F1–F6 de gratuidade, custas e honorários, com o artigo breve entre parênteses.
- Regra 14 do núcleo: cláusula resumida de contraditório antes da liberação de valores (5 dias), só junto do comando de liberação; perdimento e sentença condenatória não a levam.
- A minuta lê a `hipotese` do modelo; a conferência antes da entrega ganha fórmulas, cláusula e fecho.
- `gerar_docx.py` bloqueia também o cabeçalho `### Cenário N` que sobre na minuta.

## 1.5.0 — 05/10/2026

- Peça dividida em capítulos não numera parágrafos; a numeração fica para despachos e decisões simples, sempre como texto digitado, nunca lista automática do Word.
- Fecho comum: decisões e despachos não levam o arquivamento após o trânsito, salvo os que encerram o feito no juízo (arquivamento da investigação, declínio, destinação de bens após o trânsito); "delegados" sublinhado e "atos ordinatórios" em negrito no parágrafo de delegação.
- Danos morais: o arbitramento usa só precedentes comparáveis conferidos, sem campos para ementa ou referência jurisprudencial.
- Biblioteca criminal: decisões e despachos refeitos com a complexidade das fontes, atualização normativa e jurisprudencial conferida e gênero DESPACHOS.

## 1.4.25 — 05/10/2026

Pedido de dano moral, inclusive cumulado com pedido cujo modelo seja omisso, exige os módulos completos de fundamentação, caso concreto e dispositivo do modelo de danos morais. Composição expressamente autorizada, com preservação do texto padronizado, preenchimento pelos autos e eliminação apenas de duplicações. Recibo de distribuição passa a obter a versão do manifesto do pacote.

## 1.4.24 — 05/10/2026

- Contrato comum de caso no chat, proposta concreta e origem/aderência de modelo; detalhes de entrada/coleta/execução local condicionais.
- Checkpoint vigente, pacote antes de criar e recibo depois, deduplicação e helper read-only de material com proposta humana fornecida ou capturada.
- Preservação da orientação recente de perícias, fecho final e demais alterações concorrentes; rotas locais/versão de distribuição reconciliadas.

## 1.4.17 — 03/10/2026

Oito itens de grill de modelo são lentes internas, não teto que impeça achado pertinente necessário ou oportuno. Mudança de escopo exige justificativa, autorização e foco na melhoria; não se criam oito perguntas obrigatórias.

## 1.4.16 — 03/10/2026

Ponteiro condicionado para consulta futura ao registro de orientações e decisões: refinamento-de-modelos.md encaminha ao ledger datado ao recuperar instruções anteriores ou resolver precedência. Ledger documenta origem e estado, sem substituir regra canônica. Patch de versão permite instalação nativa verificável após a 1.4.15.

## 1.4.15 — candidato de 03/10/2026

Achados necessários ou oportunos de refinamento de modelos geram sugestão explicada e grill da opção substantiva nova, com uma pergunta por vez, registro e deduplicação. Correções mecânicas autorizadas seguem sem reaprovação; solução de um caso não vira regra geral nem altera resultado judicial por inferência.

Regra posterior expressa do magistrado substitui, neste fluxo, o recálculo antes da assinatura por pedido ao assessor após a assinatura. Relatório identifica bases alteradas e necessidade da conta nova; decisão e parâmetros devem estar definidos, com apuração posterior viável. Providência posterior não bloqueia Conferir por si só nem permite fixar dado indispensável sem prova. Cooperação Judiciária passa a ser exigida no perfil Núcleo 4.0 comprovado, com complementos e persistência verificados; arquivamento depende das provas aplicáveis. Fundamentação deve ligar prova, regra, contraponto material e conclusão, sem inventar razão para preservar resultado.

Codex usa GPT-6.1 Sol medium no trabalho corrente, executor e conversas de processo; Astra medium e roteamento Claude preservados. Inserção Word→Chrome aceita o padrão institucional do Badon, com mensagem da operação, reabertura, novo DOCX, comparação integral de texto, parágrafos e ênfases e conferência visual. Classificação mapeia todos os comandos novos efetivamente decididos, inclusive tutela e gratuidade quando cabíveis, com códigos/rótulos observados e persistência do conjunto completo sem extras incompatíveis. Fechos Publique-se, Registre-se, Intimem-se e Intime-se ficam em caixa normal. Candidato local: build não equivale a instalação, ativação ou publicação.

## Em preparação — 29/09/2026

Fonte pós-migração reconciliada seletivamente com a versão preservada 1.4.14 e seus complementos, sem alterar instalações. Regra de recálculo agora exige refazer a conta afetada, informar no chat a pendência ao assessor e separar conferência do cálculo de marcação como conferida no PJe. Mantidos o gatilho material e o prosseguimento da diligência já aprovada.

## Em preparação — 28/09/2026

Inserção no PJe por cópia direta do Word formatado, com verificação visual separada da comparação textual integral. Mapa registra a saída do fullscreen por Minimizar e o ensaio Word→PJe, complementado por captura pós-reabertura em novo Word e comparação integral do corpo delimitado. AX sozinho permanece insuficiente. Busca de modelos inclui PCD e regressões das consultas literais BPC/LOAS.

## 1.4.14 — 29/09/2026

Revisões previdenciárias passam a registrar, no relatório interno de conclusão, se mudança de períodos ou de outra premissa material exige recálculo do assessor antes da assinatura. A pendência identifica a conta anterior, as premissas alteradas e os efeitos sobre tempo, carência, DER ou reafirmação, regra, direito e RMI. Conversão em diligência pode seguir, mas o recálculo permanece bloqueante para a futura sentença de mérito depois de fixados os períodos.

## 1.4.13 — 28/09/2026

Inserir no PJe uma versão aprovada que altere inequivocamente a natureza do ato ou o resultado processual sugerido passa a abranger também a correção de **Tipo do Documento** e **Movimentos Processuais**. A rotina registra estado anterior, destino e fundamento da classificação, remove sugestões incompatíveis e verifica separadamente corpo, metadados e conferência. O mapa documenta que selecionar o movimento 11022 persistiu sem salvar o corpo e não retirou automaticamente o 221, de modo que a seleção é tratada como mutação própria e reconciliada após recarga.

## 1.4.12 — 28/09/2026

Pesquisa de modelos passa a inventariar cinco repositórios canônicos, incluindo MODELOS - IA, sentenças históricas e MODELOS VARA. Helper local pesquisa nomes/conteúdo com normalização Unicode e sinônimos, extrai metadados DOCX e hashes, trata dataless antes da leitura e limita tempo/volume. Relatório distingue ausência na biblioteca, histórico, autoria fora da biblioteca, inacessibilidade e ausência apenas no escopo conferido. Regressões cobrem BPC externo, nomes NFD, conteúdo sem título temático e falhas de leitura sem falsa inexistência.

## 1.4.11 — 28/09/2026

Captura de minuta admite Word nativo como receptor local alternativo ao TextEdit, após piloto com DOCX íntegro e comparação integral de 48 parágrafos contra original validado. Preservados identidade, backup, normalização restrita, hashes e verificação após reabertura; AX isolado e páginas receptoras bloqueadas continuam insuficientes ou vedadas. Tabelas e estruturas não ensaiadas exigem prova própria.

## 1.4.10 — 28/09/2026

Relatório prático informa a relação da minuta original do assessor com os modelos do magistrado: modelo utilizado, ausência de modelo aplicável ou modelo aplicável não seguido. Exige inventário e comparação dos candidatos, nome exato e evidência resumida no chat; distingue origem comprovada, inferência textual e origem não confirmada, sem atribuir ao assessor o modelo adotado somente no refino.

## 1.4.9 — 28/09/2026

O fluxo do PJe deixa de exigir identificador ou número de versão que a interface não expõe. CNJ, tarefa, tipo e conteúdo integral aberto sustentam a correspondência; `work_item_id` é chave local estável, registros antigos continuam válidos e a ausência de `document.id` ou `document.version` não bloqueia refino, salvamento verificado nem a conferência já autorizada.

## 1.4.8 — 28/09/2026

Inspeção do PJe confirma que a seleção individual em Assinaturas revela Conferir, Desconferir e Assinar conferidos; documenta a separação entre seleção, conferência e assinatura, sem alegar execução da conferência. Abas e janelas temporárias passam a ser fechadas imediatamente após sua função, preservando conteúdo não salvo, operações ativas e superfícies do usuário ou de outras tarefas.

## 1.4.7 — 28/09/2026

Pedido de refino de minuta identificada no PJe passa a autorizar inserção e salvamento da versão validada. Aprovação da minuta autoriza marcação individual como conferida na página de Assinaturas, sem assinatura. Registro distingue aprovação, persistência do texto e conferência comprovada; operador único e reconciliação de versão preservados.

## 1.4.6 — 28/09/2026

Codex passa a usar GPT-5.6 Sol high no trabalho corrente, executor e conversas de processo; GPT-6 Astra medium na coordenação e revisão crítica. Agentes locais e instrução da Magistratura alinhados. Roteamento Claude mantido.

## 1.4.5 — 28/09/2026

Defeito material do laudo recebe tratamento próprio, distinto de insuficiência probatória imputável à parte. A revisão confere quesitos, impugnações, esclarecimentos anteriores e persistência da falha; pode propor esclarecimento, complementação ou nova perícia, inclusive reabertura da instrução, com fundamento nos arts. 473, 477, 479 e 480 do CPC. Mantidos relatório prático, grill de uma pergunta por vez e decisão expressa do magistrado sobre a providência.

## 1.4.4 — 28/09/2026

O chat passa a abrir com relatório prático: pedido, posições essenciais, prova decisiva, proposta do assessor e refino recomendado. Teses não prevalentes propostas para adoção e controvérsias jurídicas ou probatórias materiais ainda dependentes de escolha seguem para grill com explicação localizada e uma pergunta por vez. Aprofundamento acompanha a questão da rodada; decisões já dadas permanecem respeitadas. Revogadas a exposição exaustiva inicial e a apresentação conjunta de várias perguntas.

## 1.4.3 — 28/09/2026

A explicação no chat passa a exigir profundidade suficiente para o julgamento: objeto e percurso processual, teses de cada parte, prova e impugnações, raciocínio efetivo do assessor por questão e análise fundamentada do refino, com efeitos no dispositivo. Sai o teto de cinco alterações ou riscos da entrega de revisão. Respostas anteriores rasas devem ser substituídas por exposição completa na própria conversa; artefatos e avisos de recarga não suprem essa entrega.

## 1.4.2 — 28/09/2026

Julgamento civil com instrução encerrada passa a ter referência canônica própria. O fluxo mapeia fato constitutivo, impeditivo, modificativo ou extintivo, distribuição vigente do ônus, prova existente, insuficiência e consequência; falta de prova não vira prova do contrário. Reabertura ou diligência deixa de ser resposta automática à insuficiência quando a orientação é julgar no estado atual, sem negar os poderes instrutórios do CPC e sem transportar a regra ao processo penal.

Minutar, revisar, grill e PJe agora distinguem insuficiência probatória de documento existente que o assistente não conseguiu ler. Achado, tese, risco, divergência ou pedido pendente alimenta primeiro a análise e não força grill; só há pergunta quando o fechamento depende de decisão do magistrado. No PJe, a pergunta versa sobre valoração e mérito no acervo existente, não reapresenta diligência afastada, e a solução segue diretamente para revisão quando a distribuição do ônus resolve o ponto. Executor e revisor receberam os mesmos limites por ponteiro; pedidos de prova e impugnações pendentes exigem tratamento concreto, mas não produção automática.

Toda conversa de processo passa a contextualizar, antes da avaliação, o processo e a proposta efetivamente lançada na minuta do assessor. A análise do agente explicita o que preserva, corrige ou completa e o resultado refinado, mesmo sem grill; material parcial é delimitado e os artefatos internos de rastreabilidade não substituem a explicação no chat.

Testes de contrato cobrem prova insuficiente de autor e réu, documento tecnicamente ilegível, redistribuição dinâmica sem surpresa, pedidos probatórios pendentes e grill condicional. Build, instalação, ativação e publicação permanecem etapas separadas.

## 1.4.1 — 28/09/2026

Limpeza de código morto: saem de `gerar_html.py` duas funções que nunca foram chamadas (`_atributo` e `_texto_sem_marcacao`), a pasta vazia `commands/`, o `skills/.gitkeep` e o histórico `referencias/_historico-claude-md-ms-2026-08-05.md`, que só constava da lista de exclusão; o histórico foi para o arquivo no SSD. Sem mudança de comportamento.

## 1.4.0 — 28/09/2026

Roteamento reescrito para um modelo por host em dois níveis de esforço. No Claude Code, a conversa principal roda em Opus 5.5 `high`; o plugin passa a trazer dois subagentes, `gabinete:executor` (Opus 5.5 `low`, execução mecânica e verificável) e `gabinete:revisor` (Opus 5.5 `high`, revisão independente sem ferramentas de escrita), materializados só no pacote do Claude. No Codex, `.codex/agents/gabinete-executor.toml` e `gabinete-revisor.toml`, no vault, fixam GPT-6 Astra em `low` e `high` e leem o mesmo texto de `agents/`. A conversa de cada processo na rotina do PJe sai de GPT-5.6 Sol e passa a GPT-6 Astra `high`, porque revisa a peça e conduz o grill. `referencias/orquestracao.md` ganhou `## Delegação`, com o que cabe a cada nível e a regra de reconferir na fonte o que o executor devolve.

O núcleo passou a dizer quando a tarefa termina e quais paradas não são paradas: resumo que anuncia o próximo passo sem dá-lo, oferta de continuar, lista de pontos que não bloqueiam e interrupção porque a leitura acabou. Nota breve de progresso no chat acompanha a próxima ação em trabalho longo.

As catorze `description` foram encurtadas para o gatilho e o corte com a vizinha, preservando as frases que os testes prendem. Os wrappers locais do Codex em `.agents/skills/gabinete-*` receberam as mesmas descrições; a antiga, em inglês, ainda prometia pré-visualização que o plugin não entrega.

## 1.3.1 — 23/09/2026

A conversa própria de cada processo continua podendo começar com material parcial suficiente, sem esperar outro processo. O fechamento agora exige o download integral dos autos, distinguido no registro pelo estado `download-completo`; `coletado`, `pronto` e eventual salvamento não podem se apoiar apenas no recorte inicialmente necessário à revisão.

O fluxo documenta a avaliação de contexto no Codex e no Claude Code e integra com cautela o divisor local `PDFdivididor10`. Segmentar não amplia a janela de contexto: só é indicado diante de limite, falha ou benefício seletivo verificável. O PDF integral permanece canônico, o divisor roda sobre uma cópia em pasta isolada, e todas as partes precisam de hashes, faixas contíguas, reabertura e conferência de cobertura. A segmentação ocorre depois de liberar o portão do download do PJe, permitindo iniciar o download de outro processo.

Foi registrado que o script usa 100 páginas como alvo, mas não limita a saída a dez arquivos; 1.001 páginas produzem onze partes. O estudo local conserva as fontes oficiais, os limites conhecidos e as diferenças entre API, aplicativo e leitura de arquivos no workspace.

## 1.3.0 — 22/09/2026

Skill nova: `gabinete-pje-preparar`, para operar pela interface autenticada do navegador Codex a fila de sentenças e decisões aguardando assinatura. Ela coleta autos e minuta, encaminha o conteúdo para a revisão jurídica existente, pesquisa modelos sem presumir autoria ou aprovação e leva ao magistrado somente decisões realmente bloqueantes.

O fluxo ganhou registro JSONL append-only no `Output/` da matéria, com estados evidenciados e retomáveis. Salvar no editor depende de autorização no pedido, cópia e hash do original, conferência contra edição concorrente, registro prévio da intenção e reabertura do documento; resultado ambíguo vira `salvamento-incerto` e não é repetido automaticamente. Assinar, expedir, publicar, remover documento e movimentar processo permanecem fora do escopo.

O mapa provisório registra as telas e rotas observadas em 22/09/2026, inclusive os limites da navegação no `iframe`, a pesquisa de modelos e as telas legadas que não provam a fila atual. A operação fica restrita às APIs documentadas de `cua_repl`, sem HTTP, engenharia reversa ou persistência de credenciais.

`pje_guard.py` acrescenta lock cooperativo de sessão, identidade por processo, um download ativo, uma mutação em curso, teto do lote, orçamento e espaçamento de requisições, checkpoint de uso e circuit breaker. Retry fica limitado a esperas interrompíveis de 30 e 60 segundos para 429 ou 503 em leitura, respeitando `Retry-After` maior; mutação em curso após retomada vira bloqueio explícito e exige marcação incerta e reconciliação. O helper não acessa o PJe nem substitui a restrição de permissões do perfil autenticado.

A skill agora encerra cada execução com triagem de aprendizado evidenciado. Observações e promoções ficam em histórico append-only fora do Git; hipótese não altera procedimento, falha só produz correção depois de teste e toda promoção conserva hashes, backup e rollback. O auto-refino não amplia autorização e não pode alterar os limites de assinatura, decisão judicial, autenticação, taxa, transporte documentado ou proteção dos dados dos autos.

O mapa passou a distinguir carregamento tardio de bloqueio, timeout da ferramenta de ausência de conteúdo e falha de transporte de falha do PJe. Repetição de alvo indisponível encerra cliques e abre diagnóstico limitado a uma hipótese nova e testável; um único `js_reset` invalida handles anteriores e exige inventário fresco de navegadores e abas antes de vincular pelo ID atual. Também registra o caminho observado para prosseguir sem ativar PJe Token Digital, sem tocar em token, validação ou assinatura mobile, e a refutação datada da hipótese de progressão oculta do foco. Instalação e checker não contam como validação funcional da coleta.

No Chrome normal autorizado, a coleta integral de minuta foi validada por seleção e cópia do corpo para TXT UTF-8 no TextEdit, com colagem restrita ao aplicativo local e conferência de âncoras além do corte da prévia AX. O PDF agregado dos autos também foi salvo localmente com as opções de cronologia, expedientes e movimentos registradas e conferência de páginas, inventário e tamanho. IDs AX obsoletos e menus transitórios agora exigem reinspeção e nova admissão, e impressão recortada ou texto AX truncado não contam como coleta.

Cada processo recebe uma tarefa Codex própria e retomável em GPT-5.6 Sol high, no projeto Magistratura e no ambiente padrão compatível com o Git. A conversa pode começar com material parcial suficiente e processos diferentes podem avançar em paralelo, sem aguardar decisão ou encerramento dos anteriores. Apenas o download do PJe é exclusivo, com portões próprios no guard; a coleta acrescenta documentos à mesma conversa conforme a análise revelar necessidade. Astra permanece como principal/orquestrador da conversa principal e revisa pontos críticos quando solicitado ou materialmente justificado, sem revisão final obrigatória por item. A conversa pedida pelo usuário não é substituída por subagente.

A entrega jurídica padrão passou a ser o grill explicativo na própria conversa do processo: relato factual com referências, alternativas **(a)**, **(b)** e **(c)** com consequências, recomendação motivada e pontos consolidados na ordem de dependência. Relatórios e artefatos locais permanecem apoio interno; não substituem a conversa nem geram DOCX por padrão. A escolha do magistrado é registrada por `decision_ref` e aplicada somente depois da resposta. `clientThreadId` de preparação fica como `setup-pending` e não é tratado como tarefa ativa.

As alternativas do grill usam `request_user_input_async` para aparecer como escolhas clicáveis, com contexto autossuficiente e letras idênticas às da explicação. Recomendação ou seleção visual não conta como decisão: somente o envio explícito gera `decision_recorded`. Quando a ferramenta assíncrona não estiver disponível, a rotina registra a limitação e não simula botões ou afirma interatividade inexistente.

O fechamento de cada conversa de processo agora retorna ao principal um resumo padronizado da decisão e o acrescenta ao consolidado externo em `Output/`, separando o comando do magistrado do estado efetivamente comprovado no PJe.

## 1.2.0 — 21/09/2026

O núcleo e as treze skills passaram a distinguir tarefas simples de fluxos documentais, com leitura integral inicial e consulta incremental depois. As salvaguardas de prosa, matéria criminal, lei no tempo, confissão, DOCX e roteiro de audiência foram corrigidas e cobertas por testes dirigidos.

Roteadores e wrappers agora apontam para as fontes canônicas e tratam dependência necessária inacessível como impedimento real. O checker separa integridade autocontida da integração externa e só certifica o vault quando recebe sua raiz explicitamente.

Uma allowlist materializa pacotes isolados para Codex, Claude Code e Cursor. Cada pacote recebe um único manifesto de host e um adaptador local em `referencias/ambiente.md`; testes, fixtures, caches, históricos, registros e acervo jurídico ficam fora. Recibos externos registram hashes determinísticos sem autorreferência. O construtor não instala, ativa nem publica os pacotes.

## 1.1.2 — 16/09/2026

A varredura passou a ler a prosa onde ela realmente mora. O extrator só enxergava os emissores, e as famílias de roteiro, âncora e originais compõem o modelo a partir de constantes de módulo e de arrays: em cumprimento de sentença, 73 dos 306 trechos de prosa eram lidos, e a matéria aparecia quase limpa por falta de leitura, não por qualidade.

Agora a rede é larga — constantes, arrays e campos de objeto —, com três exclusões: o que sai por `q()`, o nome de arquivo de modelo e o que não tem cara de prosa. A cobertura subiu de 7.636 para 8.575 parágrafos, e nenhum veto novo apareceu.

## 1.1.1 — 15/09/2026

Primeira auditoria do acervo inteiro, e o que ela ensinou de volta ao plugin.

A regra da citação ficou explícita no ponto de risco — na hora de corrigir, e não só na referência de leitura: achado que cai dentro de transcrição não vira correção de texto, e sim migração para `q()`.

`auditar_prosa.py` deixou de acusar "recurso com efeito suspensivo" como rebuscamento, que é termo legal.

`referencias/materia-criminal.md` passou a registrar como a parte se chama no processo penal — acusado —, com as três exceções que não são prosa própria.

## 1.1.0 — 15/09/2026

Skill nova: `gabinete-auditar-modelos`, que põe o acervo em conformidade com a régua de prosa. Ela audita os geradores, e não os modelos publicados, porque um parágrafo escrito uma vez vira dezenas de modelos e só a correção na fonte sobrevive à regeneração.

Duas passagens. `scripts/auditar_prosa.py` extrai a prosa própria dos geradores — sem tocar no que sai por `q()`, que é transcrição — e separa bloqueio de candidato a exame. A segunda passagem é leitura de fato, com protocolo por família de bloco em `referencias/leitura-material.md`.

Na primeira varredura da biblioteca inteira: 71 arquivos, 7.636 parágrafos extraídos, 5 bloqueios de léxico e 1.547 pontos a examinar. Cinco arquivos ficam como "prosa não extraída" — compõem o texto por caminho que o script não lê — e vão inteiros para a leitura.

## 1.0.1 — 15/09/2026

Dosimetria com os critérios que o magistrado adota: 1/8 do intervalo por vetor negativo como regra ordinária, 1/6 por vetor preponderante nos crimes de drogas, pelo art. 42 da Lei 11.343/2006, e fração diversa apenas no caso extremamente reprovável, que foge da normalidade do tipo.

A multa deixou de aparecer como escolha controvertida: ela percorre a mesma técnica trifásica da pena privativa, sobre o intervalo do art. 49 do CP. Como o intervalo e o piso são outros, a fração que trava na prisão pode não travar nela, e a diferença entre as duas contas é resultado da técnica, não incoerência.

## 1.0.0 — 15/09/2026

Primeira versão publicada em repositório próprio. O conteúdo vinha sendo desenvolvido dentro do vault desde 06/08/2026; o que muda aqui é o empacotamento, a documentação de escopo e a promessa de estabilidade das interfaces — nome de skill, caminho de referência e contrato dos scripts.

**Skills novas**

- `gabinete-escrever-prosa`: a prosa própria do gabinete, com referências por tema — argumento, citação de prova, frase e clichês. Passa a ser a fonte única de regra de redação; o `referencias/voz-e-formato.md` deixou de repetir vetos de léxico e passou a apontar para ela.
- `gabinete-minutar-criminal`: camada criminal sobre `gabinete-minutar`, com padrão de prova, lei penal no tempo, dosimetria em três fases, regime, efeitos da condenação e determinações finais.

**Método de grill**

`referencias/metodo-de-grill.md` passou a registrar três regras que antes só existiam na prática: o checklist de teses não enfrentadas nasce junto com o relatório e serve depois para conferir a minuta; a posição jurídica do modelo aprovado se adota, e só sobe ao magistrado quando tema repetitivo, súmula ou precedente vinculante apontar em sentido diverso; a explicação vem antes de cada pergunta, e a mensagem leva no máximo cinco pontos.

**Documentação**

`docs/` com escopo e contexto, arquitetura, instalação nos harnesses e rotina de desenvolvimento.

## 0.11.x — setembro de 2026

Delegação de atos ordinatórios em toda sentença; fecho do relatório uniformizado em "É o relatório." e "Passo a decidir."; linha em branco antes de cada capítulo a partir do II; correção da ordem dos elementos de formatação do Word e suporte a sublinhado no conversor.
