# Execução do trabalho

Como percorrer o material necessário sem transformar toda tarefa numa cadeia de fases. O padrão é uma sessão e uma entrega útil, dimensionadas pelo produto.

## Proporcionalidade por produto

**Cenário curto — consulta pontual.** Questão → fonte → chat. Localize no workspace o documento ou dado já disponível, confira a fonte jurídica precisa e responda. Sem inventário, sem modelo, sem Word, sem painel, sem agentes, sem registro do método e sem revisão adicional por rotina.

**Cenário complexo — minuta ou análise integral.** Leia integralmente os autos relevantes, identifique as questões decisivas, consulte a referência da matéria, use modelo somente quando a modalidade o exigir, entregue o relatório prático e a proposta pelo contrato `./contrato-caso.md`; produza e valide DOCX quando o produto pedido for documento ou peça judicial final. Inventário, exploração mecânica e apoio paralelo só entram quando o volume ou a fragmentação dos autos compensarem seu custo.

Entre esses extremos, aplique apenas as fases que alterem a qualidade ou a segurança do produto. Não imponha quantidade fixa de resultados, perguntas, riscos, agentes ou rodadas; não documente o método quando o magistrado pediu o resultado.

Quando a tarefa fizer parte de uma orquestração de projeto, o contexto principal coordena a execução e confere os pontos críticos do produto. O redator revisa o próprio produto; não há etapa de revisão delegada. Quem faz o quê está em `## Delegação`.

## O fluxo antes de redigir

Localize os materiais do pedido, confira as fontes necessárias e entregue o produto pela skill correspondente. As condições de fonte, escolha e entrega estão no núcleo e no `./contrato-caso.md`; não percorra um segundo fluxo equivalente.

Cronologia, inventário e registros intermediários são auxiliares quando ajudarem a cobrir o material. Ao mudar de modalidade ou retomar a tarefa, aproveite o que continua válido. Alteração de arquivo exige reconferir apenas a seleção ou conclusão afetada; não reinicia toda a leitura.

## Leitura e atualização dos autos

Na primeira minuta ou análise integral, a leitura dos autos relevantes é integral. Em `minutar` e `revisar-minuta`, os autos em PDF se leem pelas partes de `./fracionamento-de-autos.md`. Consulta pontual claramente delimitada usa leitura proporcional dos documentos que sustentam o ponto, sem transformar a pergunta em auditoria do processo inteiro.

Em continuação posterior, a leitura é incremental: leia o que entrou ou mudou desde a passagem anterior e reaproveite o que permanece válido. Antes de fechar, reconfira na fonte toda premissa decisiva para desfecho, dispositivo, prazo, risco ou recomendação. Mudança material nos autos substitui a conclusão anterior; simples passagem do tempo não obriga recomeçar do zero.

## Autos volumosos

Volume grande admite exploração mecânica para localizar documento, data, página e `Num.`. Ela pode ser feita com extração local ou pelo mecânico, conforme `## Delegação`. O resultado é inventário, nunca conclusão jurídica.

A leitura principal reconfere na fonte todo fato capaz de sustentar desfecho, dispositivo, prazo, risco ou pergunta de audiência. Nas demais modalidades, processo pequeno e PDF único não se fatiam: a coordenação custaria mais que a leitura.

## Delegação

A conversa principal conduz a tarefa inteira e responde por ela. Delegar é exceção que se paga: vale quando o volume é mecânico e verificável ou quando uma dúvida técnica decisiva pede o advisor. Tarefa que cabe na conversa principal fica nela.

São três papéis. O **redator** é o modelo da conversa principal: lê, redige, revisa o próprio produto e decide o que aplicar. O **mecânico** faz volume verificável — varrer autos, inventariar documentos e `Num.`, extrair trechos, buscar literalmente, gerar arquivo por script e conferir mecanicamente — e não conclui questão jurídica. O **advisor** só é consultado quando o redator não consegue resolver pelas fontes um ponto que muda o resultado: interpretação de norma, valoração de prova ou coerência do argumento. O advisor lê, não grava arquivo e devolve parecer; o redator decide e aplica. Escolha que pertence ao magistrado vai a ele pelo `./metodo-de-grill.md`, nunca ao advisor. A consulta não é etapa automática.

