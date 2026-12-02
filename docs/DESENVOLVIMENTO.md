# Desenvolvimento

## Onde se edita

A fonte é a pasta `plugin-gabinete` no vault. Pacotes materializados e instalações são destinos descartáveis; nenhuma alteração volta deles para a fonte.

O conteúdo jurídico do acervo permanece fora do plugin. Modelo se altera no gerador da biblioteca, e norma se coleta pelo parser do acervo. A distribuição contém método, conversores e ponteiros, sem autos, PDFs, outputs ou corpus.

## Ciclo de alteração

1. Edite a referência, skill, script ou manifesto na fonte.
2. Rode os testes dirigidos da interface alterada em diretório temporário.
3. Confira a estrutura com `python3 scripts/checar_plugin.py`.
4. Para conferir fontes externas e roteadores, informe a raiz real: `python3 scripts/checar_plugin.py --vault <raiz-do-vault> --roteadores --wrappers`.
5. Quando o lote estiver integrado, rode a suíte completa conforme o piso de Python documentado em `INSTALACAO.md`.
6. Atualize a versão nos três manifestos e no marketplace do Claude.
7. Materialize pacotes novos; nunca altere ou sincronize uma instalação durante o build.

## Skills

A `description` dispara a skill e separa uma modalidade da vizinha. O corpo contém percurso, pontos de decisão e ponteiros. Regra compartilhada vive uma vez em `referencias/`; detalhe de uma única modalidade pode viver sob a própria skill.

Skill nova exige entrada na allowlist, palavra de vitrine no checker, descrição dos manifestos e linha no README. Quando PyYAML estiver disponível no ambiente de desenvolvimento, confira cada pasta com o `quick_validate.py` da skill de sistema `skill-creator`.

## Build reproduzível

```bash
python3 scripts/build_distribution.py --output-dir /tmp/gabinete-dist
```

O diretório de saída precisa não existir. O resultado contém `codex/gabinete-digilex`, `claude/gabinete-digilex`, `cursor/gabinete-digilex` e `receipts/<host>.json`. Cada pacote recebe somente o manifesto do próprio host; o Claude também recebe seu marketplace. `referencias/ambiente.md` é substituído pelo adaptador daquele host.

`docs/runtime-inventory.json` enumera cada arquivo admitido. Testes, fixtures, caches, históricos e registros ficam fora. Arquivo novo sem classificação, extensão inesperada fora das exclusões, link simbólico, travessia, segredo ou colisão de destino interrompem o build antes da publicação da saída.

O recibo fica fora do pacote e registra o hash do inventário e o SHA-256 de cada arquivo materializado. Repetir o build sobre a mesma fonte e o mesmo inventário produz recibos idênticos.

## Limite da prova

O build e os hashes provam composição local. O checker prova estrutura e, quando recebe `--vault`, a existência das referências externas configuradas. A validação nativa de cada host e a instalação continuam etapas separadas.
