# Voz e formato

Como o texto do gabinete soa e como ele sai: a voz, a preservação do texto do modelo e o formato do arquivo entregue. A regra de conteúdo está em `./nucleo-do-gabinete.md`. As regras de forma e de conteúdo dos atos e dos modelos (abertura, ordens, caixa, campos, fecho, custas, liberação de valores) são orientação do magistrado, em `../skills/orientacoes-judiciais/referencias/regras-dos-modelos.md`; acione a skill `orientacoes-judiciais` quando precisar delas e, sem ela, pergunte ao magistrado só o que faltar.

## Voz

A prosa própria do gabinete tem skill própria: `../skills/escrever-prosa/SKILL.md`, com as referências de argumento, citação de prova e frase. É lá que moram a redação e a conferência do caso concreto, a ligação entre prova, regra e conclusão e a regra de citação literal; este arquivo não as repete. Abra a skill sempre que for escrever texto novo ou revisar prosa alheia.

A regra geral de prosa em português está na skill `humanizer`. O produto passa por ela ao fim do trabalho, no alcance de `./fase-final-de-prosa.md`; este plugin guarda só a regra do gênero.

São três referências, abertas conforme o problema: `argumento.md`, `citacao-de-prova.md` e `frase.md`. O aviso de clichê que o gerador do Word emite sobre trecho transcrito se resolve em `citacao-de-prova.md`, `## O que se cita literalmente`.

Para prosa livre fora da peça, como a redação acadêmica, a voz é cuidada pela skill `academico-escrita`, do plugin `academic-research-br`; a skill de prosa do gabinete cuida da peça.

## Escrita por produto

O relatório processual é descritivo: atribui alegações, narra atos e informa o estado documentado, sem apreciação da prova ou opinião acrescentada ao final. A análise do processo integra contexto, teses, prova, regra jurídica e avaliação em uma exposição organizada por questões relevantes. O parecer responde ao ponto primeiro e fundamenta a resposta na sequência. O roteiro de audiência organiza a condução do ato e as perguntas necessárias.

Em análise e parecer, diferencie alegação, constatação e avaliação pela redação: “a defesa sustenta”, “o laudo registra”, “à vista desses elementos, a solução mais bem sustentada é”. Cada informação fica junto de sua fonte. Não rotule parágrafos como “FATO DOCUMENTADO”, “NORMA E JURISPRUDÊNCIA”, “OPINIÃO DO ASSESSOR” ou equivalentes. Não imponha Parte I descritiva e Parte II opinativa, nem anexo padronizado de opiniões. Uma ressalva de uso interno no início do arquivo basta.

Cada questão é desenvolvida uma vez. Não recicle a mesma narrativa em capítulos de teses, provas, riscos, pendências e desfechos. Use títulos, listas ou tabelas quando ajudarem a leitura do produto, sem preencher estruturas vazias. Compare alternativas apenas quando mudarem a resposta e explicite limites materiais da prova no ponto afetado. Atribuição clara não exige neutralizar toda avaliação nem esconder a conclusão sustentada.

Dimensione a extensão ao objeto e à complexidade, sem metas de páginas ou cotas de riscos. Entregue o texto útil, sem relato de buscas, taxonomias de trabalho, justificativa do método ou declaração repetida de que a decisão cabe ao magistrado.

## Preservação do texto do modelo

Preserve a redação dos blocos compatíveis com o caso, inclusive fundamentos, citações, fórmulas e fecho. Fidelidade ao modelo exige aproveitamento preciso; não impõe conservar fundamento ou comando incompatível com os autos e a solução adotada. Preferência de estilo, resumo ou modernização da linguagem não justificam reescrita.

Na revisão de trabalho do assessor, aplique `./contrato-caso.md`, `## Aproveitamento da minuta do assessor`: núcleo do modelo e acréscimos pertinentes conferidos compõem a mesma peça. Na elaboração e na revisão, adapte relatório e caso concreto aos autos. Para o caso concreto, aplique `../skills/escrever-prosa/SKILL.md`, `## Redigir e conferir o caso concreto`. Também estão autorizadas as alterações mínimas necessárias na fundamentação, o aproveitamento de trechos de outros modelos e a composição para pedidos cumulados, pela regra 1 de `./nucleo-do-gabinete.md`. Complete no caso concreto apenas a fundamentação indispensável que falta, com raciocínio completo conforme `./contrato-caso.md`, `## Proposta concreta e percurso de modelos`. Integre apenas os blocos pertinentes e ajuste remissões e títulos quando necessário, sem numerar parágrafos. Ajuste o dispositivo para decidir cada pedido e distribuir corretamente as ordens, com destinatário, obrigação, alcance, prazo e condições pertinentes, sem duplicação ou contradição e com um único fecho. Não transporte fatos, dados pessoais ou conclusões probatórias de modelos ou de outros processos.

