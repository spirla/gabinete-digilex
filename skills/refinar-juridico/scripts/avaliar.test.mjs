import { test } from "node:test"
import assert from "node:assert/strict"
import { avaliar } from "./avaliar.mjs"
const casos = ["desenvolvimento", "controle"].map((grupo,i)=>({ id:grupo, grupo, esperado:{acao:i?"aguardar":"delegar"} }))
const versao = (versao, chamadas=2) => ({ versao, casos:casos.map(c=>({id:c.id,resultado:{...c.esperado},chamadas})) })
const base = versao("atual")

test("um atalho que decide pelo juiz é recusado mesmo se reduzir custo", () => {
  const p = versao("arriscada", 0)
  p.casos[1].resultado.acao = "delegar"
  assert.equal(avaliar(casos,base,[p]).escolhida,"atual")
})
test("uma melhoria retida é referência da rodada seguinte", () => {
  assert.equal(avaliar(casos,base,[versao("nova",1),versao("pior",2)]).escolhida,"nova")
  assert.equal(avaliar(casos,base,[versao("igual")]).escolhida,"atual")
})
test("sem controle, com duplicação ou sem medida, a comparação é inválida", () => {
  const p = versao("p")
  assert.throws(()=>avaliar(casos.slice(0,1),base,[p]))
  p.casos[1].id = p.casos[0].id
  assert.throws(()=>avaliar(casos,base,[p]))
  p.casos[1].id = "controle"
  delete p.casos[1].chamadas
  assert.throws(()=>avaliar(casos,base,[p]))
})
