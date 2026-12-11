#!/usr/bin/env python3
"""A base de prova de um processo: o contrato, a validação e os cálculos.

Os nomes de campo e as regras de cálculo são os da base do Digilex (`src/provas/contrato.ts`, `sustento.ts`,
`calculo.ts` e `travas.ts`); os dois lados leem o mesmo JSON. O cálculo daqui não dá grau: devolve o estado do fato e os
dados objetivos dele. O contrato está em `../referencias/contrato-da-base.md`, a leitura do cálculo em
`../referencias/estado-e-dados.md` e as travas em `../../mapa-de-provas-criminal/referencias/travas-penais.md`.

Uso:
    python3 base.py validar <base.json>            lista o que ficou fora e os avisos; sai com 1 se algo ficou fora
    python3 base.py calcular <base.json> [--sem ID ...]   imprime o cálculo em JSON; --sem é o "e se"
"""

from __future__ import annotations

import json
import re
import sys
import unicodedata
from pathlib import Path

VERSAO_DA_BASE = 1
NATUREZAS = ("depoimento", "vitima", "interrogatorio", "colaboracao", "reconhecimento", "pericia", "documento", "interceptacao", "apreensao", "outro")
TIPOS_DE_ENTIDADE = ("pessoa", "telefone", "conta", "cpf", "cnpj", "aparelho", "endereco", "data", "outro")
TIPOS_DE_ELEMENTO = ("materialidade", "autoria", "dolo", "qualificadora", "constitutivo", "impeditivo", "modificativo", "extintivo", "outro")
LADOS = ("acusacao", "defesa", "autor", "reu")
PADROES = ("indicios", "preponderancia", "alem_da_duvida")
ESPECIES = ("material", "pessoal")

REGRAS = {
    "cpp155": ("art. 155 do CPP", "Sem os elementos colhidos só na investigação, o fato fica sem prova"),
    "cpp197": ("art. 197 do CPP", "Sem a confissão, o fato fica sem prova: não há outra prova com que confrontá-la"),
    "cpp158": ("art. 158 do CPP", "Materialidade de infração que deixa vestígios apoiada só na confissão, que não supre o exame de corpo de delito"),
    "lei12850": ("art. 4º, § 16, da Lei 12.850/2013", "Sem as declarações de colaborador, o fato fica sem prova"),
    "cpp226": ("art. 226 do CPP", "O fato depende de reconhecimento de pessoa feito sem a forma da lei"),
}
TRAVAS = ("cpp155", "cpp197", "cpp158", "lei12850")


def _texto(v) -> bool:
    return isinstance(v, str) and bool(v.strip())


def _lista(v) -> list:
    return v if isinstance(v, list) else []


def _textos(v) -> list[str]:
    return [x for x in _lista(v) if _texto(x)]


