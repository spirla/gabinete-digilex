"""Testes da base de prova sobre o processo fictício de `skills/mapa-de-provas/exemplo` (nomes, números e fatos inventados).

`calculo-do-digilex.json` é o cálculo que o código do Digilex (`src/provas`) dá para a mesma base: enquanto este
teste passar, os dois lados leem o mesmo JSON e chegam ao mesmo quadro.

    python3 -m pytest test_mapa_de_provas.py
"""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills" / "mapa-de-provas"
EXEMPLO = SKILL / "exemplo"
sys.path.insert(0, str(SKILL / "scripts"))

from base import avisos, calcular, dados_do_fato, lacunas, o_que_cai, validar  # noqa: E402
from conferir_trechos import conferir, textos_dos_autos  # noqa: E402
from vista import html_do_mapa  # noqa: E402


def bruta() -> dict:
    return json.loads((EXEMPLO / "base.json").read_text(encoding="utf-8"))


def pronta(mudar=None) -> dict:
    dado = bruta()
    if mudar:
        mudar(dado)
    return validar(dado)[0]


def desfecho(calculo: dict, id_: str) -> dict:
    return next(d for d in calculo["desfechos"] if d["id"] == id_)


def test_a_base_do_exemplo_entra_inteira():
    base, fora, _ = validar(bruta())
    assert fora == []
    assert base == bruta()


def test_o_calculo_e_o_mesmo_do_digilex():
    ouro = json.loads((EXEMPLO / "calculo-do-digilex.json").read_text(encoding="utf-8"))
    base = pronta()
    c = calcular(base)
    # O Digilex ainda dá grau e chama de "provado" o fato não contestado; o resto tem de coincidir.
    def sem_grau(x):
        return {k: v for k, v in x.items() if k not in ("forca", "eloFraco", "basta", "motivos")}

    for id_, esperado in ouro["fatos"].items():
        esperado = {**sem_grau(esperado), "estado": "nao_contestado" if esperado["estado"] == "provado" else esperado["estado"]}
        assert {k: c["fatos"][id_][k] for k in esperado} == esperado, id_
    for id_, esperado in ouro["hipoteses"].items():
        assert {k: c["hipoteses"][id_][k] for k in sem_grau(esperado)} == sem_grau(esperado), id_
    for esperado in ouro["desfechos"]:
        d = desfecho(c, esperado["id"])
        assert {k: d[k] for k in sem_grau(esperado)} == sem_grau(esperado), esperado["id"]
        assert [b["hipotese"] for b in d["basta"]] == [b["hipotese"] for b in esperado["basta"]]
    for corte, esperado in ouro["cai"].items():
        assert o_que_cai(base, corte.split("+")) == esperado, corte


def test_o_calculo_nao_da_grau_e_diz_os_dados_por_extenso():
    c = calcular(pronta())
    assert "forca" not in json.dumps(c) and "notas" not in json.dumps(c)
    f = c["fatos"]["conta-do-reu"]
    assert f["estado"] == "nao_contestado" and f["origens"] and f["fases"]
    assert "origem" in dados_do_fato(f) and "inferência" in dados_do_fato(f)


def test_elo_fraco_vem_com_o_motivo():
    d = desfecho(calcular(pronta()), "condenacao")
    assert d["eloFraco"] and all(e["motivos"] for e in d["eloFraco"])


def test_item_que_aponta_para_o_que_nao_existe_sai_com_o_que_dependia_dele():
    def mudar(d):
        d["enunciados"] = [e for e in d["enunciados"] if e["id"] != "E1002.2"]

    dado = bruta()
    mudar(dado)
    base, fora, _ = validar(dado)
    assert any("p1" in linha for linha in fora)
    assert all("E1002.2" not in p["de"] for p in base["passos"])


def test_enunciado_sem_trecho_ou_pagina_nao_entra():
    dado = bruta()
    dado["enunciados"][0]["trecho"] = ""
    dado["enunciados"][1]["pagina"] = 0
    _, fora, _ = validar(dado)
    assert sum("sem trecho literal" in linha for linha in fora) == 2


def test_condenacao_so_com_inquerito_recebe_a_trava_do_155():
    d = desfecho(calcular(pronta()), "condenacao")
    assert {t["regra"] for t in d["travas"]} == {"cpp155"}
    assert d["padrao"] == "alem_da_duvida"
    assert any("art. 155 do CPP" in p for p in d["pendencias"])
    assert any(p.startswith("versão concorrente") for p in d["pendencias"])


def test_pendencias_sao_lista_e_o_padrao_menor_pede_menos():
    def mudar(d):
        d["desfechos"][0]["padrao"] = "indicios"

    d = desfecho(calcular(pronta(mudar)), "condenacao")
    assert d["padrao"] == "indicios"
    assert d["pendencias"] == []


def test_colaborador_sozinho_trava_a_condenacao_e_pende_tambem_para_indicios():
    def mudar(d):
        for f in d["fontes"]:
            f["natureza"] = "colaboracao"
        d["desfechos"][0]["padrao"] = "indicios"

    d = desfecho(calcular(pronta(mudar)), "condenacao")
    assert "lei12850" in {t["regra"] for t in d["travas"]}
    assert any("12.850" in p for p in d["pendencias"])