Só a conversa principal delega, com no máximo dois delegados ativos; delegado não cria outro agente nem escala por conta própria. Modelo, esforço e ferramenta de cada papel estão em `./ambiente.md`; fixe-os em cada chamada. Instrução do usuário no ambiente prevalece sobre o padrão do adaptador. Onde o ambiente não oferecer delegação, faça tudo na conversa principal e leve a dúvida decisiva ao magistrado.

O pedido ao delegado é autossuficiente: objetivo, caminhos absolutos, formato do retorno e limites de escrita. As regras jurídicas não viajam em resumo; quando o trabalho depende de uma delas, indique o arquivo e a seção. Ao advisor, diga qual é o ponto, por que ele muda o resultado e onde ele aparece no produto. Na extração de prova, exija que o mecânico distinga documento ausente dos autos de documento localizado que ele não conseguiu ler; essa falha técnica não prova insuficiência. Valoração, distribuição do ônus e consequência continuam na conversa principal, com `./julgamento-prova-e-onus.md` quando acionado. O retorno do delegado é material a conferir e não substitui a contextualização publicada na conversa do processo; todo fato que sustente desfecho, dispositivo, prazo ou pergunta de audiência se reconfere na fonte pela conversa principal. Complexidade superveniente ou falha material no trabalho mecânico volta ao redator, sem repetir o mesmo trabalho no mecânico.

## Trava mecânica

Quando a exploração gerar `Entregas/<CNJ>/material/_inventario-<CNJ>.json`, use o formato `[{num, tipo, data, arquivo, paginas}]`, uma entrada por documento localizado. Passe esse arquivo a `gerar_docx.py --inventario`; o conversor bloqueia `Num.` inexistente.

Sem inventário, a conferência documental continua obrigatória. Explique a ausência da trava automática no chat somente quando essa limitação for material para o produto ou para um risco identificado. Autos lidos diretamente não exigem inventário nem alerta de rotina apenas para cumprir rito.

## Rodadas

O fluxo normal termina na primeira entrega. Nova rodada só existe se o magistrado responder a decisão bloqueante ou pedir ajuste. Correção demonstrável, preenchimento, pesquisa necessária e refinamento já autorizados pelo pedido entram na primeira passagem.

## Resolução autônoma de entraves operacionais

Resolva entraves operacionais e técnicos de forma autônoma em qualquer harness que opere o plugin do gabinete e a extensão do PJe, mantendo o trabalho mecânico com o agente:

- **Diagnosticar antes de repetir:** quando um salvamento, preparo, classificação de movimentos, etiqueta ou transição de tarefa falhar ou estagnar, inspecione o estado real e os registros (`pje.json`, `salvos-no-pje.jsonl`, `extensao-pje.log`, `registro.json`, `repasse/`) até identificar a causa concreta. Em vez de repetir em loop a chamada parada, aja sobre a causa (por exemplo, use `preparar_marcados` somente para preparar itens novos e atue na fila ou na ponte quando o salvamento estagnar).
- **Mudar de estratégia e destravar o que é mecânico:** limpe ou reinicie fila presa, alinhe divergência de título × tarefa do PJe, resolva pontos já cobertos por metadados ou modelos aprovados e retente apenas o item afetado depois de remover o bloqueio.
- **Corrigir na raiz quando houver acesso ao código:** quando o harness tiver acesso ao repositório do Digilex ou da extensão e identificar defeito recorrente no código, siga `../skills/refinar-juridico/SKILL.md` para reproduzir o defeito em teste e corrigir a causa no código autorizado. Em todos os casos, preserve `src/decider.ts` e os modelos de decisão aprovados, editando-os apenas com autorização expressa.
- **Escalar ao magistrado apenas o que depende dele:** leve por `./metodo-de-grill.md` somente escolhas judiciais abertas (sem definição nas fontes, modelos ou metadados) e bloqueios externos de ação humana direta (login no PJe, CAPTCHA, janela de permissão ou navegador offline).