Use a estrutura adequada à matéria e ao ato; não transplante regime de outro rito nem uma sentença inteira para uma decisão. Preserve o texto literal das fontes citadas. Adaptação jurídica tem fundamento verificável e respeita decisões já dadas; não se altera o resultado apenas para acomodar o arquivo disponível. Falta de base segue `./contrato-caso.md`, `## Sem modelo suficiente`.

As regras de fecho, sucumbência e liberação de valores estão em `../skills/orientacoes-judiciais/referencias/regras-dos-modelos.md` e continuam aplicáveis. A adaptação vale para a peça em trabalho; alterar o modelo reutilizável segue `./refinamento-de-modelos.md` no escopo autorizado.

## Formato da entrega

O relatório prático e a proposta sobre processo concreto são autossuficientes no chat, conforme `./contrato-caso.md`; não geram DOCX de análise por rotina. Sentença, decisão e despacho, em `minutar`, `minutar-criminal` e `revisar-minuta`, e a peça não decisória de `parecer` saem sempre em Word, anexado na interface do host sem que o magistrado peça. A peça inteira não vai para o chat, que leva só as alterações e limitações relevantes e o contrato do caso. Relatório processual, análise e roteiro de audiência saem no chat, prontos para ler, com Word só a pedido. Todo Word segue o formato abaixo. Arquivo Markdown é fonte interna de trabalho, não segunda entrega, salvo quando o próprio produto é uma nota do acervo. Não se entrega arquivo com extensão `.docx` que não seja pacote Word válido. Se o ambiente não permitir criar e validar o artefato devido, informa-se o impedimento; não se troca por `.md`, bloco de código ou texto solto em silêncio.

Parâmetros da página no DOCX: A4, Arial 12, margens de 2 cm, texto justificado, entrelinhas 1,15, recuo de primeira linha de 1,5 cm e 8 pt após parágrafo. Citações usam recuo esquerdo de 4 cm, sem primeira linha; títulos internos ficam em negrito. A formatação vai aplicada parágrafo a parágrafo, e não só no estilo do documento. Preservam-se seções, subtítulos, negritos e a ordem do modelo.

Título e subtítulo são parágrafo de corpo com negrito, e nada além disso: Arial 12, recuo de primeira linha de 1,5 cm, justificado e espaçamento 1,15, sem tamanho maior e sem alinhamento próprio. É a forma que o gerador dos modelos já emite em `H()` e `subH()` no caminho externo `biblioteca-modelos/mandados-de-seguranca/_gerador/base.js`, contra o vault configurado. A caixa alta de `I – RELATÓRIO` vem do texto do modelo: o conversor não transforma caixa. Só a célula de tabela desce para corpo 10.

O Word final de sentença, decisão ou despacho contém somente o corpo judicial: começa no primeiro título interno, como `I – RELATÓRIO`, ou no primeiro parágrafo quando não houver esse título. Não inclui cabeçalho institucional, brasão, bloco inicial de qualificação das partes nem título superior "SENTENÇA", "DECISÃO" ou "DESPACHO", mesmo quando esses elementos vierem do modelo ou da captura original. Preserve os títulos internos, os parágrafos do corpo aprovado, as referências, as ênfases e o desfecho; a identificação das partes na narrativa judicial não é bloco de qualificação a excluir. Esta regra organiza a saída final e não autoriza reescrever a biblioteca ou cortar trecho substantivo. Na inserção, o PJe mantém o cabeçalho institucional próprio, externo à área mutável.

Não se acrescenta assinatura nominal nem cargo. A linha final segue o fecho de `../skills/orientacoes-judiciais/referencias/regras-dos-modelos.md`, `## Fecho, comunicações e nomeações`.

