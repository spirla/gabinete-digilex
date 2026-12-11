"""Testes da camada rural sobre o processo fictício de `skills/mapa-de-provas-rural/exemplo` (tudo inventado).

    python3 -m pytest test_mapa_de_provas_rural.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / "skills"
EXEMPLO = SKILLS / "mapa-de-provas-rural" / "exemplo"
sys.path.insert(0, str(SKILLS / "mapa-de-provas" / "scripts"))
sys.path.insert(0, str(SKILLS / "mapa-de-provas-rural" / "scripts"))

from base import calcular, validar  # noqa: E402
from conferir_trechos import conferir, textos_dos_autos  # noqa: E402
from rural import html_do_mapa_rural, linha_do_tempo  # noqa: E402


def pronta(mudar=None) -> dict:
    dado = json.loads((EXEMPLO / "base.json").read_text(encoding="utf-8"))
    if mudar:
        mudar(dado)
    base, fora, _ = validar(dado)
    assert fora == []
    return base


def test_o_exemplo_entra_inteiro_e_os_trechos_conferem():
    base = pronta()
    assert base == json.loads((EXEMPLO / "base.json").read_text(encoding="utf-8"))
    assert conferir(base, textos_dos_autos(EXEMPLO / "autos")) == ([], [], [])


def test_a_linha_do_tempo_separa_material_de_pessoal_ano_a_ano():
    r = linha_do_tempo(pronta())["resumo"]
    assert r["comMaterialProprio"] == [2088, 2089, 2090, 2091, 2095]
    assert r["comMaterialSoDeFamiliar"] == [2085]
    assert r["soPessoal"] == [2084, 2086, 2087, 2092, 2093, 2094, 2096, 2097, 2098]
    assert r["comContrario"] == [2093, 2094]
    assert r["documentoMaisAntigo"] == 2085 and r["semInicioMaterial"] is False


def test_declaracao_escrita_conta_como_prova_pessoal():
    t = linha_do_tempo(pronta())
    ano = next(a for a in t["anos"] if a["ano"] == 2084)
    assert "F3004" in ano["pessoal"] and ano["situacao"] == "so_pessoal"


def test_sem_prova_material_o_calculo_aponta_e_nao_decide():
    def mudar(d):
        for f in d["fontes"]:
            if f.get("especie") == "material" and not f.get("contrario"):
                f["especie"] = "pessoal"

    t = linha_do_tempo(pronta(mudar))
    assert t["resumo"]["semInicioMaterial"] is True
    assert any("ausência de início de prova material" in p for p in t["aPerguntar"])


def test_os_pontos_vao_ao_magistrado_como_pergunta():
    perguntas = linha_do_tempo(pronta())["aPerguntar"]
    assert any("antes do documento mais antigo" in p for p in perguntas)
    assert any("Honório Fictício" in p for p in perguntas)
    assert any("Vínculo urbano" in p for p in perguntas)
    d = next(x for x in calcular(pronta())["desfechos"] if x["id"] == "procedencia")
    assert d["aValorar"] == ["renda-urbana"]


def test_fonte_sem_especie_ou_titular_vira_aviso():
    def mudar(d):
        d["fontes"][0].pop("especie")
        d["fontes"][1].pop("emNomeDe")

    avisos = linha_do_tempo(pronta(mudar))["avisos"]
    assert any("não tem `especie`" in a for a in avisos) and any("sem `emNomeDe`" in a for a in avisos)


def test_a_vista_rural_traz_a_linha_do_tempo_sem_script_nem_grau():
    base = pronta()
    pagina = html_do_mapa_rural(base, calcular(base), [])
    assert "Linha do tempo da prova rural, 2084 a 2098" in pagina
    assert "<script" not in pagina and "http" not in pagina and "força" not in pagina
    assert pagina.index("Linha do tempo") < pagina.index("<h2>Desfechos</h2>")