def test_excecao_provada_torna_controvertido_o_fato_do_passo():
    def mudar(d):
        next(p for p in d["passos"] if p["id"] == "p6")["excecoes"] = ["primo-usava"]

    assert calcular(pronta())["fatos"]["conta-do-reu"]["estado"] == "nao_contestado"
    depois = calcular(pronta(mudar))["fatos"]["conta-do-reu"]
    assert depois["estado"] == "controvertido"
    assert "há exceção provada contra um passo do caminho" in depois["motivos"]


def test_e_se_nao_altera_a_base():
    base = pronta()
    antes = copy.deepcopy(base)
    sem_o_extrato = calcular(base, ["F1003.1"])
    assert base == antes
    assert desfecho(sem_o_extrato, "condenacao")["falta"]


def test_avisos_apontam_o_que_muda_a_leitura():
    def mudar(d):
        d["documentos"][-1]["estado"] = "nao_lido"
        d["entidades"].append({"id": "pessoa:berenice", "tipo": "pessoa", "nome": "Berenice", "grafias": ["Berenice"]})
        d["fatos"][0]["texto"] = "A vítima teria transferido o valor."
        d.pop("leituraCetica")

    a = avisos(pronta(mudar))
    assert any("não lido" in x for x in a)
    assert any("possível mesma pessoa" in x for x in a)
    assert any("modal" in x for x in a)
    assert any("leitura cética" in x for x in a)


def test_lacunas_dao_a_materia_das_perguntas():
    base = pronta()
    tipos = {l["tipo"] for l in lacunas(base, calcular(base))}
    assert {"so_inquerito", "origem_unica", "contradicao"} <= tipos


def test_os_trechos_do_exemplo_estao_na_pagina_citada():
    base = pronta()
    autos = textos_dos_autos(EXEMPLO / "autos")
    assert conferir(base, autos) == ([], [], [])


def test_trecho_inventado_e_pagina_errada_sao_apanhados():
    def mudar(d):
        d["enunciados"][0]["trecho"] = "frase que não consta de lugar nenhum dos autos fictícios"
        d["enunciados"][1]["pagina"] = d["enunciados"][1]["pagina"] + 7

    base = pronta(mudar)
    corrigir, sem_lastro, _ = conferir(base, textos_dos_autos(EXEMPLO / "autos"))
    assert sem_lastro == [base["enunciados"][0]["id"]]
    assert [id_ for id_, _ in corrigir] == [base["enunciados"][1]["id"]]


def test_a_vista_e_um_arquivo_so_sem_script_nem_recurso_externo():
    base = pronta()
    pagina = html_do_mapa(base, calcular(base), avisos(base))
    assert "<script" not in pagina and "http" not in pagina and "@import" not in pagina and "url(" not in pagina
    for d in base["desfechos"]:
        assert d["nome"] in pagina
    assert "Versões em confronto" in pagina and "Inventário dos autos" in pagina
    assert "E se:" in html_do_mapa(base, calcular(base, ["F1003.1"]), [], ["F1003.1"])


def test_o_ponto_controvertido_fica_para_o_magistrado_nas_duas_areas():
    for area in ("criminal", "civel"):
        def mudar(d, area=area):
            d["area"] = area

        base = pronta(mudar)
        c = calcular(base)
        d = desfecho(c, "condenacao")
        assert d["aValorar"] and all(c["fatos"][f]["estado"] == "controvertido" for f in d["aValorar"])
        pagina = html_do_mapa(base, c, [])
        assert "a valorar pelo magistrado" in pagina and "depende de ponto a valorar" in pagina
        assert "força" not in pagina


def test_a_valoracao_do_magistrado_fecha_o_ponto():
    aberto = desfecho(calcular(pronta()), "condenacao")["aValorar"]
    ponto = aberto[0]

    def provado(d):
        next(f for f in d["fatos"] if f["id"] == ponto)["valoracao"] = {"estado": "provado", "razao": "motivo dado pelo magistrado"}

    def nao_provado(d):
        next(f for f in d["fatos"] if f["id"] == ponto)["valoracao"] = {"estado": "nao_provado", "razao": "motivo dado pelo magistrado"}

    c = calcular(pronta(provado))
    assert c["fatos"][ponto]["estado"] == "provado" and c["fatos"][ponto]["valoradoPeloMagistrado"] == "provado"
    assert ponto not in desfecho(c, "condenacao")["aValorar"]
    c = calcular(pronta(nao_provado))
    assert c["fatos"][ponto]["estado"] == "sem_prova"
    assert ponto in desfecho(c, "condenacao")["falta"]
    assert "valorado pelo magistrado" in html_do_mapa(pronta(nao_provado), c, [])


def test_valoracao_sem_razao_nao_entra():
    def mudar(d):
        d["fatos"][0]["valoracao"] = {"estado": "provado"}

    assert "valoracao" not in pronta(mudar)["fatos"][0]
