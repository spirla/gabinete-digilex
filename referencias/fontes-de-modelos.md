# Fontes locais de modelos

A análise do caso concreto, a complementação com modelos compatíveis e o encaminhamento de escolhas materiais sem solução suficiente no acervo seguem `./caso-concreto-modelos.md`, inclusive na matéria criminal. Leia também o metadado `caso_concreto` do modelo selecionado.

Use este procedimento sempre que precisar determinar a origem da minuta ou a existência de modelo aplicável, antes de concluir ausência. A busca serve para localizar e comparar material; não incorpora, aprova nem promove arquivo.

## Seleção e busca suficientes

Quando o produto aproveitar modelos, comece pelo arquivo atual identificado no pedido ou no workspace. Leia o arquivo integral e sua condição de uso; compare rito, hipótese fática, fundamento e dispositivo com o caso e, havendo, a minuta original. Considere a compatibilidade dos trechos aproveitados, mesmo que o arquivo inteiro não sirva. Resolvida a base necessária, prossiga no produto pedido. Essa confirmação dispensa inventariar os demais repositórios.

Se o modelo não estiver identificado ou for incompatível, consulte primeiro a biblioteca operacional da matéria, descrita em `## Biblioteca atual`. Amplie para os acervos externos abaixo somente se faltar base compatível, houver dúvida concreta que exija apurar a origem ou for necessário sustentar conclusão de ausência. Incerteza histórica de origem não impede usar uma base atual aplicável; qualifique-a conforme `./contrato-caso.md`.

Não exija correspondência exata nem um único arquivo: adaptação, composição e falta de base seguem a regra 1 do núcleo e `./contrato-caso.md`, `## Sem modelo suficiente`. Reaproveite buscas válidas e pare quando a questão estiver resolvida. Busca parcial só sustenta conclusão no recorte conferido. A busca ampliada continua necessária antes de afirmar ausência nos demais repositórios; o catálogo vazio ou um arquivo inacessível não provam inexistência.

## Metadados e escolha na família

Todo modelo publicado traz metadados de uso fora do corpo da peça. Leia-os antes de escolher o modelo e antes de preenchê-lo.

- **Onde estão.** No Markdown, no frontmatter de `assessores-ia/<MATÉRIA>/<GÊNERO>/<NOME>.md`. No Word, nas propriedades personalizadas do pacote (`docProps/custom.xml`), presentes também nas cópias do Gabinete e da Secretaria; o campo com mais de 255 caracteres vem fracionado em `nome.1`, `nome.2`… A leitura do Word segue `## Disponibilidade e leitura de DOCX`.
- **Campos.** `hipotese` (gatilho, alternativas, exclusões e modelo vizinho), `quando_nao_usar` (exclusões e remissões ao vizinho), `origem`, `aprovado`, `relatorio`, `caso_concreto` e, quando houver, `modelo`, `mpf`, `analise_ia`, `destinacao_bens` e `revisao_pendente`.
- **Escolha entre irmãos.** O nome localiza o candidato; a hipótese decide. Antes de fixar o modelo, liste os da mesma família: mesmo tema no início do nome, na pasta da matéria e nas pastas que servem a mais de uma matéria (`ATOS COMUNS`; `EXECUÇÃO`, comum à execução de título extrajudicial e ao cumprimento de sentença contra particular). Compare a `hipotese` e o `quando_nao_usar` de cada um com o caso: rito, fase, pedido, resultado, regime temporal e prova exigida. Leia também o modelo vizinho que a hipótese indicar. Escolha o irmão cuja hipótese cobre o caso; se nenhum cobrir inteiro, componha pela regra 1 do núcleo.
- **Destino.** Os metadados orientam a escolha e o preenchimento e ficam fora da peça e do Word gerado para o processo.

## Inventário e busca ampliada

Use esta etapa nas condições acima ou quando o pedido for inventariar o acervo; limite-a ao alcance dessa pergunta. Resolva a raiz real do vault e do OneDrive e amplie a busca pelo tema e pela lacuna, nesta ordem de prioridade. Pare ao obter base suficiente; inventário de todas as raízes cabe somente a levantamento amplo pedido ou à afirmação de ausência nesse alcance:

