import json
import sys
import zipfile

import pytest

from gerar_docx import ErroDeEntrada
from gerar_roteiro_docx import ModoRoteiro, escrever_roteiro, main, validar_roteiro


TEMPLATE = """## MAPA DO CASO

| Parte | [NOME] |
|---|---|

---

## I. ABERTURA

1. Confirme o nome de [TESTEMUNHA].
"""


def _xml(caminho):
    with zipfile.ZipFile(caminho) as pacote:
        return pacote.read("word/document.xml").decode("utf-8")


def _inventario(tmp_path, *nums):
    caminho = tmp_path / "inventario.json"
    caminho.write_text(json.dumps([{"num": num} for num in nums]), encoding="utf-8")
    return caminho


def _markdown(tmp_path, texto=TEMPLATE):
    caminho = tmp_path / "roteiro.md"
    caminho.write_text(texto, encoding="utf-8")
    return caminho


def _rodar(monkeypatch, *args):
    monkeypatch.setattr(sys, "argv", ["gerar_roteiro_docx.py", *map(str, args)])
    return main()


def test_modo_template_preserva_campos_e_quebra_de_pagina(tmp_path):
    saida = tmp_path / "template.docx"
    escrever_roteiro(TEMPLATE, saida, modo=ModoRoteiro.TEMPLATE)
    xml = _xml(saida)
    assert "[NOME]" in xml and "[TESTEMUNHA]" in xml
    assert '<w:br w:type="page"/>' in xml
    assert ">---</w:t>" not in xml


def test_modo_caso_bloqueia_campo_do_template_sem_bloquear_anotacao_de_citacao():
    texto = """## I. ABERTURA

1. Ouvir [TESTEMUNHA] sobre o fato.

> \"[...] o veículo já estava parado [sic].\"
"""
    bloqueios = validar_roteiro(texto, ModoRoteiro.CASO)
    assert bloqueios == ["há campo entre colchetes não preenchido no roteiro do caso"]


@pytest.mark.parametrize(("residuo", "marca"), [
    ("1. Ouvir <mark>NOME</mark> sobre o fato.\n", "mark"),
    ("1. Processo #{processoTrfHome.instance.classeJudicial}.\n", "PJe"),
])
def test_modo_caso_bloqueia_marcas_de_preenchimento_do_roteiro(residuo, marca):
    bloqueios = validar_roteiro(residuo, ModoRoteiro.CASO)
    assert any(marca in bloqueio for bloqueio in bloqueios), bloqueios


@pytest.mark.parametrize("residuo", [
    "## III. SE HOUVER ALEGAÇÃO DE TORTURA\n",
    "Antes da audiência, risque os blocos cujo ponto os autos já resolvem.\n",
    "d.2 a d.n — Um bloco por ponto controvertido\n",
])
def test_modo_caso_bloqueia_instrucao_editorial_do_template(residuo):
    bloqueios = validar_roteiro(residuo, ModoRoteiro.CASO)
    assert any("instrução editorial" in bloqueio for bloqueio in bloqueios), bloqueios


def test_modo_caso_aceita_condicao_concreta_de_conducao():
    texto = "1. Se houver impugnação durante a audiência, ouvirei a parte contrária.\n"
    assert validar_roteiro(texto, ModoRoteiro.CASO) == []


def test_modo_caso_nao_herda_travas_editoriais_de_sentenca():
    texto = """## CENÁRIO DA AUDIÊNCIA

Hipótese A — a testemunha comparece. É o breve relatório do que será perguntado.
"""
    assert validar_roteiro(texto, ModoRoteiro.CASO) == []


def test_modo_caso_confere_apenas_membership_do_num_quando_ha_inventario(tmp_path):
    texto = "1. Confrontar a versão da parte com o depoimento do Num. 99999999.\n"
    inventario = _inventario(tmp_path, "12345678")
    assert validar_roteiro(texto, ModoRoteiro.CASO, inventario) == [
        "Num. 99999999 citado e ausente do inventário dos autos"
    ]


