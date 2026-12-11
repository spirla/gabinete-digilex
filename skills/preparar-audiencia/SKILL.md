---
name: preparar-audiencia
description: >-
  Use para preparar audiência de instrução, custódia ou ato negocial a partir dos autos. Entrega no chat a preparação concisa e o roteiro de perguntas por pessoa ouvida, com Word só a pedido. Audiência sobre trabalho rural ou nocividade no meio rural segue preparar-audiencia-rural. Não decide o mérito; panorama sem audiência é analisar-processo.
---

# Preparar a audiência

Prepare um documento para conduzir o ato, sem antecipar julgamento. Aplique `../../referencias/nucleo-do-gabinete.md` e `../../referencias/voz-e-formato.md`. Consulte `../../referencias/mapa-de-materias.md` quando rito ou acervo influírem no roteiro.

## Ler e preparar

Localize os autos disponíveis, as decisões sobre a prova e os documentos necessários à audiência. Confira quem será ouvido, intimações, pontos controvertidos e pendências que alterem o ato, com `Num.`. Qualificação, origem do conhecimento e advertências derivam da finalidade do ato; não exigem inventar documento que as motive.

Escolha o roteiro correspondente e leia os blocos pertinentes, preservando suas balizas legais:

| Roteiro | Quando |
|---|---|
| `../preparar-audiencia-rural/SKILL.md` | Trabalho rural, segurado especial, pescador/extrativista e nocividade no meio rural; aposentadoria e outros benefícios. |
| `./references/previdenciario-pensao-por-morte.md` | Pensão, com os anexos pertinentes à dependência e à atividade do falecido. |
| `./references/civel.md` | Instrução cível, depoimento pessoal e contradita. |
| `./references/previdenciario-reclamatoria-trabalhista.md` | Averbação ou revisão fundada em trabalho urbano discutido em reclamação trabalhista; aplicar junto ao roteiro cível. |
| `./references/criminal-instrucao.md` | Instrução criminal e interrogatório. |
| `./references/criminal-custodia.md` | Custódia e protocolo de tortura. |
| `./references/criminal-negocial.md` | ANPP, transação penal ou suspensão condicional do processo. |

Se a skill rural já estiver em uso, aplique aqui apenas as regras comuns de preparação, condução e entrega, sem reiniciar o roteamento.

A preparação identifica objeto, participantes, questões e pendências em prosa ou tabelas úteis, sem duplicação. Descreva os documentos sem valoração no relato; recomendação necessária ao ato acompanha o respectivo ponto, com fundamento e condição documental. Não narre expediente sem efeito na sessão. Norma invocada exige fonte conferida por `../../referencias/fontes-do-vault.md`.

## Formular o roteiro

Adapte os blocos aos pontos ainda dependentes de prova oral. Cada pergunta específica se apoia no fato documentado; sua vinculação ao `Num.` fica na preparação. Preserve a ordem das oitivas, direitos, advertências, contradita e limitações legais da pessoa ouvida conforme o roteiro. Aberturas e advertências ficam fora da lista numerada de perguntas. Em instrução com prova já produzida, tire esses pontos das lacunas do mapa de `../mapa-de-provas/SKILL.md` (nos autos criminais, `../mapa-de-provas-criminal/SKILL.md`): fato sem prova, só com elemento da investigação, de origem única, com objeção ou com contradição aberta.

Escreva fala pronta para a sala: uma pergunta e um fato por linha, aberta antes de fechada, com seguimento condicionado quando a resposta mudar o caminho. Comece a testemunha pela origem de seu conhecimento. Pergunte por percepção, sem induzir, fornecer resposta ou pedir conclusão jurídica. Documento já disponível só motiva pergunta se autenticidade, autoria, contexto ou reconhecimento forem relevantes.

O roteiro é do magistrado: esclarece o que cabe ao ato, sem substituir a inquirição das partes nem favorecer uma versão. Preserve as balizas do silêncio e da defesa no penal e as de escusa e contradita pertinentes. Registre os atos que precisam constar do termo. Antes de encerrar toda a instrução, confira provas e requerimentos ainda pendentes; terminar as oitivas não resolve automaticamente perícia ou complementação documental. Use apenas as tabelas, perguntas e anexos úteis ao caso.

## Entregar

Antes de entregar, execute `../../referencias/fase-final-de-prosa.md`.

Entregue no chat a preparação concisa e, depois dela, o roteiro. Pedido o Word, gere-o com uma linha `---`, convertida em quebra de página, entre as duas partes:

```bash
python3 "plugin-gabinete/scripts/gerar_roteiro_docx.py" <audiencia.md> "Entregas/<CNJ>/interno/<CNJ>__AUDIENCIA.docx" --modo caso [--inventario <inventario.json>]
```

`--modo caso` é para roteiro adaptado; `--modo template` somente para modelo vazio pedido. Inventário, quando disponível, confere a existência dos `Num.`, não sua exatidão jurídica. Roteiro anterior do mesmo processo vai para `historico/` antes da nova geração. Sem CNJ, use o destino indicado pelo magistrado, sem abrir biblioteca por rotina.

Havendo Word, confira conteúdo, pacote e quebra de página. Disponibilize por `../../referencias/ambiente.md`, com alertas materiais para a sessão. O arquivo não recebe tarja de uso interno nem se mistura à minuta judicial. Correção de roteiro reutilizável se faz no Markdown-fonte, não no DOCX gerado.
