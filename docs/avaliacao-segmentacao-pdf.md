# Avaliação da segmentação de PDFs para Codex e Claude Code

**Data da verificação:** 23 de setembro de 2026

**Escopo:** Codex desktop/CLI, Claude Code desktop/CLI e, apenas como referência técnica claramente separada, as APIs oficiais da OpenAI e da Anthropic.

**Fontes:** documentação oficial da OpenAI e da Anthropic e código local do `PDFdivididor10`. Não foram usadas fontes de terceiros.

> **Nota de 03/12/2026.** O magistrado decidiu que `minutar` e `revisar-minuta` fracionam automaticamente os autos recebidos em PDF, com os padrões do divisor, agora embutido em `scripts/fracionar_pdfs.py`. A regra está em `referencias/fracionamento-de-autos.md` e prevalece sobre a regra de decisão abaixo nessas duas skills. O estudo fica como registrado em 23/09/2026. A versão embutida já difere da auditada: limita a saída a 10 partes, impõe 10 MB por parte, confere hashes antes de reaproveitar saída e tem um modo que preserva o original no lugar.

## Conclusão executiva

O download integral dos autos continua necessário. O PDF original deve ser preservado como fonte canônica, porque garante completude, permite conferir a paginação e evita que uma falha na segmentação elimine silenciosamente uma parte do processo.

Segmentar o PDF não aumenta a janela de contexto do modelo e não melhora, por si só, a compreensão. Se todas as partes forem inseridas na mesma conversa ou lidas integralmente, o volume de texto e imagens permanece praticamente o mesmo e ainda há custo adicional de nomes, instruções, metadados e coordenação entre arquivos. Cortes arbitrários também podem separar uma peça de seus anexos ou uma decisão de sua fundamentação.

A segmentação é útil quando resolve um problema concreto: limite rígido de entrada, falha ou lentidão do extrator, PDF digitalizado muito denso, necessidade de OCR em lotes, repetição de uma etapa que falhou ou leitura seletiva de apenas um intervalo relevante. Para arquivos locais, a melhor regra inicial é preservar o original, extrair um inventário pesquisável e abrir páginas ou peças sob demanda. Se for preciso segmentar, os lotes devem respeitar, sempre que possível, os limites documentais do processo e trazer um manifesto que relacione cada parte às páginas do original.

## Quatro questões que não devem ser confundidas

| Questão | O que limita | Efeito da segmentação |
|---|---|---|
| Upload ou ingestão | Bytes, páginas ou tokens aceitos por uma interface/API | Pode tornar cada envio admissível, desde que cada parte respeite o limite aplicável |
| Janela de contexto | Quantidade total de tokens que o modelo recebe em uma chamada ou conversa | Não aumenta; carregar todas as partes recompõe o mesmo volume e pode acrescentar sobrecarga |
| Qualidade de leitura e recuperação | Capacidade de localizar e relacionar evidências relevantes | Ajuda quando permite seleção dirigida; pode piorar quando rompe a unidade documental ou dispersa a proveniência |
| Custo operacional | Tokens, imagens, OCR, tempo, armazenamento, repetição e risco de omissão | Reduz o custo somente se partes irrelevantes deixarem de ser processadas ou se o retrabalho ficar restrito ao lote que falhou |

## Codex desktop e CLI

### Arquivo local não é contexto automático

O Codex CLI trabalha sobre um diretório local, inspeciona arquivos e executa ferramentas instaladas. A documentação do aplicativo também descreve o trabalho em projetos e worktrees. A presença de um PDF no workspace não significa que todo o seu conteúdo foi colocado automaticamente na janela de contexto. O agente precisa abrir, extrair ou pesquisar o arquivo por meio das ferramentas disponíveis. Por isso, um PDF integral pode ficar armazenado localmente enquanto apenas resultados de busca, texto extraído e páginas decisivas chegam ao modelo.

