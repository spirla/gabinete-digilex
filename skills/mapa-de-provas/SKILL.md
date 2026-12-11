---
name: mapa-de-provas
description: >-
  Use quando o magistrado pedir o mapa de provas ou quando os autos tiverem prova extensa ou em confronto: o que cada prova diz, que fato sustenta, o que se infere dos fatos e o que falta a cada desfecho. Autos simples seguem sem mapa. Entrega a base conferida, a vista em HTML e leva cada ponto controvertido ao magistrado em pergunta. Autos criminais usam mapa-de-provas-criminal; tempo rural, mapa-de-provas-rural.
---

# Mapa de provas

Monte a base de prova dos autos e entregue o quadro que o magistrado lê antes de decidir: cada desfecho possível, os fatos que ele exige, o que tem lastro, o que falta e onde está o elo fraco. O mapa separa três coisas: o fato que a prova afirma, o que se infere dos fatos e os desfechos possíveis. Ele informa a decisão e para antes dela. Aplique `../../referencias/nucleo-do-gabinete.md`.

O mapa é opcional. Monte-o a pedido do magistrado ou quando a prova for extensa ou estiver em confronto; autos em que a prova cabe na análise comum seguem sem ele. Em autos criminais, aplique também `../mapa-de-provas-criminal/SKILL.md`; em pedido que dependa de tempo rural, `../mapa-de-provas-rural/SKILL.md`. A camada prevalece no que dispuser.

Quatro palavras organizam o trabalho. **Inventário** é a lista de todos os documentos dos autos, cada um com destino declarado. **Lastro** é o trecho literal com documento e página que sustenta um enunciado. **Elo fraco** é o fato de que o desfecho depende e que está sem prova, controvertido, apoiado em uma origem só ou só em elemento de investigação. **Leitura cética** é a segunda leitura, que ataca as cadeias já montadas.

A base é um JSON com o contrato de `./referencias/contrato-da-base.md`. Os scripts de `./scripts/` validam, conferem e calculam. O cálculo devolve o estado de cada fato e os dados objetivos dele, por extenso, e não atribui grau a prova nenhuma. Rode-os por `../../referencias/execucao-local.md`, com a base e os textos em `Entregas/<CNJ>/interno/provas/`.

## 1. Inventariar os autos

Liste todos os documentos dos autos, na ordem, com o Num. de cada um. Recebidos em PDF, fracione por `../../referencias/fracionamento-de-autos.md` e grave o texto página a página:

```
uv run --with pypdf python3 ./scripts/texto_dos_autos.py "<documento.pdf>" "<provas>/autos" --num <Num.> --ordem <N>
```

Cada documento entra em `documentos` com `hash`, `paginas` e `estado`: `lido`, `sem_conteudo` com o `motivo` (certidão de publicação, guia, procuração) ou `nao_lido` com o motivo (digitalizado sem texto, ilegível, mídia). Peça de parte entra como `lido` e tem as teses registradas em `alegacoes`; alegação orienta as hipóteses e não sustenta fato.

Pronto quando a contagem de `documentos` for igual à de documentos dos autos e cada página digitalizada sem texto estiver apontada.

## 2. Extrair fontes e enunciados

Leia cada documento `lido` inteiro. Cada prova dentro dele vira uma `fonte` com natureza, fase, se é repetível, quem declara, de quem ouviu e de que outra peça é reprodução. Cada afirmação útil da fonte vira um `enunciado` com o `trecho` copiado dos autos, a `pagina` e a paráfrase curta em `diz`. Pessoas, telefones, contas e documentos citados entram em `entidades`, uma por indivíduo, com as grafias encontradas e o papel no caso.

Registre o que a fonte diz, inclusive o que favorece a outra parte e o que ela diz não saber. Prova que deveria existir e não está nos autos (o laudo mencionado e não juntado, a testemunha arrolada e não ouvida) entra na resposta final como ausência.

Confira o lastro por código e corrija a base com o resultado:

```
python3 ./scripts/conferir_trechos.py "<provas>/base.json" "<provas>/autos" --gravar
```

Pronto quando a conferência terminar sem `SEM LASTRO` e sem `SEM TEXTO`. Enunciado cujo trecho o código não achou sai da base; reescreva-o a partir da página ou deixe-o fora.

## 3. Montar fatos, inferências, versões e desfechos

Comece pelo fim. Os `desfechos` são as decisões possíveis no ponto em que o processo está; cada um exige `hipoteses`, que são as versões de cada lado sobre cada `elemento` (fato constitutivo, impeditivo, modificativo, extintivo). A versão do réu entra como hipótese própria, com os fatos que ela exige, mesmo que tenha pouca prova. A improcedência por falta de prova do fato constitutivo usa `bastaFaltar`.

