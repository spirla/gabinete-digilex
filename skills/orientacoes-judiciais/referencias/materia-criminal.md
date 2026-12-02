# Matéria — Criminal

Para localizar os modelos publicados, pesquise por tema e gênero no MOC `biblioteca-modelos/criminal/moc-roteamento-modelos.md`, que transcreve a `hipotese`, a `origem` e o `aprovado` de cada arquivo. A conferência de atualidade e a manutenção seguem `../../../referencias/mapa-de-materias.md`, `## MOCs de roteamento`.

## Onde está e quem decide o quê

O gerador está em `biblioteca-modelos/criminal/_gerador/`, os modelos em `biblioteca-modelos/criminal/` e a base operacional em `assessores-ia/CRIMINAL/`, nos gêneros `SENTENÇAS/`, `DECISÕES/` e `DESPACHOS/`. Confira o arquivo selecionado e seu estado de aprovação; o alcance da busca segue `../../gabinete-pje-preparar/referencias/fontes-de-modelos.md`.

Esta referência é a entrada da matéria no plugin: diz como selecionar o modelo, como a parte se chama, onde está a base normativa e os limites de uso. A sistemática da biblioteca — convenção de nomes, forma das peças, insertos, custas, defensor dativo, liberação de valores, fecho, aprovação e regras próprias de cada família — tem fonte única em `biblioteca-modelos/criminal/AGENTS.md`, a que esta referência remete. A instrução de uso de cada modelo está no campo `hipotese` do seu frontmatter, ao lado de `origem` e `aprovado`.

## Seleção do modelo

Leia a `hipotese` dos candidatos antes de escolher; ela diz o gatilho, os limites e o modelo vizinho. Decisões e despachos vêm completos por pedido e resultado; fundamento só gera variante quando altera substancialmente a peça, conforme `AGENTS.md`. Os critérios se aplicam nesta ordem, e o critério seguinte só desempata dentro do anterior.

1. **Gênero e rito.** Mérito da ação penal, extinção da punibilidade ou do processo e habeas corpus extinto: `SENTENÇAS/`. Incidente: `DECISÕES/`. Ato de impulso: `DESPACHOS/`.
2. **Sentença de mérito:** (a) crime imputado e configuração fática — o que foi apreendido, com quem, em que concurso; (b) desfecho, condenatório ou absolutório, sendo a procedência parcial resolvida na condenatória, por alíneas; (c) data do fato, quando a lei no tempo separa arquivos (ECA) ou blocos internos (agrotóxicos, tráfico com arma, receptação, adulteração de sinal); (d) bifurcações jurídicas internas indicadas na `hipotese`; (e) insertos comuns da família.
3. **Extinção:** (a) causa extintiva; (b) prescrição punitiva efetivamente consumada — em abstrato, retroativa ou superveniente, cada qual em arquivo próprio — ou prescrição executória, respeitado o momento em que o prazo se completou; (c) pena apenas projetada segue o modelo de prescrição virtual. O trânsito posterior para ambas as partes não transforma em executória uma prescrição punitiva já consumada. Coisa julgada encerra a ação duplicada e preserva o título anterior.
4. **Flagrante e custódia:** (a) audiência de custódia já realizada ou decisão sobre o auto antes dela; (b) representação ou requerimento de preventiva (Súmula 676 do STJ); (c) configuração específica (moeda falsa com reiteração); (d) plantão ou expediente; (e) conjunto de cautelares efetivamente imposto. Ajustar circunstâncias pontuais sem criar outro arquivo para cada combinação.
5. **Cautelares após a decretação:** (a) objeto — revisão periódica ou prisão domiciliar; (b) resultado; (c) pressupostos próprios da pessoa e da medida. Pai único responsável e mãe têm versões completas; argumento adicional é integrado ao caso concreto, sem instrução de montagem no Word.
6. **Bens apreendidos:** (a) antes ou depois do trânsito em julgado; (b) objeto — uso provisório, restituição ou destinação; (c) resultado.
7. **Demais incidentes, despachos e habeas corpus:** pelo objeto do pedido e pelo resultado, conforme a `hipotese`. Quebra bancária com RIF ao Coaf tem versão cumulativa completa. Prorrogação de interceptação, pedido de dados locais de celular, coleta de perfil genético e transferência prisional têm atos próprios. Na destinação pós-trânsito, escolher pelo bem e pelo comando já contido no título; a decisão de cumprimento não cria perdimento novo.

Sem modelo suficiente, aplique `../../../referencias/contrato-caso.md`, `## Sem modelo suficiente`; `../../../referencias/roteiro-por-rito.md` auxilia o relatório. Estrutura aproveitável não fornece, por analogia, elementos de outro crime ou prova ausente.

## Como a parte se chama

Acusado, em toda prosa própria de peça criminal — sentença, decisão e despacho. Três coisas não seguem a regra, porque não são prosa própria: a fórmula do art. 386, V, do CPP, que diz "prova de ter o réu concorrido"; o texto de lei, ementa ou acórdão transcrito; e o plural e os compostos — "corréu", "todos os réus" —, que não nomeiam a parte daquele processo.

## Base normativa no vault

`legislacao/penal/` contém o Código Penal, a Lei nº 11.343/2006, a Lei nº 10.826/2003, a Lei nº 12.850/2013 e as RDCs Anvisa nº 660/2022 e nº 1.012 a 1.015/2026, estas coletadas verbatim da base oficial da Agência. `legislacao/processual-penal/` contém o Código de Processo Penal e a Lei nº 9.296/1996. Pesquisas e catálogos conferidos da matéria estão em `biblioteca-modelos/criminal/pesquisas/`.

Dispositivo ainda ausente do acervo é conferido na fonte oficial, conforme a regra 2 de `../../../referencias/nucleo-do-gabinete.md`.

## Limites

Aproveitamento estrutural ou de trecho de outra matéria exige compatibilidade demonstrada; não se importam padrões probatórios, consequências ou fórmulas de rito diverso. Gratuidade, custas e honorários não seguem as fórmulas F1 a F6 da regra 13 de `./regras-dos-modelos.md`: custas penais pelo art. 804 do CPP, conforme `AGENTS.md`. A cláusula de liberação observa o âmbito e as exceções da regra 14 de `./regras-dos-modelos.md`; nenhuma sentença a recebe. Modelo pendente segue o regime de aprovação e autorização de uso do núcleo, sem nova pergunta quando a sessão já resolveu a questão. Compatibilidade com o caso e conferência das fontes continuam necessárias.


### Bens nas sentenças e decisões autônomas

Conserve somente destinações usuais e pertinentes à família; demais bens e valores serão apreciados em decisão autônoma, com parágrafo expresso na sentença. A remuneração do dativo pode permanecer. Não inserir catálogo abstrato de bens. Usar os atos por tipo comum, inclusive imóvel, e resultado, com incidentes individualizados conforme Resolução CJF 780/2022, art. 1º, §§ 1º-A a 1º-E. Armas: Polícia Judicial da SJMS, com prova da aptidão, registro e entrega. Consultar `biblioteca-modelos/criminal/pesquisas/pesquisa-destinacao-bens-criminais-20261017.md` e os metadados antes de compor.
