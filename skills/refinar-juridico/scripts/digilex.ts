// Ensaio sem rede nem banco. Use apenas com código local de confiança.
import { resolve, join } from "node:path"
import { writeFileSync, readFileSync } from "node:fs"
import { createHash } from "node:crypto"

import { avaliar } from "./avaliar.mjs"

async function executar(pasta:string) {
  const alvo = resolve(pasta, "src")
  const lote = join(alvo, "orquestrador-do-lote.ts")
  const fluxo = join(alvo, "pje/acoes-no-fluxo.ts")
  const { estadoDoLote } = await import(lote)
  const { planoDepoisDoSalvamento } = await import(fluxo)
  const casos: {id:string, resultado:{acao:string}}[] = []
  const registrar = (id:string, acao:string) => casos.push({ id, resultado: { acao } })
  const numeros = ["0000001-01.2099.4.03.0000", "0000002-02.2099.4.03.0000"]
  const consultar = (estado:string, aberta:boolean) => estadoDoLote(
    { numeros, sessoes: [], criado: "2099-01-01T00:00:00Z" },
    [{ numero:numeros[0], estado }, { numero:numeros[1], estado:"pronto" }],
    (n:string) => n, aberta ? new Map([[numeros[0], {situacao:"pergunta", desde:1}]]) : new Map(),
  ).itens
  const pendente = consultar("pronto", true)
  registrar("pergunta-aberta", pendente[0].estado)
  registrar("filha-liberada", consultar("pronto", false)[0].estado)
  registrar("outra-filha", pendente[1].estado)
  registrar("pergunta-em-revisao", consultar("revisando", true)[0].estado)
  const testar = (id:string, extra:object) => {
    const plano = planoDepoisDoSalvamento({ conferida:true, movimentosConferidos:true, deMinutar:true,
      enviarParaRevisao:true, sensivel:false, transicao:"Enviar para revisão fictícia", ...extra })
    registrar(id, plano.movimentar ? "revisar" : "aguardar")
  }
  testar("texto-conferido", {})
  testar("sem-movimento", { movimentosConferidos:false })
  testar("sem-conferencia", { conferida:false })
  testar("transicao-indevida", { transicao:"Revisar e assinar" })
  testar("sem-etiqueta", { sensivel:true })
  testar("fora-de-minutar", { deMinutar:false })
  const versao = createHash("sha256").update(readFileSync(lote)).update(readFileSync(fluxo)).digest("hex").slice(0,12)
  return { versao, casos }
}

const [pasta, destino, candidata] = process.argv.slice(2)
if (pasta === "--comparar" && destino && candidata) {
  const casos = JSON.parse(readFileSync(new URL("../casos.json", import.meta.url), "utf8"))
  const base = await executar(destino)
  const proposta = await executar(candidata)
  const relatorio = avaliar(casos, base, [proposta])
  console.log(JSON.stringify(relatorio, null, 2))
  process.exitCode = relatorio.escolhida === base.versao ? 1 : 0
} else if (pasta && destino && !candidata) {
  writeFileSync(destino, JSON.stringify(await executar(pasta)), {flag:"wx", mode:0o600})
} else throw new Error("Informe --comparar BASE PROPOSTA ou RAIZ SAIDA.json")
