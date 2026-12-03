# Arquitetura

## As camadas

```
referencias/nucleo-do-gabinete.md     as doze regras de trabalho; toda skill lê antes de produzir
referencias/<transversal>.md          voz e formato, fase final de prosa, fontes do vault, grill, orquestração, rito
referencias/materia-<x>.md            o que é próprio de cada matéria: modelos, distinções, armadilhas
skills/<skill>/SKILL.md               o percurso de uma modalidade
skills/<skill>/referencias/<y>.md     o detalhe que só aquela modalidade usa
scripts/                              geração, validação de DOCX, coleta e bootstrap
```

A skill é a porta de entrada e manda ler o núcleo. Depois, abra apenas as referências cujas condições se aplicam: `contrato-caso.md` para análise/revisão e entrega no chat; `execucao-local.md` para operações locais; `fracionamento-de-autos.md` para autos em PDF em `minutar` e `revisar-minuta`; `fontes-de-modelos.md` para seleção e busca de modelos. A referência de matéria complementa o método com as distinções próprias, sem carregar todo o percurso técnico por rotina.

## Cada regra tem um lugar só

Skill, referência de matéria e README apontam para o arquivo que define a regra e não a reescrevem, nem em resumo. O plugin existe porque a mesma regra vivia em duas cópias que precisavam ser editadas juntas; reproduzir a regra em três arquivos recria o problema com mais um passo.

Disso decorre a regra de um salto: o ponteiro diz onde a regra está e quando abri-la, e chega nela direto. Cadeia de dois saltos — a skill manda ler uma referência, que manda ler outra — na prática não chega, e a regra que não chega é regra que não existe.

Onde um arquivo divergir do núcleo, prevalece o núcleo, e a divergência é defeito a corrigir.

## Caminhos relativos

De `skills/<x>/SKILL.md` para as referências do plugin: `../../referencias/`.
De `skills/<x>/referencias/<y>.md`: `../../../referencias/`.
Entre skills: `../<outra-skill>/SKILL.md`.

`scripts/checar_plugin.py` confere esses links, acusa alvo inexistente e exige que cada skill tenha palavra de vitrine registrada nos dois manifestos.

## Camadas que se somam

Duas skills não competem quando uma é camada da outra. `minutar-criminal` não substitui `minutar`: acrescenta o que a matéria penal tem de próprio. `escrever-prosa` não substitui nenhuma: é a camada que as demais abrem quando vão escrever. Sua seção `## Redigir e conferir o caso concreto` contém a composição e a passagem editorial; as referências subordinadas detalham o argumento, a citação e a calibração da voz. Minutar, revisar, criar e auditar modelos apontam diretamente para essa seção no momento da escrita ou conferência.

A camada se declara na primeira seção da skill, com o caminho da skill-base, para que o percurso geral seja lido antes.

A regra geral de prosa em português fica fora do plugin, na skill `humanizer`. Toda skill que entrega texto a aciona ao fim do trabalho, pela fase separada de `referencias/fase-final-de-prosa.md`. O plugin guarda a regra do gênero, que prevalece no que for próprio dela.

## Os trabalhadores

`agents/executor.md` (o mecânico) e `agents/advisor.md` são os trabalhadores. O Claude Code os usa como agentes; os pacotes do Codex e do Antigravity levam o mesmo corpo, que os agentes de `codex-agents/` e os workers do `swarm` leem. Os papéis e as condições de delegação estão em `referencias/orquestracao.md`; o modelo e o esforço de cada papel ficam no adaptador de cada harness, em `adapters/`.

O corpo do trabalhador não carrega regra jurídica: a conversa principal, que tem a skill carregada, passa no pedido os arquivos e seções que o trabalho exige. Quando delegar está em `referencias/orquestracao.md`, `## Delegação`.

## Os scripts

`gerar_docx.py` é o único caminho de saída da peça. Ele valida o pacote, imprime `BLOQUEIO:` para defeito que impede a entrega e `AVISO:` para ponto a rever, e recusa a gravação quando há bloqueio. Bloqueio é defeito da minuta: corrige-se a minuta, nunca o script.

`gerar_html.py` existe para pré-visualização a pedido expresso, fora do fluxo das skills.

`auditar_prosa.py` é a varredura mecânica da prosa dos geradores de modelos, usada por `auditar-modelos`. Ele lê código e não escreve nada; sai com 1 quando encontra veto de léxico.

`checar_plugin.py` confere o pacote materializado. Testes, construtor, inventário e documentação de desenvolvimento permanecem somente na fonte e não integram o runtime.

## Distribuição por host

A fonte mantém uma allowlist fechada e três adaptadores de ambiente. O construtor materializa uma raiz `gabinete` para cada host, com um único manifesto e `referencias/ambiente.md` substituído pelo adaptador correspondente. Esse adaptador trata apenas da entrega local do arquivo; regras jurídicas continuam nas referências comuns.

Arquivo não classificado, caminho inseguro, link simbólico, nome privado ou destino repetido interrompe a construção. Cada recibo fica fora do pacote e registra o SHA-256 de todos os arquivos distribuídos, sem incluir a si próprio.