As páginas oficiais consultadas do [Codex CLI](https://learn.chatgpt.com/docs/codex/cli) e do [aplicativo Codex](https://learn.chatgpt.com/docs/app) não publicam, nesta data, um limite específico de megabytes ou páginas para PDF. Portanto, não é correto importar automaticamente para o desktop ou a CLI os limites da API descritos abaixo. Também não é correto concluir, da ausência de um número publicado, que não exista limite prático na interface, no extrator, no sistema operacional ou no provedor usado.

### Limites oficiais da API OpenAI, quando o fluxo realmente usa a API

Na API, os [file inputs](https://developers.openai.com/api/docs/guides/file-inputs) aceitam arquivos individuais de até **50 MB**, e o total de arquivos de uma mesma requisição também é limitado a **50 MB**. Em modelos com visão, um PDF é processado com o texto extraído e uma imagem de cada página; ambos entram no modelo e aumentam o uso de tokens. A própria documentação recomenda o File Search para recuperação sobre arquivos grandes, em vez de passar o documento inteiro em cada requisição.

No [File Search/Retrieval](https://developers.openai.com/api/docs/guides/retrieval), o limite documentado é **512 MB e 5.000.000 de tokens por arquivo**. O serviço cria os trechos automaticamente; a configuração padrão informada é de 800 tokens por trecho com sobreposição de 400 tokens. Nesse fluxo, cortar fisicamente um PDF em blocos de 100 páginas não é necessário para obter chunking e pode fragmentar a proveniência documental. Pode continuar sendo útil por organização ou para contornar um erro específico de ingestão, mas não como requisito geral de contexto.

A janela depende do modelo usado. Como referência, o [GPT-5.6 Sol](https://developers.openai.com/api/docs/models/gpt-5.6-sol), modelo de execução quando este estudo foi preparado em 23/09/2026, documenta janela de **1.050.000 tokens** e saída máxima de 128.000 tokens; a coordenação usa GPT-6 Astra, cuja janela se confere na documentação oficial antes de apoiar nela uma decisão de segmentar. Isso não transforma um PDF de qualquer tamanho em leitura gratuita ou infalível: texto, imagens, histórico, instruções, resultados de ferramentas e resposta competem pela janela. A [compactação](https://developers.openai.com/api/docs/guides/compaction) preserva a continuidade de interações longas ao condensar o histórico, mas também não amplia o limite da chamada nem substitui uma estratégia de recuperação seletiva.

### Consequência para o Codex

Para o fluxo local do Codex, não há base documental para dividir todo PDF com 100 páginas ou mais. Deve-se começar pelo arquivo integral e usar ferramentas locais para contar páginas, extrair texto, identificar peças e pesquisar termos. A divisão passa a ser indicada se a ferramenta de leitura/OCR falhar, se o lote ficar excessivamente lento, se for necessário restringir uma nova tentativa a um intervalo ou se o caminho escolhido enviar o PDF à API e o arquivo ultrapassar o limite dessa API.

## Claude Code desktop e CLI

### Diferença entre desktop e CLI

A documentação do [Claude Code Desktop](https://code.claude.com/docs/en/desktop) informa que o aplicativo aceita anexos e menções a imagens, PDFs e outros arquivos. A mesma comparação oficial registra anexos de PDF no desktop e marca anexos como indisponíveis na CLI. Isso não impede a CLI de trabalhar com arquivos do diretório por meio das ferramentas locais; significa que o mecanismo é acesso ao workspace, e não um anexo gráfico equivalente ao desktop.

A página oficial do desktop não publica, nesta data, um teto numérico próprio de páginas ou megabytes para anexos PDF. Assim, os limites da API Anthropic abaixo servem como referência técnica para integrações que realmente usam a API, e como margem prudente de planejamento quando a implementação do cliente não é documentada, mas não devem ser apresentados como limite confirmado da interface Claude Code Desktop.

### Limites oficiais da API Anthropic

O guia de [suporte a PDF da Claude API](https://platform.claude.com/docs/en/build-with-claude/pdf-support) documenta:

- requisição de até **32 MB**, incluindo o PDF e o restante do payload;
- até **600 páginas** em modelos com janela de 1 milhão de tokens;
- até **100 páginas** quando a janela do pedido for inferior a 1 milhão de tokens;
- PDF padrão, sem senha ou criptografia;
- possibilidade de o contexto se esgotar antes do teto de páginas em documentos densos.

Cada página é convertida em imagem e tem o texto extraído. A estimativa oficial é de aproximadamente **1.500 a 3.000 tokens de texto por página**, além do custo da imagem. O guia recomenda dividir PDFs grandes em seções quando necessário e reduzir a resolução quando apropriado. Esses números explicam por que 600 páginas é um teto de entrada, não uma promessa de leitura igualmente boa para qualquer PDF de 600 páginas.

Os modelos principais atuais listados na [visão geral de modelos](https://platform.claude.com/docs/en/models/overview) têm janela de 1 milhão de tokens, enquanto modelos menores podem ter janela de 200 mil tokens. A página de [janelas de contexto](https://platform.claude.com/docs/en/build-with-claude/context-windows) esclarece que mensagens, documentos, imagens, resultados de ferramentas, definições de ferramentas e a resposta disputam a mesma janela. Ela também alerta que mais contexto não garante mais precisão: a recuperação pode degradar à medida que o contexto cresce.

No Claude Code, o comando [`/context`](https://code.claude.com/docs/en/commands) mostra o consumo da janela e `/compact` condensa a conversa. Isso ajuda a administrar uma sessão longa, mas não transforma a divisão física do PDF em aumento de contexto. O ganho aparece quando o agente seleciona somente os trechos pertinentes em cada etapa.

### Consequência para o Claude Code

No desktop, um PDF que funcione bem como anexo pode ser usado inteiro. Na CLI, o original deve ficar no diretório autorizado e ser lido com ferramentas locais. A segmentação torna-se indicada quando o PDF ou a requisição ultrapassa o limite da integração efetivamente usada, quando a densidade ameaça ocupar a janela, quando o parser/OCR falha ou quando a tarefa pode ser resolvida com poucos lotes bem identificados. O alvo fixo de 100 páginas é conservador para um modelo de 1 milhão de tokens, mas coincide apenas com o teto documentado para pedidos abaixo de 1 milhão; não é regra universal do Claude Code.

## Qualidade de recuperação e leitura jurídica

Dividir por páginas pode melhorar a operação sem melhorar a compreensão. O benefício real surge quando cada lote permite localizar uma peça e evitar que centenas de páginas irrelevantes disputem atenção. A divisão pode piorar o resultado se uma petição terminar em uma parte e seus documentos começarem em outra, se a paginação original for perdida ou se o agente deixar de consultar uma parte aparentemente irrelevante.

Para autos judiciais, a unidade preferencial é a peça ou o documento do PJe, identificados pelo número do documento e pelas páginas do PDF original. Quando isso não puder ser detectado de forma confiável, intervalos contíguos ainda são aceitáveis, desde que o nome e o manifesto preservem o intervalo original e haja uma pequena sobreposição ou uma regra explícita para consultar as páginas vizinhas ao encontrar um corte de peça.

O fluxo recomendado é:

1. baixar e preservar o arquivo integral;
2. registrar tamanho, quantidade de páginas e, se possível, hash do original;
3. tentar extração de texto e inventário de peças sem carregar o PDF inteiro no prompt;
4. pesquisar no inventário e abrir somente as peças ou páginas relevantes;
5. segmentar apenas diante de limite, falha, lentidão, OCR ou necessidade de lotes recuperáveis;
6. manter manifesto com nome da parte, páginas inicial e final do original, quantidade de páginas e hash da parte;
7. validar a soma/continuidade das páginas e conferir visualmente amostras e pontos de corte;
8. conservar o PDF integral junto das partes e citar sempre a paginação ou o identificador original.

Enviar todas as partes simultaneamente elimina quase todo o ganho. A vantagem econômica e cognitiva vem da seleção: carregar uma parte de cada vez ou apenas as partes recuperadas por busca.

## Auditoria do `PDFdivididor10`

Foram inspecionados o README e o arquivo Python local em:

- `<pasta-de-ferramentas>/PDFdivididor10/README.md`
- `<pasta-de-ferramentas>/PDFdivididor10/fracionar_pdfs.py`

### O que o script garante

Com os parâmetros padrão, PDFs com menos de 100 páginas são copiados inteiros. A partir de 100 páginas, a quantidade de partes é calculada por `ceil(total_de_paginas / 100)` e as páginas são distribuídas de modo aproximadamente uniforme entre intervalos contíguos. Por exemplo, 150 páginas viram duas partes de 75, e não uma de 100 e outra de 50. Os nomes informam o número da parte e o intervalo de páginas do PDF original. O script grava metadados básicos e move os arquivos de entrada processados para uma pasta de processados, em vez de apagá-los.

### O que o script não garante

Apesar do nome `PDFdivididor10`, não existe limite de dez partes. Um PDF de 1.001 páginas, com a configuração padrão, produz 11 partes. O código limita páginas por parte, não quantidade de arquivos.

O script também não impõe limite de megabytes, tokens ou tamanho total da requisição. Uma parte com poucas páginas digitalizadas em alta resolução pode continuar acima de 32 MB ou 50 MB. Portanto, ele não garante conformidade com a API Anthropic, com a API OpenAI nem com qualquer limite não publicado dos aplicativos.

Há outras limitações relevantes para automação:

- uma pasta de saída é considerada já processada se contiver o arquivo de metadados **ou qualquer PDF**; o script não confere se todas as partes esperadas existem;
- se uma execução falhar depois de escrever algumas partes, os arquivos parciais podem permanecer, e uma nova execução sem `--overwrite` pode tratar a saída incompleta como pronta;
- não há hash do original ou das partes, reabertura das saídas, conferência pós-gravação do total de páginas, teste de extração de texto ou inspeção de legibilidade;
- o `PdfWriter` adiciona as páginas a novos arquivos, mas o script não copia nem valida explicitamente marcadores, anexos incorporados, formulários e outros recursos do documento;
- não há detecção de limites de peças processuais; o corte é puramente aritmético;
- os parâmetros são validados apenas como positivos. Se `--min-pages-to-split` for configurado acima de `--pages-per-part`, um PDF abaixo do primeiro limiar pode permanecer inteiro apesar de exceder o alvo de páginas por parte.

O script é útil como divisor mecânico e preserva intervalos contíguos legíveis nos nomes. Antes de integrá-lo a um fluxo automático de gabinete, ele precisaria validar completude e integridade, definir uma política de retomada segura, aceitar um teto por bytes e, idealmente, cortar por peça processual. O original deve continuar preservado independentemente dessas melhorias.

## Regra de decisão recomendada

**Não segmentar por padrão** quando o PDF está disponível no workspace, a extração local funciona e o agente pode pesquisar/abrir páginas seletivamente; quando a ingestão por File Search aceita o original; ou quando o arquivo cabe no canal de entrada usado e a tarefa exige relações entre partes distantes dos autos.

**Segmentar** quando houver ao menos um destes gatilhos verificáveis:

- o arquivo ou a requisição excede o limite documentado do canal realmente usado;
- a quantidade de páginas excede o teto do modelo/API realmente usado;
- a estimativa de tokens, incluindo imagens e histórico, aproxima-se da janela disponível;
- o extrator, visualizador ou OCR falha, fica instável ou torna a retomada muito cara;
- a investigação já delimitou peças ou intervalos relevantes e processar só esses lotes economiza contexto;
- é necessário tornar repetíveis lotes de OCR, revisão ou extração.

Quando a segmentação for necessária, deve-se preferir lotes por peça ou seção. Se isso não for possível, usar intervalos contíguos com manifesto, validação e referência às páginas originais. O número de partes deve resultar do limite concreto encontrado; “dez arquivos” e “cem páginas” não são limites gerais do Codex ou do Claude Code.

## Fontes oficiais consultadas

- OpenAI, [File inputs](https://developers.openai.com/api/docs/guides/file-inputs), consultado em 23 set. 2026.
- OpenAI, [Retrieval and File Search](https://developers.openai.com/api/docs/guides/retrieval), consultado em 23 set. 2026.
- OpenAI, [GPT-5.6 Sol](https://developers.openai.com/api/docs/models/gpt-5.6-sol), consultado em 23 set. 2026.
- OpenAI, [Compaction](https://developers.openai.com/api/docs/guides/compaction), consultado em 23 set. 2026.
- OpenAI, [Codex CLI](https://learn.chatgpt.com/docs/codex/cli), consultado em 23 set. 2026.
- OpenAI, [Codex app](https://learn.chatgpt.com/docs/app), consultado em 23 set. 2026.
- Anthropic, [PDF support](https://platform.claude.com/docs/en/build-with-claude/pdf-support), consultado em 23 set. 2026.
- Anthropic, [Models overview](https://platform.claude.com/docs/en/models/overview), consultado em 23 set. 2026.
- Anthropic, [Context windows](https://platform.claude.com/docs/en/build-with-claude/context-windows), consultado em 23 set. 2026.
- Anthropic, [Claude Code Desktop](https://code.claude.com/docs/en/desktop), consultado em 23 set. 2026.
- Anthropic, [Claude Code commands](https://code.claude.com/docs/en/commands), consultado em 23 set. 2026.
