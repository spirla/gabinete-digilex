---
name: mapa-de-provas-rural
description: >-
  Use quando o pedido depender de tempo rural ou da condição de segurado especial e o magistrado pedir o mapa de provas, ou quando a prova material e a pessoal do período estiverem em confronto; autos simples seguem sem mapa. Camada sobre mapa-de-provas: separa prova material de prova pessoal e mostra, ano a ano, o que cobre o período a comprovar. Insumo de preparar-audiencia-rural e da minuta com modelo rural.
---

# Mapa de provas rural

Camada sobre `../mapa-de-provas/SKILL.md`: siga os seis passos de lá, com os scripts de `../mapa-de-provas/scripts/`, e aplique aqui o que é próprio da prova do trabalho rural. Grave a base com `area: "civel"`.

O eixo é a diferença entre **prova material** e **prova pessoal**, como o modelo de segurado especial do magistrado a traz. Material é a informação que vem de coisa, vestígio ou registro produzido pelo fato. Pessoal é a que vem da declaração de alguém, mesmo reduzida a escrito. A espécie se decide pelo conteúdo e pela origem da informação, e o nome do documento não a resolve. As regras e as fontes que o modelo cita estão em `./referencias/prova-material-e-pessoal.md`; leia também `../preparar-audiencia-rural/references/prova-rural.md` para classificar cada tipo de documento.

## Delimitar o período

Leia o modelo selecionado para o caso e as orientações do magistrado para a matéria previdenciária, por `../../referencias/fontes-de-modelos.md`. Tire dali o benefício, o período a comprovar (a carência imediatamente anterior ao requerimento ou ao implemento da idade, ou o período de averbação pedido) e os desfechos que o modelo prevê. Grave no topo da base:

```json
"rural": { "periodo": { "de": 2084, "ate": 2098 }, "segurado": "<id da parte>", "grupoFamiliar": ["<ids dos familiares>"] }
```

## Classificar cada fonte

Além dos campos da skill comum, cada fonte que toca o período recebe:

- `especie`: `material` ou `pessoal`, pelo conteúdo. Declaração de vizinho, de sindicato ou de ex-empregador sobre trabalho passado é `pessoal`, ainda que escrita e com firma reconhecida. Ficha, nota, contrato, certidão e cadastro são `material` quanto ao fato que registram.
- `anos`: no material, o ano ou o intervalo do fato registrado, pelo registro originário e não pela data de emissão da via. No pessoal, o intervalo que o declarante afirma conhecer.
- `emNomeDe`: no material, a pessoa a quem o registro se refere.
- `contrario`: texto curto, só na fonte que pesa contra o trabalho rural ou a condição de segurado especial (vínculo urbano no CNIS, endereço urbano, renda de outro membro, empregados, empresa). Leva `anos` do mesmo modo.

No `diz` de cada enunciado, escreva o fato efetivamente registrado: a certidão registra a profissão declarada no ato, a nota registra uma venda, o cadastro registra a titularidade do imóvel. O trabalho da parte se infere daí por passo, com a regra por extenso.

Pronto quando toda fonte com data dentro do período tiver `especie` e `anos`, e `rural.py calcular` não listar aviso.

## Montar os desfechos

Use os do modelo selecionado, com os nomes dele. Na aposentadoria por idade rural do acervo do magistrado são: procedência; improcedência, quando a prova delimita os períodos e o tempo rural fica abaixo da carência ou a forma de exploração afasta o enquadramento; e extinção sem resolução do mérito por ausência de início de prova material. O reconhecimento de parte do período entra como desfecho próprio só quando o modelo do pedido o prevê, como na averbação sem concessão.

Os elementos costumam ser três: o início de prova material, a atividade rural no período e o regime de economia familiar. A objeção do INSS (vínculo urbano, empregados permanentes, empresa, renda de outro membro) é hipótese do réu sobre o elemento que ela atinge.

## Linha do tempo

```
python3 ./scripts/rural.py calcular "<provas>/base.json"
python3 ./scripts/rural.py vista "<provas>/base.json" "Entregas/<CNJ>/interno/<CNJ>__MAPA-DE-PROVAS.html"
```

O cálculo cruza anos e espécies: em cada ano do período, se há prova material em nome da parte, só em nome de familiar ou de terceiro, só prova pessoal, nenhuma prova, e o que contraria. A vista põe a linha do tempo no alto do mapa comum. O código só cruza; se o conjunto basta, quem diz é o magistrado.

## Pontos a valorar

Além dos fatos de `aValorar`, a linha do tempo devolve em `aPerguntar` os pontos próprios do rural: os anos anteriores ao documento mais antigo cobertos só por prova pessoal, os anos entre documentos cobertos só por prova pessoal, o documento em nome de familiar e a participação da parte naquele núcleo, o efeito de cada fonte contrária no intervalo dela e a falta de qualquer prova material no período. Leve cada um ao magistrado pelo passo 6 da skill comum, um por mensagem, com a explicação detalhada, as opções e a recomendação identificada como proposta. Na explicação, diga o que o modelo dele traz sobre o ponto, com a fonte que o modelo cita.

Antes da audiência, esses pontos são a matéria das perguntas de `../preparar-audiencia-rural/SKILL.md`, e a valoração espera a instrução.

## Entregar

No chat: o período a comprovar; a linha do tempo em uma frase por intervalo; os documentos materiais, cada um com titular, data do registro, fato registrado e `Num.`; a prova pessoal, com quem declara e o intervalo que diz conhecer; o que contraria; a prova ausente; e a lista dos pontos a valorar. Antes de entregar, execute `../../referencias/fase-final-de-prosa.md`.
