#!/usr/bin/env python3
"""A vista do mapa de provas: um arquivo HTML só, sem script e sem nada de fora.

Uso:
    python3 vista.py <base.json> <saida.html> [--sem ID ...]

Em cima, o quadro dos desfechos. Depois, o caminho de um desfecho por vez, da esquerda para a direita: fontes,
enunciados, fatos, versões e o desfecho. Por fim, o quadro de versões e o inventário. `--sem` recalcula o quadro
desconsiderando uma fonte, um enunciado, um fato ou um passo, sem alterar a base.
"""

from __future__ import annotations

import html
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import calcular, dados_do_fato, ler  # noqa: E402

ESTADO = {"nao_contestado": "não contestado", "provado": "provado pelo magistrado", "controvertido": "controvertido", "sem_prova": "sem prova"}
LADO = {"acusacao": "acusação", "defesa": "defesa", "autor": "parte autora", "reu": "parte ré"}
FASE = {"inquerito": "investigação", "juizo": "juízo"}
PADRAO = {"indicios": "O que pende para a decisão que pede indícios", "preponderancia": "O que pende na comparação das versões", "alem_da_duvida": "O que pende para condenar"}
COLUNA, LINHA, LETRAS = 244, 50, 34

ESTILO = """
:root{--tinta:#1d1d1f;--t2:#55555a;--t3:#8a8a8f;--linha:#e3e3e8;--alerta:#b3261e}
body{font:14px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",system-ui,sans-serif;margin:20px 24px;color:var(--tinta)}
h1{font-size:17px;font-weight:600;margin:0}
h2{font-size:13px;font-weight:600;margin:28px 0 8px}
h3{font-size:12px;font-weight:600;margin:16px 0 2px}
.nota-do-alto,.se{margin:2px 0 0;color:var(--t2);font-size:12px;max-width:80ch}
.se{color:var(--alerta)}
table{border-collapse:collapse;width:100%;font-size:13px}
th,td{text-align:left;vertical-align:top;padding:6px 14px 6px 0;border-bottom:1px solid var(--linha)}
th{font-weight:400;color:var(--t3);font-size:12px}
td.n{font-variant-numeric:tabular-nums;white-space:nowrap}
td span,li span{color:var(--t2)}
td.falta,td.elo,td.contraria{color:var(--alerta)}
ul{margin:0;padding:0;list-style:none;font-size:13px;max-width:92ch}
li{padding:3px 0}
input[name=d]{position:absolute;opacity:0;pointer-events:none}
.abas{display:flex;flex-wrap:wrap;gap:4px 20px;border-bottom:1px solid var(--linha);font-size:13px}
.abas label{padding:6px 0;color:var(--t2);cursor:pointer;border-bottom:2px solid transparent;margin-bottom:-1px}
.desfecho{display:none}
.rolagem{overflow-x:auto;margin:10px 0 0}
svg{display:block;font-family:inherit}
.coluna{font-size:11px;fill:var(--t3)}
.fio{stroke:var(--linha)}
.liga path{fill:none;stroke:#b9b9c0;stroke-width:1}
.liga.contraria path,.liga.basta path{stroke-dasharray:4 3;stroke:var(--t2)}
.liga.objetado path{stroke-dasharray:1 3}
.liga path.alvo{stroke:transparent;stroke-width:9;stroke-dasharray:none}
.rotulo{font-size:11.5px;fill:var(--tinta);paint-order:stroke;stroke:#fff;stroke-width:3px}
.no .nota{font-size:10.5px;fill:var(--t3);paint-order:stroke;stroke:#fff;stroke-width:3px}
.no rect,.no circle,.no .losango{fill:var(--tinta);stroke:var(--tinta);stroke-width:1.5}
.no.inquerito rect,.no.em-falta .losango,.no.controvertido circle,.no.sem_prova circle{fill:#fff}
.no.sem_prova circle{stroke-dasharray:2 2;stroke:var(--alerta)}
.no.sem_prova .nota,.no.elo .nota{fill:var(--alerta)}
.no .metade{fill:var(--tinta);stroke:none}
.no .anel{fill:none;stroke:var(--alerta);stroke-width:1.5}
.no.enunciado circle{fill:var(--t3);stroke:none}
.no.desfecho-no .rotulo{font-weight:600}
.no.tirado{opacity:.35}.no.tirado .rotulo{text-decoration:line-through}
.legenda{display:flex;flex-wrap:wrap;gap:4px 16px;margin:8px 0 0;font-size:11.5px;color:var(--t2)}
.legenda span{display:inline-flex;align-items:center;gap:6px}
.m{display:inline-block;width:9px;height:9px;border:1.5px solid var(--tinta);border-radius:50%;box-sizing:border-box}
.m.q{border-radius:0}.m.cheio{background:var(--tinta)}.m.meio{background:linear-gradient(90deg,var(--tinta) 50%,#fff 50%)}
.m.vazio{border-style:dashed;border-color:var(--alerta)}.m.anel{border-color:var(--alerta);outline:1.5px solid var(--tinta);outline-offset:-5px}
.t{display:inline-block;width:18px;border-top:1.5px dashed var(--t2)}
details{margin-top:16px;font-size:13px}summary{cursor:pointer;color:var(--t2);font-size:12px}
@media (prefers-reduced-motion:no-preference){.abas label{transition:color .12s}}
"""


