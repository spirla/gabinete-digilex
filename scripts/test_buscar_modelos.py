import json
import unicodedata
import zipfile
from pathlib import Path

import pytest

import buscar_modelos as bm


def docx(path, text='Benefício de prestação continuada ao idoso. Julgo procedente.'):
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, 'w') as z:
        z.writestr('word/document.xml', '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>' + text + '</w:t></w:r></w:p></w:body></w:document>')
        z.writestr('docProps/core.xml', '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:creator>FULANO DE TAL</dc:creator><cp:lastModifiedBy>magistrado</cp:lastModifiedBy></cp:coreProperties>')


@pytest.mark.parametrize('query', ['BPC', 'tenho modelo de bpc', 'BPC idoso', 'LOAS'])
def test_bpc_busca_todos_repositorios_e_nao_declara_ausencia(tmp_path, monkeypatch, query):
    vault = tmp_path / 'vault'
    (vault / '02 - Magistratura/biblioteca-modelos').mkdir(parents=True)
    (vault / '02 - Magistratura/assessores-ia').mkdir()
    for rel in ['MODELOS - IA/PREVIDENCIÁRIO/BPC LOAS.docx', 'MODELOS/1 - SENTENÇAS/PREVIDENCIÁRIO/BPC - IDOSO - PROCEDENTE.docx']:
        docx(tmp_path / unicodedata.normalize('NFD', rel))
    blocked = tmp_path / 'PASTA DA VARA/MODELOS VARA/Sentenças/Melissa/DR. FULANO - LOAS - idosa.docx'
    docx(blocked)
    real = bm.file_flags
    monkeypatch.setattr(bm, 'file_flags', lambda p: {'dataless': True, 'compressed': True} if Path(p) == blocked else real(p))
    fontes = [('modelos-ia', 'MODELOS - IA'), ('historico-sentencas', 'MODELOS/1 - SENTENÇAS'),
              ('modelos-vara', 'PASTA DA VARA/MODELOS VARA')]
    result = bm.search(vault, tmp_path, query, matter='previdenciario', product='sentença', limit=10,
                       fontes=fontes)
    names = [unicodedata.normalize('NFC', Path(c['path']).name) for c in result['candidates']]
    assert 'BPC LOAS.docx' in names
    assert 'BPC - IDOSO - PROCEDENTE.docx' in names
    c = next(c for c in result['candidates'] if c['path'] == str(blocked))
    assert c['status'] == 'inacessivel-dataless' and 'sha256' not in c
    assert result['absence_proven'] is False
    assert len(result['repositories']) == 5
    assert any(c.get('creator', '').startswith('FULANO') for c in result['candidates'])


def test_conteudo_sem_titulo_tematico_e_resultado_nao_substring(tmp_path):
    vault = tmp_path / 'vault'
    docx(vault / '02 - Magistratura/biblioteca-modelos/previdenciario/SENTENÇAS/modelo 27.docx')
    docx(tmp_path / 'MODELOS - IA/PREVIDENCIÁRIO/BPC - IMPROCEDENTE.docx', 'BPC. Julgo improcedente.')
    r = bm.search(vault, tmp_path, 'LOAS', outcome='procedente', limit=10,
                  fontes=[('modelos-ia', 'MODELOS - IA')])
    assert any(Path(c['path']).name == 'modelo 27.docx' for c in r['candidates'])
    wrong = next(c for c in r['candidates'] if 'IMPROCEDENTE' in c['path'])
    assert wrong['matches']['outcome'] is False


def test_timeout_e_arquivo_corrompido_nao_viram_ausencia(tmp_path, monkeypatch):
    p = tmp_path / 'BPC.docx'
    p.write_bytes(b'not a zip')
    assert bm.inspect_file(p)['status'] == 'erro-leitura'
    monkeypatch.setattr(bm.subprocess, 'run', lambda *a, **kw: (_ for _ in ()).throw(bm.subprocess.TimeoutExpired('worker', 1)))
    assert bm.inspect_file(p, timeout=1)['status'] == 'timeout'


