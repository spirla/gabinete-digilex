# Regras dos modelos

Fonte única das regras de forma e de conteúdo da sentença, da decisão e do despacho, para o modelo reutilizável e para a minuta feita a partir dele. Quem cria, revisa ou usa um modelo lê a mesma seção. Mudança de regra se faz aqui, numa edição só, e entra também em `../../../scripts/test_formulas_superadas.py` quando aposentar uma fórmula. Os demais documentos (referências do plugin, `AGENTS.md` da biblioteca e das matérias, skills) apontam para cá e não reescrevem a regra.

Vale a ordem expressa mais recente do magistrado sobre o tema. Registro de revisão, aprovação ou pesquisa conserva a redação da sua data e não serve de fonte de regra.

## Metadados, origem e aprovação

Todo modelo leva `hipotese`, `origem`, `aprovado` e `relatorio` na fonte de geração e no Markdown publicado; o procedimento está em `../../criar-modelo/SKILL.md`. Orientação de uso, alternativa, limite e cautela de composição vão nesses metadados, fora da peça.

Modelo novo sem documento da Vara nasce com `origem: 'sem-documento'` e `aprovado: false`. Exceção: o ato comum novo, escrito só com a lei, nasce aprovado. A aprovação de um conjunto identifica os arquivos daquele momento e não alcança modelos futuros.

O modelo aprovado vale para a hipótese equivalente em outra matéria, com a adaptação de partes, rito, fundamento legal e prazos; não se pede de novo aprovação de texto ou critério idêntico. Mudança que altere resultado, pressuposto jurídico, ônus, prova exigida ou alcance da medida vai ao magistrado, com o que muda e por quê. Em sentença, a autorização de reduzir campos e refinar relatório ou caso concreto não autoriza reescrever por rotina a fundamentação geral ou o dispositivo.

## Um ato por etapa

- Um modelo corresponde a uma decisão ou despacho identificável. Deferimento e indeferimento têm modelos próprios, com o resultado no nome.
- A decisão resolve o que está maduro. A etapa que depende de nova apreciação termina com a conclusão em parágrafo próprio: os autos voltam ao supervisor, que examina o resultado, prepara a próxima minuta e a submete ao magistrado. Quem cumpre a ordem não precisa interpretar o resultado para escolher a próxima medida.
- Ficam no mesmo ato as providências ligadas por pressupostos já definidos, as condições objetivas de cumprimento e as consequências legais já determinadas. Eventos que levam à mesma decisão partilham uma só conclusão, preservados os prazos e as manifestações de cada um.
- Quem cumpre recebe ato, destinatário, prazo, alcance e condições definidos; a escolha entre alternativas jurídicas fica com o gabinete.
- Cada parte faz as diligências ao seu alcance; o auxílio judicial se funda em necessidade concreta, informação reservada ou obstáculo demonstrado. Na execução, o regime é o de `./iniciativa-credor-execucao.md`; em conhecimento, previdenciário e MS, vale o regime próprio de prova e instrução, e o parágrafo dos arts. 771 e 797 do CPC não é fórmula geral para o mérito.

Execução frustrada (art. 921 do CPC): em regra, suspensão por um ano e arquivamento sobrestado, sem baixa, no mesmo ato, conforme `./iniciativa-credor-execucao.md`, `## Suspensão por execução frustrada`. Os autos já suspensos sem arquivamento recebem o ato próprio de arquivamento após a suspensão anual; os dois modelos convivem, e a escolha depende da fase e do que ocorreu nos autos.

## Abertura e relatório

Despacho e decisão simples começam pela questão a resolver ou pela determinação. Sem abertura genérica com classe e nomes das partes e sem "determino as seguintes providências" só para anunciar a sequência. Quando o ato determina providências sem relato suficiente, explique a pendência na medida necessária à compreensão da ordem, integrada ao texto; não anuncie a providência para depois repeti-la nem diga que "resta" praticar o ato. As premissas pré-preenchidas são conferidas nos autos.