def esc(t) -> str:
    return html.escape(str(t), quote=True)


def plural(n: int, um: str, muitos: str) -> str:
    return f"{n} {um if n == 1 else muitos}"


def linhas_do_rotulo(texto: str) -> list[str]:
    """O rótulo em até duas linhas; o texto inteiro fica no detalhe do nó."""
    linhas, atual = [], ""
    for palavra in texto.split():
        if len(atual) + len(palavra) + 1 <= LETRAS or not atual:
            atual = f"{atual} {palavra}".strip()
        elif len(linhas) == 0:
            linhas.append(atual)
            atual = palavra
        else:
            atual = f"{atual} {palavra}"
    linhas.append(atual)
    return [l if len(l) <= LETRAS else f"{l[: LETRAS - 1]}…" for l in linhas[:2]]


def lista(titulo: str, itens: list[str]) -> str:
    return f"<h3>{titulo}</h3><ul>{''.join(f'<li>{i}</li>' for i in itens)}</ul>" if itens else ""


def grau_do_desfecho(d: dict) -> str:
    """O que o desfecho ainda espera do magistrado, quando há ponto controvertido entre os fatos que exige."""
    if any(f in d["exige"] for f in d.get("aValorar", [])):
        return "depende de ponto a valorar"
    return ""


def elos(d: dict) -> list[dict]:
    return [e for e in d["eloFraco"] if e["fato"] not in d.get("aValorar", [])]


