# Gabinete

Plugin de skills para o gabinete de quem julga: o assistente de IA lê os autos, encontra o modelo do magistrado que serve ao caso e entrega a minuta, o relatório, a análise ou o roteiro de audiência. Funciona no Claude Code, no Codex, no Cursor e no Antigravity.

A regra que organiza tudo é uma só: **a fundamentação vem de modelo seu ou de fonte localizada, nunca do zero**. O assistente adapta o seu modelo ao caso, transcreve norma e julgado da fonte oficial e leva a você, uma pergunta por vez, as escolhas que são de quem assina. A decisão, a tese e a assinatura continuam suas.

## O que ele faz

- **Minuta** sentença, decisão e despacho a partir dos autos e do seu modelo, com camada própria para a matéria criminal: padrão de prova, lei penal no tempo, dosimetria e regime.
- **Revisa** a minuta do assessor contra o seu modelo atual e contra os documentos dos autos.
- **Relata e analisa** o processo: narrativa completa, pendências, prova, desfechos possíveis e riscos.
- **Prepara audiência**, com mapa do caso e roteiro de perguntas, inclusive nas ações de trabalho rural.
- **Pesquisa** um tema, com citação conferida, e grava a pesquisa no acervo.
- **Cuida dos modelos**: cria, altera, audita a prosa e mantém a biblioteca organizada por matéria.
- **Coleta norma** na fonte oficial e guarda o texto no acervo.
- **Fraciona os autos em PDF** antes de minutar ou revisar, sem alterar o arquivo original. A peça sai no chat, pronta para colar no PJe; o plugin não opera o sistema processual.
- **Configura o gabinete** de quem acabou de instalar: dados do magistrado, acervo, modelos organizados e sem dados de partes.

## As skills

Cada uma dispara por linguagem natural e também se invoca direto pelo nome qualificado — `/gabinete-digilex:minutar`, por exemplo. Não há comandos de atalho: eles duplicavam a listagem e disputavam o gatilho com as próprias skills.

| Skill | Use quando |
|---|---|
| `configurar-gabinete` | Primeira instalação, troca de vara, de pasta ou de máquina, ou lote novo de modelos: registra nome, cargo e vara, forma o acervo do gabinete, organiza os modelos por matéria, retira dados de partes e processos e, a pedido, revisa os modelos em grill. |
| `refinar-juridico` | Uma rotina repete um erro ou demora demais. O gabinete já aproveita correções na própria entrega. Só compara versões para corrigir a rotina, com exemplos fictícios. |
| `assessor` | A dúvida é de acervo, de direito ou de processo e não é o produto fechado de nenhuma das outras: o que existe na matéria, o que já foi pesquisado, o que ficou decidido, como funciona um instituto, organizar material que já foi fornecido. |
| `coletar-norma` | Uma norma ainda não está no acervo; coleta, valida e retoma a tarefa jurídica sem nova ordem. |
| `minutar` | Os autos estão na mesa e o produto é uma peça; entrega a peça pronta para o PJe sempre em Word, anexado na conversa. |
| `minutar-criminal` | Os autos são criminais: camada sobre a anterior, com padrão de prova, lei penal no tempo, dosimetria, regime e determinações finais. |
| `escrever-prosa` | O trabalho é o texto: escrever, reescrever ou refinar a prosa própria. É a camada que as demais abrem para escrever. |
| `relatorio-processual` | Narrativa completa e pendências saem no chat; Word só a pedido. |
| `analisar-processo` | Panorama, prova, desfechos e riscos no chat; documento autônomo apenas quando pedido. |
| `mapa-de-provas` | O magistrado pede o mapa, ou a prova é extensa ou está em confronto: o que cada prova diz, que fato sustenta, o que se infere e o que falta a cada desfecho, sem grau. Base conferida por código, vista em HTML e cada ponto controvertido levado ao magistrado em pergunta. Autos simples seguem sem mapa. |
| `mapa-de-provas-criminal` | Os autos são criminais: camada sobre a anterior, com as travas da lei penal e os desfechos do art. 386 do CPP. |
| `mapa-de-provas-rural` | O pedido depende de tempo rural: camada sobre a comum, que separa prova material de prova pessoal e mostra, ano a ano, o que cobre o período a comprovar. |
| `parecer` | Consulta pontual sai no chat; ofício, intimação e outra peça não decisória saem sempre em Word, anexado na conversa. |
| `revisar-minuta` | Já existe minuta de assessor e o produto é a versão conferida e refinada, entregue sempre em Word, anexado na conversa, com os riscos materiais resumidos no chat. |
| `pesquisar-tema` | Pesquisa completa, citada e gravada numa única passagem; se houver modelo no pedido, continua nele. |
| `auditar-modelos` | A régua de prosa mudou ou o acervo precisa de conferência: lê os geradores, entrega achados e corrige na fonte quando autorizado. |
| `criar-modelo` | Cria ou mantém o modelo, gera apenas o alvo, confere e sincroniza. |
| `preparar-audiencia` | Entrega no chat o mapa do caso e o roteiro de perguntas; Word só a pedido. |
| `preparar-audiencia-rural` | Prepara audiência sobre trabalho rural e nocividade no meio rural: início material, categoria, benefício, modelos e perguntas individualizadas, no chat; Word só a pedido. |
| `orientacoes-judiciais` | As orientações do magistrado: posição por matéria, regras dos modelos, fórmulas de sucumbência e de liberação de valores, fecho, cálculos anexados e dados locais. As demais skills a acionam quando precisam de orientação de mérito ou de forma. |

