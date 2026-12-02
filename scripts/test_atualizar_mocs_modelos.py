"""O índice deve acompanhar renomeações e preservar a última versão se faltar fonte."""
from pathlib import Path
import unicodedata

import pytest

from atualizar_mocs_modelos import atualizar


def preparar(raiz, slug='civel', assessor='CÍVEL'):
    for genero in ('SENTENÇAS', 'DECISÕES', 'DESPACHOS'):
        (raiz / 'assessores-ia' / unicodedata.normalize('NFD', assessor) /
         unicodedata.normalize('NFD', genero)).mkdir(parents=True)
        (raiz / 'biblioteca-modelos' / slug / genero).mkdir(parents=True)
    pasta = raiz / 'assessores-ia' / unicodedata.normalize('NFD', assessor)
    md = pasta / unicodedata.normalize('NFD', 'SENTENÇAS') / 'HIPÓTESE.md'
    docx = raiz / 'biblioteca-modelos' / slug / 'SENTENÇAS' / 'HIPÓTESE.docx'
    md.write_text('---\nhipotese: "Pedido específico; não usar fora dele."\n'
                  'origem: sem-documento\naprovado: false\n---\nCorpo.\n', encoding='utf-8')
    docx.touch()  # O pareamento é nominal; este teste não valida documentos Word.
    return md, docx, raiz / 'biblioteca-modelos' / slug / 'moc-roteamento-modelos.md'


def test_renomeacao_unicode_e_pendencia_aparecem_no_indice(tmp_path):
    md, docx, moc = preparar(tmp_path)
    atualizar(tmp_path, ['civel'], escrever=True)
    texto = moc.read_text(encoding='utf-8')
    assert 'Pedido específico; não usar fora dele.' in texto
    assert '**Aprovado no arquivo:** `false`' in texto
    assert atualizar(tmp_path, ['civel']) == []
    md.rename(md.with_name('NOVA.md'))
    docx.rename(docx.with_name('NOVA.docx'))
    assert atualizar(tmp_path, ['civel']) == [moc]
    atualizar(tmp_path, ['civel'], escrever=True)
    assert '### NOVA' in moc.read_text(encoding='utf-8')
    assert '### HIPÓTESE' not in moc.read_text(encoding='utf-8')


def test_fonte_ilegivel_preserva_indice_anterior(tmp_path):
    md, _, moc = preparar(tmp_path)
    atualizar(tmp_path, ['civel'], escrever=True)
    anterior = moc.read_bytes()
    md.write_bytes(b'\xff')
    with pytest.raises(ValueError):
        atualizar(tmp_path, ['civel'], escrever=True)
    assert moc.read_bytes() == anterior


def test_par_divergente_impede_gravar_inclusive_materia_ja_lida(tmp_path):
    _, _, moc = preparar(tmp_path)
    _, docx, outro = preparar(tmp_path, 'criminal', 'CRIMINAL')
    docx.unlink()
    with pytest.raises(ValueError, match='Pares MD/DOCX divergentes'):
        atualizar(tmp_path, ['civel', 'criminal'], escrever=True)
    assert not moc.exists()
    assert not outro.exists()