def desenho(base: dict, c: dict, d: dict, sem: set[str]) -> str:
    fato = {f["id"]: f for f in base["fatos"]}
    enunciado = {e["id"]: e for e in base["enunciados"]}
    fonte = {f["id"]: f for f in base["fontes"]}
    elemento = {e["id"]: e for e in base["elementos"]}
    do_desfecho = next(x for x in base["desfechos"] if x["id"] == d["id"])
    hipoteses = [next(x for x in base["hipoteses"] if x["id"] == h) for h in do_desfecho["exige"] + do_desfecho.get("bastaFaltar", [])]
    no_caminho = set(d["caminho"])
    passos = [p for p in base["passos"] if p["conclui"] in no_caminho]

    camada: dict[str, int] = {}

    def medir(f: str, subindo: frozenset) -> int:
        if f in camada:
            return camada[f]
        if f in subindo:
            return 0
        premissas = [x for p in passos if p["conclui"] == f for x in p["de"] if x in no_caminho]
        camada[f] = 1 + max([0] + [medir(x, subindo | {f}) for x in premissas])
        return camada[f]

    for f in d["caminho"]:
        medir(f, frozenset())
    camadas = max([1] + list(camada.values()))

    colunas: list[list[str]] = [[] for _ in range(camadas + 4)]
    visto: set[str] = set()

    def por(coluna: int, id_: str) -> None:
        if id_ not in visto:
            visto.add(id_)
            colunas[coluna].append(id_)

    def visitar(f: str) -> None:
        if f in visto:
            return
        por(1 + camada[f], f)
        for p in passos:
            if p["conclui"] != f:
                continue
            for premissa in p["de"]:
                if premissa in no_caminho:
                    visitar(premissa)
                elif premissa in enunciado:
                    por(1, premissa)
                    por(0, enunciado[premissa]["fonte"])

    por(camadas + 3, d["id"])
    for h in hipoteses:
        por(camadas + 2, h["id"])
        for f in h["exige"]:
            visitar(f)

    nos: dict[str, dict] = {}
    for coluna, ids in enumerate(colunas):
        for linha, id_ in enumerate(ids):
            tirado = " tirado" if id_ in sem else ""
            if coluna == 0:
                f = fonte[id_]
                criminal = base["area"] == "criminal"
                nota = " · ".join(x for x in (f"Num. {f['documento']}", FASE[f["fase"]] if criminal else "", f.get("ressalva"), "" if f["repetivel"] or not criminal else "não repetível") if x)
                no = {"marca": "fonte", "classe": f"fonte {f['fase'] if criminal else 'juizo'}{tirado}", "rotulo": f["descricao"], "nota": nota, "detalhe": f"{f['descricao']} ({nota})" + (f"\nVínculo registrado nos autos: {f['vinculo']}" if f.get("vinculo") else "")}
            elif coluna == 1:
                e = enunciado[id_]
                fora = tirado or (" tirado" if e["fonte"] in sem else "")
                no = {"marca": "enunciado", "classe": f"enunciado{fora}", "rotulo": e["diz"], "nota": f"p. {e['pagina']}{' · confissão' if e.get('confissao') else ''}", "detalhe": f"{e['diz']}\nTrecho (p. {e['pagina']}): “{e['trecho']}”"}
            elif coluna <= camadas + 1:
                s = c["fatos"][id_]
                elo = any(e["fato"] == id_ for e in d["eloFraco"])
                cinzento = id_ in d.get("aValorar", [])
                elo = elo and not cinzento
                nota = "não provado · valorado pelo magistrado" if s.get("valoradoPeloMagistrado") == "nao_provado" else "provado · valorado pelo magistrado" if s.get("valoradoPeloMagistrado") else "sem prova" if s["estado"] == "sem_prova" else "controvertido · a valorar pelo magistrado" if cinzento else f"{ESTADO[s['estado']]}{' · elo fraco' if elo else ''}"
                notas = f"\n{dados_do_fato(s, base['area'] == 'criminal')}."
                no = {"marca": "fato", "classe": f"fato {s['estado']}{' elo' if elo else ''}{tirado}", "rotulo": fato[id_]["texto"], "nota": nota, "detalhe": f"{fato[id_]['texto']}\n{'; '.join(s['motivos'])}.{notas}"}
            elif coluna == camadas + 2:
                h = next(x for x in hipoteses if x["id"] == id_)
                s = c["hipoteses"][id_]
                basta = id_ not in do_desfecho["exige"]
                falta = f"Falta: {'; '.join(fato[f]['texto'] for f in s['falta'])}" if s["falta"] else "Todos os fatos que exige têm prova."
                grau = "depende de ponto a valorar" if any(f in d.get("aValorar", []) for f in h["exige"]) else "com prova" if s["sustentada"] else "falta prova"
                no = {"marca": "hipotese", "classe": f"hipotese {'sustentada' if s['sustentada'] else 'em-falta'}", "rotulo": elemento[h["elemento"]]["nome"], "nota": f"{LADO[h['lado']]} · {grau}{' · basta faltar' if basta else ''}", "detalhe": f"{h['texto']}\nVersão da {LADO[h['lado']]}. {falta}"}
            else:
                no = {"marca": "desfecho", "classe": "desfecho-no", "rotulo": d["nome"], "nota": grau_do_desfecho(d), "detalhe": d["nome"]}
            nos[id_] = {**no, "x": coluna * COLUNA + 10, "y": 46 + linha * LINHA}

    arestas = []
    for p in passos:
        if p["conclui"] not in nos:
            continue
        for premissa in p["de"]:
            if premissa in nos:
                detalhe = f"{'Contra o fato. ' if p['sentido'] == 'contraria' else ''}Regra de experiência: {p['regra']}" + (f"\nObjeção da leitura cética: {p['objecao']}" if p.get("objecao") else "")
                arestas.append((premissa, p["conclui"], f"{p['sentido']}{' objetado' if p.get('objecao') else ''}", detalhe))
        for excecao in p.get("excecoes", []):
            if excecao in nos:
                arestas.append((excecao, p["conclui"], "contraria", f"Exceção ao passo. Regra de experiência atacada: {p['regra']}"))
    for id_, no in nos.items():
        if no["marca"] == "enunciado":
            arestas.append((enunciado[id_]["fonte"], id_, "apoia", "A fonte diz"))
    for h in hipoteses:
        for f in h["exige"]:
            if f in nos:
                arestas.append((f, h["id"], "apoia", "A versão exige este fato"))
        exigida = h["id"] in do_desfecho["exige"]
        arestas.append((h["id"], d["id"], "apoia" if exigida else "basta", "O desfecho exige esta versão" if exigida else "Basta faltar prova desta versão"))

    def marcador(no: dict) -> str:
        x, y = no["x"], no["y"]
        if no["marca"] == "fonte":
            return f'<rect x="{x - 4.5}" y="{y - 4.5}" width="9" height="9"/>'
        if no["marca"] == "enunciado":
            return f'<circle cx="{x}" cy="{y}" r="3"/>'
        if no["marca"] in ("hipotese", "desfecho"):
            return f'<path class="losango" d="M{x} {y - 6}L{x + 6} {y}L{x} {y + 6}L{x - 6} {y}Z"/>'
        meio = f'<path class="metade" d="M{x} {y - 5.5}A5.5 5.5 0 0 0 {x} {y + 5.5}Z"/>' if "controvertido" in no["classe"] else ""
        anel = f'<circle class="anel" cx="{x}" cy="{y}" r="9.5"/>' if " elo" in no["classe"] else ""
        return f'{anel}<circle cx="{x}" cy="{y}" r="5.5"/>{meio}'

    largura = (camadas + 4) * COLUNA
    altura = 46 + max(len(x) for x in colunas) * LINHA
    titulos = ["Fontes", "O que dizem", "Fatos"] + [""] * (camadas - 1) + ["Versões", "Desfecho"]
    cabecalho = "".join(f'<text class="coluna" x="{n * COLUNA + 4}" y="14">{t}</text>' for n, t in enumerate(titulos) if t)
    ligas = ""
    for de, para, classe, detalhe in arestas:
        a, b = nos[de], nos[para]
        sai = a["x"] + COLUNA - 30 if b["x"] > a["x"] else a["x"]  # a linha sai depois do rótulo, sem riscá-lo
        meio = (sai + b["x"]) / 2
        caminho = f"M{sai} {a['y']}C{meio} {a['y']} {meio} {b['y']} {b['x'] - 9} {b['y']}"
        ligas += f'<g class="liga {classe}"><path d="{caminho}"/><path class="alvo" d="{caminho}"><title>{esc(detalhe)}</title></path></g>'
    pontos = ""
    for no in nos.values():
        l = linhas_do_rotulo(no["rotulo"])
        x, y = no["x"] + 14, no["y"]
        segunda = f'<tspan x="{x}" dy="13">{esc(l[1])}</tspan>' if len(l) > 1 else ""
        pontos += (
            f'<g class="no {no["classe"]}"><title>{esc(no["detalhe"])}</title>{marcador(no)}'
            f'<text class="rotulo" x="{x}" y="{y - 4 if len(l) > 1 else y + 4}">{esc(l[0])}{segunda}</text>'
            f'<text class="nota" x="{x}" y="{y + (23 if len(l) > 1 else 18)}">{esc(no["nota"])}</text></g>'
        )
    descricao = f"Caminho da prova até o desfecho {d['nome']}"
    return f'<div class="rolagem"><svg role="img" aria-label="{esc(descricao)}" viewBox="0 0 {largura} {altura}" width="{largura}" height="{altura}">{cabecalho}<line class="fio" x1="0" y1="22" x2="{largura}" y2="22"/>{ligas}{pontos}</svg></div>'