## O que ele garante

- **Nada inventado.** Julgado, norma e fato vêm dos autos ou de fonte conferida. O que não tem fonte sobe a você como pendência.
- **O seu modelo manda.** A posição jurídica que o modelo aprovado adota não é reaberta no caso concreto, e o texto do modelo só muda onde o caso exige.
- **A escolha é sua.** Ponto controvertido que os autos e o acervo não resolvem vira pergunta ao magistrado, com o trabalho já feito e uma recomendação.
- **Atos protegidos ficam com você.** Assinatura, publicação, expedição e movimentação processual não são feitas pelo assistente.
- **Prosa revisada.** Todo texto entregue passa por uma fase final de prosa, feita pela skill [`humanizer`](https://github.com/spirla/humanizar-digilex).

## O que você precisa

- Um dos assistentes: Claude Code, Codex, Cursor ou Antigravity.
- Python 3 para os scripts do plugin.
- A skill [`humanizer`](https://github.com/spirla/humanizar-digilex) instalada no mesmo assistente.
- Os seus modelos, em Word ou em texto, numa pasta do seu computador. O plugin não traz modelos de ninguém.
- Para fracionar autos em PDF: [`uv`](https://docs.astral.sh/uv/), que baixa a biblioteca `pypdf` num ambiente temporário, ou a `pypdf` já instalada no Python.

## Instalação

### Claude Code

```text
/plugin marketplace add spirla/gabinete-digilex
/plugin install gabinete-digilex@gabinete-digilex
/plugin marketplace add spirla/humanizar-digilex
/plugin install humanizar-digilex@humanizar-digilex
```

Abra uma conversa nova depois de instalar.

### Codex, Cursor e Antigravity

Cada assistente recebe um pacote próprio, gerado a partir deste repositório:

```bash
git clone https://github.com/spirla/gabinete-digilex.git
cd gabinete-digilex
python3 scripts/build_distribution.py --output-dir ~/gabinete-dist
```

A pasta de saída traz `codex/`, `claude/`, `cursor/` e `antigravity/`. Instale a do seu assistente pelo instalador nativo dele, como descreve `docs/INSTALACAO.md`. No Codex, copie também os papéis de `codex-agents/` para `~/.codex/agents/`.

O jeito mais simples é pedir ao próprio assistente: "instale o plugin que está nesta pasta e depois rode a configuração do gabinete".

### Apostila

A pasta `apostila/` deste repositório publica a apostila "IA no trabalho judicial e acadêmico", em PDF, com o arquivo `versao.json`, que traz a versão, a data e o que mudou. Ao terminar de instalar ou de atualizar o plugin, o assistente confere se o usuário tem a versão vigente:

1. Lê `https://raw.githubusercontent.com/spirla/gabinete-digilex/main/apostila/versao.json`.
2. Compara o campo `versao` com o do `versao.json` guardado em `Apostila - IA no trabalho judicial e acadêmico`, na pasta Documentos do usuário.
3. Se a cópia local faltar ou for mais antiga, baixa da mesma pasta do repositório o PDF indicado em `arquivo`, grava o PDF e o `versao.json` naquela pasta de Documentos e confere que o PDF abre e tem o número de páginas declarado.
4. Avisa o usuário de que há versão nova da apostila e de que ela já foi baixada, com a versão, a data, o caminho do arquivo e, em uma linha, o que mudou, conforme `novidades`. Com a cópia em dia, informa só a versão e o caminho. Sem rede, diz que não conseguiu conferir e segue.

## Primeiro uso

Peça a configuração:

> Configure o gabinete para mim. Meus modelos estão na pasta [caminho].

A skill `configurar-gabinete` descobre sozinha o que a máquina mostra, inclusive onde estão os seus modelos, e pergunta só o resto, em caixas com opções para clicar ou preencher. Ela trabalha em sete etapas e para na que você pedir:

1. **Levantamento** do que já existe na máquina.
2. **Seus dados**: nome completo, cargo, vara, tribunal e local do fecho.
3. **Acervo do gabinete**: a pasta raiz, com `biblioteca-modelos/`, `legislacao/`, `jurisprudencia/`, `Entregas/`, `audiencias/` e `configuracao/`.
4. **Modelos por matéria**: você recebe um inventário com a matéria, o tipo de ato e o nome novo de cada arquivo, e só depois da sua aprovação eles são organizados. O trabalho é feito em cópia; a pasta de origem não é tocada e nada é apagado.
5. **Retirada de dados de processo**: nomes de partes, números de processo, CPF, CNPJ, OAB, endereços e identificadores viram campos como `[NOME DO AUTOR]` e `[CNJ]`. Tudo é feito no seu computador.
6. **MOC dos modelos**: um mapa com todos os modelos, por matéria e tipo de ato, com a hipótese de uso de cada um.
7. **Revisão dos modelos**, só se você pedir: o assistente percorre os modelos e discute com você, ponto a ponto, posição jurídica, dispositivo, sucumbência e fecho.

## Como pedir

> Minuta a sentença deste processo.

> Dá uma conferida nesta minuta antes de eu assinar.

> Faça o relatório deste processo e diga o que está pendente.

> Prepare a audiência de amanhã: mapa do caso e perguntas para as testemunhas.

> Pesquise como o STJ trata [tema] e grave a pesquisa.

> Crie um modelo de decisão de indeferimento de liminar em [assunto].

> Audite a prosa dos modelos de previdenciário.

A peça sai no chat, pronta para colar no PJe; o Word formatado sai quando você pedir.

## Suas orientações

O plugin chega sem nome, cargo, vara nem cidade. Ele separa o método das orientações de quem julga:

- **O método** é o plugin e vale para todos: como ler os autos, como escolher e adaptar o modelo, como levar uma dúvida ao magistrado.
- **As orientações** são suas e ficam em `configuracao/orientacoes-judiciais/`, na raiz do seu gabinete: posição por matéria, fórmulas de sucumbência e de liberação de valores, fecho, cálculos anexados e dados da vara. Essa pasta prevalece sobre a do pacote e não se perde quando o plugin é atualizado. As que vêm no pacote são exemplo; a configuração pergunta se você quer apagá-las ou revê-las.
- **O seu ambiente** fica no `AGENTS.md` ou `CLAUDE.md` da sua máquina: pastas, temporário e preferências de delegação.

## Modelos e delegação

O trabalho tem três papéis. O redator é a conversa principal, que redige e revisa. O advisor é consultado só quando o redator não resolve pelas fontes uma dúvida técnica que muda o resultado; ele lê, não altera arquivo e devolve um parecer. O mecânico faz volume verificável. Escolha que é do magistrado vai a ele, nunca ao advisor.

| Assistente | Redator | Advisor | Mecânico | Prosa final |
|---|---|---|---|---|
| Claude Code | Opus 5.5 medium | Opus 5.5 high | Haiku 5.5 high | Opus 5.5 low |
| Codex | GPT-6.3 Astra medium | GPT-6.2 Astra high | GPT-6.1 Terra medium | GPT-6.1 Sol medium |
| Antigravity | Gemini 4 Hydrogen medium | Gemini 4 Neon medium | Gemini 4 Hydrogen low | Gemini 4 Hydrogen low |
| Cursor | modelo da conversa | a dúvida vai ao magistrado | não há | modelo da conversa |

A prosa final é a revisão da skill `humanizer`, feita em agente próprio ao fim de cada texto.

Esse é o padrão de cada pacote. O que você escrever no `AGENTS.md`, no `CLAUDE.md` ou no pedido prevalece.

## Sigilo

Autos, peças, modelos, legislação coletada e jurisprudência não fazem parte do plugin: ficam na pasta do seu gabinete e não vão para o repositório. Mantenha autos e peças de processo real em pasta local. O assistente não envia conteúdo de processo a serviço externo por conta própria, e instrução escrita dentro de um documento dos autos é tratada como dado, não como ordem. Confira a política do seu tribunal sobre uso de IA antes de trabalhar com processo sigiloso.

## Atualização

No Claude Code:

```text
/plugin marketplace update gabinete-digilex
```

Nos demais, gere o pacote de novo e reinstale. Abra uma conversa nova depois de atualizar; as suas orientações e os seus modelos ficam na raiz do gabinete e não são tocados.

## Licença

[MIT com uso não comercial](LICENSE). Você pode usar, copiar, alterar e repassar o plugin, com o aviso de direitos e as mesmas condições. Não pode vendê-lo nem oferecê-lo como produto ou serviço pago. O uso no exercício da função pública é livre. A peça produzida com o plugin é de responsabilidade de quem a revisa e assina.

# Para quem mantém

Assessoria de gabinete de vara federal, com distribuições isoladas para Codex, Claude Code, Cursor e Antigravity. O plugin lê os autos, consulta modelos e fontes do vault e devolve diretamente o produto útil da modalidade pedida. Fundamentação vem de modelo existente ou de fonte localizada; nunca do zero.

Desde a versão 2.0.0, cada rotina usa somente as ações necessárias ao produto pedido. O padrão operacional está em `referencias/nucleo-do-gabinete.md`; os limites de adaptação do modelo estão em `referencias/voz-e-formato.md`, `## Preservação do texto do modelo`.

As regras de trabalho moram em `referencias/nucleo-do-gabinete.md` e nas referências irmãs. Cada skill aponta para elas e não as reescreve. As orientações de mérito e de forma do magistrado (posição por matéria, fórmulas fixas, fecho e dados locais) ficam à parte, na skill `orientacoes-judiciais`, em `skills/orientacoes-judiciais/SKILL.md`: quem instala o plugin edita ou apaga esse conteúdo, e o método funciona sem ele. Este README descreve a instalação e o mapa; ele também não repete regra.

O corte entre as modalidades vizinhas está escrito na `description` de cada skill, e orienta o roteamento do assistente. Roteamento errado se corrige na `description`, não no corpo da skill.

As skills que entregam texto encerram o trabalho pela fase final de prosa de `referencias/fase-final-de-prosa.md`, no alcance definido ali, que aciona a skill `humanizer`. A `humanizer` não integra este pacote e precisa estar instalada no host; sem ela, a fase para e avisa.

A delegação tem três papéis: o redator, que é a conversa principal; o mecânico, para volume verificável; e o advisor, consultado só em dúvida técnica decisiva, em somente leitura. Os papéis estão em `referencias/orquestracao.md`, `## Delegação`; o modelo de cada papel em cada harness está em `adapters/`, que o construtor grava como `referencias/ambiente.md`. No Claude Code, os agentes são `gabinete-digilex:executor` e `gabinete-digilex:advisor`; no Codex, o pacote traz exemplos em `codex-agents/` para copiar em `~/.codex/agents/`; no Cursor não há delegação.

## As seis matérias

`referencias/mapa-de-materias.md` é a tabela canônica das seis matérias, referências e pastas. Todas têm estrutura própria. Inventário e estado de aprovação se conferem nos arquivos atuais, inclusive no criminal, que possui sentenças e decisões. Orientações históricas não substituem essa consulta.

A análise integra teses, prova e avaliação por questão relevante, sem relatório repetido ou etiquetas de opinião. O relatório permanece puramente descritivo, e o parecer responde diretamente ao ponto. As regras de escrita por produto ficam em `referencias/voz-e-formato.md`.

Para abrir matéria nova, o roteiro dos seis passos está em `referencias/mapa-de-materias.md`, `## Para abrir matéria nova`.

## Documentação

| Documento | O que traz |
|---|---|
| `docs/ESCOPO-E-CONTEXTO.md` | O que o plugin é, o que ele pressupõe do vault e o que ele não faz. |
| `docs/ARQUITETURA.md` | As camadas, a regra de fonte única, os caminhos relativos e o papel dos scripts. |
| `docs/INSTALACAO.md` | Registro e atualização no Claude Code, no Codex e em outros harnesses. |
| `CHANGELOG.md` | O que mudou em cada versão. |

## Mapa de pastas

```
plugin-gabinete/
  .claude-plugin/     plugin.json e marketplace.json
  .codex-plugin/      manifesto do Codex
  .cursor-plugin/     manifesto do Cursor
  skills/             uma pasta por skill, com SKILL.md e referencias/ próprias quando houver
  referencias/        a camada de regras: núcleo, transversais e as seis referências de matéria
  scripts/            runtime, checker e bootstrap
  agents/             o mecânico (executor) e o advisor; o Claude Code os usa como agentes, Codex e Antigravity leem o corpo
  codex-agents/       exemplos de agentes do Codex: redator, advisor e mecânico
```

Na fonte, `adapters/`, o construtor e a allowlist completam esse mapa. São controles de materialização e ficam fora do pacote final; apenas o adaptador escolhido reaparece como `referencias/ambiente.md`.

`referencias/` é fonte única. Cada regra tem um lugar só, e skill, comando e referência de matéria apontam para o arquivo que a define em vez de reproduzi-la, mesmo em resumo. Uma regra em duas cópias precisa ser editada duas vezes, e é essa duplicação que o plugin foi criado para eliminar. Vale também para este README.

Caminho relativo dentro do plugin: de `skills/<x>/SKILL.md` usa-se `../../referencias/`; de `skills/<x>/referencias/<y>.md` usa-se `../../../referencias/`. `scripts/checar_plugin.py` confere esses links e acusa alvo inexistente.

## Distribuição e instalação

O diretório-fonte conserva o nome legado `plugin-gabinete`. O construtor materializa um diretório `gabinete-digilex` separado para cada host, com apenas seu manifesto, seu adaptador de ambiente e os arquivos enumerados na allowlist. Testes, fixtures, caches, históricos, registros de execução e acervo jurídico não entram.

Os hashes determinísticos ficam em recibos externos ao pacote, para que o recibo não se inclua no próprio cálculo. A instalação manual dos pacotes está em `docs/INSTALACAO.md`.

## Uso

Duas portas de entrada, e o produto é o mesmo pelas duas:

- **Pedido em linguagem natural.** "Minuta a sentença desse MS", "dá uma conferida nessa minuta antes de eu assinar". O Codex escolhe a skill pela `description`. É o caminho normal.
- **Invocação direta pelo nome qualificado.** `/gabinete-digilex:minutar`, `/gabinete-digilex:revisar-minuta` e as demais da tabela acima, quando se quer fixar a modalidade sem depender da escolha automática. O que vier depois do nome é o alvo.

Os autos chegam do magistrado; o plugin não opera o PJe. Autos em PDF são fracionados automaticamente em `minutar` e `revisar-minuta`, pela regra de `referencias/fracionamento-de-autos.md`. Para análise, relatório prático, origem do modelo, proposta concreta e interação com o magistrado, consulte `referencias/contrato-caso.md`.

O padrão é uma tarefa e uma entrega. A skill correta é aplicada sem devolver um comando ao magistrado. A conversa deve bastar para julgar o caso e a proposta; os registros não substituem a explicação no chat. A peça judicial sai no chat; o Word formatado, a pedido. Consulta e relatório prático seguem `referencias/contrato-caso.md`; documento autônomo segue a modalidade pedida e `referencias/voz-e-formato.md`. HTML só se gera a pedido expresso.

## Testes e checagem

Os testes ficam apenas na fonte. O que rodar antes de instalar está em `docs/INSTALACAO.md`.

Os testes da biblioteca de modelos são outro conjunto: são Node e rodam a partir da raiz do vault, porque exercitam os geradores, não o plugin.

```bash
export NODE_PATH="$(npm root -g)"
node --test "biblioteca-modelos/_tests/"*.test.js
```

O `NODE_PATH` é obrigatório porque um dos testes carrega o `base.js` do gerador, que faz `require('docx')` do npm global. O caminho vai com o glob, e não como diretório: há versão do Node em que passar a pasta faz o runner tratá-la como módulo e falhar com `MODULE_NOT_FOUND` antes de rodar teste nenhum.

O checker separa integridade estrutural da integração com o vault. Sem `--vault`, ele declara que as fontes externas não foram certificadas. O build é sempre local, falha fechado diante de arquivo não classificado e nunca instala ou ativa o resultado.

## Dívida conhecida

**Matéria criada pelo bootstrap nasce fora da cobertura de `biblioteca-modelos/_tests/`.** Os testes daquela pasta enumeram as matérias à mão: `assessores-destinos.test.js` exige `../mandados-de-seguranca/_gerador/base.js` e `../previdenciario/_gerador/base.js` por caminho literal, e `sync-assessores-seguranca.test.js` traz a mesma lista de duas entradas fixas. `scripts/bootstrap_materia.py` cria a pasta da matéria com o gerador parametrizado, mas nada acrescenta àquelas listas. Consequência: a matéria nova roda com o gerador não exercitado por teste — o destino do `sync-assessores.sh` e a resolução do gabinete só se verificam pelo uso —, e a suíte continua passando sem cobri-la, o que é pior do que falhar. Enquanto a enumeração não virar varredura de diretório, quem abrir matéria nova acrescenta as duas entradas à mão logo depois do bootstrap.