O texto pré-preenchido representa a hipótese comum, não prova. A cobertura do relatório, a concisão entre relatório e fundamentação e as duas variantes de fechamento estão em `../../../referencias/relatorio-descritivo.md`. O relato brevíssimo segue direto à fundamentação ou à ordem, sem "É o relatório." e sem "Passo a decidir.", e o relatório desenvolvido conserva as duas fórmulas, em parágrafos separados, sem variantes ou numeração. As decisões simples sem relatório continuam diretamente na fundamentação ou na ordem; não crie relato apenas para inserir a fórmula. "Vieram os autos conclusos." só com registro do evento. "Passo a decidir." é transição para a fundamentação da peça completa e não integra o relatório entregue isoladamente. Nunca use "É o breve relatório".

Acórdão anterior descreve-se pelo que determinou; efeitos e consequências só se fundamentam quando necessários à decisão concreta. O caso concreto faz a subsunção, conforme `../../../referencias/caso-concreto-modelos.md` e a skill de prosa.

## Classe, chaves e campos

A classe é texto fixo: `AÇÃO DE PROCEDIMENTO COMUM CÍVEL` como padrão, ou a denominação própria do ato (`EMBARGOS À EXECUÇÃO`, `EMBARGOS DE DECLARAÇÃO`, `AÇÃO MONITÓRIA`, `CUMPRIMENTO DE SENTENÇA`, mandado de segurança). Não se usa a chave da classe judicial.

As chaves das partes são variáveis automáticas do PJe, não lacunas, e se preservam literalmente no modelo, inclusive maiúsculas e sinais:

- `#{processoTrfHome.processoPartePoloAtivoSemAdvogadoStr}`
- `#{processoTrfHome.processoPartePoloPassivoSemAdvogadoStr}`

Na minuta final viram as partes dos autos, sem negrito. Não precisam constar de toda peça.

Campo a preencher vai em marca-texto amarelo. Alerta, instrução e rótulo de hipótese dirigidos ao assessor vão em azul-claro `DDEBF7` (no Markdown, `<mark style="background-color: #DDEBF7">...</mark>`), e saem da minuta final. Rótulos semânticos em maiúsculas (`IDLIMINAR`, `IDPROVA`, `DATADECISÃO` e equivalentes) são campos: no Markdown, dentro de `<mark>...</mark>`, sem colchete e sem negrito. Na minuta final, cada campo recebe o dado comprovado, escolhe-se uma só alternativa, e não sobra colchete, rótulo, instrução nem marcador.

Pré-redija a hipótese repetitiva e conserve só as variáveis necessárias à decisão, à prova e ao cumprimento. Reduzir campos não autoriza reduzir razões, prova ou enfrentamento de teses. Nomes, contas, valores e IDs de exemplo viram campos.

## Caixa, títulos e numeração

Em maiúsculas: a fórmula de resultado completa (`JULGO PROCEDENTE`, `JULGO PARCIALMENTE PROCEDENTES` e variantes), os verbos decisórios do dispositivo, inclusive no infinitivo (`DECLARAR`, `CONDENAR`, `DETERMINAR`), as ordens (`CITE-SE`, `INTIMEM-SE`, `EXPEÇA-SE`, `OFICIE-SE`).

Em caixa normal, com inicial maiúscula só no início da frase, os nomes de ações, procedimentos e fases processuais no corpo ("cumprimento de sentença", "embargos à execução", "ação penal", "mandado de segurança"; Rafael, 14/12/2026), salvo em ementa, nome de modelo e campo a preencher, e "Comunique-se", "Cumpra-se", "Venham conclusos", "Observem-se", "Conste da citação", "Conste do mandado", "Conste da intimação" e suas variações, inclusive no meio da frase ("Comunique-se ao estabelecimento prisional"). Títulos, nomes de arquivo, transcrições, chaves e campos se preservam.