def painel(base: dict, c: dict, d: dict, sem: set[str]) -> str:
    fato = {f["id"]: f["texto"] for f in base["fatos"]}
    hipotese = {h["id"]: h for h in base["hipoteses"]}
    do_desfecho = next(x for x in base["desfechos"] if x["id"] == d["id"])
    no_caminho = set(d["caminho"])
    passos = [p for p in base["passos"] if p["conclui"] in no_caminho]
    usados = {x for p in passos for x in p["de"]}
    diz = {e["id"]: e["diz"] for e in base["enunciados"]}

    def f(id_: str) -> str:
        return esc(fato[id_].rstrip("."))

    def notas(id_: str) -> str:
        return dados_do_fato(c["fatos"][id_], base["area"] == "criminal") + "."

    alternativas = [hipotese[h] for h in dict.fromkeys(a for h in do_desfecho["exige"] for a in c["hipoteses"][h]["alternativas"])]
    passos_html = "".join(
        f"<li>{'Contra: ' if p['sentido'] == 'contraria' else ''}{f(p['conclui'])} <span>De: {' + '.join(esc(fato.get(x) or diz.get(x, x)) for x in p['de'])}. Regra de experiência: {esc(p['regra'])}"
        + (f" Objeção da leitura cética: {esc(p['objecao'])}" if p.get("objecao") else "")
        + (f" Exceção: {'; '.join(f(x) for x in p['excecoes'])}." if p.get("excecoes") else "")
        + "</span></li>"
        for p in passos
    )
    return (
        f'<section class="desfecho">{desenho(base, c, d, sem)}'
        '<p class="legenda"><span><i class="m cheio"></i>não contestado</span><span><i class="m meio"></i>controvertido</span><span><i class="m vazio"></i>sem prova</span><span><i class="m anel"></i>elo fraco</span>'
        + ('<span><i class="m q cheio"></i>prova em juízo</span><span><i class="m q"></i>investigação</span>' if base["area"] == "criminal" else '<span><i class="m q cheio"></i>fonte</span>') + '<span><i class="t"></i>contra o fato</span></p>'
        + lista("Basta faltar prova de", [f"{esc(hipotese[b['hipotese']]['texto'])} <span>Hoje: {'com prova' if b['sustentada'] else 'sem prova'}.</span>" for b in d["basta"]])
        + lista(PADRAO[d["padrao"]] if "padrao" in d else "", [esc(p) for p in d.get("pendencias", [])])
        + lista("A valorar pelo magistrado", [f"{f(x)} <span>{esc('; '.join(c['fatos'][x]['motivos']))}. {notas(x)}</span>" for x in d.get("aValorar", [])])
        + lista("Elo fraco", [f"{f(e['fato'])} <span>{esc('; '.join(e['motivos']))}. {notas(e['fato'])}</span>" for e in elos(d)])
        + lista("Depende de uma origem só", [f"{esc(u['nome'])} <span>Sem ela, fica sem prova: {'; '.join(f(x) for x in u['derruba'])}.</span>" for u in d["fontesUnicas"]])
        + lista("Avisos legais", [f"{esc(t['texto'])} ({esc(t['dispositivo'])}). <span>{f(t['fato'])}</span>" for t in d["avisos"]])
        + lista("Versão concorrente com prova", [f"{esc(h['texto'])} <span>Versão da {LADO[h['lado']]}.</span>" for h in alternativas])
        + lista("Contradições pendentes", [esc(x["sobre"]) for x in base["contradicoes"] if not x.get("resolvida") and any(e in usados for e in x["entre"])])
        + f"<details><summary>Passos de inferência ({len(passos)})</summary><ul>{passos_html}</ul></details></section>"
    )


