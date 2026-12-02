#!/usr/bin/env python3
"""Reconcilia os MOCs com os Markdown publicados, sem alterar modelos ou aprovação."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import unicodedata
from urllib.parse import quote


MATERIAS = {
    'atos-comuns': 'ATOS COMUNS',
    'civel': 'CÍVEL',
    'criminal': 'CRIMINAL',
    'execucao-penal': 'EXECUÇÃO PENAL',
    'cumprimento-de-sentenca': 'CUMPRIMENTO DE SENTENÇA',
    'execucao-extrajudicial': 'EXECUÇÃO EXTRAJUDICIAL',
    'mandados-de-seguranca': 'MANDADOS DE SEGURANÇA',
    'previdenciario': 'PREVIDENCIÁRIO',
}
GENEROS = ('SENTENÇAS', 'DECISÕES', 'DESPACHOS')


def nfc(texto):
    return unicodedata.normalize('NFC', texto)


def localizar(pasta, nome):
    candidatos = [p for p in pasta.iterdir() if nfc(p.name) == nome]
    if len(candidatos) != 1:
        raise ValueError('Pasta ausente ou ambígua: {}/{}'.format(pasta, nome))
    return candidatos[0]


def inventariar(raiz, slug):
    assessor = localizar(raiz / 'assessores-ia', MATERIAS[slug])
    arquivos = []
    for genero in GENEROS:
        pasta = localizar(assessor, genero)
        modelos = sorted(pasta.glob('*.md'), key=lambda p: nfc(p.name))
        biblioteca = localizar(raiz / 'biblioteca-modelos' / slug, genero)
        nomes_docx = {nfc(p.stem) for p in biblioteca.glob('*.docx')}
        nomes_md = {nfc(p.stem) for p in modelos}
        if nomes_md != nomes_docx:
            raise ValueError('Pares MD/DOCX divergentes em {}/{}: {}'.format(
                slug, genero, sorted(nomes_md ^ nomes_docx)))
        arquivos.extend((genero, p) for p in modelos)
    if not arquivos:
        raise ValueError('Matéria sem modelos: ' + slug)
    return arquivos


def ler(item):
    genero, caminho = item
    # Processo limitado: placeholder ilegível não trava a tarefa nem vira ausência.
    # Usa o próprio runtime para manter leitura isolada com timeout em todos os
    # hosts, inclusive Windows, onde `cat` não é um executável nativo.
    resultado = subprocess.run([sys.executable, '-c',
                               'import pathlib,sys; sys.stdout.buffer.write(pathlib.Path(sys.argv[1]).read_bytes())',
                               str(caminho)], capture_output=True,
                               timeout=5, check=True)
    dados = resultado.stdout
    texto = dados.decode('utf-8')
    fm = re.match(r'\A---\r?\n(.*?)\r?\n---(?:\r?\n|$)', texto, re.S)
    if not fm:
        raise ValueError('Frontmatter ausente: ' + str(caminho))
    meta = {}
    for chave in ('hipotese', 'origem', 'aprovado'):
        campo = re.search(r'^' + chave + r':\s*(.+)$', fm[1], re.M)
        if not campo:
            raise ValueError('Metadado ausente {}: {}'.format(chave, caminho))
        valor = campo[1].strip()
        if valor.startswith('"') or chave == 'aprovado':
            valor = json.loads(valor)
        elif valor.startswith("'") and valor.endswith("'"):
            valor = valor[1:-1].replace("''", "'")
        elif chave == 'hipotese':
            raise ValueError('Formato de hipótese não suportado: ' + str(caminho))
        meta[chave] = valor
    if not isinstance(meta['aprovado'], bool) or not isinstance(meta['hipotese'], str):
        raise ValueError('Metadado inválido: ' + str(caminho))
    return genero, caminho, meta, hashlib.sha256(dados).hexdigest()


def renderizar_rotas(raiz, slug, entradas):
    fonte = raiz / 'biblioteca-modelos' / slug / '_gerador' / 'roteamento-modelos.json'
    if not fonte.exists():
        return []
    config = json.loads(fonte.read_text(encoding='utf-8'))
    publicados = {(g, nfc(p.with_suffix('.docx').name)): (p, meta)
                  for g, p, meta, _ in entradas}
    registros = config['modelos']
    chaves = [(r['genero'], nfc(r['arquivo'])) for r in registros]
    if len(set(chaves)) != len(chaves) or set(chaves) != set(publicados):
        raise ValueError('Rotas divergentes do acervo publicado: ' + slug)
    grupos = {}
    for registro in registros:
        if not registro['rotas']:
            raise ValueError('Modelo sem rota: ' + registro['arquivo'])
        for rota in registro['rotas']:
            grupos.setdefault(rota, []).append(registro)
    linhas = ['## Escolha pelo benefício ou questão', '', config['criterio'], '']
    for rota, modelos in sorted(grupos.items()):
        linhas.extend(['### ' + rota, ''])
        for registro in sorted(modelos, key=lambda r: (GENEROS.index(r['genero']), r['arquivo'])):
            g = registro['genero']
            md, _ = publicados[(g, nfc(registro['arquivo']))]
            word = localizar(raiz / 'biblioteca-modelos' / slug, g) / registro['arquivo']
            link_word = quote('../../' + word.relative_to(raiz).as_posix(), safe='/.-')
            link_md = quote('../../' + md.relative_to(raiz).as_posix(), safe='/.-')
            linhas.append('- **{}** · [{}]({}) · [Texto e metadados]({})'.format(
                g, registro['arquivo'][:-5], link_word, link_md))
        linhas.append('')
    linhas.extend(['## Modelos específicos e variantes para composição', '',
                   'Use o arquivo próprio quando indicado. As demais variantes estão nos metadados '
                   'para composição dos capítulos pertinentes, respeitados seus limites.', ''])
    for registro in registros:
        md, _ = publicados[(registro['genero'], nfc(registro['arquivo']))]
        link = quote('../../' + md.relative_to(raiz).as_posix(), safe='/.-')
        for variante in registro.get('variantes', []):
            if isinstance(variante, str):
                linhas.append('- Variante `{}` → [{}]({}). Consulte os módulos e metadados do modelo.'.format(
                    variante, registro['arquivo'][:-5], link))
                continue
            alvo = next((r for r in registros if r.get('id') == variante['fonte']
                         and variante['local'] == r['arquivo']), None)
            if alvo:
                md_alvo, _ = publicados[(alvo['genero'], nfc(alvo['arquivo']))]
                word_alvo = localizar(raiz / 'biblioteca-modelos' / slug, alvo['genero']) / alvo['arquivo']
                linhas.append('- **{}** → [{}]({}) · [Texto e metadados]({}).'.format(
                    variante['nome'], alvo['arquivo'][:-5],
                    quote('../../' + word_alvo.relative_to(raiz).as_posix(), safe='/.-'),
                    quote('../../' + md_alvo.relative_to(raiz).as_posix(), safe='/.-')))
                continue
            linhas.append('- **{}** → [{}]({}), variante `{}`. {} Campo: `{}`.'.format(
                variante['nome'], registro['arquivo'][:-5], link,
                variante['fonte'], variante['uso'], variante['local']))
    linhas.extend(['', '## Catálogo integral por gênero', ''])
    return linhas


def renderizar(raiz, slug, entradas):
    destino = raiz / 'biblioteca-modelos' / slug / 'moc-roteamento-modelos.md'
    linhas = [
        '# MOC de roteamento — ' + MATERIAS[slug], '',
        'Gerado por `plugin-gabinete/scripts/atualizar_mocs_modelos.py` a partir dos '
        'Markdown publicados em `assessores-ia/`. Fonte da sistemática: [AGENTS.md](AGENTS.md).', '',
        'Localize o tema e o gênero por busca neste MOC; leia a hipótese e depois o modelo '
        'integral no link. A hipótese abaixo é transcrita do frontmatter, sem síntese. '
        'Módulos e bases de consulta conservam os limites indicados nela. '
        'O estado de aprovação é o publicado; autorização de uso segue o núcleo do gabinete.', '',
        'Este índice não certifica revisão jurídica nem a identidade do conteúdo MD/DOCX; '
        'confere os pares pelos nomes. Antes de selecionar, confira o diretório e os '
        'metadados atuais. Para conferir a atualização, execute '
        '`python3 plugin-gabinete/scripts/atualizar_mocs_modelos.py --materia ' + slug + '`.', '',
        'Modelos indexados: {}.'.format(len(entradas)), '',
    ]
    linhas.extend(renderizar_rotas(raiz, slug, entradas))
    for genero in GENEROS:
        linhas.extend(['## ' + genero, ''])
        for g, p, meta, sha in entradas:
            if g != genero:
                continue
            relativo = '../../' + p.relative_to(raiz).as_posix()
            link = quote(relativo, safe='/.-')
            linhas.extend([
                '### ' + nfc(p.stem), '',
                '[Abrir modelo](' + link + ')', '',
                '**Aprovado no arquivo:** `{}`. **Origem:** `{}`.'.format(
                    str(meta['aprovado']).lower(), meta['origem']), '',
                '**Hipótese:** ' + meta['hipotese'], '',
                '<!-- sha256-md: ' + sha + ' -->', '',
            ])
    return destino, '\n'.join(linhas)


def atualizar(raiz, materias, escrever=False):
    planos = []
    for slug in materias:
        arquivos = inventariar(raiz, slug)
        with ThreadPoolExecutor(max_workers=8) as pool:
            entradas = list(pool.map(ler, arquivos))
        if arquivos != inventariar(raiz, slug):
            raise ValueError('Inventário mudou durante a leitura: ' + slug)
        planos.append(renderizar(raiz, slug, entradas))
    # Só escreve depois de ler integralmente todas as matérias pedidas.
    divergentes = []
    for destino, texto in planos:
        if not destino.exists() or destino.read_text(encoding='utf-8') != texto:
            divergentes.append(destino)
    if escrever:
        for destino, texto in planos:
            if destino in divergentes:
                destino.write_text(texto, encoding='utf-8')
    return divergentes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raiz', type=Path, required=True, help='Caminho absoluto de 02 - Magistratura.')
    parser.add_argument('--materia', choices=sorted(MATERIAS), action='append')
    parser.add_argument('--write', action='store_true', help='Gravar MOCs; sem isto, apenas conferir.')
    args = parser.parse_args()
    try:
        divergentes = atualizar(args.raiz.resolve(), args.materia or list(MATERIAS), args.write)
    except (OSError, ValueError, subprocess.SubprocessError) as erro:
        parser.exit(2, 'MOCs não atualizados: {}\n'.format(erro))
    for caminho in divergentes:
        print(('Atualizado: ' if args.write else 'Desatualizado: ') + str(caminho))
    if not divergentes:
        print('MOCs conferidos: nenhuma divergência.')
    return 0 if args.write or not divergentes else 1


if __name__ == '__main__':
    raise SystemExit(main())