Nenhum modelo usa recurso automático do Word: estilo de título ou subtítulo, lista ou marcador automático, tabulação, quebra de página ou tamanho de fonte próprio. O texto colado no PJe perde essa formatação. O título é parágrafo comum em negrito, e os números dos títulos e dos itens de lista são digitados (forma do Word em `../../../referencias/voz-e-formato.md`, `## Formato da entrega`). Ato de até 450 palavras dispensa subtítulos (`biblioteca-modelos/_comum/subtitulos-proporcionais.js`).

Os parágrafos corridos de todos os modelos ficam sem numeração, inclusive em decisões simples, despachos, comunicações e cautelares pessoais criminais. Preserve a numeração própria de títulos, listas, quesitos e citações. Não normalize modelos antigos por rotina. Alterações de estrutura dependem do pedido; parágrafo corrido sai sem número. Na revisão, isso vale também para o parágrafo que a minuta do assessor numerou.

## Dispositivo e ordens

"Ante o exposto," fica no mesmo parágrafo do primeiro comando: "Ante o exposto, DENEGO A SEGURANÇA...".

Cada determinação autônoma em parágrafo próprio, mesmo na mesma fase. Junto do comando ficam destinatário, prazo, alcance, condições e anexos; a quantidade de verbos não decide a divisão. Alteração de classe e intimação para impugnar ficam separadas; ofício e seus anexos, juntos. "Após, venham conclusos." é determinação autônoma, em parágrafo próprio. Separe com a mínima alteração e confira na peça final.

As alíneas identificam só os comandos que resolvem os pedidos ou extinguem o processo: declaração, anulação, condenação, obrigação de fazer ou não fazer, rejeição e extinção. Tutela, custas, honorários, sucumbência, remessa necessária e comunicações ficam em parágrafos comuns, com os enunciados autônomos ("Confirmo a tutela", "A sentença não se submete à remessa necessária"), sem infinitivos soltos como "CONFIRMAR" ou "DISPENSAR".

Na sentença, o comando sobre a liminar (deferir, indeferir, confirmar, revogar) aparece só no dispositivo.

Ordens se enunciam como ordens ("CITE-SE", "o executado deverá continuar depositando"), não no futuro descritivo. A comunicação deve permitir ao destinatário entender o que pode ou deve fazer, o prazo, as condições e as consequências, explicando o termo técnico quando preciso. As consequências das ações e omissões da parte ficam explícitas, sem ressalvas genéricas.

Ordens a auxiliares e destinatários são diretas e cooperativas, com dever, objeto e prazo; sem advertências preventivas nem catálogos de punições. Adote a providência simples suficiente; diligência mais complexa responde a pedido da parte que identifique o obstáculo, salvo a exigida em lei ou de ofício. Sem frases de encaminhamento genérico ("Pedidos urgentes serão submetidos imediatamente ao juízo") nem rotinas internas da unidade.

Fórmulas fixadas:

- Embargos de declaração desprovidos: "NEGO PROVIMENTO AOS EMBARGOS DE DECLARAÇÃO".
- Após indeferir diligência inútil, o credor é intimado para "indicar providência útil", sem "outra".
- Não se afirma que o saque de RPV ou precatório independe de alvará, em nenhuma variante.
- Não se determinam por rotina o desarquivamento diante de pedido de prosseguimento nem a conclusão subsequente.

## Fecho, comunicações e nomeações

Toda peça completa (sentença, decisão ou despacho, de qualquer matéria) termina em dois parágrafos: "Comunique-se. Cumpra-se." e "[CIDADE/UF], data e assinatura digitais.". Não entram publicação, registro e intimação; delegação de atos à Secretaria; rotina de apelação, contrarrazões, remessa ao tribunal ou retratação; arquivamento automático após o trânsito em julgado. Módulo parcial não recebe fecho e precisa da marca de módulo no gerador. O mecanismo é `biblioteca-modelos/_comum/fecho-ordinatorio.js`.

