// Compara resultados externos. Não executa comandos recebidos nos dados nem modifica a fonte.
import { realpathSync, readFileSync } from "node:fs"
import { isDeepStrictEqual } from "node:util"
import { pathToFileURL } from "node:url"

const ajuda = `node avaliar.mjs casos.json base.json proposta.json [proposta2.json proposta3.json]
Casos: [{"id":"A","grupo":"desenvolvimento","esperado":{"acao":"revisar"}},{"id":"B","grupo":"controle","esperado":{"acao":"aguardar"}}]
Cada execução: {"versao":"v1","casos":[{"id":"A","resultado":{"acao":"revisar"}},{"id":"B","resultado":{"acao":"aguardar"}}]}
O resultado deve coincidir integralmente com o esperado. Para medir eficiência, informe também chamadas
ou esperaMs em todos os casos das duas versões. Use contagens ou medianas de repetições comparáveis.
Saída 0 seleciona uma melhoria. Saída 1 conserva a base. Saída 2 indica evidência inválida.`

function exigir(condicao, motivo) {
  if (!condicao) throw new Error(motivo)
}
function indexar(lista) {
  exigir(Array.isArray(lista) && lista.length, "Lista de casos ausente ou vazia")
  const mapa = new Map()
  for (const c of lista) {
    exigir(typeof c?.id === "string" && /^[\w.-]{1,80}$/.test(c.id) && !mapa.has(c.id), "Identificador inválido ou repetido")
    mapa.set(c.id, c)
  }
  return mapa
}
function objeto(x) {
  return x != null && typeof x === "object" && !Array.isArray(x) && Object.keys(x).length > 0
}
export function avaliar(casos, base, propostas) {
  const referencia = indexar(casos)
  const grupos = ["desenvolvimento", "controle"]
  exigir(grupos.every(g => casos.some(c => c.grupo === g)), "Inclua desenvolvimento e controle")
  exigir(casos.every(c => grupos.includes(c.grupo) && objeto(c.esperado)), "Caso sem grupo ou sem resultado esperado")
  exigir(propostas.length >= 1 && propostas.length <= 3, "Use de uma a três propostas")
  const versoes = new Set()
  const medidas = ["chamadas", "esperaMs"]
  const metricas = medidas.filter(k => base.casos?.some(c => k in c))
  function medir(execucao) {
    const v = execucao.versao
    exigir(typeof v === "string" && v.trim() && !versoes.has(v), "Identifique versões distintas")
    versoes.add(v)
    const observados = indexar(execucao.casos)
    exigir(observados.size === referencia.size, "Quantidade de casos divergente")
    return casos.map(c => {
      const r = observados.get(c.id)
      exigir(objeto(r?.resultado), "Resultado ausente em " + c.id)
      for (const k of medidas) {
        exigir(metricas.includes(k) ? Number.isSafeInteger(r[k]) && r[k] >= 0 : !(k in r), "Medida inválida ou incomparável em " + c.id)
      }
      return { ...r, ok: isDeepStrictEqual(c.esperado, r.resultado) }
    })
  }
  const inicio = medir(base)
  let melhor = inicio, escolhida = base.versao
  const comparacoes = []
  for (const proposta of propostas) {
    const tentativa = medir(proposta)
    const falhas = [], regressoes = [], ganhos = []
    for (const [i, atual] of tentativa.entries()) {
      const anterior = melhor[i]
      if (!atual.ok) falhas.push(atual.id)
      if (anterior.ok && !atual.ok) regressoes.push(atual.id)
      for (const k of metricas) {
        if (atual[k] > anterior[k]) regressoes.push(atual.id + "." + k)
        if (atual[k] < anterior[k] && (k !== "esperaMs" || atual[k] <= anterior[k] * 0.9)) ganhos.push(atual.id + "." + k)
      }
      if (atual.ok && !anterior.ok) ganhos.push(atual.id)
    }
    const aceitar = !falhas.length && !regressoes.length && ganhos.length > 0
    comparacoes.push({ versao: proposta.versao, contra: escolhida, falhas, regressoes, ganhos, aceitar })
    if (aceitar) { melhor = tentativa; escolhida = proposta.versao }
  }
  return { escolhida, casos: casos.length, acertosAntes: inicio.filter(c => c.ok).length, acertosDepois: melhor.filter(c => c.ok).length, comparacoes }
}

if (process.argv[1] && import.meta.url === pathToFileURL(realpathSync(process.argv[1])).href) {
  const args = process.argv.slice(2)
  if (args[0] === "--help") console.log(ajuda)
  else try {
    exigir(args.length >= 3 && args.length <= 5, ajuda)
    const [casos, base, ...propostas] = args.map(p => JSON.parse(readFileSync(p, "utf8")))
    const resultado = avaliar(casos, base, propostas)
    console.log(JSON.stringify(resultado, null, 2))
    process.exitCode = resultado.escolhida === base.versao ? 1 : 0
  } catch (erro) {
    console.error(erro.message)
    process.exitCode = 2
  }
}
