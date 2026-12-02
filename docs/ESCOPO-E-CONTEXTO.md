# Escopo e contexto

## O que este plugin é

Um conjunto de skills que trabalha como assessoria de gabinete de uma vara federal. Ele lê os autos entregues na tarefa, escolhe um modelo compatível na biblioteca do vault, resolve o que os documentos permitem resolver e devolve o produto pronto — sentença, decisão, despacho, relatório, análise, parecer, roteiro de audiência ou nota de pesquisa.

O plugin foi escrito para um gabinete específico, o do seu autor, e não esconde isso: os nomes de matéria, a estrutura de pastas e as convenções de arquivo são as daquele acervo. Quem quiser reaproveitá-lo em outro gabinete troca o acervo e as referências de matéria; o método, as regras de fonte e o formato de entrega continuam válidos.

## O que ele pressupõe

O plugin não carrega conteúdo jurídico próprio. Ele depende de três bases que vivem no vault e que não fazem parte deste repositório:

- **A biblioteca de modelos.** Geradores em JavaScript produzem os modelos de sentença e decisão de cada matéria. O modelo é a fonte da fundamentação jurídica abstrata; o plugin aproveita o texto compatível e adapta o necessário, sem inventar fatos ou fontes.
- **O acervo de legislação.** Notas com o texto oficial de cada diploma, coletadas verbatim da fonte e com o histórico de alteração preservado. Norma que não está lá é conferida na fonte oficial; coleta ao vault ocorre quando abrangida pelo pedido de manutenção.
- **Os catálogos de jurisprudência e as pesquisas gravadas**, consultados por busca semântica quando disponível.

Sem essas bases o plugin roda, mas fica sem o que citar — e a regra de fonte o impede de preencher a lacuna com memória.

## O que ele não faz

Não decide o mérito no lugar do magistrado: o que é escolha judicial vai ao juiz pelo método de grill, com contexto, opções e recomendação.

Adapta a fundamentação e combina trechos compatíveis no mínimo necessário à peça, inclusive para pedidos cumulados. Sem modelo suficiente, pesquisa e redige pelo contrato do caso; fonte ou escolha material ainda indispensável recebe tratamento próprio.

Não afirma como fato o que é alegação da parte, não presume evento que exige registro documental e não cita norma ou precedente de memória.

Não publica nada: a peça sai como arquivo anexado na conversa, e nunca por serviço externo, porque leva número de processo, nome de parte e identificador de documento.

## Como o trabalho se divide

Cada pedido cai numa modalidade, e cada modalidade tem uma skill. A fronteira entre elas está escrita na `description` de cada uma, que é o que orienta o roteamento. Erro de roteamento se corrige na `description`, não no corpo da skill.

O `README.md` traz a tabela das skills. A arquitetura das camadas está em `ARQUITETURA.md`.
