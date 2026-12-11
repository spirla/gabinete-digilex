#!/usr/bin/env python3
"""A linha do tempo da prova rural: em cada ano do período a comprovar, que prova há e de que espécie.

Uso:
    python3 rural.py calcular <base.json>            imprime a linha do tempo em JSON
    python3 rural.py vista <base.json> <saida.html>  a vista do mapa, com a linha do tempo no alto

A base é a de `../../mapa-de-provas/referencias/contrato-da-base.md`, com `rural` no topo e, em cada fonte, `especie`,
`anos`, `emNomeDe` e, se for o caso, `contrario`. O código só cruza anos e espécies. Se o conjunto basta, quem diz é o
magistrado.
"""

from __future__ import annotations

import html
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "mapa-de-provas" / "scripts"))
from base import calcular, ler  # noqa: E402
from vista import html_do_mapa  # noqa: E402

LINHAS = (
    ("material_proprio", "Prova material em nome da parte"),
    ("material_familiar", "Prova material em nome de familiar"),
    ("material_terceiro", "Prova material em nome de terceiro"),
    ("pessoal", "Prova pessoal"),
    ("contrario", "O que contraria"),
)
SITUACAO = {
    "material_proprio": "prova material em nome da parte",
    "material_familiar": "prova material só em nome de familiar",
    "material_terceiro": "prova material só em nome de terceiro",
    "so_pessoal": "só prova pessoal",
    "descoberto": "nenhuma prova",
}


def intervalos(anos: list[int]) -> list[tuple[int, int]]:
    saida: list[tuple[int, int]] = []
    for ano in sorted(anos):
        if saida and ano == saida[-1][1] + 1:
            saida[-1] = (saida[-1][0], ano)
        else:
            saida.append((ano, ano))
    return saida


def por_extenso(anos: list[int]) -> str:
    return ", ".join(str(a) if a == b else f"{a} a {b}" for a, b in intervalos(anos))


def linha_do_tempo(base: dict) -> dict:
    """Ano a ano, as fontes de cada espécie; depois o resumo e os pontos que vão ao magistrado."""
    if "rural" not in base:
        return {"avisos": ["a base não tem `rural` (período a comprovar e segurado): sem ela não há linha do tempo"], "anos": [], "resumo": {}, "aPerguntar": []}
    rural = base["rural"]
    de, ate = rural["periodo"]["de"], rural["periodo"]["ate"]
    nome = {e["id"]: e["nome"] for e in base["entidades"]}
    avisos, classe = [], {}
    for f in base["fontes"]:
        if "anos" not in f:
            if f.get("especie") or f.get("contrario"):
                avisos.append(f"fonte {f['id']} sem `anos`: fica fora da linha do tempo")
            continue
        if f.get("contrario"):
            classe[f["id"]] = "contrario"
        elif f.get("especie") == "pessoal":
            classe[f["id"]] = "pessoal"
        elif f.get("especie") == "material":
            titular = f.get("emNomeDe")
            if not titular:
                avisos.append(f"fonte {f['id']} é prova material sem `emNomeDe`: entra como de terceiro")
            classe[f["id"]] = "material_proprio" if titular == rural["segurado"] else "material_familiar" if titular in rural["grupoFamiliar"] else "material_terceiro"
        else:
            avisos.append(f"fonte {f['id']} tem `anos` e não tem `especie`: classifique como material ou pessoal pelo conteúdo")
    fonte = {f["id"]: f for f in base["fontes"]}
    anos = []
    for ano in range(de, ate + 1):
        linha = {chave: [id_ for id_, c in classe.items() if c == chave and fonte[id_]["anos"]["de"] <= ano <= fonte[id_]["anos"]["ate"]] for chave, _ in LINHAS}
        situacao = next((k for k in ("material_proprio", "material_familiar", "material_terceiro") if linha[k]), "so_pessoal" if linha["pessoal"] else "descoberto")
        anos.append({"ano": ano, **linha, "situacao": situacao})

    def com(situacao: str) -> list[int]:
        return [a["ano"] for a in anos if a["situacao"] == situacao]

    materiais = [id_ for id_, c in classe.items() if c in ("material_proprio", "material_familiar")]
    no_periodo = [id_ for id_ in materiais if fonte[id_]["anos"]["ate"] >= de and fonte[id_]["anos"]["de"] <= ate]
    mais_antigo = min((fonte[id_]["anos"]["de"] for id_ in no_periodo), default=None)
    resumo = {
        "periodo": {"de": de, "ate": ate},
        "comMaterialProprio": com("material_proprio"),
        "comMaterialSoDeFamiliar": com("material_familiar"),
        "comMaterialSoDeTerceiro": com("material_terceiro"),
        "soPessoal": com("so_pessoal"),
        "descobertos": com("descoberto"),
        "comContrario": [a["ano"] for a in anos if a["contrario"]],
        "documentoMaisAntigo": mais_antigo,
        "semInicioMaterial": not no_periodo,
    }
    perguntar = []
    if resumo["semInicioMaterial"]:
        perguntar.append("Nenhuma fonte classificada como prova material, em nome da parte ou de familiar, alcança o período. É a situação que o modelo do magistrado trata como ausência de início de prova material.")
    antes = [a for a in resumo["soPessoal"] if mais_antigo is not None and a < mais_antigo]
    depois = [a for a in resumo["soPessoal"] if a not in antes]
    if antes:
        perguntar.append(f"Em {por_extenso(antes)}, antes do documento mais antigo ({mais_antigo}), há só prova pessoal. A prova pessoal sustenta esse período?")
    if depois:
        perguntar.append(f"Em {por_extenso(depois)}, entre documentos ou depois deles, há só prova pessoal. Os relatos demonstram a continuidade do trabalho nesses anos?")
    for id_ in (i for i, c in classe.items() if c == "material_familiar"):
        f = fonte[id_]
        perguntar.append(f"{f['descricao']} está em nome de {nome.get(f.get('emNomeDe'), 'familiar')}. Está demonstrada a participação da parte no trabalho rural daquele núcleo em {por_extenso(list(range(max(de, f['anos']['de']), min(ate, f['anos']['ate']) + 1))) or 'período fora do que se quer comprovar'}?")
    for id_ in (i for i, c in classe.items() if c == "contrario"):
        f = fonte[id_]
        perguntar.append(f"{f['contrario']} ({f['descricao']}, {por_extenso(list(range(f['anos']['de'], f['anos']['ate'] + 1)))}). Que efeito tem sobre a condição de segurado especial da parte nesse intervalo?")
    if resumo["descobertos"]:
        perguntar.append(f"Em {por_extenso(resumo['descobertos'])} não há prova de nenhuma espécie.")
    return {"avisos": avisos, "anos": anos, "resumo": resumo, "aPerguntar": perguntar}