Cada hipótese exige `fatos`, redigidos como afirmação seca. Cada fato se liga à prova por `passos`, que são as inferências. O enunciado sustenta o fato que ele afirma, e dali em diante a inferência vai de fato a fato, sempre com a `regra` de experiência escrita por extenso. Prova contrária ao fato é passo com `sentido: "contraria"`. Duas falas incompatíveis entram em `contradicoes`. O detalhe e um exemplo completo estão em `./referencias/contrato-da-base.md` e em `./exemplo/base.json`.

Pronto quando `python3 ./scripts/base.py validar "<provas>/base.json"` não listar nada `FORA` e cada `AVISO` tiver sido resolvido ou anotado para a resposta final.

## 4. Passar a leitura cética

Com as cadeias montadas, releia-as pelo roteiro de `./referencias/leitura-cetica.md`, que é feito para derrubá-las. O que a leitura achar entra na base como `objecao`, `excecoes`, passo contrário, contradição ou hipótese nova. Ao terminar, grave `leituraCetica: true` e valide de novo.

Pronto quando todo passo do caminho de cada desfecho de procedência tiver sido submetido às perguntas do roteiro.

## 5. Calcular e gerar a vista

```
python3 ./scripts/base.py calcular "<provas>/base.json"
python3 ./scripts/vista.py "<provas>/base.json" "Entregas/<CNJ>/interno/<CNJ>__MAPA-DE-PROVAS.html"
```

O cálculo se lê por `./referencias/estado-e-dados.md`, e a montagem segue `./referencias/regras-de-prova.md`. Para responder "e se esta prova cair", acrescente `--sem <id>` a qualquer dos dois comandos; a base fica como está.

A vista é o produto desta skill e sai sempre. É um arquivo só, sem script e sem recurso externo; disponibilize-o por `../../referencias/ambiente.md`.

Entregue então, no chat e em prosa curta: o quadro de desfechos (o que cada um exige, tem e falta), o elo fraco de cada caminho com o motivo, as pendências, as contradições abertas, as provas ausentes, os documentos não lidos e a lista dos pontos a valorar. Na base, na vista e nesse resumo o texto descreve a prova e deixa o adjetivo de fora.

## 6. Levar os pontos controvertidos ao magistrado

O fato controvertido sai do cálculo em `aValorar`: há prova de pé nos dois sentidos, ou ele depende de dar crédito a alguém. Quem valora é o magistrado. Leve cada ponto a ele por `../../referencias/metodo-de-grill.md`, uma pergunta por mensagem, na ordem de dependência: primeiro o ponto de que outros dependem, depois o de maior efeito sobre os desfechos. Anuncie os demais numa linha.

A explicação vem antes da pergunta e é detalhada, porque é ela que torna o ponto decidível:

1. **O ponto.** O fato em disputa, o elemento a que pertence e o que muda em cada desfecho conforme ele seja dado por provado ou por não provado. Rode `base.py calcular --sem <id>` para dizer o que cai sem ele.
2. **O que apoia.** Cada prova, com `Num.`, página e o trecho literal; quem declara e que relação tem com o caso; a inferência que liga a prova ao fato, com a regra de experiência por extenso.
3. **O que contraria.** O mesmo, para a prova contrária, a contradição, a exceção e a objeção da leitura cética.
4. **O que os autos não respondem.** A prova mencionada e não juntada, a pergunta que ninguém fez, a diligência que resolveria.
5. **Opções.** Dar o fato por provado, dar por não provado ou, cabendo no momento processual, determinar a diligência; cada uma com a consequência concreta nos desfechos.
6. **Recomendação.** A opção recomendada, o critério que a sustenta e o fato que a faria mudar, identificada como proposta do assistente.

A pergunta fecha o bloco e é sobre as opções. Onde o ambiente oferecer opções clicáveis, use-as, com a recomendada em primeiro lugar.

Registre a resposta no fato, em `valoracao`, com `estado` (`provado` ou `nao_provado`) e a `razao` nas palavras do magistrado; recalcule e regenere a vista antes da pergunta seguinte, porque a resposta pode fechar ou abrir outros pontos. O campo `valoracao` só recebe o que o magistrado disse nesta conversa. Sem o magistrado na conversa, os pontos ficam abertos e seguem na entrega com a explicação e a recomendação.

Pronto quando `aValorar` estiver vazio em todos os desfechos ou o magistrado encerrar a rodada. Entregue então o quadro de desfechos recalculado, com as valorações e a razão de cada uma. A escolha do desfecho continua do magistrado, e o mapa não a recomenda. Antes de cada entrega em prosa, execute `../../referencias/fase-final-de-prosa.md`.

Quando outra skill chamar o mapa, devolva a ela o caminho da base e o cálculo; a peça, o roteiro ou a análise continuam com quem chamou.