1. `biblioteca-modelos/`, incluindo `AGENTS.md`, catálogos e manifestos de incorporação;
2. `assessores-ia/`, nas pastas de modelos, excluindo autos;
3. `modelos-comparacao/`, quando existir;
4. as fontes externas registradas em `configuracao/fontes-de-modelos.json`, na raiz do gabinete, como acervo anterior e pasta de modelos da vara.

Consulte os manifestos e catálogos abaixo quando indicarem candidato pertinente ou forem necessários para esclarecer duplicidade ou proveniência. Registre raiz ausente, inventário parcial, catálogo inacessível e limite atingido como lacunas de cobertura. Use caminhos reais retornados pelo filesystem: normalize NFC/NFD para comparação; variações de caixa e acento ajudam a busca, mas não autorizam reconstruir um caminho que não foi encontrado.

Quando a extensão da busca justificar o helper, use `../scripts/buscar_modelos.py`; arquivo exato já disponível pode ser aberto diretamente:

```bash
python3 scripts/buscar_modelos.py --query "BPC" --matter "previdenciario" --product "sentença" --rite "procedimento comum" --outcome "procedente"
```

O helper inventaria apenas essas raízes e lista catálogos para leitura; não interpreta nem certifica sozinho os manifestos. Faz extração limitada de conteúdo, metadados e hash dos candidatos acessíveis. O resultado contém limites, quantidade examinada, candidatos omitidos e nomes temáticos ainda não examinados. Use `--limit`, `--max-files`, `--timeout` e `--seconds` proporcionalmente; uma lista curta não é inventário exaustivo. `--inspect <arquivo> --timeout 5` extrai integralmente texto e metadados com proteção de flags/timeout. Para classe processual, acrescente `--case-class`; ranking não substitui exame jurídico.

Pesquise conceito e sinônimos: BPC, LOAS, benefício assistencial e benefício de prestação continuada; combine com idoso/idosa ou deficiência, produto, classe, rito e resultado. Repita a consulta para recortes que não estejam na expansão do helper. Conteúdo também é pesquisado: título genérico não exclui candidato. O limite de leitura pode deixar conteúdo sem exame; complete a busca pertinente antes de alegar ausência. Só amplie a outros locais depois de consultar os inventários e justificar a lacuna concreta; não comece por busca global ruidosa no OneDrive.

## Disponibilidade e leitura de DOCX

Antes de abrir ou calcular hash, examine flags do arquivo. `dataless` significa candidato existente com conteúdo indisponível; `compressed` sozinho não prova indisponibilidade. O helper não abre dataless, não solicita hidratação e usa subprocesso com timeout para leitura dos demais. Timeout, ZIP inválido, arquivo vazio ou falha de materialização resultam em limitação de leitura, nunca inexistência. Não use `textutil` sem timeout nem tente repetidamente materializar o mesmo arquivo.

DOCX exige extração do pacote, não `rg` sobre os bytes: confira `word/document.xml`, texto e tabelas/estrutura relevantes. Examine `docProps/core.xml` (`creator`, `lastModifiedBy`, datas) e SHA-256 quando a questão envolver proveniência, identidade ou comparação de versões. Metadados são indícios editáveis: criador, último editor e pasta atribuída ao magistrado são evidências distintas e não equivalem, isoladamente, a autoria ou aprovação. O trecho curto do JSON serve à triagem; leia o candidato integral antes de escolhê-lo.

Para ler a orientação do modelo Word, execute `scripts/buscar_modelos.py --inspect "<modelo.docx>" --timeout 5` com Python 3. O JSON separa `text` de `metadados_modelo` e recompõe os campos longos das propriedades personalizadas. Consulte a hipótese, o quando não usar, a origem, a aprovação, o relatório, o caso concreto e as orientações específicas disponíveis, como `modelo` e `analise_ia`. Essas propriedades ficam fora do texto, da impressão e da cópia da minuta. Um extrator que leia só o corpo não as encontra.

