---
name: configurar-gabinete
description: >-
  Use para a configuração do gabinete de quem vai usar o plugin: nome completo, cargo e vara, pasta onde estão os modelos, formação do acervo do gabinete, organização dos modelos por matéria com nomes padronizados, retirada de dados de partes, processos e documentos e MOC dos modelos. A pedido, revisa todos os modelos com o magistrado, em grill. Use na primeira instalação, depois de atualizar o plugin, na troca de vara, de pasta ou de máquina, e quando chegar um lote novo de modelos. Modelo isolado é criar-modelo; auditoria de prosa é auditar-modelos.
---

# Configurar o gabinete

O plugin chega sem nome, cargo, vara nem cidade: tudo isso vem desta configuração. Ela registra o que as demais skills precisariam perguntar a cada uso e entrega um acervo em que elas encontram os modelos. Aplique `../../referencias/nucleo-do-gabinete.md`.

Faça as etapas na ordem e pare na que o pedido alcançar. Etapa já feita só se refaz a pedido.

## Como perguntar

Pergunte pela ferramenta de perguntas do ambiente, a que mostra opções clicáveis e aceita resposta escrita: `AskUserQuestion` no Claude Code, a equivalente nos demais. Sem ferramenta assim, apresente as opções numeradas no chat.

- Dado que cabe em opções (cargo, tribunal, matéria, qual pasta, o que apagar) vai com as opções prontas, a recomendada primeiro.
- Dado livre (nome completo, vara, local do fecho) vai com o campo de resposta escrita; ofereça como opção o valor que você tiver encontrado na máquina ou nos modelos.
- Agrupe numa mesma caixa as perguntas que não dependem uma da outra, até o limite da ferramenta. Pergunta que depende de resposta anterior espera a rodada seguinte.
- Não pergunte o que der para descobrir.

## 1. Levantar o que existe

Leia `configuracao/` na raiz do gabinete, se já houver, o arquivo de instruções do ambiente (`AGENTS.md` ou `CLAUDE.md`) e `~/.config/gabinete/raiz`. Descubra sozinho sistema, pastas sincronizadas e harness em uso.

**Procure a pasta de modelos.** Antes de perguntar onde ela está, procure na pasta pessoal do usuário, em Documentos, na Área de Trabalho e nas pastas sincronizadas (OneDrive, Google Drive, iCloud, Dropbox) por pastas com vários arquivos Word e nome ou conteúdo de modelo: "modelos", "sentenças", "decisões", "despachos", "minutas", "gabinete". Olhe só nomes e contagem de arquivos, até a profundidade que baste. Ofereça as candidatas como opções, cada uma com o caminho e a quantidade de arquivos, e a opção de informar outro caminho.

## 2. Dados do magistrado e da vara

Pergunte e registre:

- nome completo, como sai no fecho;
- cargo, e se é titular ou substituto;
- vara, subseção ou comarca, e tribunal;
- local do fecho;
- nome e cargo usados na apresentação das audiências;
- pasta de origem dos modelos, e as de terceiros que servem só de comparação.

Se os modelos encontrados trouxerem nome, cargo, vara ou local no fecho, ofereça esses valores como opção em vez de pedir que ele digite.

**Onde gravar.** As orientações do magistrado ficam em `configuracao/orientacoes-judiciais/`, na raiz do gabinete, que prevalece sobre a pasta do pacote e não se perde nas atualizações. Na primeira vez, copie para lá `../orientacoes-judiciais/` e preencha `## Dados locais` na cópia. Não edite a pasta instalada.

As orientações de mérito e de forma que vieram no pacote são exemplo, de outro magistrado. Pergunte, com opções, se ele quer apagar todas, manter só as de forma para revisar depois ou percorrê-las uma a uma. Arquivo esvaziado continua existindo, com uma linha que manda perguntar ao magistrado, para as remissões das outras skills não quebrarem.

## 3. Acervo do gabinete

Defina a raiz do gabinete com o magistrado, oferecendo como opções uma pasta local e a pasta onde os modelos já estão. Grave o caminho absoluto em `~/.config/gabinete/raiz`, numa linha só: é dali que os scripts leem a raiz (`../../referencias/raiz-do-gabinete.md`). Registre o mesmo caminho e o temporário de execução no arquivo de instruções do ambiente. Crie só o que faltar:

| Pasta | Conteúdo |
|---|---|
| `biblioteca-modelos/<matéria>/` | os modelos, por matéria |
| `modelos-comparacao/` | modelos de outros juízes ou de autoria incerta |
| `legislacao/` | normas coletadas por `coletar-norma` |
| `jurisprudencia/` | julgados e fichas |
| `Entregas/<CNJ>/` | autos, análises e peças de cada processo |
| `audiencias/` | roteiros e mapas de audiência |
| `configuracao/` | orientações do magistrado, inventário e fontes de modelos |