def test_unicode_e_sinonimos():
    assert bm.fold('PREVIDENCIÁRIO') == bm.fold(unicodedata.normalize('NFD', 'PREVIDENCIÁRIO'))
    assert bm.topic_match('benefício assistencial', bm.expand_terms('BPC'))


@pytest.mark.parametrize('query', ['PCD', 'pessoa com deficiência', 'deficiente'])
def test_pcd_expande_sinonimos_nos_dois_sentidos(query):
    for candidate in ['PCD', 'pessoa com deficiência', 'deficiente']:
        assert bm.topic_match(candidate, bm.expand_terms(query))


def test_limite_preserva_pistas_e_nao_certifica_ausencia(tmp_path):
    vault = tmp_path / 'vault'
    for name in ['BPC 1.docx', 'BPC 2.docx']:
        docx(tmp_path / 'MODELOS - IA' / name)
    r = bm.search(vault, tmp_path, 'BPC', max_files=1, fontes=[('modelos-ia', 'MODELOS - IA')])
    assert not r['content_scan_complete'] and not r['absence_proven']
    assert len(r['unexamined_name_matches']) == 1


def test_dataless_nao_abre_worker(tmp_path, monkeypatch):
    monkeypatch.setattr(bm, 'file_flags', lambda p: {'dataless': True, 'compressed': True})
    monkeypatch.setattr(bm.subprocess, 'run', lambda *a, **kw: (_ for _ in ()).throw(AssertionError('não abrir placeholder')))
    assert bm.inspect_file(tmp_path/'DR. FULANO LOAS.docx')['status'] == 'inacessivel-dataless'


def test_compressed_sem_dataless_pode_ser_lido(tmp_path, monkeypatch):
    p = tmp_path / 'BPC.docx'
    docx(p)
    monkeypatch.setattr(bm, 'file_flags', lambda p: {'dataless': False, 'compressed': True})
    r = bm.inspect_file(p)
    assert r['status'] == 'acessivel' and r['lastModifiedBy'] == 'magistrado'


def test_inspect_docx_separa_propriedades_do_texto_e_recompoe_partes(tmp_path):
    p = tmp_path / 'modelo.docx'
    docx(p, 'Texto do modelo.')
    values = [
        ('hipotese', 'Hipótese do modelo'),
        ('quando_nao_usar', 'Outro rito: MODELO VIZINHO'),
        ('analise_ia.2', 'cial"}'),
        ('analise_ia.1', '{"familia":"previden'),
        ('aprovado', 'false'),
        ('relatorio.1', '{"instrucao":'),
        ('relatorio.3', '"relatar"}'),
        ('campo_desconhecido', 'ignorar'),
    ]
    xml = ''.join(f'<property name="{k}"><vt:lpwstr>{v}</vt:lpwstr></property>' for k, v in values)
    with zipfile.ZipFile(p, 'a') as z:
        z.writestr('docProps/custom.xml',
                   '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/custom-properties" '
                   'xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">'
                   + xml + '</Properties>')
    result = bm.inspect_file(p)
    assert result['text'] == 'Texto do modelo.'
    assert result['metadados_modelo'] == {
        'hipotese': 'Hipótese do modelo', 'quando_nao_usar': 'Outro rito: MODELO VIZINHO', 'analise_ia': {'familia': 'previdencial'}, 'aprovado': False,
    }


def test_raiz_plana_e_fontes_do_arquivo_de_configuracao(tmp_path):
    raiz = tmp_path / 'gabinete'
    docx(raiz / 'biblioteca-modelos/previdenciario/SENTENÇAS/BPC - PROCEDENTE.docx')
    docx(tmp_path / 'antigos/BPC antigo.docx')
    (raiz / 'configuracao').mkdir()
    (raiz / 'configuracao/fontes-de-modelos.json').write_text(
        json.dumps([{'rotulo': 'antigos', 'caminho': str(tmp_path / 'antigos')}]), encoding='utf-8')
    r = bm.search(raiz, None, 'BPC', limit=10)
    nomes = {Path(c['path']).name for c in r['candidates']}
    assert {'BPC - PROCEDENTE.docx', 'BPC antigo.docx'} <= nomes
    assert [x['repository'] for x in r['repositories']] == ['biblioteca-atual', 'assessores-atual', 'antigos']
