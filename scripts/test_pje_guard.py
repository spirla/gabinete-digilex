import json

import pytest

from pje_guard import GuardError, PjeGuard


def test_recusa_lock_da_semantica_anterior(tmp_path):
    (tmp_path / "_pje-session-lock.json").write_text(
        json.dumps({
            "schema_version": 1,
            "session_id": "sessao-antiga",
            "active_process": "sha256:processo-a",
        }) + "\n",
        encoding="utf-8",
    )

    with pytest.raises(GuardError, match="schema do lock PJe incompatível"):
        PjeGuard(tmp_path).status()


def test_processos_podem_coexistir_e_apenas_download_e_exclusivo(tmp_path):
    guard = PjeGuard(tmp_path)
    guard.acquire("sessao-a", item_cap=2)
    with pytest.raises(GuardError, match="outro operador"):
        guard.acquire("sessao-b", item_cap=2)

    guard.usage("sessao-a", weekly_remaining=75, five_hour_remaining=None, quota_429=False)
    first = guard.begin_process("sessao-a", "sha256:processo-a")
    assert first["status"] == "registered"

    guard.begin_download("sessao-a", "sha256:processo-a")
    second = guard.begin_process("sessao-a", "sha256:processo-b")
    assert second["status"] == "registered"
    with pytest.raises(GuardError, match="outro download"):
        guard.begin_download("sessao-a", "sha256:processo-b")
    guard.end_download("sessao-a", "sha256:processo-a")

    guard.begin_download("sessao-a", "sha256:processo-b")
    with pytest.raises(GuardError, match="download ativo"):
        guard.release("sessao-a")
    guard.end_process("sessao-a", "sha256:processo-a", "revisao-em-andamento")
    guard.end_download("sessao-a", "sha256:processo-b")
    guard.end_process("sessao-a", "sha256:processo-b", "aguarda-decisao")
    with pytest.raises(GuardError, match="limite de itens"):
        guard.begin_process("sessao-a", "sha256:processo-c")
    guard.release("sessao-a")


def test_download_e_mutacao_exigem_identidade_registrada(tmp_path):
    guard = PjeGuard(tmp_path)
    guard.acquire("sessao-a", item_cap=1, min_request_interval=0)

    with pytest.raises(GuardError, match="processo não registrado"):
        guard.begin_download("sessao-a", "sha256:processo-a")
    with pytest.raises(GuardError, match="processo não registrado"):
        guard.begin_mutation("sessao-a", "sha256:processo-a", "op-1")


def test_mutacao_incerta_bloqueia_ate_reconciliar(tmp_path):
    guard = PjeGuard(tmp_path)
    guard.acquire("sessao-a", item_cap=1, min_request_interval=0)
    guard.usage("sessao-a", weekly_remaining=75, five_hour_remaining=None, quota_429=False)
    guard.begin_process("sessao-a", "sha256:processo-a")
    guard.begin_mutation("sessao-a", "sha256:processo-a", "op-1")
    with pytest.raises(GuardError, match="já existe uma mutação"):
        guard.begin_mutation("sessao-a", "sha256:processo-a", "op-2")
    guard.finish_mutation("sessao-a", "op-1", "salvamento-incerto")
    with pytest.raises(GuardError, match="mutação pendente"):
        guard.end_process("sessao-a", "sha256:processo-a", "salvamento-incerto")
    guard.reconcile("sessao-a", "op-1", "nao-aplicado")
    with pytest.raises(GuardError, match="já tentado"):
        guard.begin_mutation("sessao-a", "sha256:processo-a", "op-1")
    guard.begin_mutation("sessao-a", "sha256:processo-a", "op-2")
    guard.finish_mutation("sessao-a", "op-2", "salvo-verificado")
    guard.end_process("sessao-a", "sha256:processo-a", "salvo-verificado")
    guard.release("sessao-a")


def test_backoff_limitado_somente_para_leitura_429_503(tmp_path):
    guard = PjeGuard(tmp_path)
    guard.acquire("sessao-a", item_cap=1)
    first = guard.read_failure("sessao-a", "acao-listar", "429", read_only=True)
    second = guard.read_failure(
        "sessao-a", "acao-listar", "429", read_only=True, retry_after=90
    )
    third = guard.read_failure("sessao-a", "acao-listar", "429", read_only=True)
    assert (first["status"], first["wait_seconds"]) == ("retry", 30)
    assert (second["status"], second["wait_seconds"]) == ("retry", 90)
    assert third["status"] == "stop"
    assert third["circuit"]["reason"] == "rate-429"

    other = PjeGuard(tmp_path / "other")
    other.acquire("sessao-b", item_cap=1)
    with pytest.raises(GuardError, match="só existe para operação de leitura"):
        other.read_failure("sessao-b", "acao-salvar", "503", read_only=False)

    cooldown = PjeGuard(tmp_path / "cooldown")
    cooldown.acquire("sessao-c", item_cap=1)
    cooldown.begin_process("sessao-c", "sha256:processo-a")
    cooldown.read_failure("sessao-c", "listar-fila", "429", read_only=True)
    early = cooldown.begin_read("sessao-c", "sha256:processo-a", "abrir-autos")
    assert early["status"] == "wait"
    assert early["reason"] == "rate-backoff"
    assert 0 < early["wait_seconds"] <= 30
    with pytest.raises(GuardError, match="cooldown de taxa"):
        cooldown.begin_mutation("sessao-c", "sha256:processo-a", "op-cedo")