Confira o Markdown atual correspondente quando disponível. Se o Word estiver sem os campos necessários ou houver divergência, reconcilie com o gerador da família e com o Markdown correspondente antes de aplicar a orientação. A propriedade de aprovação é informativa e precisa corresponder à versão usada. Mantenha as instruções e metadados fora do texto da peça e do Word final gerado para o processo.

## Ranking e conclusão

Ordene candidatos por matéria, produto, classe/rito, hipótese fática, resultado e correspondência estrutural/textual com a minuta original. O helper fornece pontuação lexical explicável por dimensões e pode comparar um TXT original com `--original`; isso é triagem, não juízo de aplicabilidade ou prova de origem. Confira especialmente JEF versus procedimento comum, idoso versus pessoa com deficiência e procedência versus improcedência. Não escolha apenas pelo maior score.

Registre separadamente: **ausente na biblioteca atual**, **modelo histórico**, **modelo autoral fora da biblioteca** (com evidência e grau de certeza), **candidato inacessível** e **nenhum modelo aplicável nos repositórios efetivamente conferidos**. Inexistência geral não se presume: só afirme ausência no escopo cuja cobertura e candidatos foram conferidos, indicando data e limites. Candidato dataless plausível impede conclusão definitiva de ausência de modelo aplicável. `absence_proven: false` no helper é deliberado: a decisão exige avaliação humana/da revisão, não resultado vazio.

No chat, explique o modelo provavelmente ou comprovadamente usado pelo assessor e, separadamente, aquele selecionado agora, conforme o núcleo. Conclusão anterior de ausência refutada deve ser corrigida expressamente. Proveniência não reabre decisões judiciais já dadas.

## Biblioteca atual

Comece pela referência da matéria e pelos modelos publicados em `biblioteca-modelos/<matéria>/` e `assessores-ia/<MATÉRIA>/`. Leia o arquivo atual e sua condição de uso. Essa é a biblioteca operacional; nome de arquivo em acervo histórico não prevalece sobre ela.

Antes de tratar um original como novo, consulte `biblioteca-modelos/_catalogacao/modelos-usados-atualmente/incorporacao-geradores.json`. Esse manifesto liga originais, hashes, diffs, geradores e destinos do lote já incorporado. Correspondência ali registrada evita reingerir o mesmo texto como candidato independente.

## Acervos autorais e históricos

Acervo anterior do magistrado, de outra vara ou de outro rito, entra pelas fontes externas de `configuracao/fontes-de-modelos.json`. Confira a nota de proveniência da matéria antes dos DOCX: texto escrito para outro rito pode conter dado identificador e fórmula que não vale no atual.

Os acervos de autoria do magistrado, os de outros juízes e o relatório de recuperação dos modelos do gabinete estão em `../skills/orientacoes-judiciais/SKILL.md`, `## Dados locais`. Preserve na ficha do candidato a distinção entre material autoral, fonte histórica e comparação externa; nome ou pasta não provam autoria.

`biblioteca-modelos/_ingestao/candidatos-modelos-legado.md` é levantamento de 06/08/2026. Serve como pista temática, não como status atual. Sempre confronte seu candidato com o manifesto de incorporação e o inventário real da matéria.

## Comparação

Na seleção comum, bastam o caminho e a compatibilidade do texto usado. Em investigação de proveniência ou comparação de versões, registre também a evidência de origem, hash, data/versão e diferenças materiais no controle já existente; não crie ficha para cada candidato descartado por rotina. Compare o conteúdo integral, não só nome ou parágrafo inicial. Arquivos de mesmo nome podem ter versões distintas; arquivos com nomes distintos podem ser duplicatas.

Use um candidato na revisão somente nos limites admitidos pelo núcleo e por `revisar-minuta`. Trecho autoral ainda não incorporado pode integrar a peça após as conferências da regra 1 do núcleo; transformá-lo em modelo reutilizável pertence a `criar-modelo` e exige o fluxo e a autorização dessa modalidade.
