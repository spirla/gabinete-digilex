"""O divisor embutido: padrões do PDFdivididor10 e o modo que preserva o original.

As skills `minutar` e `revisar-minuta` fracionam os autos com `--file`, `--output-dir` e
`--manter-original` (`referencias/fracionamento-de-autos.md`). Cada página dos PDFs de teste
tem largura própria, para provar ordem, cobertura e ausência de sobreposição entre as partes.
"""

import re
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile

import pytest

pypdf = pytest.importorskip("pypdf")
PdfReader, PdfWriter = pypdf.PdfReader, pypdf.PdfWriter

SCRIPT = Path(__file__).with_name("fracionar_pdfs.py")
NOME_DA_PARTE = re.compile(r"_part(\d+)_p(\d{4})-(\d{4})\.pdf$")


def fazer_pdf(caminho, paginas):
    writer = PdfWriter()
    for indice in range(paginas):
        writer.add_blank_page(width=10 + indice, height=72)
    with caminho.open("wb") as destino:
        writer.write(destino)


def larguras(caminho):
    return [int(float(p.mediabox.width)) - 10 for p in PdfReader(str(caminho)).pages]


def rodar(*args, codigo=0):
    resultado = subprocess.run(
        [sys.executable, "-B", str(SCRIPT), *map(str, args)],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    assert resultado.returncode == codigo, resultado.stdout + resultado.stderr
    return resultado.stdout + resultado.stderr


def fracionar_preservando(tmp_path, paginas):
    autos = tmp_path / "autos" / "processo.pdf"
    autos.parent.mkdir()
    fazer_pdf(autos, paginas)
    antes = autos.read_bytes()
    saida = tmp_path / "partes"
    rodar("--file", autos, "--output-dir", saida, "--manter-original")
    assert autos.read_bytes() == antes, "o original foi alterado"
    assert not (autos.parent / "PDFs processados").exists(), "o original foi movido"
    assert sorted(p.name for p in autos.parent.iterdir()) == ["processo.pdf"]
    return sorted(saida.glob("*/*.pdf"))


def test_pdf_abaixo_do_minimo_fica_inteiro_e_o_original_no_lugar(tmp_path):
    partes = fracionar_preservando(tmp_path, 60)
    assert len(partes) == 1
    assert partes[0].name == "processo.pdf"
    assert larguras(partes[0]) == list(range(60))


def test_pdf_acima_do_minimo_divide_sem_lacuna_nem_sobreposicao(tmp_path):
    partes = fracionar_preservando(tmp_path, 250)
    assert len(partes) == 3
    paginas = []
    esperado_inicio = 1
    for parte in partes:
        _, inicio, fim = map(int, NOME_DA_PARTE.search(parte.name).groups())
        assert inicio == esperado_inicio
        assert larguras(parte) == list(range(inicio - 1, fim))
        paginas += larguras(parte)
        esperado_inicio = fim + 1
    assert paginas == list(range(250))


def test_pdf_acima_de_mil_paginas_sai_em_no_maximo_dez_partes(tmp_path):
    partes = fracionar_preservando(tmp_path, 1500)
    assert len(partes) == 10
    paginas = [p for parte in partes for p in larguras(parte)]
    assert paginas == list(range(1500))
    assert {len(larguras(parte)) for parte in partes} == {150}


def test_manter_original_exige_arquivo_e_saida(tmp_path):
    autos = tmp_path / "processo.pdf"
    fazer_pdf(autos, 2)
    assert "exige --file e --output-dir" in rodar("--file", autos, "--manter-original", codigo=2)
    assert "exige --file e --output-dir" in rodar(
        "--input-dir", tmp_path, "--output-dir", tmp_path / "s", "--manter-original", codigo=2)


# ───────── comportamento herdado do PDFdivididor10 (pasta inteira, original arquivado) ─────────

def test_entrada_alterada_com_o_mesmo_nome_nao_se_confunde_com_saida_antiga(tmp_path):
    fonte = tmp_path / "processo.pdf"
    fazer_pdf(fonte, 1)
    rodar("--input-dir", tmp_path, "--file", fonte)
    fazer_pdf(fonte, 2)
    rodar("--input-dir", tmp_path, "--file", fonte)
    saidas = list((tmp_path / "PDFdivididos").glob("*/*.pdf"))
    assert sorted(len(PdfReader(str(p)).pages) for p in saidas) == [1, 2]


def test_entrada_identica_so_e_pulada_com_saida_intacta(tmp_path):
    fonte = tmp_path / "processo.pdf"
    fazer_pdf(fonte, 1)
    original = fonte.read_bytes()
    rodar("--input-dir", tmp_path, "--file", fonte)
    fonte.write_bytes(original)
    assert "[SKIP]" in rodar("--input-dir", tmp_path, "--file", fonte)
    saidas = list((tmp_path / "PDFdivididos").glob("*/*.pdf"))
    assert len(saidas) == 1
    saidas[0].write_bytes(b"corrompido")
    fonte.write_bytes(original)
    rodar("--input-dir", tmp_path, "--file", fonte)
    assert len(list((tmp_path / "PDFdivididos").glob("*/*.pdf"))) == 2


def test_zip_e_extraido_processado_e_arquivado(tmp_path):
    fonte = tmp_path / "processo.pdf"
    fazer_pdf(fonte, 2)
    with ZipFile(tmp_path / "processo.zip", "w") as arquivo:
        arquivo.write(fonte, "nested/processo.pdf")
    fonte.unlink()
    rodar("--input-dir", tmp_path)
    saidas = list((tmp_path / "PDFdivididos").glob("*/*.pdf"))
    assert len(saidas) == 1
    assert len(PdfReader(str(saidas[0])).pages) == 2
    assert (tmp_path / "PDFs processados" / "processo.zip").exists()
