#!/usr/bin/env python3
"""Busca local limitada; classifica candidatos, nunca certifica inexistência global."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import time
import unicodedata
import xml.etree.ElementTree as ET
import zipfile


PROPRIEDADES_MODELO = {'hipotese', 'quando_nao_usar', 'origem', 'aprovado', 'relatorio', 'caso_concreto',
                       'modelo', 'mpf', 'analise_ia', 'destinacao_bens', 'revisao_pendente'}
PROPRIEDADE_DOCX = '{http://schemas.openxmlformats.org/officeDocument/2006/custom-properties}property'


def metadados_docx(pacote):
    try:
        info = pacote.getinfo('docProps/custom.xml')
        if info.file_size > 1024 * 1024:
            return {}
        propriedades = ET.fromstring(pacote.read(info))
    except (KeyError, ET.ParseError):
        return {}

    campos = {}
    repetidos = set()
    for propriedade in propriedades.findall(PROPRIEDADE_DOCX):
        nome, _, parte = propriedade.get('name', '').partition('.')
        if nome not in PROPRIEDADES_MODELO or (parte and not re.fullmatch(r'[1-9][0-9]{0,3}', parte)):
            continue
        partes = campos.setdefault(nome, {})
        indice = int(parte) if parte else 0
        if indice in partes:
            repetidos.add(nome)
        partes[indice] = ''.join(propriedade.itertext())

    metadados = {}
    for nome, partes in campos.items():
        if nome in repetidos:
            continue
        if set(partes) == {0}:
            valor = partes[0]
        elif set(partes) == set(range(1, len(partes) + 1)):
            valor = ''.join(partes[i] for i in range(1, len(partes) + 1))
        else:
            continue
        if nome in {'relatorio', 'caso_concreto', 'modelo', 'analise_ia', 'aprovado', 'revisao_pendente'}:
            try:
                valor = json.loads(valor)
            except ValueError:
                continue
            if nome in {'aprovado', 'revisao_pendente'} and not isinstance(valor, bool):
                continue
        elif nome == 'destinacao_bens' and valor in ('true', 'false'):
            valor = valor == 'true'
        metadados[nome] = valor
    return metadados


def fold(value):
    return ''.join(c for c in unicodedata.normalize('NFD', str(value)).casefold()
                   if not unicodedata.combining(c))


def contains(text, term):
    return re.search(r'(?<!\w)' + re.escape(fold(term)) + r'(?!\w)', fold(text)) is not None


def expand_terms(query):
    groups = [('bpc', 'loas', 'beneficio assistencial', 'beneficio de prestacao continuada'),
              ('idoso', 'idosa'), ('pcd', 'pessoa com deficiencia', 'deficiente'),
              ('sentenca', 'sentencas'), ('decisao', 'decisoes'),
              ('jef', 'juizado especial federal')]
    terms = [fold(query)]
    for group in groups:
        if any(contains(query, t) for t in group):
            terms.extend(group)
    return list(dict.fromkeys(terms))


def topic_match(text, terms):
    return any(contains(text, t) for t in terms)


def resolve_unicode(root, relative):
    """Resolva por NFC/casefold mantendo o nome real, sem reconstruir caminho NFD."""
    p = Path(root)
    for part in Path(relative).parts:
        direct = p / part
        if direct.exists():
            p = direct
            continue
        try:
            matches = [c for c in p.iterdir() if unicodedata.normalize('NFC', c.name).casefold()
                       == unicodedata.normalize('NFC', part).casefold()]
        except OSError:
            return direct
        if len(matches) != 1:
            return direct
        p = matches[0]
    return p


ARQUIVO_DE_FONTES = 'configuracao/fontes-de-modelos.json'


def raiz_do_acervo(vault):
    """Aceita a raiz do gabinete ou o vault que a contém em `02 - Magistratura`."""
    vault = Path(vault)
    aninhada = vault / '02 - Magistratura'
    return aninhada if aninhada.is_dir() else vault


def fontes_configuradas(raiz):
    """Fontes externas do magistrado: lista de {"rotulo", "caminho"} em ARQUIVO_DE_FONTES."""
    try:
        dados = json.loads((Path(raiz) / ARQUIVO_DE_FONTES).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return []
    return [(str(f['rotulo']), str(f['caminho'])) for f in dados
            if isinstance(f, dict) and f.get('rotulo') and f.get('caminho')]


def repositories(vault, onedrive=None, fontes=None):
    """Acervo do gabinete e fontes externas; caminho relativo de fonte parte de `onedrive`."""
    raiz = raiz_do_acervo(vault)
    repos = [('biblioteca-atual', resolve_unicode(raiz, 'biblioteca-modelos')),
             ('assessores-atual', resolve_unicode(raiz, 'assessores-ia'))]
    if (raiz / 'modelos-comparacao').is_dir():
        repos.append(('modelos-comparacao', raiz / 'modelos-comparacao'))
    for rotulo, caminho in (fontes_configuradas(raiz) if fontes is None else fontes):
        destino = Path(caminho).expanduser()
        if not destino.is_absolute():
            destino = resolve_unicode(Path(onedrive) if onedrive else raiz, caminho)
        repos.append((rotulo, destino))
    return repos


def file_flags(path):
    s = Path(path).stat()
    flags = getattr(s, 'st_flags', 0)
    # Darwin sys/stat.h: SF_DATALESS=0x40000000, UF_COMPRESSED=0x20.
    return {'dataless': bool(flags & 0x40000000), 'compressed': bool(flags & 0x20),
            'regular': stat.S_ISREG(s.st_mode), 'bytes': s.st_size}


def extract(path):
    """Worker limitado por processo: nenhuma chamada textutil/hidratação deliberada."""
    path = Path(path)
    if path.stat().st_size > 32 * 1024 * 1024:
        raise ValueError('arquivo excede limite de 32 MiB')
    data = path.read_bytes()
    result = {'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)}
    if path.suffix.lower() == '.docx':
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            if sum(i.file_size for i in z.infolist()) > 64 * 1024 * 1024:
                raise ValueError('DOCX expandido excede limite')
            if z.testzip() is not None:
                raise ValueError('ZIP corrompido')
            ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
            root = ET.fromstring(z.read('word/document.xml'))
            paragraphs = []
            for p in root.findall('.//w:p', ns):
                paragraphs.append(''.join((e.text or '') if e.tag.endswith('}t') else
                                          '\t' if e.tag.endswith('}tab') else '\n'
                                          for e in p.iter() if e.tag.rsplit('}', 1)[-1] in ('t', 'tab', 'br', 'cr')))
            result.update(text='\n'.join(paragraphs), paragraphs=len(paragraphs),
                          tables=len(root.findall('.//w:tbl', ns)))
            for part in ('word/footnotes.xml', 'word/endnotes.xml'):
                if part in z.namelist():
                    extra = ET.fromstring(z.read(part))
                    result['text'] += '\n' + '\n'.join(e.text or '' for e in extra.findall('.//w:t', ns))
            if 'docProps/core.xml' in z.namelist():
                core = ET.fromstring(z.read('docProps/core.xml'))
                for e in core:
                    name = e.tag.rsplit('}', 1)[-1]
                    if name in ('creator', 'lastModifiedBy', 'modified', 'created'):
                        result[name] = e.text or ''
            result['metadados_modelo'] = metadados_docx(z)
    else:
        result['text'] = data.decode('utf-8-sig')
    result['status'] = 'acessivel'
    return result


def inspect_file(path, timeout=5):
    try:
        flags = file_flags(path)
        if flags.get('dataless'):
            return dict(flags, status='inacessivel-dataless')
        if flags.get('regular') is False:
            return dict(flags, status='tipo-nao-regular')
        run = subprocess.run([sys.executable, str(Path(__file__).resolve()), '--extract', str(path)],
                             capture_output=True, text=True, timeout=timeout)
        if run.returncode:
            return dict(flags, status='erro-leitura')
        return dict(flags, **json.loads(run.stdout))
    except subprocess.TimeoutExpired:
        return {'status': 'timeout'}
    except (OSError, ValueError):
        return {'status': 'erro-leitura'}


def shingles(text):
    words = re.findall(r'\w+', fold(text))
    return set(tuple(words[i:i+8]) for i in range(max(0, len(words)-7)))


def search(vault, onedrive, query, matter='', product='', rite='', outcome='',
           limit=20, max_files=150, timeout=5, seconds=90, original_text='', case_class='',
           fontes=None):
    terms = expand_terms(query)
    deadline = time.monotonic() + seconds
    reports, items, catalogs = [], [], []
    skipped_dirs = {'output', '.git', '_gerador', 'node_modules', '.venv', '__pycache__'}
    for order, (label, root) in enumerate(repositories(vault, onedrive, fontes)):
        report = {'repository': label, 'path': str(root), 'status': 'inventariado', 'files': 0}
        reports.append(report)
        if not root.is_dir():
            report['status'] = 'raiz-ausente-ou-inacessivel'
            continue
        def walk_error(error):
            report['status'] = 'inventario-parcial'
        for folder, dirs, files in os.walk(root, onerror=walk_error, followlinks=False):
            if time.monotonic() > deadline or report['files'] > 50000:
                report['status'] = 'inventario-parcial'
                break
            dirs[:] = sorted(d for d in dirs if fold(d) not in skipped_dirs and not (Path(folder)/d).is_symlink())
            for name in sorted(files):
                p = Path(folder) / name
                if p.is_symlink() or name.startswith('~$'):
                    continue
                ext = p.suffix.lower()
                if ext not in ('.docx', '.md', '.txt', '.json', '.jsonl', '.doc'):
                    continue
                report['files'] += 1
                rel = str(p.relative_to(root))
                if any(t in fold(rel) for t in ('_catalogacao', '_ingestao')) or ext in ('.json', '.jsonl'):
                    catalogs.append({'path': str(p), 'repository': label})
                    continue
                # Matter affects priority, not exclusion: historical folders may be generic.
                named = topic_match(rel, terms)
                items.append({'path': str(p), 'repository': label, 'repository_order': order,
                              'name_match': named, 'matter_path': bool(matter and contains(rel, matter))})
    items.sort(key=lambda c: (not c['name_match'], not c['matter_path'], c['repository_order'], fold(c['path'])))
    candidates, examined = [], 0
    original = shingles(original_text)
    for c in items:
        if examined >= max_files or time.monotonic() >= deadline:
            break
        examined += 1
        if Path(c['path']).suffix.lower() == '.doc':
            data = {'status': 'formato-legado-nao-extraido'}
        else:
            data = inspect_file(c['path'], timeout=min(timeout, max(.05, deadline-time.monotonic())))
        text = data.pop('text', '')
        matched = c['name_match'] or topic_match(text, terms)
        if not matched and data['status'] == 'acessivel':
            continue
        # Inaccessible untitled documents are retained as coverage gaps, not discarded.
        combined = c['path'] + '\n' + text
        matches = {k: bool(v and topic_match(combined, expand_terms(v))) for k,v in
                   [('matter', matter), ('product', product), ('rite', rite), ('outcome', outcome), ('case_class', case_class)]}
        overlap = shingles(text) & original if original else set()
        coverage = len(overlap) / len(original) if original else None
        score = (40 if matched else 0) + (15 if c['name_match'] else 0) + sum(5 for v in matches.values() if v)
        if outcome and contains(combined, 'improcedente') and fold(outcome) == 'procedente':
            score -= 5
        if coverage:
            score += 20 * coverage
        candidates.append(dict(c, **data, matches=matches, score=score, original_shingle_coverage=coverage,
                               text_excerpt=text[:700], authorship='a-conferir', applicability='a-conferir'))
    candidates.sort(key=lambda c: (-c['score'], c['repository_order'], fold(c['path'])))
    return {'query': query, 'terms': terms, 'repositories': reports, 'catalogs': catalogs,
            'inventoried_files': len(items), 'examined_files': examined,
            'content_scan_complete': examined == len(items) and all(r['status']=='inventariado' for r in reports),
            'candidate_count': len(candidates), 'candidates': candidates[:limit],
            'unexamined_name_matches': [c['path'] for c in items[examined:] if c['name_match']],
            'omitted_candidates': max(0, len(candidates)-limit), 'absence_proven': False,
            'conclusion': 'triagem-nao-certifica-inexistencia-nem-autoria'}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--extract', type=Path, help=argparse.SUPPRESS)
    ap.add_argument('--inspect', type=Path, help='Extrai um candidato com proteção de flags e timeout')
    ap.add_argument('--vault', type=Path,
                    help='Raiz do gabinete ou vault que a contém; padrão: a raiz configurada')
    ap.add_argument('--onedrive', type=Path,
                    help='Base dos caminhos relativos das fontes externas')
    ap.add_argument('--fonte', action='append', default=None, metavar='ROTULO=CAMINHO',
                    help='Fonte externa de modelos; substitui as de ' + ARQUIVO_DE_FONTES)
    ap.add_argument('--query')
    for name in ('matter', 'product', 'rite', 'outcome'):
        ap.add_argument('--'+name, default='')
    ap.add_argument('--case-class', default='')
    ap.add_argument('--limit', type=int, default=20)
    ap.add_argument('--max-files', type=int, default=150)
    ap.add_argument('--timeout', type=float, default=5)
    ap.add_argument('--seconds', type=float, default=90)
    ap.add_argument('--original', type=Path, help='TXT da minuta original para ranking textual, não prova de origem')
    args = ap.parse_args()
    if args.inspect:
        if args.timeout <= 0:
            ap.error('--timeout deve ser positivo')
        print(json.dumps(inspect_file(args.inspect, args.timeout), ensure_ascii=False, indent=2))
        return 0
    if args.extract:
        try:
            print(json.dumps(extract(args.extract), ensure_ascii=False))
            return 0
        except Exception:
            return 1
    if not args.query:
        ap.error('--query obrigatório')
    if not args.vault:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from gabinete_paths import gabinete_root
        try:
            args.vault = gabinete_root()
        except FileNotFoundError as erro:
            ap.error(str(erro))
    fontes = None
    if args.fonte is not None:
        if any('=' not in f for f in args.fonte):
            ap.error('--fonte usa ROTULO=CAMINHO')
        fontes = [tuple(f.split('=', 1)) for f in args.fonte]
    if min(args.limit, args.max_files, args.timeout, args.seconds) <= 0:
        ap.error('limites devem ser positivos')
    original = ''
    if args.original:
        data = inspect_file(args.original, args.timeout)
        if data['status'] != 'acessivel':
            ap.error('minuta original inacessível')
        original = data['text']
    print(json.dumps(search(args.vault, args.onedrive, args.query, args.matter, args.product,
                            args.rite, args.outcome, args.limit, args.max_files, args.timeout,
                            args.seconds, original, args.case_class, fontes), ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
