#!/usr/bin/env python3
"""Confere se cada trecho literal da base está na página citada do documento.

Uso:
    python3 conferir_trechos.py <base.json> <pasta-dos-textos> [--gravar]

A pasta traz um arquivo de texto por documento, `<ordem>-<Num.>.txt` ou `<Num.>.txt`, com `[página N]` no começo de
cada página (é o que `texto_dos_autos.py` grava). A tolerância é só de espaço, caixa e acento, e trecho com menos de
20 caracteres não prova nada. O trecho que atravessa a quebra vale pela página em que começa.

Com `--gravar`, a base é regravada: a página errada é corrigida quando o trecho está em outra página do mesmo
documento, e o enunciado cujo trecho não está no documento sai, com o que dependia dele. Sai com 1 se algum trecho
não confere.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import sem_acento, validar  # noqa: E402

TRECHO_MINIMO = 20


def paginas_do_texto(texto: str) -> dict[int, str]:
    partes = re.split(r"^\[página (\d+)(?:, lida por OCR)?\]\n", texto, flags=re.M)
    return {int(partes[n]): sem_acento(partes[n + 1]) for n in range(1, len(partes) - 1, 2) if partes[n + 1].strip()}


def textos_dos_autos(pasta: Path) -> dict[str, dict[int, str]]:
    autos = {}
    for arquivo in sorted(pasta.glob("*.txt")):
        num = re.sub(r"^\d+-", "", arquivo.stem)
        autos[num] = paginas_do_texto(arquivo.read_text(encoding="utf-8"))
    return autos


def onde_esta(trecho: str, paginas: dict[int, str], citada: int) -> int | None:
    """A página em que o trecho está: a citada, se confere; senão a primeira em que aparece; `None` se não aparece."""
    t = sem_acento(trecho)
    if len(t) < TRECHO_MINIMO:
        return None
    numeros = sorted(paginas)

    def na_pagina(n: int) -> bool:
        if t in paginas.get(n, ""):
            return True
        seguinte = next((x for x in numeros if x > n), None)
        return seguinte is not None and t not in paginas[seguinte] and t in f"{paginas.get(n, '')} {paginas[seguinte]}"

    return citada if na_pagina(citada) else next((n for n in numeros if na_pagina(n)), None)


def conferir(base: dict, autos: dict[str, dict[int, str]]) -> tuple[list[tuple[str, int]], list[str], list[str]]:
    """(correções de página, enunciados sem lastro, documentos sem texto para conferir)."""
    documento = {f["id"]: f["documento"] for f in base["fontes"]}
    corrigir, sem_lastro, sem_texto = [], [], []
    for e in base["enunciados"]:
        doc = documento[e["fonte"]]
        if doc not in autos:
            if doc not in sem_texto:
                sem_texto.append(doc)
            continue
        pagina = onde_esta(e["trecho"], autos[doc], e["pagina"])
        if pagina is None:
            sem_lastro.append(e["id"])
        elif pagina != e["pagina"]:
            corrigir.append((e["id"], pagina))
    return corrigir, sem_lastro, sem_texto


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    caminho = Path(argv[0])
    bruto = json.loads(caminho.read_text(encoding="utf-8"))
    base, _, _ = validar(bruto)
    corrigir, sem_lastro, sem_texto = conferir(base, textos_dos_autos(Path(argv[1])))
    for id_, pagina in corrigir:
        print(f"PÁGINA   {id_}: o trecho está na p. {pagina}")
    for id_ in sem_lastro:
        print(f"SEM LASTRO  {id_}: o trecho não está no documento")
    for doc in sem_texto:
        print(f"SEM TEXTO   documento {doc}: não há texto na pasta para conferir")
    print(f"{len(base['enunciados'])} enunciados; {len(corrigir)} com página errada, {len(sem_lastro)} sem lastro, {len(sem_texto)} documentos sem texto")
    if "--gravar" in argv and (corrigir or sem_lastro):
        paginas, fora = dict(corrigir), set(sem_lastro)
        fonte_de = {e["id"]: e["fonte"] for e in base["enunciados"]}
        documento = {f["id"]: f["documento"] for f in base["fontes"]}
        for id_ in fora:
            for doc in base["documentos"]:
                if doc["id"] == documento[fonte_de[id_]]:
                    doc["descartados"] = doc.get("descartados", 0) + 1
        base["enunciados"] = [{**e, "pagina": paginas.get(e["id"], e["pagina"])} for e in base["enunciados"] if e["id"] not in fora]
        limpa, saiu, _ = validar(base)
        caminho.write_text(json.dumps(limpa, ensure_ascii=False, indent=2), encoding="utf-8")
        for linha in saiu:
            print(f"FORA   {linha}")
        print(f"base regravada em {caminho}")
    return 1 if sem_lastro or sem_texto else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
