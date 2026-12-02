import json
import os
from pathlib import Path

import pytest

from checar_plugin import main, roteadores_padrao, verificar, wrappers_padrao


HOSTS = (".claude-plugin", ".codex-plugin", ".cursor-plugin")


def _manifesto(descricao="Minuta de peça.", versao="1.4.17"):
    return {"name": "gabinete", "version": versao, "description": descricao}


def montar_plugin(raiz: Path, hosts=HOSTS) -> None:
    for host in hosts:
        (raiz / host).mkdir(parents=True, exist_ok=True)
        (raiz / host / "plugin.json").write_text(json.dumps(_manifesto()), encoding="utf-8")
    if len(hosts) == 3:
        (raiz / ".claude-plugin" / "marketplace.json").write_text(
            json.dumps({"name": "gabinete", "plugins": [{
                "name": "gabinete", "version": "1.4.17", "description": "Minuta de peça."
            }]}), encoding="utf-8")
    (raiz / "referencias").mkdir(exist_ok=True)
    (raiz / "referencias" / "nucleo-do-gabinete.md").write_text("núcleo\n", encoding="utf-8")
    skill = raiz / "skills" / "gabinete-minutar"
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text(
        "---\nname: gabinete-minutar\ndescription: Use para minuta.\n---\n\n"
        "Leia `../../referencias/nucleo-do-gabinete.md`.\n", encoding="utf-8")


def test_pacote_fonte_com_tres_hosts_e_integro(tmp_path):
    montar_plugin(tmp_path)
    assert verificar(tmp_path) == []


def test_distribuicao_com_um_manifesto_e_integra(tmp_path):
    montar_plugin(tmp_path, hosts=(".codex-plugin",))
    assert verificar(tmp_path) == []


def test_recusa_estado_intermediario_com_dois_manifests(tmp_path):
    montar_plugin(tmp_path, hosts=(".claude-plugin", ".codex-plugin"))
    assert any("um, três ou quatro manifests" in p for p in verificar(tmp_path))


def test_recusa_versoes_divergentes_entre_hosts(tmp_path):
    montar_plugin(tmp_path)
    alvo = tmp_path / ".cursor-plugin" / "plugin.json"
    dados = json.loads(alvo.read_text(encoding="utf-8"))
    dados["version"] = "0.11.0"
    alvo.write_text(json.dumps(dados), encoding="utf-8")
    assert any("versões divergentes" in p for p in verificar(tmp_path))


def test_frontmatter_aceita_description_yaml_multilinha(tmp_path):
    montar_plugin(tmp_path)
    skill = tmp_path / "skills" / "gabinete-minutar" / "SKILL.md"
    skill.write_text(
        "---\nname: gabinete-minutar\ndescription: >\n"
        "  Use para produzir\n  uma minuta.\n---\n\n"
        "Leia `../../referencias/nucleo-do-gabinete.md`.\n", encoding="utf-8")
    assert verificar(tmp_path) == []


def test_frontmatter_multilinha_vazio_nao_finge_description(tmp_path):
    montar_plugin(tmp_path)
    skill = tmp_path / "skills" / "gabinete-minutar" / "SKILL.md"
    skill.write_text("---\nname: gabinete-minutar\ndescription: |\n---\n\nx\n", encoding="utf-8")
    assert any("sem 'description'" in p for p in verificar(tmp_path))


def test_link_relativo_em_backticks_precisa_existir(tmp_path):
    montar_plugin(tmp_path)
    skill = tmp_path / "skills" / "gabinete-minutar" / "SKILL.md"
    skill.write_text(skill.read_text(encoding="utf-8") + "Leia `./sumiu.md`.\n", encoding="utf-8")
    assert any("sumiu.md" in p for p in verificar(tmp_path))


def test_link_markdown_relativo_precisa_existir(tmp_path):
    montar_plugin(tmp_path)
    (tmp_path / "README.md").write_text("Veja [guia](./sumiu.md).\n", encoding="utf-8")
    assert any("sumiu.md" in p for p in verificar(tmp_path))


def test_link_relativo_nao_pode_escapar_do_pacote(tmp_path):
    pacote = tmp_path / "pacote"
    montar_plugin(pacote)
    (tmp_path / "fora.md").write_text("fora\n", encoding="utf-8")
    (pacote / "README.md").write_text("Veja [fora](../fora.md).\n", encoding="utf-8")
    assert any("sai do pacote" in p for p in verificar(pacote))


def test_externos_so_sao_certificados_com_vault_explicito(tmp_path):
    pacote = tmp_path / "pacote"
    montar_plugin(pacote)
    (pacote / "referencias" / "externa.md").write_text(
        "Consulte `02 - Magistratura/legislacao/ausente.md`.\n", encoding="utf-8")
    assert verificar(pacote) == []
    assert any("ausente.md" in p for p in verificar(pacote, vault=tmp_path / "vault"))


def test_externo_existente_passa_com_vault_explicito(tmp_path):
    pacote, vault = tmp_path / "pacote", tmp_path / "vault"
    montar_plugin(pacote)
    alvo = vault / "02 - Magistratura" / "legislacao" / "lei.md"
    alvo.parent.mkdir(parents=True)
    alvo.write_text("lei\n", encoding="utf-8")
    (pacote / "referencias" / "externa.md").write_text(
        "Consulte [a lei](02 - Magistratura/legislacao/lei.md).\n", encoding="utf-8")
    assert verificar(pacote, vault=vault) == []


def test_main_sem_vault_declara_limitacao(tmp_path, capsys):
    montar_plugin(tmp_path)
    assert main([str(tmp_path)]) == 0
    saida = capsys.readouterr().out
    assert "LIMITAÇÃO" in saida and "externas não certificadas" in saida


