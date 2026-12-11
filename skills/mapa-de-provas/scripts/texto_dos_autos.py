#!/usr/bin/env python3
"""Grava o texto de um PDF dos autos, página a página, para a conferência dos trechos.

Uso:
    uv run --with pypdf python3 texto_dos_autos.py <arquivo.pdf> <pasta-dos-textos> --num <Num.> [--ordem N]

Grava `<ordem>-<Num.>.txt` com `[página N]` no começo de cada página e imprime o `hash` do documento para o
inventário da base. Página digitalizada sem camada de texto sai vazia e é avisada: o trecho dela não se confere por
código, e o documento entra no inventário como `nao_lido` até haver OCR.
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path


def main(argv: list[str]) -> int:
    if len(argv) < 4 or "--num" not in argv:
        print(__doc__)
        return 2
    try:
        from pypdf import PdfReader
    except ImportError:
        print("Falta o pypdf: rode com `uv run --with pypdf python3 texto_dos_autos.py ...`.")
        return 2
    num = argv[argv.index("--num") + 1]
    ordem = int(argv[argv.index("--ordem") + 1]) if "--ordem" in argv else 1
    paginas = [(pagina.extract_text() or "").strip() for pagina in PdfReader(argv[0]).pages]
    texto = "\n\n".join(f"[página {n}]\n{t}" for n, t in enumerate(paginas, 1))
    pasta = Path(argv[1])
    pasta.mkdir(parents=True, exist_ok=True)
    destino = pasta / f"{ordem:03d}-{num}.txt"
    destino.write_text(texto, encoding="utf-8")
    vazias = [n for n, t in enumerate(paginas, 1) if not t]
    print(f"{destino}: {len(paginas)} páginas, hash {hashlib.sha256(texto.encode()).hexdigest()[:16]}")
    if vazias:
        print(f"sem texto (digitalizadas): páginas {', '.join(map(str, vazias))}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