def test_modo_caso_aceita_num_presente_e_nao_exige_inventario(tmp_path):
    texto = "1. Confrontar a versão da parte com o depoimento do Num. 12345678.\n"
    assert validar_roteiro(texto, ModoRoteiro.CASO, _inventario(tmp_path, "12345678")) == []
    assert validar_roteiro(texto, ModoRoteiro.CASO) == []


def test_inventario_exige_modo_caso(tmp_path):
    with pytest.raises(ErroDeEntrada, match="modo caso"):
        validar_roteiro(TEMPLATE, ModoRoteiro.TEMPLATE, _inventario(tmp_path, "12345678"))


def test_escrever_roteiro_caso_nao_grava_quando_ha_residuo(tmp_path):
    saida = tmp_path / "caso.docx"
    with pytest.raises(ValueError, match="TESTEMUNHA|colchetes"):
        escrever_roteiro("1. Ouvir [TESTEMUNHA].\n", saida, modo=ModoRoteiro.CASO)
    assert not saida.exists()


def test_escrever_roteiro_caso_grava_quando_esta_preenchido(tmp_path):
    saida = tmp_path / "caso.docx"
    escrever_roteiro(
        "1. Ouvir Maria sobre o Num. 12345678.\n",
        saida,
        modo=ModoRoteiro.CASO,
        inventario=_inventario(tmp_path, "12345678"),
    )
    assert saida.is_file()


def test_cli_existente_continua_gerando_template_por_padrao(tmp_path, monkeypatch, capsys):
    saida = tmp_path / "template.docx"
    assert _rodar(monkeypatch, _markdown(tmp_path), saida) == 0
    assert saida.is_file()
    assert "[NOME]" in _xml(saida)
    assert str(saida) in capsys.readouterr().out


def test_cli_modo_caso_aplica_inventario_e_nao_grava_bloqueado(
        tmp_path, monkeypatch, capsys):
    entrada = _markdown(
        tmp_path,
        "1. Confrontar a versão com o depoimento do Num. 99999999.\n",
    )
    saida = tmp_path / "caso.docx"
    codigo = _rodar(
        monkeypatch,
        entrada,
        saida,
        "--modo", "caso",
        "--inventario", _inventario(tmp_path, "12345678"),
    )
    assert codigo == 1
    capturado = capsys.readouterr()
    assert "BLOQUEIO: Num. 99999999 citado e ausente" in capturado.err
    assert "Traceback" not in capturado.err
    assert not saida.exists()


def test_cli_modo_caso_grava_com_num_presente(tmp_path, monkeypatch, capsys):
    entrada = _markdown(tmp_path, "1. Ouvir Maria sobre o Num. 12345678.\n")
    saida = tmp_path / "caso.docx"
    assert _rodar(
        monkeypatch,
        entrada,
        saida,
        "--modo", "caso",
        "--inventario", _inventario(tmp_path, "12345678"),
    ) == 0
    assert saida.is_file()
    assert capsys.readouterr().err == ""


def test_cli_inventario_sem_modo_caso_e_erro_de_entrada(tmp_path, monkeypatch, capsys):
    saida = tmp_path / "template.docx"
    assert _rodar(
        monkeypatch,
        _markdown(tmp_path),
        saida,
        "--inventario", _inventario(tmp_path, "12345678"),
    ) == 1
    capturado = capsys.readouterr()
    assert "ERRO DE ENTRADA: --inventario exige --modo caso" in capturado.err
    assert "Traceback" not in capturado.err
    assert not saida.exists()


def test_cli_inventario_malformado_nao_vaza_traceback(tmp_path, monkeypatch, capsys):
    inventario = tmp_path / "inventario.json"
    inventario.write_text("{", encoding="utf-8")
    saida = tmp_path / "caso.docx"
    assert _rodar(
        monkeypatch,
        _markdown(tmp_path, "1. Ouvir Maria.\n"),
        saida,
        "--modo", "caso",
        "--inventario", inventario,
    ) == 1
    capturado = capsys.readouterr()
    assert capturado.err.startswith("ERRO DE ENTRADA:")
    assert "Traceback" not in capturado.err
    assert not saida.exists()