Despacho e decisão completos levam, uma vez, antes do fecho: "Cópia deste despacho servirá como documento de comunicação." ou "Cópia desta decisão servirá como documento de comunicação.". A cópia com função própria de alvará, mandado, ofício ou fiança continua quando necessária.

O fecho substitui os encerramentos genéricos sem duplicá-los. Nas sentenças de mandado de segurança, omita a enumeração de quem deve ser intimado da sentença e a dispensa de nova intimação do Ministério Público Federal. Ficam os comandos próprios do caso: pagamento, cálculos, intimação ou ofício a destinatário certo, remessa necessária e arquivamento condicionado a providência do caso, como a destinação de bens.

Defensor dativo: a própria decisão nomeia o profissional identificado, "NOMEIO para atuar como defensor dativo o(a) advogado(a) [NOME]", sem remeter a nomeação à Secretaria ou ao sistema AJG; o AJG só paga. Na curadoria especial, a nomeação vem desde logo, condicionada à impossibilidade de atuação da DPU. Honorários do dativo no valor máximo da tabela aplicável da Resolução CJF 305/2014, identificada expressamente, sem campo de valor.

Perito: honorários no valor máximo da tabela da Resolução CJF 305/2014, identificada expressamente, sem valor numérico nem campo em aberto. Justiça Federal comum, inclusive previdenciários: "FIXO os honorários no valor máximo da Tabela II do Anexo Único da Resolução CJF 305/2014." Juizado Especial Federal: "FIXO os honorários no valor máximo da Tabela V do Anexo Único da Resolução CJF 305/2014." Exceção: na avaliação da aposentadoria da pessoa com deficiência pelo IFBrA/Fuzzy, o valor e a fundamentação estão no `AGENTS.md` do previdenciário. Nomeações médica e social em parágrafos separados. Teto ordinário não se confunde com majoração excepcional, que exige decisão fundamentada própria.

## Gratuidade, custas e honorários

É a regra 13 citada nos modelos e nas skills. O dispositivo-base atribui custas, despesas e honorários à parte efetivamente vencida. A procedência parcial, por si, não impõe rateio. Modelos gerais, procedentes ou improcedentes, contêm esse parágrafo único; blocos de sucumbência recíproca ficam nos modelos de procedência parcial e na adaptação concreta fundamentada. Preservam-se as regras próprias de MS, JEF, ACP, Fazenda Pública, reconhecimento e causalidade.

Redação objetiva, com o artigo breve entre parênteses. O modelo traz a fórmula da hipótese mais comum da sua fase; a `hipotese` aponta a alternativa e quando usá-la. A minuta transcreve a fórmula sem variação, ajustando só o polo (parte autora, impetrante, embargante, exequente) e o réu.

- **F1, gratuidade deferida na própria sentença:** "DEFIRO a gratuidade da justiça à parte autora (art. 98 do CPC e art. 1º, §§ 6º e 8º, da Lei nº 9.289/1996). Custas pela parte autora, suspensa a exigibilidade (art. 98, § 3º, do CPC)."
- **F2, gratuidade já deferida nos autos:** "Custas pela parte autora, suspensa a exigibilidade em razão da gratuidade (art. 98, § 3º, do CPC)."
- **F3, honorários de 10% devidos por beneficiário da gratuidade:** "Condeno a parte autora ao pagamento de honorários advocatícios de 10% sobre o valor atualizado da causa (art. 85, §§ 2º e 3º, do CPC), suspensa a exigibilidade em razão da gratuidade (art. 98, § 3º, do CPC)." Na desistência posterior à citação, a remissão é "(arts. 85, §§ 2º e 3º, e 90 do CPC)".
- **F4, suspensão após condenação por percentual a preencher ou pelas faixas do art. 85, § 3º:** "Suspensa a exigibilidade da sucumbência da parte autora, beneficiária da gratuidade (art. 98, § 3º, do CPC)."
- **F5, extinção antes da citação:** "Sem honorários advocatícios, porque o INSS não foi citado (art. 85 do CPC, a contrario sensu)."
- **F6, acordo homologado:** "DEFIRO a gratuidade da justiça à parte autora (art. 98 do CPC e art. 1º, §§ 6º e 8º, da Lei nº 9.289/1996). Sem honorários advocatícios, salvo o ajustado no acordo."