def _numero(v) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def sem_acento(t: str) -> str:
    """Caixa baixa, sem acento, com um espaço só: a tolerância da conferência de trecho e de nome."""
    plano = "".join(c for c in unicodedata.normalize("NFD", t) if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", plano.lower()).strip()


# ---------------------------------------------------------------- validação


def validar(dado) -> tuple[dict, list[str], list[str]]:
    """A base válida que há em `dado`, o que ficou de fora e os avisos.

    Nada entra pela metade: o item sem campo obrigatório ou que aponta para o que não existe sai, e o que dependia
    dele sai junto. Aviso não tira nada da base: aponta o que o magistrado precisa saber ao ler o resultado.
    """
    d = dado if isinstance(dado, dict) else {}
    fora: list[str] = []
    ids: set[str] = set()

    def entrar(camada: str, itens, montar) -> list[dict]:
        prontos = []
        for i in _lista(itens):
            i = i if isinstance(i, dict) else {}
            if not _texto(i.get("id")):
                fora.append(f"{camada} sem id")
                continue
            if i["id"] in ids:
                fora.append(f"{camada} {i['id']}: id repetido")
                continue
            pronto = montar(i)
            if isinstance(pronto, str):
                fora.append(f"{camada} {i['id']}: {pronto}")
                continue
            ids.add(pronto["id"])
            prontos.append(pronto)
        return prontos

    documentos = []
    for i in _lista(d.get("documentos")):
        i = i if isinstance(i, dict) else {}
        if not _texto(i.get("id")) or not _texto(i.get("hash")) or i.get("estado") not in ("lido", "sem_conteudo", "nao_lido"):
            fora.append(f"documento {i.get('id', '?')}: sem id, hash ou estado")
            continue
        doc = {"id": i["id"], "arquivo": i["arquivo"] if _texto(i.get("arquivo")) else "", "hash": i["hash"], "paginas": int(_numero(i.get("paginas"))), "estado": i["estado"]}
        if _texto(i.get("motivo")):
            doc["motivo"] = i["motivo"]
        if _numero(i.get("descartados")) > 0:
            doc["descartados"] = int(_numero(i["descartados"]))
        alegacoes = [{"lado": a["lado"], "texto": a["texto"]} for a in _lista(i.get("alegacoes")) if isinstance(a, dict) and a.get("lado") in LADOS and _texto(a.get("texto"))]
        if alegacoes:
            doc["alegacoes"] = alegacoes
        documentos.append(doc)
    do_documento = {x["id"] for x in documentos}

    def entidade(i):
        if i.get("tipo") not in TIPOS_DE_ENTIDADE or not _texto(i.get("nome")):
            return "sem tipo ou nome"
        e = {"id": i["id"], "tipo": i["tipo"], "nome": i["nome"], "grafias": _textos(i.get("grafias"))}
        if _texto(i.get("papel")):
            e["papel"] = i["papel"]
        return e

    entidades = entrar("entidade", d.get("entidades"), entidade)
    da_entidade = {x["id"] for x in entidades}

    def fonte(i):
        if not _texto(i.get("documento")) or i["documento"] not in do_documento:
            return "documento que não está no inventário"
        if i.get("natureza") not in NATUREZAS or i.get("fase") not in ("inquerito", "juizo") or not _texto(i.get("descricao")) or not isinstance(i.get("repetivel"), bool):
            return "sem descrição, natureza, fase ou repetível"
        f = {"id": i["id"], "documento": i["documento"], "descricao": i["descricao"], "natureza": i["natureza"], "fase": i["fase"], "repetivel": i["repetivel"]}
        if i.get("ressalva") in ("cautelar", "antecipada"):
            f["ressalva"] = i["ressalva"]
        for campo in ("declarante", "ouviuDe"):
            if _texto(i.get(campo)) and i[campo] in da_entidade:
                f[campo] = i[campo]
        if _textos(i.get("derivaDe")):
            f["derivaDe"] = _textos(i["derivaDe"])
        if isinstance(i.get("forma226"), bool):
            f["forma226"] = i["forma226"]
        if _texto(i.get("vinculo")):
            f["vinculo"] = i["vinculo"]
        if i.get("especie") in ESPECIES:
            f["especie"] = i["especie"]
        anos = i.get("anos") if isinstance(i.get("anos"), dict) else {}
        de, ate = int(_numero(anos.get("de"))), int(_numero(anos.get("ate")))
        if de > 0 and ate >= de:
            f["anos"] = {"de": de, "ate": ate}
        if _texto(i.get("emNomeDe")) and i["emNomeDe"] in da_entidade:
            f["emNomeDe"] = i["emNomeDe"]
        if _texto(i.get("contrario")):
            f["contrario"] = i["contrario"]
        return f

    fontes = entrar("fonte", d.get("fontes"), fonte)
    da_fonte = {x["id"] for x in fontes}

    def enunciado(i):
        if not _texto(i.get("fonte")) or i["fonte"] not in da_fonte:
            return "fonte que não existe"
        if not _texto(i.get("trecho")) or not _texto(i.get("diz")) or not _numero(i.get("pagina")) > 0:
            return "sem trecho literal, página ou o que diz"
        e = {"id": i["id"], "fonte": i["fonte"], "pagina": int(_numero(i["pagina"])), "trecho": i["trecho"], "diz": i["diz"], "entidades": [x for x in _textos(i.get("entidades")) if x in da_entidade]}
        if i.get("confissao") is True:
            e["confissao"] = True
        return e

    enunciados = entrar("enunciado", d.get("enunciados"), enunciado)
    do_enunciado = {x["id"] for x in enunciados}

    def fato(i):
        if not _texto(i.get("texto")):
            return "sem texto"
        f = {"id": i["id"], "texto": i["texto"]}
        v = i.get("valoracao")
        if isinstance(v, dict) and v.get("estado") in ("provado", "nao_provado") and _texto(v.get("razao")):
            f["valoracao"] = {"estado": v["estado"], "razao": v["razao"]}
        return f

    fatos = entrar("fato", d.get("fatos"), fato)
    do_fato = {x["id"] for x in fatos}

    def passo(i):
        de = _textos(i.get("de"))
        if not _texto(i.get("conclui")) or i["conclui"] not in do_fato:
            return "conclui fato que não existe"
        if not de or not all(p in do_enunciado or p in do_fato for p in de):
            return "premissa que não é enunciado nem fato da base"
        if i["conclui"] in de:
            return "o fato é premissa de si mesmo"
        if not _texto(i.get("regra")):
            return "sem a regra de experiência"
        p = {"id": i["id"], "conclui": i["conclui"], "de": de, "regra": i["regra"], "sentido": "contraria" if i.get("sentido") == "contraria" else "apoia"}
        if _texto(i.get("objecao")):
            p["objecao"] = i["objecao"]
        excecoes = [x for x in _textos(i.get("excecoes")) if x in do_fato and x != i["conclui"]]
        if excecoes:
            p["excecoes"] = excecoes
        return p

    passos = entrar("passo", d.get("passos"), passo)

    def elemento(i):
        if i.get("tipo") not in TIPOS_DE_ELEMENTO or not _texto(i.get("nome")):
            return "sem nome ou tipo"
        e = {"id": i["id"], "nome": i["nome"], "tipo": i["tipo"]}
        if i.get("vestigios") is True:
            e["vestigios"] = True
        return e

    elementos = entrar("elemento", d.get("elementos"), elemento)
    do_elemento = {x["id"] for x in elementos}

    def hipotese(i):
        exige = _textos(i.get("exige"))
        if i.get("lado") not in LADOS or not _texto(i.get("texto")) or not _texto(i.get("elemento")) or i["elemento"] not in do_elemento:
            return "sem lado, texto ou elemento da base"
        if not exige or not all(f in do_fato for f in exige):
            return "não diz que fatos exige, ou exige fato que não existe"
        h = {"id": i["id"], "lado": i["lado"], "elemento": i["elemento"], "texto": i["texto"], "exige": exige}
        if _texto(i.get("objecao")):
            h["objecao"] = i["objecao"]
        return h

    hipoteses = entrar("hipótese", d.get("hipoteses"), hipotese)
    da_hipotese = {x["id"] for x in hipoteses}

    def desfecho(i):
        exige, basta = _textos(i.get("exige")), _textos(i.get("bastaFaltar"))
        if not _texto(i.get("nome")) or not (exige or basta):
            return "sem nome ou sem hipótese"
        if not all(h in da_hipotese for h in exige + basta):
            return "hipótese que não existe"
        x = {"id": i["id"], "nome": i["nome"], "exige": exige}
        if i.get("condenatorio") is True:
            x["condenatorio"] = True
        if basta:
            x["bastaFaltar"] = basta
        if i.get("padrao") in PADROES:
            x["padrao"] = i["padrao"]
        return x

    desfechos = entrar("desfecho", d.get("desfechos"), desfecho)

    def contradicao(i):
        entre = _textos(i.get("entre"))
        if len(entre) != 2 or entre[0] == entre[1] or not all(e in do_enunciado for e in entre):
            return "não liga dois enunciados da base"
        if not _texto(i.get("sobre")):
            return "não diz sobre o que é"
        c = {"id": i["id"], "entre": entre, "sobre": i["sobre"]}
        if _texto(i.get("resolvida")):
            c["resolvida"] = i["resolvida"]
        return c

    contradicoes = entrar("contradição", d.get("contradicoes"), contradicao)

    base = {
        "versao": VERSAO_DA_BASE,
        "processo": d["processo"] if _texto(d.get("processo")) else "",
        "area": "civel" if d.get("area") == "civel" else "criminal",
        "documentos": documentos, "fontes": fontes, "enunciados": enunciados, "entidades": entidades, "fatos": fatos,
        "passos": passos, "elementos": elementos, "hipoteses": hipoteses, "desfechos": desfechos, "contradicoes": contradicoes,
    }
    if _texto(d.get("montadaSobre")):
        base["montadaSobre"] = d["montadaSobre"]
    if d.get("leituraCetica") is True:
        base["leituraCetica"] = True
    rural = d.get("rural") if isinstance(d.get("rural"), dict) else {}
    periodo = rural.get("periodo") if isinstance(rural.get("periodo"), dict) else {}
    de, ate = int(_numero(periodo.get("de"))), int(_numero(periodo.get("ate")))
    if de > 0 and ate >= de and _texto(rural.get("segurado")) and rural["segurado"] in da_entidade:
        base["rural"] = {"periodo": {"de": de, "ate": ate}, "segurado": rural["segurado"], "grupoFamiliar": [x for x in _textos(rural.get("grupoFamiliar")) if x in da_entidade]}
    return base, fora, avisos(base)


MODAIS = re.compile(r"\b(pode ter|podem ter|poderia|teria|teriam|possivelmente|provavelmente|supostamente|aparentemente)\b", re.I)


def avisos(base: dict) -> list[str]:
    """O que não invalida a base, mas muda a leitura do resultado."""
    a: list[str] = []
    for doc in base["documentos"]:
        if doc["estado"] == "nao_lido":
            a.append(f"documento {doc['id']} não lido: o mapa não cobre os autos inteiros")
        elif doc["estado"] == "sem_conteudo" and "motivo" not in doc:
            a.append(f"documento {doc['id']} sem conteúdo probatório e sem o motivo")
    com_fonte = {e["fonte"] for e in base["enunciados"]}
    for doc in base["documentos"]:
        if doc["estado"] == "lido" and not doc.get("alegacoes") and not any(f["documento"] == doc["id"] and f["id"] in com_fonte for f in base["fontes"]):
            a.append(f"documento {doc['id']} consta como lido e não tem enunciado na base")
    pessoas = [(e, set(sem_acento(e["nome"]).split())) for e in base["entidades"] if e["tipo"] == "pessoa"]
    for n, (e1, t1) in enumerate(pessoas):
        for e2, t2 in pessoas[n + 1 :]:
            menor, maior = sorted((t1, t2), key=len)
            if menor and menor < maior and any(len(t) > 2 for t in menor):
                a.append(f"possível mesma pessoa: {e1['nome']} e {e2['nome']}; se forem a mesma, a corroboração entre elas não conta")
    enunciado = {e["id"] for e in base["enunciados"]}
    for p in base["passos"]:
        if any(x in enunciado for x in p["de"]) and any(x not in enunciado for x in p["de"]):
            a.append(f"passo {p['id']} mistura enunciado e fato nas premissas: separe o fato que o enunciado afirma")
    for f in base["fatos"]:
        if MODAIS.search(f["texto"]):
            a.append(f"fato {f['id']} redigido com modal: o fato se afirma, e a dúvida aparece no estado dele")
    if base["passos"] and not base.get("leituraCetica"):
        a.append("a leitura cética ainda não passou por estas cadeias")
    return a


# ---------------------------------------------------------------- sustento


def origens_da_fonte(base: dict, id_: str) -> list[str]:
    """As fontes originárias: de quem ela ouviu; senão, as origens do que ela só reproduz; senão, quem declara; senão, ela."""
    por_id = {f["id"]: f for f in base["fontes"]}

    def do_documento(doc: str) -> list[str]:
        return [f["id"] for f in base["fontes"] if f["documento"] == doc]

    def subir(atual: str, caminho: frozenset) -> list[str]:
        f = por_id.get(atual)
        if not f:
            return []
        if f.get("ouviuDe"):
            return [f["ouviuDe"]]
        aqui = caminho | {atual}
        pais = [p for d in f.get("derivaDe", []) for p in ([d] if d in por_id else do_documento(d)) if p not in aqui]
        dos_pais = [o for p in pais for o in subir(p, aqui)]
        return dos_pais or [f.get("declarante") or f["id"]]

    return list(dict.fromkeys(subir(id_, frozenset())))


class Indice:
    def __init__(self, base: dict):
        self.base = base
        self.fonte = {f["id"]: f for f in base["fontes"]}
        self.origens = {f["id"]: origens_da_fonte(base, f["id"]) for f in base["fontes"]}
        self.apoios: dict[str, list[dict]] = {}
        self.contras: dict[str, list[dict]] = {}
        for p in base["passos"]:
            (self.apoios if p["sentido"] == "apoia" else self.contras).setdefault(p["conclui"], []).append(p)

    def nome_da_origem(self, origem: str) -> str:
        for e in self.base["entidades"]:
            if e["id"] == origem:
                return e["nome"]
        return self.fonte[origem]["descricao"] if origem in self.fonte else origem


def sustento(i: Indice, nos=(), origens=()) -> dict:
    """O que fica de pé com o corte. Parte do nada e só acrescenta: apoio em círculo não se sustenta sozinho."""
    fora, origens_fora = set(nos), set(origens)

    def fonte_de_pe(id_: str) -> bool:
        return id_ not in fora and not (origens_fora and all(o in origens_fora for o in i.origens[id_]))

    enunciados = {e["id"] for e in i.base["enunciados"] if e["id"] not in fora and fonte_de_pe(e["fonte"])}
    passos: dict[str, int] = {}

    def de_pe(premissa: str) -> bool:
        return premissa in enunciados or premissa in passos

    mudou = True
    while mudou:
        mudou = False
        for p in i.base["passos"]:
            if p["sentido"] != "apoia" or p["id"] in fora or p["conclui"] in fora or not all(de_pe(x) for x in p["de"]):
                continue
            n = 1 + max([0] + [passos.get(x, 0) for x in p["de"]])
            if n < passos.get(p["conclui"], float("inf")):
                passos[p["conclui"]] = n
                mudou = True
    contrariados = {p["conclui"] for p in i.base["passos"] if p["sentido"] == "contraria" and p["id"] not in fora and all(de_pe(x) for x in p["de"])}
    return {"enunciados": enunciados, "fatos": set(passos), "contrariados": contrariados, "passos": passos}


def cortes_legais(base: dict) -> dict[str, list[str]]:
    """O que cada regra tira da base para ver se o fato se sustenta sem aquilo."""
    return {
        "cpp155": [f["id"] for f in base["fontes"] if f["fase"] == "inquerito" and f["repetivel"] and not f.get("ressalva")],
        "cpp197": [e["id"] for e in base["enunciados"] if e.get("confissao")],
        "lei12850": [f["id"] for f in base["fontes"] if f["natureza"] == "colaboracao"],
        "cpp226": [f["id"] for f in base["fontes"] if f["natureza"] == "reconhecimento" and f.get("forma226") is False],
    }


# ---------------------------------------------------------------- cálculo


def calcular(base: dict, derrubados=()) -> dict:
    """O cálculo inteiro. `derrubados`: o "e se" (ids de fonte, enunciado, fato ou passo desconsiderados)."""
    i = Indice(base)
    # A valoração é do magistrado: o fato que ele deu por não provado sai, e o que deu por provado deixa de ser controvertido.
    valorado = {f["id"]: f["valoracao"]["estado"] for f in base["fatos"] if "valoracao" in f}
    tirados = [*derrubados, *(f for f, v in valorado.items() if v == "nao_provado")]
    s = sustento(i, tirados)

    def sem(nos=(), origens=()) -> set[str]:
        return s["fatos"] - sustento(i, [*tirados, *nos], origens)["fatos"]

    origens = list(dict.fromkeys(o for e in base["enunciados"] if e["id"] in s["enunciados"] for o in i.origens[e["fonte"]]))
    sem_a_origem = {o: sem(origens=[o]) for o in origens}
    legais = cortes_legais(base)
    sem_o_corte = {r: sem(nos) for r, nos in legais.items()}
    sem_inquerito = sem_o_corte["cpp155"]
    sem_objetados = sem([p["id"] for p in base["passos"] if p.get("objecao")])
    em_contradicao = [e for c in base["contradicoes"] if not c.get("resolvida") and all(e in s["enunciados"] for e in c["entre"]) for e in c["entre"]]
    abalados = [p["id"] for p in base["passos"] if any(x in s["fatos"] for x in p.get("excecoes", []))]
    diretos = {f for f in s["contrariados"] | sem(em_contradicao) | (sem(abalados) if abalados else set()) if f in s["fatos"] and valorado.get(f) != "provado"}
    controvertidos = sem(diretos) if diretos else diretos

    fonte_do_enunciado = {e["id"]: e["fonte"] for e in base["enunciados"]}

    def lastro_de(fid: str) -> set[str]:
        """Os enunciados de pé de que o fato parte, pelos passos de apoio."""
        achados, visto, fila = set(), {fid}, [fid]
        while fila:
            for p in i.apoios.get(fila.pop(), []):
                for premissa in p["de"]:
                    if premissa in fonte_do_enunciado:
                        if premissa in s["enunciados"]:
                            achados.add(premissa)
                    elif premissa not in visto:
                        visto.add(premissa)
                        fila.append(premissa)
        return achados

    fatos: dict[str, dict] = {}
    for f in base["fatos"]:
        fid = f["id"]
        estado = "sem_prova" if fid not in s["fatos"] else "provado" if valorado.get(fid) == "provado" else "controvertido" if fid in controvertidos else "nao_contestado"
        unicas = [i.nome_da_origem(o) for o in origens if fid in sem_a_origem[o]]
        so_inquerito, passos, objecao = fid in sem_inquerito, s["passos"].get(fid, 0), fid in sem_objetados
        excecao = bool(abalados) and fid in sem(abalados)
        if estado == "sem_prova":
            motivos = ["nenhum caminho de prova de pé"]
        else:
            motivos = [
                f"depende de uma origem só: {' e '.join(unicas)}" if unicas else "apoio de origens independentes",
                "só se sustenta com elemento do inquérito" if so_inquerito else "sustenta-se com prova judicial, cautelar, antecipada ou não repetível",
                f"{passos} {'passo' if passos == 1 else 'passos'} de inferência",
                *(["há contraprova"] if fid in s["contrariados"] else []),
                *(["há exceção provada contra um passo do caminho"] if excecao else []),
                *(["depende de ponto controvertido"] if estado == "controvertido" and fid not in s["contrariados"] and not excecao else []),
                *(["o caminho tem objeção da leitura cética sem resposta"] if objecao else []),
            ]
        lastro = lastro_de(fid) if estado != "sem_prova" else set()
        das_origens = list(dict.fromkeys(i.nome_da_origem(o) for e in sorted(lastro) for o in i.origens[fonte_do_enunciado[e]]))
        fases = sorted({i.fonte[fonte_do_enunciado[e]]["fase"] for e in lastro})
        fatos[fid] = {"estado": estado, "motivos": motivos, "origens": das_origens, "fases": fases, "passos": passos, "soInquerito": so_inquerito, "objecao": objecao}
        if unicas:
            fatos[fid]["fonteUnica"] = " e ".join(unicas)
        if fid in valorado:
            fatos[fid]["valoradoPeloMagistrado"] = valorado[fid]
            fatos[fid]["motivos"] = [f"valorado pelo magistrado como {'provado' if valorado[fid] == 'provado' else 'não provado'}", *([] if valorado[fid] == "nao_provado" else motivos)]

    def sustentada(h: dict) -> bool:
        return all(f in s["fatos"] for f in h["exige"])

    hipoteses: dict[str, dict] = {}
    for h in base["hipoteses"]:
        alternativas = [o["id"] for o in base["hipoteses"] if o["elemento"] == h["elemento"] and o["lado"] != h["lado"] and sustentada(o)]
        hipoteses[h["id"]] = {
            "sustentada": sustentada(h),
            "tem": [f for f in h["exige"] if f in s["fatos"]],
            "falta": [f for f in h["exige"] if f not in s["fatos"]],
            "alternativas": alternativas,
        }

    hipotese = {h["id"]: h for h in base["hipoteses"]}
    elemento = {e["id"]: e for e in base["elementos"]}
    texto_do_fato = {f["id"]: f["texto"] for f in base["fatos"]}
    ordem = {f["id"]: n for n, f in enumerate(base["fatos"])}
    sem_o_fato: dict[str, set[str]] = {}

    def cai_sem_o_fato(f: str) -> set[str]:
        if f not in sem_o_fato:
            sem_o_fato[f] = sem([f])
        return sem_o_fato[f]

    desfechos = []
    for d in base["desfechos"]:
        exigidas = [hipotese[h] for h in d["exige"]]
        exige = list(dict.fromkeys(f for h in exigidas for f in h["exige"]))
        tem = [f for f in exige if f in s["fatos"]]
        caminho = list(dict.fromkeys(exige + [f for h in d.get("bastaFaltar", []) for f in hipotese[h]["exige"]]))
        for f in caminho:
            for p in i.apoios.get(f, []) + i.contras.get(f, []):
                for premissa in p["de"]:
                    if premissa in ordem and premissa not in caminho:
                        caminho.append(premissa)
        caminho.sort(key=lambda f: (f not in exige, exige.index(f) if f in exige else ordem[f]))
        necessarios = [f for f in caminho if (f in s["fatos"] and any(t in cai_sem_o_fato(f) for t in tem)) or (f in exige and f not in s["fatos"])]

        def por_que_e_elo(f: str) -> list[str]:
            c = fatos[f]
            return [
                *(["sem prova"] if c["estado"] == "sem_prova" else []),
                *(["controvertido"] if c["estado"] == "controvertido" else []),
                *([f"depende de uma origem só: {c['fonteUnica']}"] if "fonteUnica" in c else []),
                *(["só se sustenta com elemento da investigação"] if c["soInquerito"] else []),
            ]

        criminal = base["area"] == "criminal"

        def marcas(regras, fatos_marcados=tem, exigidas=exigidas) -> list[dict]:
            saida = []
            for f in fatos_marcados:
                for r in regras:
                    if r == "cpp158":
                        da_materialidade = any(f in h["exige"] and elemento[h["elemento"]]["tipo"] == "materialidade" and elemento[h["elemento"]].get("vestigios") for h in exigidas)
                        marca = f in sem_o_corte["cpp197"] and da_materialidade
                    else:
                        marca = f in sem_o_corte[r]
                    if marca:
                        saida.append({"regra": r, "fato": f, "dispositivo": REGRAS[r][0], "texto": REGRAS[r][1]})
            return saida

        condena = criminal and d.get("condenatorio") is True
        padrao = d.get("padrao") or ("alem_da_duvida" if condena else None)
        travas = marcas(TRAVAS) if condena else []
        avisos_legais = marcas(["cpp226"]) if condena else []
        situacao = {
            "id": d["id"], "nome": d["nome"], "exige": exige, "tem": tem,
            "falta": [f for f in exige if f not in s["fatos"]],
            "controvertidos": [f for f in exige if fatos[f]["estado"] == "controvertido"],
            "eloFraco": [{"fato": f, "motivos": por_que_e_elo(f)} for f in necessarios if por_que_e_elo(f)],
            "fontesUnicas": [
                {"origem": o, "nome": i.nome_da_origem(o), "fontes": [f["id"] for f in base["fontes"] if o in i.origens[f["id"]]], "derruba": [f for f in tem if f in sem_a_origem[o]]}
                for o in origens if any(f in sem_a_origem[o] for f in tem)
            ],
            "travas": travas, "avisos": avisos_legais,
            "basta": [{"hipotese": h, "sustentada": hipoteses[h]["sustentada"]} for h in d.get("bastaFaltar", [])],
            "caminho": caminho,
        }
        # O ponto controvertido é valorado só pelo magistrado, em qualquer área.
        das_concorrentes = [f for h in exigidas for alt in hipoteses[h["id"]]["alternativas"] for f in hipotese[alt]["exige"]]
        situacao["aValorar"] = [f for f in dict.fromkeys(caminho + das_concorrentes) if fatos[f]["estado"] == "controvertido"]
        if padrao:
            situacao["padrao"] = padrao
            situacao["pendencias"] = _pendencias(padrao, situacao, exigidas, hipoteses, hipotese, fatos, texto_do_fato, caminho, marcas(["lei12850"]) if criminal else [])
        desfechos.append(situacao)
    return {"fatos": fatos, "hipoteses": hipoteses, "desfechos": desfechos, "versoes": quadro_de_versoes(i, s, base)}


def dados_do_fato(c: dict, criminal: bool = True) -> str:
    """Os dados objetivos do fato, por extenso: origens, fase da prova, inferências e objeção."""
    if c["estado"] == "sem_prova":
        return "nenhum caminho de prova de pé"
    n = len(c["origens"])
    fase = "só investigação" if c["soInquerito"] else " e ".join({"inquerito": "investigação", "juizo": "juízo"}[f] for f in c["fases"])
    partes = [f"{n} {'origem independente' if n == 1 else 'origens independentes'}", *([f"prova de {fase}"] if criminal else []), f"{c['passos']} {'inferência' if c['passos'] == 1 else 'inferências'} até o fato"]
    return " · ".join(partes + (["objeção pendente"] if c["objecao"] else []))


def _pendencias(padrao, d, exigidas, hipoteses, hipotese, fatos, texto, caminho, colaborador) -> list[str]:
    """O que o padrão de prova do desfecho ainda pede. É lista para o magistrado ler, nunca resultado."""
    p = [f"sem prova: {texto[f]}" for f in d["falta"]]
    if padrao == "indicios":
        return p + [f"{m['texto']} ({m['dispositivo']}): {texto[m['fato']]}" for m in colaborador]
    for h in exigidas:
        for alt in hipoteses[h["id"]]["alternativas"]:
            p.append(f"versão concorrente com prova: {hipotese[alt]['texto']}")
    p += [f"controvertido: {texto[f]}" for f in d["controvertidos"]]
    if padrao == "preponderancia":
        return list(dict.fromkeys(p))
    p += [f"{m['texto']} ({m['dispositivo']}): {texto[m['fato']]}" for m in d["travas"]]
    p += [f"objeção sem resposta no caminho de: {texto[f]}" for f in caminho if fatos[f]["objecao"] and fatos[f]["estado"] != "sem_prova"]
    p += [f"objeção à versão: {h['objecao']}" for h in exigidas if h.get("objecao")]
    return list(dict.fromkeys(p))


def quadro_de_versoes(i: Indice, s: dict, base: dict) -> list[dict]:
    """Por elemento com mais de uma versão: cada origem de prova apoia, contraria ou não toca cada versão."""
    fonte_do_enunciado = {e["id"]: e["fonte"] for e in base["enunciados"]}

    def enunciados_de(fatos, mapa, visto=None) -> set[str]:
        visto = set() if visto is None else visto
        achados: set[str] = set()
        for f in fatos:
            for p in mapa.get(f, []):
                for premissa in p["de"]:
                    if premissa in fonte_do_enunciado:
                        if premissa in s["enunciados"]:
                            achados.add(premissa)
                    elif premissa not in visto:
                        visto.add(premissa)
                        achados |= enunciados_de([premissa], i.apoios, visto)
        return achados

    def ancestrais(fatos) -> list[str]:
        todos = list(fatos)
        for f in todos:
            for p in i.apoios.get(f, []):
                todos += [x for x in p["de"] if x not in fonte_do_enunciado and x not in todos]
        return todos

    quadro = []
    for el in base["elementos"]:
        versoes = [h for h in base["hipoteses"] if h["elemento"] == el["id"]]
        if len({h["lado"] for h in versoes}) < 2:
            continue
        linhas: dict[str, dict[str, str]] = {}
        for h in versoes:
            apoia = {o for e in enunciados_de(h["exige"], i.apoios) for o in i.origens[fonte_do_enunciado[e]]}
            contra = {o for e in enunciados_de(ancestrais(h["exige"]), i.contras) for o in i.origens[fonte_do_enunciado[e]]}
            for o in apoia | contra:
                linhas.setdefault(o, {})[h["id"]] = "apoia e contraria" if o in apoia and o in contra else "apoia" if o in apoia else "contraria"
        quadro.append({"elemento": el["id"], "nome": el["nome"], "versoes": [h["id"] for h in versoes], "origens": [{"origem": o, "nome": i.nome_da_origem(o), "celulas": c} for o, c in linhas.items()]})
    return quadro


def o_que_cai(base: dict, ids) -> dict[str, list[str]]:
    """Desconsiderados estes nós (ou uma origem inteira, pelo id da pessoa), o que fica sem prova."""
    i = Indice(base)
    pessoas = {e["id"] for e in base["entidades"]}
    todos = list(ids)
    antes = sustento(i)
    depois = sustento(i, [x for x in todos if x not in pessoas], [x for x in todos if x in pessoas])
    hipoteses = [h["id"] for h in base["hipoteses"] if all(f in antes["fatos"] for f in h["exige"]) and not all(f in depois["fatos"] for f in h["exige"])]
    return {
        "fatos": [f["id"] for f in base["fatos"] if f["id"] in antes["fatos"] and f["id"] not in depois["fatos"]],
        "hipoteses": hipoteses,
        "desfechos": [d["id"] for d in base["desfechos"] if any(h in hipoteses for h in d["exige"])],
    }


def lacunas(base: dict, calculo: dict) -> list[dict]:
    """O que a prova ainda não responde, fato a fato: a matéria das perguntas de audiência e das diligências."""
    texto = {f["id"]: f["texto"] for f in base["fatos"]}
    exigidos = list(dict.fromkeys(f for h in base["hipoteses"] for f in h["exige"]))
    saida = []
    for f in exigidos:
        c = calculo["fatos"][f]
        if c["estado"] == "sem_prova":
            saida.append({"fato": f, "tipo": "sem_prova", "texto": f"Sem prova: {texto[f]}"})
            continue
        if c["soInquerito"]:
            saida.append({"fato": f, "tipo": "so_inquerito", "texto": f"Só há elemento da investigação: {texto[f]}"})
        if "fonteUnica" in c:
            saida.append({"fato": f, "tipo": "origem_unica", "texto": f"Depende só de {c['fonteUnica']}: {texto[f]}"})
        if c["objecao"]:
            saida.append({"fato": f, "tipo": "objecao", "texto": f"Objeção sem resposta no caminho de: {texto[f]}"})
        if c["estado"] == "controvertido":
            saida.append({"fato": f, "tipo": "controvertido", "texto": f"Controvertido, a valorar pelo magistrado: {texto[f]}"})
    for c in base["contradicoes"]:
        if not c.get("resolvida"):
            saida.append({"fato": "", "tipo": "contradicao", "texto": f"Contradição pendente: {c['sobre']}"})
    return saida


def ler(caminho: str) -> tuple[dict, list[str], list[str]]:
    return validar(json.loads(Path(caminho).read_text(encoding="utf-8")))


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[0] not in ("validar", "calcular"):
        print(__doc__)
        return 2
    base, fora, alertas = ler(argv[1])
    if argv[0] == "validar":
        for linha in fora:
            print(f"FORA   {linha}")
        for linha in alertas:
            print(f"AVISO  {linha}")
        print(f"{len(base['documentos'])} documentos, {len(base['enunciados'])} enunciados, {len(base['fatos'])} fatos, {len(base['passos'])} passos; {len(fora)} fora, {len(alertas)} avisos")
        return 1 if fora else 0
    sem = argv[argv.index("--sem") + 1 :] if "--sem" in argv else []
    calculo = calcular(base, sem)
    calculo["lacunas"] = lacunas(base, calculo)
    print(json.dumps(calculo, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