def quadro_de_versoes(base: dict, c: dict) -> str:
    hipotese = {h["id"]: h for h in base["hipoteses"]}
    saida = ""
    for q in c["versoes"]:
        cabecalho = "".join(f"<th>{esc(hipotese[h]['texto'])}<br>{LADO[hipotese[h]['lado']]}</th>" for h in q["versoes"])
        corpo = "".join(
            f"<tr><td>{esc(o['nome'])}</td>" + "".join(f'<td class="{"contraria" if "contraria" in o["celulas"].get(h, "") else ""}">{o["celulas"].get(h, "").replace("contraria", "contra") or "<span>não toca</span>"}</td>' for h in q["versoes"]) + "</tr>"
            for o in q["origens"]
        )
        saida += f"<h3>{esc(q['nome'])}</h3><table><thead><tr><th>Origem da prova</th>{cabecalho}</tr></thead><tbody>{corpo}</tbody></table>"
    return f"<h2>Versões em confronto</h2>{saida}" if saida else ""


def html_do_mapa(base: dict, c: dict, avisos: list[str], sem=()) -> str:
    sem = set(sem)
    fato = {f["id"]: f["texto"] for f in base["fatos"]}

    def nomes(ids: list[str]) -> str:
        return "<br>".join(esc(fato[f]) for f in ids)

    def doc(estado: str) -> list[dict]:
        return [d for d in base["documentos"] if d["estado"] == estado]

    descartados = sum(d.get("descartados", 0) for d in base["documentos"])
    inventario = " · ".join(
        [plural(len(base["documentos"]), "documento", "documentos"), f"{len(doc('lido'))} com prova extraída", f"{len(doc('sem_conteudo'))} sem conteúdo probatório"]
        + ([f"{len(doc('nao_lido'))} não lidos"] if doc("nao_lido") else [])
        + [plural(len(base["enunciados"]), "enunciado com trecho e página", "enunciados com trecho e página")]
        + ([plural(descartados, "trecho fora por não estar na página citada", "trechos fora por não estarem na página citada")] if descartados else [])
    )
    abas = "".join(
        f"#d{n}:checked~.abas label[for=d{n}]{{color:var(--tinta);border-bottom-color:var(--tinta)}}#d{n}:checked~.paineis>section:nth-child({n + 1}){{display:block}}#d{n}:focus-visible~.abas label[for=d{n}]{{outline:2px solid #2f5bff;outline-offset:2px}}"
        for n in range(len(c["desfechos"]))
    )
    quadro = ""
    for d in c["desfechos"]:
        regras = list(dict.fromkeys(t["dispositivo"] for t in d["travas"] + d["avisos"]))
        controv = f"<br><span>{plural(len(d['controvertidos']), 'controvertido', 'controvertidos')}, a valorar</span>" if d["controvertidos"] else ""
        tem = f"{len(d['tem'])} de {len(d['exige'])} fatos{controv}" if d["exige"] else f"<span>basta faltar prova de {plural(len(d['basta']), 'versão', 'versões')}</span>"
        forca = f"<br><span>{grau_do_desfecho(d)}</span>" if grau_do_desfecho(d) else ""
        quadro += f"<tr><td>{esc(d['nome'])}{forca}</td><td class=\"n\">{tem}</td><td class=\"falta\">{nomes(d['falta']) or '<span>nada</span>'}</td><td class=\"elo\">{nomes([e['fato'] for e in elos(d)]) or '<span>nenhum</span>'}</td><td>{'<br>'.join(esc(r) for r in regras) or '<span>nenhuma</span>'}</td></tr>"
    para_o_juiz = [a for a in avisos if a.startswith(("possível mesma pessoa", "documento"))]
    return (
        f'<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Mapa de provas</title><style>{ESTILO}{abas}</style><main>'
        f'<h1>Mapa de provas</h1><p class="nota-do-alto">Processo {esc(base["processo"])} · {inventario}{"" if base.get("leituraCetica") else " · sem a leitura cética"}</p>'
        + (f'<p class="se">E se: cálculo feito sem {esc(", ".join(sorted(sem)))}. A base não mudou.</p>' if sem else "")
        + lista("Antes de ler", [esc(a) for a in para_o_juiz])
        + f"<h2>Desfechos</h2><table><thead><tr><th>Desfecho</th><th>Tem</th><th>Falta</th><th>Elo fraco</th><th>Regras legais</th></tr></thead><tbody>{quadro}</tbody></table>"
        + "<h2>Caminho de cada desfecho</h2>"
        + "".join(f'<input type="radio" name="d" id="d{n}"{"" if n else " checked"}>' for n in range(len(c["desfechos"])))
        + f'<nav class="abas">{"".join(f"""<label for="d{n}">{esc(d["nome"])}</label>""" for n, d in enumerate(c["desfechos"]))}</nav>'
        + f'<div class="paineis">{"".join(painel(base, c, d, sem) for d in c["desfechos"])}</div>'
        + quadro_de_versoes(base, c)
        + f"<details><summary>Inventário dos autos ({len(base['documentos'])})</summary><ul>"
        + "".join(
            f"<li>Num. {esc(d['id'])} <span>"
            + (plural(sum(1 for f in base["fontes"] if f["documento"] == d["id"]), "fonte", "fontes") if d["estado"] == "lido" else f"{'não lido' if d['estado'] == 'nao_lido' else 'sem conteúdo probatório'}: {esc(d.get('motivo', ''))}")
            + "</span></li>"
            for d in base["documentos"]
        )
        + "</ul></details></main></html>"
    )


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    base, fora, avisos = ler(argv[0])
    sem = argv[argv.index("--sem") + 1 :] if "--sem" in argv else []
    Path(argv[1]).write_text(html_do_mapa(base, calcular(base, sem), avisos, sem), encoding="utf-8")
    for linha in fora:
        print(f"FORA   {linha}")
    print(f"vista gravada em {argv[1]}")
    return 1 if fora else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