ESTILO = """
.tempo{border-collapse:collapse;width:auto;font-size:12px;margin-top:6px}
.tempo th,.tempo td{border-bottom:1px solid var(--linha);padding:5px 6px;text-align:center}
.tempo th:first-child,.tempo td:first-child{text-align:left;padding-right:16px;white-space:nowrap}
.tempo thead th{font-variant-numeric:tabular-nums}
.q{display:inline-block;width:11px;height:11px;border:1.5px solid var(--tinta);box-sizing:border-box}
.q.cheio{background:var(--tinta)}
.q.contra{border-color:var(--alerta);background:var(--alerta)}
.q.pessoal{border-radius:50%}
.tempo tr.situacao td{color:var(--t2);font-size:11px;border-bottom:0}
"""


def html_da_linha(base: dict, t: dict) -> str:
    if not t["anos"]:
        return ""
    fonte = {f["id"]: f for f in base["fontes"]}

    def celula(chave: str, ids: list[str]) -> str:
        if not ids:
            return "<td></td>"
        marca = "q contra" if chave == "contrario" else "q pessoal" if chave == "pessoal" else "q cheio" if chave == "material_proprio" else "q"
        titulo = html.escape("; ".join(f"{fonte[i]['descricao']} (Num. {fonte[i]['documento']})" for i in ids), quote=True)
        return f'<td><i class="{marca}" title="{titulo}"></i></td>'

    cabecalho = "".join(f"<th>{a['ano']}</th>" for a in t["anos"])
    corpo = "".join(f"<tr><td>{rotulo}</td>{''.join(celula(chave, a[chave]) for a in t['anos'])}</tr>" for chave, rotulo in LINHAS if any(a[chave] for a in t["anos"]))
    r = t["resumo"]
    partes = [(r["comMaterialProprio"], "com prova material em nome da parte"), (r["comMaterialSoDeFamiliar"], "com prova material só de familiar"), (r["comMaterialSoDeTerceiro"], "com prova material só de terceiro"), (r["soPessoal"], "só com prova pessoal"), (r["descobertos"], "sem prova"), (r["comContrario"], "com prova que contraria")]
    resumo = " · ".join(f"{por_extenso(anos)}: {texto}" for anos, texto in partes if anos)
    perguntas = "".join(f"<li>{html.escape(p)}</li>" for p in t["aPerguntar"])
    return (
        f'<h2>Linha do tempo da prova rural, {r["periodo"]["de"]} a {r["periodo"]["ate"]}</h2>'
        f'<p class="nota-do-alto">{html.escape(resumo)}</p>'
        f'<div class="rolagem"><table class="tempo"><thead><tr><th></th>{cabecalho}</tr></thead><tbody>{corpo}</tbody></table></div>'
        '<p class="legenda"><span><i class="q cheio"></i>material, da parte</span><span><i class="q"></i>material, de familiar ou terceiro</span><span><i class="q pessoal"></i>pessoal</span><span><i class="q contra"></i>contraria</span></p>'
        + (f"<h3>A valorar pelo magistrado</h3><ul>{perguntas}</ul>" if perguntas else "")
    )


def html_do_mapa_rural(base: dict, calculo: dict, avisos: list[str]) -> str:
    pagina = html_do_mapa(base, calculo, avisos)
    linha = html_da_linha(base, linha_do_tempo(base))
    return pagina.replace("</style>", ESTILO + "</style>", 1).replace("<h2>Desfechos</h2>", linha + "<h2>Desfechos</h2>", 1)


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[0] not in ("calcular", "vista") or (argv[0] == "vista" and len(argv) < 3):
        print(__doc__)
        return 2
    base, fora, avisos = ler(argv[1])
    for linha in fora:
        print(f"FORA   {linha}", file=sys.stderr)
    if argv[0] == "calcular":
        print(json.dumps(linha_do_tempo(base), ensure_ascii=False, indent=2))
    else:
        Path(argv[2]).write_text(html_do_mapa_rural(base, calcular(base), avisos), encoding="utf-8")
        print(f"vista gravada em {argv[2]}")
    return 1 if fora else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
