# Prova material e prova pessoal no tempo rural

As regras abaixo vêm do modelo de segurado especial rural do magistrado (`biblioteca-modelos/previdenciario/_gerador/aposentadoria-rural.js` e `modulos-segurado-especial-rural.js`) e das orientações dele para a matéria previdenciária. O gerador é a fonte; antes de usar uma regra na explicação de um ponto, leia o texto atual do modelo selecionado. Nenhuma delas é aplicada pelo código, que só cruza anos e espécies.

"Conferido" quer dizer lido no texto compilado do Planalto em 11/12/2026. Súmulas e temas estão como o modelo os cita e não foram conferidos no texto oficial para esta referência: `#a-verificar`.

## Campos da fonte

| Campo | Conteúdo |
|---|---|
| `especie` | `material` ou `pessoal`, pelo conteúdo e pela origem da informação |
| `anos` | `{ "de", "ate" }`: no material, o ano do fato registrado, pelo registro originário; no pessoal, o intervalo que o declarante diz conhecer |
| `emNomeDe` | no material, `id` da pessoa a quem o registro se refere |
| `contrario` | texto curto, só na fonte que pesa contra o trabalho rural ou a condição de segurado especial |

No topo da base, `rural` traz o `periodo` a comprovar, o `segurado` e o `grupoFamiliar`. Material em nome do segurado é "da parte"; em nome de alguém do grupo, "de familiar"; nos demais casos, "de terceiro".

## O que o modelo traz

| Regra, como está no modelo | Fonte que o modelo cita | Situação da fonte |
|---|---|---|
| A comprovação exige início de prova material contemporânea aos fatos; a prova exclusivamente testemunhal não basta, salvo força maior ou caso fortuito | art. 55, § 3º, da Lei 8.213/1991; Súmula 149/STJ | artigo conferido; súmula `#a-verificar` |
| Prova material é espécie de prova real: a informação vem de coisa, vestígio ou registro produzido pelo fato. Prova pessoal é a que vem da declaração de alguém. A declaração reduzida a escrito conserva a natureza pessoal | texto do modelo | sem fonte externa |
| No documento público, a fé pública alcança a formação e o que o agente declara ter ocorrido em sua presença; a declaração de ciência não dispensa a prova do fato declarado | arts. 405 e 408, parágrafo único, do CPC | `#a-verificar` |
| Início de prova material é prova material incompleta, em conteúdo ou extensão. A prova pessoal pode completá-la; não se exige documento para cada ano, nem se substitui o suporte material por declarações isoladas | texto do modelo e orientações do magistrado | sem fonte externa |
| A emissão recente de certidão não impede o aproveitamento do registro histórico nela reproduzido | texto do modelo | sem fonte externa |
| Registro sindical de filiação, com conteúdo e data verificáveis, pode documentar fato ligado à atividade; declaração sindical sobre trabalho pretérito é pessoal | texto do modelo | sem fonte externa |
| Documento em nome de integrante do grupo familiar aproveita à parte quando demonstrada a participação dela no trabalho rural naquele núcleo e período | texto do modelo | sem fonte externa |
| Documento que qualifica o cônjuge ou companheiro como empregado rural também é início de prova material para o segurado especial | Tema 327/TNU | `#a-verificar` |
| A prova testemunhal convincente, colhida sob contraditório, permite reconhecer período anterior ao documento mais antigo | Súmula 577/STJ; Súmula 14/TNU | `#a-verificar` |
| Economia familiar: trabalho dos membros indispensável à subsistência e ao desenvolvimento socioeconômico do núcleo, em mútua dependência e colaboração, sem empregados permanentes | art. 11, § 1º, da Lei 8.213/1991 | conferido |
| A atividade urbana de outro integrante da família não exclui, por si, a condição de quem permanece no campo | art. 11, §§ 8º e 9º, da Lei 8.213/1991 | `#a-verificar` |
| Atividade remunerada da própria parte por até 120 dias no ano civil é compatível; excedido o limite, a exclusão ocorre no mês seguinte, e o retorno comprovado recupera o enquadramento | art. 11, § 9º, III, e § 10 da Lei 8.213/1991; Tema 301/TNU | `#a-verificar` |
| O tamanho do imóvel, por si só, não descaracteriza a economia familiar | Tema 1.115/STJ | `#a-verificar` |
| O período rural se afere imediatamente antes do requerimento ou do implemento da idade | Tema 642/STJ; Súmula 54/TNU | `#a-verificar` |
| Sem início de prova material, o desfecho é extinção sem resolução do mérito, e não improcedência | Tema 629/STJ | `#a-verificar`; a ementa está transcrita no gerador |

O modelo não traz regra de eficácia do documento "para a frente" com nome próprio. O que ele diz é que não se exige documento para cada ano e que os relatos completam a demonstração; para trás do documento mais antigo, cita a Súmula 577/STJ. A linha do tempo mostra os dois casos em separado para o magistrado decidir cada um.

## Da regra à base

- O início de prova material é um fato da base, sustentado pelos enunciados das fontes `material`. A hipótese do autor sobre esse elemento exige esse fato, e o desfecho de extinção sem mérito usa `bastaFaltar` sobre ela.
- O trabalho em cada intervalo é fato próprio. Onde há material e pessoal, os dois são passos de apoio separados, e a origem de cada um conta à parte.
- O documento em nome de familiar sustenta o fato que registra ("o marido era lavrador em 2085"). O trabalho da parte se infere daí por passo, e a dúvida sobre a participação dela entra como `objecao` desse passo.
- A fonte contrária sustenta o fato que registra ("o marido teve emprego urbano de 2093 a 2094"). O efeito sobre a condição de segurado especial é hipótese do réu e ponto a valorar.
