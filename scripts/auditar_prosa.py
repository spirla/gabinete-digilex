"""Varredura mecânica da prosa dos geradores de modelos.

Audita o texto onde ele mora: no gerador. Um parágrafo escrito uma vez em
`<matéria>/_gerador/<arquivo>.js` é carimbado em dezenas de modelos, e é por isso
que a auditoria não percorre modelo a modelo — corrigir na fonte corrige todos.

O que este script decide é o que se decide por forma: os três vetos de léxico, o
rebuscamento, o jargão importado, o contraste de correção e mais alguns padrões
listados em `PADROES`. O que ele não vê — se o parágrafo argumenta a favor da
conclusão, se a tese foi enfrentada, se o abstrato empacota uma norma — é a
segunda passagem da skill `gabinete-auditar-modelos`, que é leitura, não regex.

Transcrição não se audita, pela regra de `skills/gabinete-escrever-prosa/referencias/
citacao-de-prova.md`: o texto emitido por `q()` fica de fora, e dentro do parágrafo o
trecho entre aspas também.

Uso:
    python3 "02 - Magistratura/plugin-gabinete/scripts/auditar_prosa.py" \
        "02 - Magistratura/biblioteca-modelos/criminal/_gerador"
    python3 auditar_prosa.py <gerador.js> --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

BLOQUEIO = "BLOQUEIO"
EXAME = "EXAME"

# Funções do gerador que emitem prosa própria. `q()` fica fora: é transcrição.
EMISSORES = ("p", "pe", "hyp", "H", "subH", "pc", "hc", "topico")

# Léxico de triagem da prosa própria. A regra geral de cada família está na skill
# `humanizer`; estes padrões só localizam candidatos à leitura.
PADROES: list[tuple[str, str, str, str]] = [
    # (id, severidade, regex, o que fazer)
    ("veto", BLOQUEIO, r"\b(crucial|em conclusão|em síntese)\b",
     "veto expresso na prosa própria: retire a palavra e afirme direto"),
    ("rebuscamento", EXAME,
     r"\b(impõe-se|cumpre (?:registrar|salientar|observar|destacar)"
     r"|convém (?:registrar|destacar)|vale (?:registrar|ressaltar|destacar|notar)"
     r"|note-se|com efeito(?! suspensivo)|outrossim|destarte|nesse diapasão|in casu|data venia"
     r"|caso em tela|mister se faz)\b",
     "anúncio do próprio movimento: corte o anúncio e diga a coisa"),
    ("jargao", EXAME,
     r"\b(orquestrar|orquestração|pipeline|framework|granularidade|input|output"
     r"|baseline|escalável|ecossistema|stack|trade-off|governar)\b",
     "jargão de engenharia no texto jurídico: use o termo do direito"),
    ("contraste", EXAME,
     r"(,\s+e não\s|\bnão é apenas\b|\bnão se confunde com\b"
     r"|\bnão apenas\b[^.]{0,80}\bmas\b|,\s+mas sim\s|,\s+e sim\s)",
     "contraste de correção vazio: afirme o primeiro termo; "
     "teste de cortar o segundo termo, da skill humanizer"),
    ("lateral", EXAME,
     r"(\bpor si só\b|\bnão basta\b|\bnão autoriza\b|\bnão dispensa\b"
     r"|\bisoladamente considerad|\bnão prova\b)",
     "candidato a argumento lateral: diga o que a prova demonstra e por quê"),
    ("negacao", EXAME,
     r"(\bnão deixa de\b|\bnão é incompatível\b|\bnão é inexistente\b"
     r"|\bnão se pode negar\b|\bnão é de se afastar\b)",
     "negação que não afirma: escreva a afirmação"),
    ("metodo", EXAME,
     r"(\bPasso a examinar\b|\bExamino cada\b|\bCumpre examinar\b|\bFaço a análise\b)",
     "frase de método: fora as fórmulas fixas do modelo, diga o exame em vez de anunciá-lo"),
]

PERIODO_LONGO = 40  # palavras num período; acima disso, dividir

MASCARA = "\x01"  # marca o trecho protegido sem mudar o comprimento do texto


def _mascarar_protegido(texto: str) -> str:
    """Neutraliza o que não se audita: trecho entre aspas, campo e chave do PJe."""
    def apagar(m: re.Match) -> str:
        return MASCARA * len(m.group(0))

    texto = re.sub(r"[“\"][^”\"]{0,600}[”\"]", apagar, texto)
    texto = re.sub(r"<mark>.*?</mark>", apagar, texto, flags=re.S)
    texto = re.sub(r"\[[^\]]*\]", apagar, texto)
    texto = re.sub(r"#\{[^}]*\}", apagar, texto)
    texto = re.sub(r"\$\{[^}]*\}", apagar, texto)
    return texto


def _desescapar(bruto: str) -> str:
    return (bruto.replace("\\'", "'").replace("\\`", "`")
            .replace("\\n", " ").replace('\\"', '"'))


# O spread é a forma usual de compor os blocos — `...H('x')` —, e o lookbehind não
# pode recusá-lo. Por isso ele barra só identificador, e não o ponto: `base.p('x')`
# também é prosa.
ABERTURA = re.compile(r"(?<![A-Za-z0-9_$])(" + "|".join(EMISSORES) + r")\s*\(")
CAMPO_TEXTO = re.compile(r"\btexto\s*:\s*(['\"`])((?:\\.|(?!\1).)*)\1", re.S)
# Famílias de roteiro e de âncora guardam a prosa em constante de módulo, que depois
# vira bloco do modelo. Sem ler isso, o arquivo inteiro sairia como se não tivesse texto.
CONSTANTE = re.compile(r"\b(?:const|let|var)\s+[A-Za-z_$][\w$]*\s*=\s*\[?\s*(['\"`])((?:\\.|(?!\1).)*)\1", re.S)
ASPAS = "'\"`"


def _literais_da_chamada(codigo: str, inicio: int) -> tuple[list[str], int]:
    """Do parêntese de abertura ao fecho, devolve todo literal encontrado.

    Percorre em vez de casar um literal só porque o gerador concatena
    (`p('a ' + x + ' b')`) e porque a chamada tem outros argumentos.
    """
    literais, i, profundidade = [], inicio, 0
    while i < len(codigo):
        c = codigo[i]
        if c in ASPAS:
            fim, corpo = i + 1, []
            while fim < len(codigo):
                if codigo[fim] == "\\":
                    corpo.append(codigo[fim:fim + 2]); fim += 2; continue
                if codigo[fim] == c:
                    break
                corpo.append(codigo[fim]); fim += 1
            literais.append("".join(corpo))
            i = fim + 1
            continue
        if c == "(":
            profundidade += 1
        elif c == ")":
            profundidade -= 1
            if profundidade == 0:
                return literais, i
        i += 1
    return literais, i


def extrair_prosa(codigo: str) -> list[tuple[int, str, str]]:
    """Devolve (linha, emissor, texto) de cada string de prosa do gerador."""
    achados: list[tuple[int, str, str]] = []
    vistos: set[tuple[int, str]] = set()
    for m in ABERTURA.finditer(codigo):
        literais, _ = _literais_da_chamada(codigo, m.end() - 1)
        linha = codigo.count("\n", 0, m.start()) + 1
        for bruto in literais:
            texto = _desescapar(bruto)
            if not texto.strip() or (linha, texto) in vistos:
                continue
            vistos.add((linha, texto))
            achados.append((linha, m.group(1), texto))
    # O campo `texto:` é prosa por construção; a constante de módulo passa pelo filtro,
    # porque ali também moram caminho, chave e identificador.
    for regex, rotulo, filtrar in ((CAMPO_TEXTO, "texto:", False), (CONSTANTE, "const", True)):
        for m in regex.finditer(codigo):
            linha = codigo.count("\n", 0, m.start()) + 1
            texto = _desescapar(m.group(2))
            if not texto.strip() or (linha, texto) in vistos:
                continue
            if filtrar and not _parece_prosa(texto):
                continue
            vistos.add((linha, texto))
            achados.append((linha, rotulo, texto))
    # Rede larga para as famílias que compõem o modelo fora dos emissores — roteiros,
    # âncoras e originais guardam a prosa em array e em campo de objeto. Fora daqui, a
    # varredura enxergaria um punhado de parágrafos e o arquivo pareceria limpo.
    faixas_q = _faixas_de_q(codigo)
    for m in LITERAL.finditer(codigo):
        if any(a <= m.start() <= b for a, b in faixas_q):
            continue
        linha = codigo.count("\n", 0, m.start()) + 1
        texto = _desescapar(m.group(2))
        if (linha, texto) in vistos or not _parece_prosa(texto):
            continue
        if NAO_E_PROSA.search(texto.strip()):
            continue
        vistos.add((linha, texto))
        achados.append((linha, "literal", texto))
    return sorted(achados, key=lambda t: t[0])


LITERAL = re.compile(r"(['\"`])((?:\\.|(?!\1).)*)\1", re.S)
NAO_E_PROSA = re.compile(r"\.docx$|^[A-ZÀ-Ú0-9 ,.\-—]+\.docx|^https?:|^\.{0,2}/")


def _faixas_de_q(codigo: str):
    """Onde começa e termina cada q(): transcrição, que não se audita."""
    faixas = []
    for m in re.finditer(r"(?<![A-Za-z0-9_$])q\s*\(", codigo):
        i, profundidade = m.end() - 1, 0
        while i < len(codigo):
            c = codigo[i]
            if c == "(":
                profundidade += 1
            elif c == ")":
                profundidade -= 1
                if profundidade == 0:
                    faixas.append((m.start(), i))
                    break
            i += 1
    return faixas


def _parece_prosa(texto: str) -> bool:
    """Constante de caminho, chave ou identificador não é texto de peça."""
    texto = texto.strip()
    if len(texto) < 60 or " " not in texto:
        return False
    if texto.startswith((".", "/", "http", "#{")) or "\\" in texto:
        return False
    return bool(re.search(r"[a-zà-ú]{3,}\s+[a-zà-ú]{3,}", texto, re.I))


def _periodos(texto: str) -> list[str]:
    return [p.strip() for p in re.split(r"(?<=[.!?])\s+", texto) if p.strip()]


def auditar_texto(texto: str) -> list[tuple[str, str, str, str]]:
    """Devolve (id, severidade, trecho, orientação) de cada achado do texto."""
    alvo = _mascarar_protegido(texto)
    achados = []
    for ident, severidade, padrao, orientacao in PADROES:
        for m in re.finditer(padrao, alvo, re.I):
            trecho = texto[max(0, m.start() - 30):m.end() + 30].strip()
            achados.append((ident, severidade, trecho, orientacao))
    for periodo in _periodos(alvo):
        palavras = len(periodo.split())
        # Enumeração de dispositivo é longa por natureza: a lista é a forma correta.
        enumeracao = periodo.count(";") >= 2 or len(re.findall(r"\b\w\)", periodo)) >= 2
        if palavras > PERIODO_LONGO and not enumeracao:
            achados.append(("periodo-longo", EXAME, periodo[:90].strip(),
                            f"{palavras} palavras num período: dividir"))
    # A régua de travessões e dois-pontos retóricos fala do parágrafo, e o travessão é o
    # de verdade: hífen de citação não conta.
    if ":" in alvo and "\u2014" in alvo:
        achados.append(("pontuacao", EXAME, texto[:90].strip(),
                        "dois-pontos retórico e travessão no mesmo parágrafo: deixe um"))
    return achados


def _alcance(codigo: str) -> int:
    """Estimativa de alcance: quantos artefatos o arquivo declara em `file:`.

    Módulo comum não declara nenhum e mesmo assim alimenta a matéria inteira por
    `require`; zero aqui significa "alcance por require", e não alcance pequeno.
    A fila de leitura se monta por bloco, não só por este número.
    """
    return len(re.findall(r"\bfile\s*:", codigo))


def auditar_arquivo(caminho: Path) -> dict:
    codigo = caminho.read_text(encoding="utf-8")
    prosa = extrair_prosa(codigo)
    itens = []
    for linha, emissor, texto in prosa:
        for ident, severidade, trecho, orientacao in auditar_texto(texto):
            itens.append({"linha": linha, "emissor": emissor, "regra": ident,
                          "severidade": severidade, "trecho": trecho,
                          "orientacao": orientacao})
    tem_emissor = bool(ABERTURA.search(codigo) or CAMPO_TEXTO.search(codigo))
    return {"arquivo": str(caminho), "alcance": _alcance(codigo),
            "paragrafos": len(prosa), "prosa_nao_extraida": tem_emissor and not prosa,
            "achados": itens}


def coletar(alvos: list[str]) -> list[Path]:
    arquivos: list[Path] = []
    for alvo in alvos:
        p = Path(alvo)
        if p.is_dir():
            arquivos.extend(sorted(a for a in p.rglob("*.js")
                                   if not a.name.endswith(".test.js")))
        elif p.is_file():
            arquivos.append(p)
        else:
            raise SystemExit(f"não encontrei: {alvo}")
    return arquivos


def relatorio(resultados: list[dict]) -> str:
    linhas = []
    total_b = total_e = 0
    mudos = [r["arquivo"] for r in resultados if r["prosa_nao_extraida"]]
    for r in resultados:
        if not r["achados"]:
            continue
        b = sum(1 for a in r["achados"] if a["severidade"] == BLOQUEIO)
        e = len(r["achados"]) - b
        total_b, total_e = total_b + b, total_e + e
        linhas.append(f"\n{r['arquivo']} — {r['paragrafos']} parágrafos, "
                      f"{r['alcance']} artefatos publicados, {b} bloqueios, {e} a examinar")
        for a in sorted(r["achados"], key=lambda x: (x["severidade"] != BLOQUEIO, x["linha"])):
            linhas.append(f"  {a['severidade']}:{a['linha']} [{a['regra']}] ...{a['trecho']}...")
            linhas.append(f"      {a['orientacao']}")
    if mudos:
        linhas.append("\nProsa não extraída — o arquivo chama emissor e nada foi lido; "
                      "audite estes por leitura:")
        linhas.extend(f"  {m}" for m in mudos)
    if not linhas:
        return "Nenhum achado mecânico. A leitura material continua sendo necessária."
    linhas.append(f"\nTotal: {total_b} bloqueios, {total_e} pontos a examinar.")
    linhas.append("A varredura não julga argumento, enfrentamento nem compressão obscura: "
                  "isso é a segunda passagem, de leitura.")
    return "\n".join(linhas)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Audita a prosa dos geradores de modelos.")
    ap.add_argument("alvos", nargs="+", help="arquivos .js de gerador ou pasta _gerador")
    ap.add_argument("--json", action="store_true", help="saída em JSON")
    args = ap.parse_args(argv)
    resultados = [auditar_arquivo(a) for a in coletar(args.alvos)]
    if args.json:
        print(json.dumps(resultados, ensure_ascii=False, indent=2))
    else:
        print(relatorio(resultados))
    return 1 if any(a["severidade"] == BLOQUEIO
                    for r in resultados for a in r["achados"]) else 0


if __name__ == "__main__":
    sys.exit(main())
