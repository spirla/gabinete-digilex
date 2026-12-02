import hashlib
import json
from pathlib import Path

import pytest

from build_distribution import DistributionError, build_distributions, main


TARGETS = ("codex", "claude", "cursor", "antigravity")


def _write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _manifest() -> str:
    return json.dumps({
        "name": "gabinete-digilex",
        "version": "1.4.23",
        "description": "Plugin de teste.",
    })


def montar_fonte(tmp_path: Path) -> tuple[Path, Path]:
    fonte = tmp_path / "plugin-gabinete"
    _write(fonte / "skills/gabinete-teste/SKILL.md", (
        "---\nname: gabinete-teste\ndescription: Skill sintética.\n---\n\n"
        "Leia `../../referencias/nucleo.md` e `../../referencias/ambiente.md`.\n"
    ))
    _write(fonte / "referencias/nucleo.md", "# Núcleo\n")
    _write(fonte / "referencias/ambiente.md", "# Ambiente portátil\n")
    _write(fonte / "scripts/runtime.py", "print('runtime')\n")
    _write(fonte / "scripts/test_runtime.py", "raise AssertionError('não distribuir')\n")
    _write(fonte / "referencias/_historico.md", "não distribuir\n")
    _write(fonte / ".pytest_cache/nodeids", "não distribuir\n")
    for alvo in TARGETS:
        _write(fonte / f".{alvo}-plugin/plugin.json", _manifest())
        _write(fonte / f"adapters/{alvo}.md", f"# Ambiente — {alvo}\n")
    _write(fonte / ".claude-plugin/marketplace.json", json.dumps({
        "name": "gabinete-digilex",
        "plugins": [{"name": "gabinete-digilex", "version": "1.4.23"}],
    }))
    inventario = tmp_path / "runtime-inventory.json"
    inventario.write_text(json.dumps({
        "schema_version": 1,
        "package_name": "gabinete-digilex",
        "plugin_version": "1.4.23",
        "common_runtime_files": [
            "skills/gabinete-teste/SKILL.md",
            "referencias/nucleo.md",
            "scripts/runtime.py",
        ],
        "targets": {
            alvo: {
                "manifest_source": f".{alvo}-plugin/plugin.json",
                "manifest_destination": "plugin.json" if alvo == "antigravity" else f".{alvo}-plugin/plugin.json",
                "adapter_source": f"adapters/{alvo}.md",
                "adapter_destination": "referencias/ambiente.md",
                "additional_files": ([{
                    "source": ".claude-plugin/marketplace.json",
                    "destination": ".claude-plugin/marketplace.json",
                }] if alvo == "claude" else []),
            }
            for alvo in TARGETS
        },
        "source_exclusions": {
            "prefixes": [".pytest_cache/", "scripts/test_"],
            "files": ["referencias/_historico.md", "referencias/ambiente.md"],
        },
    }, indent=2), encoding="utf-8")
    return fonte, inventario


def test_constroi_quatro_pacotes_com_um_manifesto_e_adaptador_por_host(tmp_path):
    fonte, inventario = montar_fonte(tmp_path)
    saida = tmp_path / "dist"

    contagens = build_distributions(fonte, inventario, saida, TARGETS)

    assert set(contagens) == set(TARGETS)
    for alvo in TARGETS:
        pacote = saida / alvo / "gabinete-digilex"
        manifests = sorted(pacote.glob(".*-plugin/plugin.json"))
        assert [p.parent.name for p in manifests] == ([] if alvo == "antigravity" else [f".{alvo}-plugin"])
        assert (pacote / "plugin.json").exists() == (alvo == "antigravity")
        assert alvo in (pacote / "referencias/ambiente.md").read_text(encoding="utf-8")
        assert not list(pacote.rglob("test_*.py"))
        assert not (pacote / "referencias/_historico.md").exists()
        assert not (pacote / ".pytest_cache").exists()


def test_recibo_externo_cobre_todos_os_arquivos_sem_autorreferencia(tmp_path):
    fonte, inventario = montar_fonte(tmp_path)
    saida = tmp_path / "dist"
    build_distributions(fonte, inventario, saida, TARGETS)

    for alvo in TARGETS:
        pacote = saida / alvo / "gabinete-digilex"
        recibo_path = saida / "receipts" / f"{alvo}.json"
        recibo = json.loads(recibo_path.read_text(encoding="utf-8"))
        esperados = {
            p.relative_to(pacote).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(pacote.rglob("*")) if p.is_file()
        }
        assert recibo["files"] == esperados
        assert not (pacote / recibo_path.name).exists()
        assert recibo["plugin_version"] == "1.4.23"