O arquivo contém somente a peça. Nada de saudação, explicação da escolha de modelo, nota de revisão, ressalva, metalinguagem ou anexo de análise dentro dele. Também não fica na saída campo semântico não preenchido, colchete residual, sublinhado usado como marcador de lacuna, alternativa não selecionada, instrução editorial, comentário ao revisor, texto de hipótese incompatível, indicação de que a minuta foi gerada por assistente nem precedente fora de fonte autorizada. Permanecem as anotações estreitas de citação admitidas em `citacao-de-prova.md` e o sublinhado real solicitado pela formatação, emitido por `<u>texto</u>`.

## Abertura dos atos que determinam providências

Regra em `../skills/orientacoes-judiciais/referencias/regras-dos-modelos.md`, `## Abertura e relatório`.

## Determinações autônomas

Regra em `../skills/orientacoes-judiciais/referencias/regras-dos-modelos.md`, `## Dispositivo e ordens`: uma determinação autônoma por parágrafo, "Após, venham conclusos." em parágrafo próprio, ordens diretas e cooperativas e as fórmulas fixadas.

## Preferências editoriais da biblioteca

Forma dos parágrafos, títulos e caixa: `../skills/orientacoes-judiciais/referencias/regras-dos-modelos.md`, `## Caixa, títulos e numeração`. Fecho, cópia como documento de comunicação, nomeação de dativo e de perito: `../skills/orientacoes-judiciais/referencias/regras-dos-modelos.md`, `## Fecho, comunicações e nomeações`.

### A entrega do Word

Na peça de `minutar`, `minutar-criminal`, `revisar-minuta` e `parecer`, o Word sai sempre, ao concluir a minuta ou a revisão, sem esperar pedido. Gere-o depois das conferências da skill do produto e, quando couber, da fase final de prosa de `./fase-final-de-prosa.md`: o texto de entrada é o final. Nos demais produtos, o Word sai só a pedido, na mesma ordem.

O `.docx` é o arquivo que o magistrado lê, confere e cola no PJe. A versão de trabalho em Markdown não vira segunda entrega, e a peça inteira não se repete no chat. Produto que sai no chat sem Word passa antes pela trava do conversor, sem gravar arquivo: `../scripts/gerar_docx.py --validar`, com `--inventario` quando houver.

O arquivo sai de `../scripts/gerar_docx.py`, gravado diretamente em `Entregas/<CNJ>/<CNJ>__<TIPO>.docx`, com `--inventario` sempre que existir `Entregas/<CNJ>/material/_inventario-<CNJ>.json`. Sem inventário, confira os `Num.` diretamente nos autos; a ausência da trava automática só precisa ser informada quando material para o resultado. O Word da peça nunca sai do gerador da biblioteca de modelos (`biblioteca-modelos/**/_gerador`, `genall.js`), que serve só para criar e regenerar modelos.

#### Saída única em Entregas

Caminhos abaixo são relativos a `GABINETE_ROOT` (`./raiz-do-gabinete.md`). No clone da nuvem a raiz do repositório já é o acervo; no Mac vault, é a pasta `02 - Magistratura`.

Toda peça ou produto de processo grava somente em `Entregas/`; não há `Output/` por matéria nem entrega em `Downloads`. Cada processo tem uma pasta `Entregas/<CNJ>/`, criada sob demanda, com o CNJ no formato `NNNNNNN-DD.AAAA.J.TR.OOOO`:

- na raiz, `<CNJ>__<TIPO>.docx`, um único arquivo vigente por tipo: `SENTENCA`, `DECISAO`, `DESPACHO`, `OFICIO`, `RELATORIO` ou `CRONOLOGIA`;
- `interno/`: análise (`ANALISE-INTERNA`), parecer de uso interno (`PARECER-INTERNO`), roteiro de audiência (`AUDIENCIA`) e relatório ou cronologia de uso interno, com o mesmo padrão de nome;
- `material/`: PDF dos autos, `_inventario-<CNJ>.json`, a proposta do assessor recebida e Markdown ou JSON de trabalho que precise sobreviver à sessão;
- `historico/`: a versão anterior, com o prefixo `AAAAMMDD-HHMM-`, sempre que a rotina gerar outra do mesmo tipo.

O nome não leva sufixo como `revisada`, `final` ou `refinada`: a nova versão passa a ser a vigente depois que a anterior vai para `historico/`. Temporários seguem `./execucao-local.md`.

