# Fracionamento dos autos em PDF

`minutar` e `revisar-minuta` fracionam os autos recebidos em PDF antes da leitura, sem perguntar ao magistrado. A regra vale também para `minutar-criminal`, que roda sobre `minutar`.

## Como fracionar

Use `../scripts/fracionar_pdfs.py` com os padrões dele. Não ajuste páginas, partes nem tamanho por conta própria.

- O PDF sai em no máximo 10 partes. As 100 páginas por parte são só a referência inicial, e um PDF de 2.000 páginas sai em 10 partes de cerca de 200.
- Cada parte fica abaixo de 10 MB. Se o tamanho não couber em 10 partes, o script cria quantas partes o limite exigir. Página isolada acima de 10 MB fica sozinha numa parte, com aviso.
- PDF com menos de 100 páginas e abaixo de 10 MB fica inteiro.

Grave as partes numa pasta nova da área temporária de `./execucao-local.md`, fora do vault e de pasta sincronizada. O modo `--manter-original` deixa o PDF de origem intacto e no lugar:

```bash
uv run --with pypdf python3 <plugin>/scripts/fracionar_pdfs.py --file "<autos.pdf>" --output-dir "<temporário>/partes" --manter-original
```

Sem `uv`, rode `python3` direto se a `pypdf` já estiver instalada. Se não estiver, instale-a só no temporário, com `python3 -m pip install --target "<temporário>/pypdf" pypdf`, e rode com `PYTHONPATH` apontando para essa pasta. Não crie `.venv` dentro do plugin nem do vault. Se nada disso for possível, leia o PDF inteiro e diga no chat que o fracionamento não rodou e por quê.

Rode uma vez por PDF recebido. Vários PDFs se fracionam um a um, cada um na sua pasta.

## Como ler as partes

As partes saem como `<nome>_partNN_pINÍCIO-FIM.pdf`, com a numeração de páginas do original. O PDF que fica inteiro sai como cópia, com o nome original.

1. Confira a cobertura antes de ler: a primeira parte começa na página 1, cada uma começa na página seguinte ao fim da anterior e a última termina na última página do original. Lacuna ou sobreposição impede seguir; refaça o fracionamento ou leia o original.
2. Leia todas as partes, na ordem.
3. Quando um corte separar uma peça, leia também a parte vizinha até o fim da peça.
4. Cite documento e página pela numeração do original, nunca pela página da parte. O `Num.` do documento continua o do processo.

Apague a pasta das partes ao fechar o trabalho, conforme `./execucao-local.md`.