Em regra, o modelo de mérito traz F2 e a extintiva anterior à citação traz F1; havendo honorários de 10% a cargo do beneficiário, F3. Parte vencida sem gratuidade: suprime-se a frase de suspensão. Onde o modelo fixa honorários pelas faixas do art. 85, § 3º, contra ou a favor da Fazenda Pública, preservam-se as faixas e acrescenta-se F4. No cumprimento contra a Fazenda em que a exequente sai vencida, as custas seguem F2 com o polo da exequente; "Sem custas, por ser a executada isenta" só cabe quando a vencida é a Fazenda. Seguem o próprio modelo a isenção da União, das autarquias e das fundações (art. 4º, I, da Lei 9.289/1996, que não alcança as entidades fiscalizadoras do exercício profissional), os honorários em mandado de segurança (art. 25 da Lei 12.016/2009), a ação civil pública (art. 18 da Lei 7.347/1985) e as custas penais (art. 804 do CPP).

Na aplicação, identifique os pedidos autônomos acolhidos ou rejeitados e a importância de cada perda. Havendo decaimento mínimo, aplique o art. 86, parágrafo único, do CPC. Perdas relevantes de ambas as partes exigem calibração motivada, inclusive divisão em partes iguais quando justificada; individualize as bases e preserve a vedação à compensação dos honorários. A perda superior a 50% é sinal interno de revisão, não limiar legal; a relevância de pedido autônomo pode exigir esse exame antes dele. Êxito majoritário, isolado, não prova decaimento mínimo.

Dano moral acolhido em valor inferior ao estimado não gera sucumbência do autor por essa diferença. Dano moral integralmente rejeitado é pedido autônomo perdido quando cumulado; examine sua relevância no conjunto. A Súmula 326/STJ não cobre a rejeição integral. Pesquisa conferida: `biblioteca-modelos/civel/pesquisas/pesquisa-sucumbencia-dano-moral-20261005.md`. A composição do pedido de dano moral segue `./composicao-danos-morais.md`. A minuta traz a conclusão e sua razão concreta, sem copiar alternativas desta seção.

Critério da Justiça Federal: a gratuidade da pessoa natural não se decide só pelo CPC. Presume-se a insuficiência de quem comprova renda tributável dentro da faixa de redução máxima do imposto de renda; acima dela, exige-se prova da insuficiência efetiva; a presunção é relativa, e a prova em contrário cabe à parte adversa (art. 1º, §§ 6º a 8º, da Lei 9.289/1996, incluídos pela Lei 15.498/2026). Na decisão inicial sem modelo próprio de gratuidade, o deferimento cita a declaração (Num. e página), confere no CNIS o período e a renda mensal, diz que não há elementos que afastem a presunção e defere "nos termos do art. 98 do CPC e do art. 1º, §§ 6º e 8º, da Lei nº 9.289/1996" (bloco `deferimentoInicialPF` de `biblioteca-modelos/_comum/gratuidade-decisoes.js`).

Hipossuficiência: a afirmação em petição subscrita por advogado com poder específico (art. 105 do CPC) supre a declaração autônoma. A procuração isolada não faz a declaração, e a dispensa do documento não dispensa a comprovação econômica exigível no regime aplicável. Nos modelos de gratuidade, distinga declaração ausente ou irregular, prova econômica insuficiente e decisão já proferida, para pessoa natural ou jurídica.