def test_admissao_de_leitura_tem_espacamento_e_orcamento(tmp_path):
    guard = PjeGuard(tmp_path)
    guard.acquire(
        "sessao-a", item_cap=1, min_request_interval=2, max_operations_per_item=2
    )
    guard.begin_process("sessao-a", "sha256:processo-a")
    first = guard.begin_read("sessao-a", "sha256:processo-a", "abrir-autos")
    waiting = guard.begin_read("sessao-a", "sha256:processo-a", "abrir-documento")
    assert first["status"] == "allowed"
    assert waiting["status"] == "wait"
    assert 0 < waiting["wait_seconds"] <= 2
    assert waiting["interruptible"] is True

    state = json.loads((tmp_path / "_pje-session-lock.json").read_text())
    state["last_request_epoch"] = 0
    (tmp_path / "_pje-session-lock.json").write_text(json.dumps(state) + "\n")
    second = guard.begin_read("sessao-a", "sha256:processo-a", "abrir-documento")
    assert second["status"] == "allowed"
    with pytest.raises(GuardError, match="orçamento de operações"):
        guard.begin_read("sessao-a", "sha256:processo-a", "outra-requisicao")


def test_retomada_de_mutacao_em_andamento_falha_fechada(tmp_path):
    guard = PjeGuard(tmp_path)
    guard.acquire("sessao-a", item_cap=1, min_request_interval=0)
    guard.begin_process("sessao-a", "sha256:processo-a")
    guard.begin_mutation("sessao-a", "sha256:processo-a", "op-1")

    restarted = PjeGuard(tmp_path)
    resumed = restarted.acquire("sessao-a", item_cap=1)
    assert resumed["status"] == "blocked-in-progress"
    assert resumed["requires"] == "mark-uncertain-then-reconcile-read-only"
    assert restarted.status()["status"] == "blocked-in-progress"
    restarted.mark_uncertain("sessao-a", "op-1")
    assert restarted.status()["status"] == "blocked-uncertain"
    with pytest.raises(GuardError, match="somente leitura de reconciliação"):
        restarted.begin_read("sessao-a", "sha256:processo-a", "listar")
    reconciliation = restarted.begin_read(
        "sessao-a",
        "sha256:processo-a",
        "reabrir-documento",
        reconciliation_only=True,
        operation_id="op-1",
    )
    assert reconciliation["status"] == "allowed"
    assert reconciliation["remaining_operations"] == 9
    with pytest.raises(GuardError, match="não corresponde"):
        restarted.begin_read(
            "sessao-a",
            "sha256:processo-a",
            "outro-documento",
            reconciliation_only=True,
            operation_id="op-errada",
        )
    restarted.reconcile("sessao-a", "op-1", "nao-aplicado")
    restarted.end_process("sessao-a", "sha256:processo-a", "salvamento-incerto")
    restarted.release("sessao-a")


def test_reconciliacao_nao_fura_circuito_de_autenticacao(tmp_path):
    guard = PjeGuard(tmp_path)
    guard.acquire("sessao-a", item_cap=1, min_request_interval=0)
    guard.begin_process("sessao-a", "sha256:processo-a")
    guard.begin_mutation("sessao-a", "sha256:processo-a", "op-1")
    guard.read_failure("sessao-a", "reabrir", "auth", read_only=True)
    guard.mark_uncertain("sessao-a", "op-1")
    with pytest.raises(GuardError, match="autenticação ou taxa"):
        guard.begin_read(
            "sessao-a",
            "sha256:processo-a",
            "reabrir",
            reconciliation_only=True,
            operation_id="op-1",
        )


def test_uso_baixo_quota_e_janela_indisponivel(tmp_path):
    guard = PjeGuard(tmp_path)
    guard.acquire("sessao-a", item_cap=1)
    ok = guard.usage(
        "sessao-a", weekly_remaining=75, five_hour_remaining=None, quota_429=False
    )
    assert ok["allowed_new_work"] is True
    low = guard.usage(
        "sessao-a", weekly_remaining=10, five_hour_remaining=None, quota_429=False
    )
    assert low["allowed_new_work"] is False
    with pytest.raises(GuardError, match="uso ou quota"):
        guard.begin_process("sessao-a", "sha256:processo-a")

    events = [json.loads(line) for line in (tmp_path / "_pje-guard.jsonl").read_text().splitlines()]
    assert events[-1]["five_hour_remaining"] is None