def test_build_e_recibos_sao_deterministicos(tmp_path):
    fonte, inventario = montar_fonte(tmp_path)
    primeira, segunda = tmp_path / "dist-a", tmp_path / "dist-b"
    build_distributions(fonte, inventario, primeira, TARGETS)
    build_distributions(fonte, inventario, segunda, TARGETS)

    for alvo in TARGETS:
        assert (primeira / "receipts" / f"{alvo}.json").read_bytes() == (
            segunda / "receipts" / f"{alvo}.json").read_bytes()


@pytest.mark.parametrize("relativo", ["nota-nova.md", "assets/novo.bin"])
def test_falha_fechado_para_arquivo_nao_classificado(tmp_path, relativo):
    fonte, inventario = montar_fonte(tmp_path)
    _write(fonte / relativo, "novo\n")
    with pytest.raises(DistributionError, match="não classificado"):
        build_distributions(fonte, inventario, tmp_path / "dist", TARGETS)


def test_rejeita_arquivo_privado_mesmo_em_prefixo_excluido(tmp_path):
    fonte, inventario = montar_fonte(tmp_path)
    _write(fonte / ".pytest_cache/.env", "SEGREDO=x\n")
    with pytest.raises(DistributionError, match="privado"):
        build_distributions(fonte, inventario, tmp_path / "dist", TARGETS)


def test_rejeita_symlink_na_fonte(tmp_path):
    fonte, inventario = montar_fonte(tmp_path)
    (fonte / "scripts/link.py").symlink_to(fonte / "scripts/runtime.py")
    with pytest.raises(DistributionError, match="link simbólico"):
        build_distributions(fonte, inventario, tmp_path / "dist", TARGETS)


def test_rejeita_traversal_no_inventario(tmp_path):
    fonte, inventario = montar_fonte(tmp_path)
    dados = json.loads(inventario.read_text(encoding="utf-8"))
    dados["common_runtime_files"].append("../fora.md")
    inventario.write_text(json.dumps(dados), encoding="utf-8")
    with pytest.raises(DistributionError, match="inseguro"):
        build_distributions(fonte, inventario, tmp_path / "dist", TARGETS)


def test_rejeita_destinos_duplicados(tmp_path):
    fonte, inventario = montar_fonte(tmp_path)
    dados = json.loads(inventario.read_text(encoding="utf-8"))
    dados["targets"]["codex"]["additional_files"] = [{
        "source": "referencias/nucleo.md",
        "destination": "referencias/ambiente.md",
    }]
    inventario.write_text(json.dumps(dados), encoding="utf-8")
    with pytest.raises(DistributionError, match="sobrescrever"):
        build_distributions(fonte, inventario, tmp_path / "dist", ("codex",))


def test_rejeita_marketplace_claude_com_versao_divergente(tmp_path):
    fonte, inventario = montar_fonte(tmp_path)
    marketplace = fonte / ".claude-plugin/marketplace.json"
    dados = json.loads(marketplace.read_text(encoding="utf-8"))
    dados["plugins"][0]["version"] = "1.1.2"
    marketplace.write_text(json.dumps(dados), encoding="utf-8")
    with pytest.raises(DistributionError, match="marketplace Claude diverge"):
        build_distributions(fonte, inventario, tmp_path / "dist", ("claude",))


def test_nao_sobrescreve_saida_existente(tmp_path):
    fonte, inventario = montar_fonte(tmp_path)
    saida = tmp_path / "dist"
    saida.mkdir()
    with pytest.raises(DistributionError, match="já existe"):
        build_distributions(fonte, inventario, saida, TARGETS)


def test_rejeita_nome_de_alvo_capaz_de_escapar_da_saida(tmp_path):
    fonte, inventario = montar_fonte(tmp_path)
    dados = json.loads(inventario.read_text(encoding="utf-8"))
    dados["targets"]["../fora"] = dados["targets"].pop("cursor")
    inventario.write_text(json.dumps(dados), encoding="utf-8")
    with pytest.raises(DistributionError, match="codex, claude, cursor e antigravity"):
        build_distributions(fonte, inventario, tmp_path / "dist", ("codex",))


def test_rejeita_alvo_solicitado_fora_do_conjunto_fixo(tmp_path):
    fonte, inventario = montar_fonte(tmp_path)
    with pytest.raises(DistributionError, match="alvo incompatível"):
        build_distributions(fonte, inventario, tmp_path / "dist", ("../fora",))


def test_main_constroi_todos_os_alvos_por_padrao(tmp_path, capsys):
    fonte, inventario = montar_fonte(tmp_path)
    saida = tmp_path / "dist"
    assert main([
        "--source-root", str(fonte),
        "--inventory", str(inventario),
        "--output-dir", str(saida),
    ]) == 0
    assert all((saida / alvo / "gabinete-digilex").is_dir() for alvo in TARGETS)
    assert "codex" in capsys.readouterr().out