## Liberação de valores

É a regra 14 citada nos modelos e nas skills. O despacho ou a decisão cujo comando autorize pagamento, levantamento, transferência de valores a parte ou terceiro, apropriação de valor penhorado, devolução de fiança, conversão em renda ou transmissão de requisitório contém, uma única vez e logo após esse comando, a cláusula aplicável, transcrita sem alteração e com o negrito indicado:

- **Geral:** "Antes da expedição de alvará, ofício ou outro **documento que autorize pagamento**, JUNTE-SE a minuta integral e INTIMEM-SE especificamente as partes para manifestação em 5 dias. Não havendo oposição, EXPEÇA-SE. Havendo oposição, venham conclusos."
- **RPV e precatório:** "Antes da transmissão do ofício requisitório ou da expedição de outro **documento que autorize pagamento**, JUNTE-SE a minuta integral e INTIMEM-SE especificamente as partes do seu teor (art. 13 da Resolução CJF 983/2026), com prazo de 5 dias para manifestação. Não havendo oposição, TRANSMITA-SE ou EXPEÇA-SE. Havendo oposição, venham conclusos."

Exceção: o despacho proferido quando a minuta do requisitório já está juntada (RPV E PRECATÓRIO - MINUTA - INTIMAÇÃO DO TEOR) não manda juntá-la. Ele intima as partes do inteiro teor da minuta, **documento que autorize pagamento**, com prazo de 5 dias (art. 13 da Resolução CJF 983/2026), e manda transmitir se não houver oposição.

Modelo cujo comando libera valores já traz a cláusula; suprimido o comando na minuta, suprime-se a cláusula. A ordem de levantar constrição só a atrai quando o dinheiro já estiver em conta judicial. Não a recebem, por isso, o desbloqueio pelo SISBAJUD de valor ainda retido na conta do executado, que o banco cumpre em 24 horas (art. 854, § 4º, do CPC); o desbloqueio de valor irrisório ou absorvido pelas custas; e a destinação de valores perdidos à União, ao FUNPEN ou ao FUNAD, que também dispensa contraditório prévio. Nenhuma sentença, de nenhuma matéria, traz a cláusula, a liquidação invertida nem a requisição dos honorários periciais; essas providências ficam no despacho ou na decisão que as executa. Pagamento de perito, intérprete ou defensor dativo pelo sistema AJG dispensa a cláusula e a intimação prévia. Se o mesmo ato autorizar outra liberação abrangida, a cláusula se aplica a ela. O prazo de 5 dias é determinação do magistrado: o art. 13 da Resolução CJF 983/2026 exige a intimação do teor do requisitório sem fixar prazo.

## Onde estão os temas vizinhos

| Tema | Fonte |
|---|---|
| Redação, caso concreto, citação de prova | `../../escrever-prosa/SKILL.md` |
| Cobertura e fechamento do relatório | `../../../referencias/relatorio-descritivo.md` |
| Ordem de análise no caso concreto | `../../../referencias/caso-concreto-modelos.md` |
| Prova, ônus e prova técnica | `../../../referencias/julgamento-prova-e-onus.md` |
| Diligências, pesquisas e constrições na execução | `./iniciativa-credor-execucao.md` |
| Preservação do texto do modelo e formato do Word entregue | `../../../referencias/voz-e-formato.md` |
| Criação, geração, conferência e metadados | `../../criar-modelo/SKILL.md` |
| Publicação, sincronização e MOC | `../../../referencias/fontes-do-vault.md`, `## Manutenção da biblioteca de modelos` |
| Nomes, gêneros e destinos | `biblioteca-modelos/AGENTS.md`, `## Publicação e nomes` |
| O que é próprio de cada matéria | a referência de uso da matéria, listada em `../../../referencias/mapa-de-materias.md`, e o `AGENTS.md` da pasta da matéria na biblioteca (manutenção) |