Pasta externa de modelos que continue em uso, como a da vara, entra em `configuracao/fontes-de-modelos.json`, uma lista de `{"rotulo": "...", "caminho": "..."}` que `../../scripts/buscar_modelos.py` percorre.

Autos e peças de processo real ficam em pasta local do magistrado. Se a raiz estiver em pasta sincronizada, avise e deixe a escolha com ele. Temporário de execução fica fora de pasta sincronizada, conforme `../../referencias/execucao-local.md`.

## 4. Organizar os modelos

Trabalhe em cópia; a pasta de origem fica intacta. Antes de mover qualquer coisa, entregue ao magistrado o inventário: arquivo de origem, matéria proposta, tipo de ato (sentença, decisão, despacho), resultado e nome novo. Aplique depois da aprovação dele, no todo ou por matéria.

- Matéria: use as de `../../referencias/mapa-de-materias.md`. Abrir matéria é criar a pasta com `SENTENÇAS/`, `DECISÕES/` e `DESPACHOS/`, conforme o que houver. `../../scripts/bootstrap_materia.py` serve só a quem for gerar modelos por código, que é trabalho de `criar-modelo`.
- Nome: siga `biblioteca-modelos/AGENTS.md`, `## Publicação e nomes`, quando existir; na falta, tipo de ato, resultado e assunto, nessa ordem, com o resultado no nome.
- Duplicado e versão antiga do mesmo modelo: aponte, proponha qual fica e guarde a outra em `_versoes-anteriores/` da matéria, sem apagar.
- Modelo de outro juiz ou de autoria incerta vai a `modelos-comparacao/` e leva essa marca no inventário.

Grave o inventário em `configuracao/`, com a correspondência entre o nome antigo e o novo. Erro de redação ou de mérito percebido no caminho entra nele como achado; não corrija por conta própria.

## 5. Retirar dados de processo

Cada modelo organizado sai sem dado que identifique caso real. Troque por campo entre colchetes, como `[NOME DO AUTOR]`, `[CNJ]` e `[Num.]`:

- nomes de partes, advogados, peritos, testemunhas e servidores;
- números de processo, de benefício, de inscrição e de documento, CPF, CNPJ, RG, OAB e matrícula;
- endereços, telefones, e-mails, contas e placas;
- identificadores de documento dos autos, datas e valores que só valem para o caso.

Ficam o nome do magistrado que usa o plugin no fecho, os entes e órgãos públicos como instituição, os dados de julgados citados e o texto literal de norma e de ementa. Fato do caso que serve de exemplo de fundamentação vira descrição genérica; se a retirada mudar o sentido, leve o trecho ao magistrado. Nome de outro juiz, em modelo de comparação, também vira campo.

Faça a retirada localmente, sem enviar o conteúdo a serviço externo. Ao fim, varra o lote atrás de CNJ, CPF, CNPJ e dos nomes que apareceram no inventário, e entregue a contagem do que foi trocado e a lista do que ficou em dúvida.

## 6. MOC dos modelos

Com os modelos organizados, grave `biblioteca-modelos/MOC - Modelos.md`: o mapa por onde o magistrado e as skills chegam ao modelo. Uma seção por matéria e, dentro dela, por tipo de ato; uma linha por modelo, com ligação para o arquivo, o resultado e a hipótese de uso em uma frase, tirada da leitura do modelo. Modelos de comparação entram em seção própria, ao fim, com a marca. Refaça o MOC sempre que um lote novo for organizado.

## 7. Revisão dos modelos, a pedido

Só quando o magistrado pedir. Percorra os modelos por matéria e leve a ele, por `../../referencias/metodo-de-grill.md` e `../../referencias/refinamento-de-modelos.md`, uma pergunta por vez: posição jurídica que o modelo adota, fórmulas de dispositivo, sucumbência e fecho, e divergência entre modelos da mesma matéria. Registre cada resposta em `configuracao/orientacoes-judiciais/` e aplique-a por `../criar-modelo/SKILL.md`. Defeito de prosa segue `../auditar-modelos/SKILL.md`. A revisão é retomável: anote no inventário o que já foi decidido.

## Apostila

Na primeira instalação e depois de cada atualização do plugin, confira a apostila pelo procedimento de `../../README.md`, `### Apostila`, e dê ao magistrado o aviso previsto ali.

## Conferir

Releia o que ficou gravado, confirme que cada pasta registrada existe, que cada modelo do inventário está no destino e abre, e que toda linha do MOC aponta para arquivo existente. Entregue ao magistrado o que foi registrado, onde, e o que ficou em aberto.