def test_main_exige_vault_para_roteadores(tmp_path, capsys):
    montar_plugin(tmp_path)
    assert main([str(tmp_path), "--roteadores"]) == 2
    assert "--vault" in capsys.readouterr().err


ROTEADOR_FINO = """# Assessoria — CRIMINAL

## Roteamento

| Pedido | Skill |
|---|---|
| Autos e minuta | `gabinete-minutar` |

## Fallback sem plugin

Leia integralmente `../../plugin-gabinete/referencias/nucleo-do-gabinete.md` e, quando a matéria for relevante ao pedido, `../../plugin-gabinete/skills/orientacoes-judiciais/referencias/materia-criminal.md`. Se uma dependência necessária estiver inacessível, registre o impedimento real e não prossiga por suposição.

## Escopo local

- Peças e produtos de processo saem só em `../../Entregas/<CNJ>/`.
"""


def _roteador(tmp_path, texto=ROTEADOR_FINO, nome="CRIMINAL"):
    pasta = tmp_path / nome
    pasta.mkdir(parents=True)
    (pasta / "AGENTS.md").write_text(texto, encoding="utf-8")
    return pasta


def test_roteador_fino_declara_fontes_fallback_e_impedimento(tmp_path):
    montar_plugin(tmp_path)
    assert verificar(tmp_path, roteadores=[_roteador(tmp_path)]) == []


@pytest.mark.parametrize("trecho", [
    "../../plugin-gabinete/referencias/nucleo-do-gabinete.md",
    "../../plugin-gabinete/skills/orientacoes-judiciais/referencias/materia-criminal.md",
    "impedimento real",
])
def test_roteador_incompleto_falha(tmp_path, trecho):
    montar_plugin(tmp_path)
    pasta = _roteador(tmp_path, ROTEADOR_FINO.replace(trecho, "ausente"))
    assert verificar(tmp_path, roteadores=[pasta])


def test_roteador_recusa_minimo_duplicado(tmp_path):
    montar_plugin(tmp_path)
    pasta = _roteador(tmp_path, ROTEADOR_FINO + "\n## O mínimo que vale mesmo sem skill\n\n- Regra.\n")
    assert any("duplica" in p for p in verificar(tmp_path, roteadores=[pasta]))


def test_raiz_dos_assessores_nao_exige_referencia_de_materia(tmp_path):
    montar_plugin(tmp_path)
    pasta = _roteador(tmp_path, "# Assessores de IA\n\nRoteia entre matérias.\n", "assessores-ia")
    assert verificar(tmp_path, roteadores=[pasta]) == []


def test_roteador_recusa_claude_md_paralelo(tmp_path):
    montar_plugin(tmp_path)
    pasta = _roteador(tmp_path)
    (pasta / "CLAUDE.md").write_text("duplicado\n", encoding="utf-8")
    assert any("CLAUDE.md" in p for p in verificar(tmp_path, roteadores=[pasta]))


def test_roteador_aceita_claude_md_que_so_importa_o_agents(tmp_path):
    montar_plugin(tmp_path)
    pasta = _roteador(tmp_path)
    (pasta / "CLAUDE.md").write_text("@AGENTS.md\n", encoding="utf-8")
    assert verificar(tmp_path, roteadores=[pasta]) == []


WRAPPER = """---
name: gabinete-minutar
description: Use para minuta.
---

Leia integralmente a fonte canônica:

`02 - Magistratura/plugin-gabinete/skills/gabinete-minutar/SKILL.md`

Se a fonte canônica ou suas referências estiverem inacessíveis, registre o impedimento real e não prossiga somente com este wrapper.
"""


def test_wrapper_fino_aponta_skill_canonica(tmp_path):
    montar_plugin(tmp_path)
    pasta = tmp_path / "wrappers" / "gabinete-minutar"
    pasta.mkdir(parents=True)
    (pasta / "SKILL.md").write_text(WRAPPER, encoding="utf-8")
    assert verificar(tmp_path, wrappers=[pasta]) == []


def test_wrapper_sem_impedimento_real_falha(tmp_path):
    montar_plugin(tmp_path)
    pasta = tmp_path / "wrappers" / "gabinete-minutar"
    pasta.mkdir(parents=True)
    (pasta / "SKILL.md").write_text(WRAPPER.replace("impedimento real", "problema"), encoding="utf-8")
    assert verificar(tmp_path, wrappers=[pasta])


def test_candidato_real_passa_estrutura_e_integracao_explicita():
    raiz = Path(__file__).resolve().parent.parent
    candidato = Path(os.environ.get("GABINETE_TEST_VAULT", str(raiz.parents[1])))
    assert verificar(raiz) == []
    assert verificar(raiz, roteadores=roteadores_padrao(candidato),
                     wrappers=wrappers_padrao(candidato), vault=candidato) == []


def test_cli_confere_roteadores_no_vault_explicito(tmp_path, capsys):
    pacote = tmp_path / "pacote"
    montar_plugin(pacote)
    vault = tmp_path / "vault"
    area = vault / "02 - Magistratura" / "assessores-ia"
    for pasta in ("CÍVEL", "BLOCOS COMUNS", "_historico-modelos"):
        (area / pasta).mkdir(parents=True)
    (area / "AGENTS.md").touch()

    assert main([str(pacote), "--vault", str(vault), "--roteadores"]) == 1
    assert capsys.readouterr().out.splitlines()[0] == "CÍVEL: AGENTS.md ausente"
    assert roteadores_padrao(vault) == [area, area / "CÍVEL"]