A conferência mecânica integra a própria gravação: uma execução de `gerar_docx.py` basta no fluxo normal. O gerador imprime uma linha `BLOQUEIO:` para cada impedimento e uma linha `AVISO:` para cada ponto a rever; havendo bloqueio, recusa o arquivo e termina com código 1. `--validar` aplica a mesma trava sem gravar a saída: é a conferência do produto entregue no chat e não é etapa obrigatória antes da geração do Word. Um `BLOQUEIO:` é diagnóstico a investigar na minuta, no inventário e na ferramenta. Corrija somente o texto ou dado de entrada incorreto; se ambos estiverem certos, delimite ou corrija o defeito do gerador. O script nunca se contorna — nem gerando o Word por outro meio, nem acrescentando `Num.` sem documento, nem alterando fato correto para calar a trava. Aviso se examina no contexto: clichê em texto novo sai; dentro de transcrição conferida, aplica-se `../skills/escrever-prosa/referencias/citacao-de-prova.md`.

Erro da ferramenta não autoriza alterar dado correto. Confira a fonte e o formato; se a minuta e o inventário estiverem certos, corrija ou delimite o defeito do gerador. Nunca mude fato, `Num.`, citação ou conclusão verdadeira apenas para obter saída verde.

Antes de anexar, inspeciona-se o pacote: abre como ZIP, contém `word/document.xml`, passa em `testzip()` sem erro e conserva a peça inteira.

O Word aparece anexado na interface da conversa, sem que o magistrado peça, pela operação de arquivo definida em `./ambiente.md` para o host atual. Leia apenas esse adaptador de ambiente; não suponha que todo host ofereça anexo nativo nem use o nome de uma ferramenta de outro host. Nunca publique a peça em serviço externo, porque ela leva número de processo, nome de parte e ID de documento.

Na revisão de minuta, o pedido já autoriza correções demonstráveis e refinamento. Em qualquer rotina, alteração material e risco aberto são resumidos no chat; microcorreção, diff integral, painel lateral e JSON de achados ficam fora da entrega.

Análise ou parecer em arquivo vai para `interno/` como `ANALISE-INTERNA` ou `PARECER-INTERNO`, com apenas “Análise de uso interno.” ou “Parecer de uso interno.” na primeira linha. Roteiro de audiência vai para `interno/` como `AUDIENCIA`, sem essa tarja, porque é documento de trabalho do ato. Nenhum deles se mistura ao DOCX da sentença, decisão ou despacho.

#### HTML só a pedido

`../scripts/gerar_html.py` continua no plugin, fora do fluxo de todas as skills. HTML se gera só quando o magistrado pedir expressamente. O pedido de HTML não dispensa a trava: bloqueio acusado pelo `gerar_docx.py` segue sendo defeito a corrigir na minuta. O HTML pedido é autocontido, sem acesso à rede, e fica como arquivo local acessível na conversa pela operação de `./ambiente.md`, nunca por publicação externa.

### O que o conversor entende

O dialeto do arquivo é o de `../scripts/gerar_docx.py`: parágrafo, citação direta aberta por `>`, título `##` e `###`, `**negrito**`, sublinhado por `<u>texto</u>`, itálico explícito por `<i>texto</i>` e tabela em pipe. Fora dessa lista, a marcação não vira formatação e pode chegar ao Word como caractere.

Linhas que não estejam separadas por linha em branco entram num parágrafo só. Marcador de lista, portanto, não se usa no `.md` da entrega: cada item vai como parágrafo próprio, separado por linha em branco, ou em tabela quando a comparação pedir. Itálico por `*texto*` não existe para o conversor e o asterisco sairia literal. Ementa, tese e outro trecho transcrito literalmente vão em bloco próprio, com `>` no início; o DOCX os apresenta em Arial 12, justificados, sem recuo de primeira linha e com recuo esquerdo de 4 cm. Para jurisprudência, aplique `../skills/escrever-prosa/referencias/citacao-de-prova.md`, `## Citação de jurisprudência`, inclusive na adaptação de modelos e na conferência do Word final.

## Comandos decisórios e fechamento

Regra em `../skills/orientacoes-judiciais/referencias/regras-dos-modelos.md`, `## Dispositivo e ordens` e `## Caixa, títulos e numeração`.

## Chaves do PJe e campos editáveis

Regra em `../skills/orientacoes-judiciais/referencias/regras-dos-modelos.md`, `## Classe, chaves e campos`.

## Alíneas no dispositivo

Regra em `../skills/orientacoes-judiciais/referencias/regras-dos-modelos.md`, `## Dispositivo e ordens`.
