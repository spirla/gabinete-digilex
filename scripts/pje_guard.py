#!/usr/bin/env python3
"""Intertravamento local e orçamento operacional para sessões PJe.

O helper não acessa o PJe nem controla permissões do navegador. Ele materializa um lock
cooperativo, limita itens e tentativas e registra checkpoints sem dados dos autos.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterator, Optional


# A troca de `active_process` por `active_download` muda a semântica do estado
# persistido. Recuse locks da versão anterior em vez de interpretá-los como se
# já tivessem a exclusão restrita ao download.
SCHEMA_VERSION = 2
SESSION_FILE = "_pje-session-lock.json"
MUTEX_FILE = "_pje-guard-command.lock"
EVENTS_FILE = "_pje-guard.jsonl"
SAFE_ID = re.compile(r"^[A-Za-z0-9:._-]{1,160}$")
RETRY_DELAYS = (30, 60)


class GuardError(RuntimeError):
    """Recusa segura do intertravamento."""


def _now() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def _safe_id(value: str, label: str) -> str:
    if not SAFE_ID.fullmatch(value):
        raise GuardError(f"{label} inválido; use identificador opaco sem dado pessoal")
    return value


class PjeGuard:
    def __init__(self, state_dir: Path):
        self.state_dir = Path(state_dir).resolve()
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self.session_path = self.state_dir / SESSION_FILE
        self.mutex_path = self.state_dir / MUTEX_FILE
        self.events_path = self.state_dir / EVENTS_FILE

    @contextmanager
    def command_lock(self) -> Iterator[None]:
        try:
            fd = os.open(str(self.mutex_path), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError as error:
            raise GuardError(
                f"outro comando do guard está em curso: {self.mutex_path}"
            ) from error
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump({"pid": os.getpid(), "created_at": _now()}, handle)
                handle.write("\n")
            yield
        finally:
            try:
                self.mutex_path.unlink()
            except FileNotFoundError:
                pass

    def _load(self) -> Dict[str, Any]:
        try:
            data = json.loads(self.session_path.read_text(encoding="utf-8"))
        except FileNotFoundError as error:
            raise GuardError("sessão PJe sem lock; execute acquire") from error
        except json.JSONDecodeError as error:
            raise GuardError("lock PJe corrompido; não sobrescreva, reconcilie") from error
        if not isinstance(data, dict) or data.get("schema_version") != SCHEMA_VERSION:
            raise GuardError("schema do lock PJe incompatível")
        return data

    def _save(self, state: Dict[str, Any]) -> None:
        fd, temporary = tempfile.mkstemp(prefix=".pje-guard-", dir=str(self.state_dir))
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump(state, handle, ensure_ascii=False, sort_keys=True)
                handle.write("\n")
                handle.flush()
                os.fsync(handle.fileno())
            os.chmod(temporary, 0o600)
            os.replace(temporary, self.session_path)
        finally:
            try:
                Path(temporary).unlink()
            except FileNotFoundError:
                pass

    def _event(self, state: Dict[str, Any], event_type: str, **fields: Any) -> None:
        event = {
            "schema_version": SCHEMA_VERSION,
            "recorded_at": _now(),
            "session_id": state["session_id"],
            "event_type": event_type,
        }
        event.update(fields)
        with self.events_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(event, ensure_ascii=False, sort_keys=True) + "\n")

    @staticmethod
    def _require_session(state: Dict[str, Any], session_id: str) -> None:
        if state.get("session_id") != session_id:
            raise GuardError("lock pertence a outra sessão; não assuma o navegador")

    @staticmethod
    def _usage_allows_work(state: Dict[str, Any]) -> bool:
        usage = state.get("usage", {})
        if usage.get("quota_429"):
            return False
        available = [usage.get("weekly_remaining"), usage.get("five_hour_remaining")]
        return all(value is None or value > 10 for value in available)

    @staticmethod
    def _resume_status(state: Dict[str, Any]) -> Dict[str, Any]:
        mutation = state.get("mutation")
        if mutation and mutation.get("status") == "in-progress":
            return {
                "status": "blocked-in-progress",
                "requires": "mark-uncertain-then-reconcile-read-only",
                "state": state,
            }
        if mutation and mutation.get("status") == "salvamento-incerto":
            return {
                "status": "blocked-uncertain",
                "requires": "reconcile-read-only",
                "state": state,
            }
        return {"status": "held", "state": state}

    def acquire(
        self,
        session_id: str,
        item_cap: int,
        min_request_interval: float = 2.0,
        max_operations_per_item: int = 300,
    ) -> Dict[str, Any]:
        session_id = _safe_id(session_id, "session_id")
        if item_cap < 1:
            raise GuardError("item_cap deve ser positivo")
        if min_request_interval < 0:
            raise GuardError("min_request_interval não pode ser negativo")
        if max_operations_per_item < 1:
            raise GuardError("max_operations_per_item deve ser positivo")
        with self.command_lock():
            if self.session_path.exists():
                state = self._load()
                if state.get("session_id") == session_id:
                    resumed = self._resume_status(state)
                    if resumed["status"] == "held":
                        resumed["status"] = "already-held"
                    return resumed
                raise GuardError("outro operador já detém a sessão PJe")
            state: Dict[str, Any] = {
                "schema_version": SCHEMA_VERSION,
                "session_id": session_id,
                "acquired_at": _now(),
                "item_cap": item_cap,
                "started_processes": [],
                "active_download": None,
                "mutation": None,
                "mutation_operations": [],
                "write_blocked_processes": [],
                "read_failures": {},
                "request_policy": {
                    "min_interval_seconds": min_request_interval,
                    "max_operations_per_item": max_operations_per_item,
                },
                "request_counts": {},
                "reconciliation_read_counts": {},
                "last_request_epoch": None,
                "rate_blocked_until_epoch": None,
                "circuit": None,
                "usage": {
                    "weekly_remaining": None,
                    "five_hour_remaining": None,
                    "quota_429": False,
                },
            }
            flags = os.O_CREAT | os.O_EXCL | os.O_WRONLY
            try:
                fd = os.open(str(self.session_path), flags, 0o600)
            except FileExistsError as error:
                raise GuardError("corrida ao adquirir lock; outra sessão venceu") from error
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump(state, handle, ensure_ascii=False, sort_keys=True)
                handle.write("\n")
            self._event(state, "session-acquired", item_cap=item_cap)
            return {"status": "acquired", "state": state}

    def usage(
        self,
        session_id: str,
        weekly_remaining: Optional[float],
        five_hour_remaining: Optional[float],
        quota_429: bool,
    ) -> Dict[str, Any]:
        with self.command_lock():
            state = self._load()
            self._require_session(state, session_id)
            for value in (weekly_remaining, five_hour_remaining):
                if value is not None and not 0 <= value <= 100:
                    raise GuardError("percentual de uso deve ficar entre 0 e 100")
            state["usage"] = {
                "weekly_remaining": weekly_remaining,
                "five_hour_remaining": five_hour_remaining,
                "quota_429": quota_429,
            }
            allowed = self._usage_allows_work(state)
            self._save(state)
            self._event(state, "usage-checkpoint", allowed_new_work=allowed, **state["usage"])
            return {"status": "recorded", "allowed_new_work": allowed, "usage": state["usage"]}

    def begin_process(self, session_id: str, process_key: str) -> Dict[str, Any]:
        process_key = _safe_id(process_key, "process_key")
        with self.command_lock():
            state = self._load()
            self._require_session(state, session_id)
            if state.get("circuit"):
                raise GuardError("circuito aberto; registre checkpoint e pare")
            if not self._usage_allows_work(state):
                raise GuardError("uso ou quota impede iniciar novo item")
            started = state["started_processes"]
            if process_key in started:
                return {"status": "already-registered", "process_key": process_key}
            if len(started) >= state["item_cap"]:
                raise GuardError("limite de itens desta execução atingido; deixe novos para o próximo lote")
            started.append(process_key)
            self._save(state)
            self._event(state, "process-registered", process_key=process_key)
            return {"status": "registered", "process_key": process_key, "started": len(started)}

    def end_process(self, session_id: str, process_key: str, final_state: str) -> Dict[str, Any]:
        process_key = _safe_id(process_key, "process_key")
        final_state = _safe_id(final_state, "final_state")
        with self.command_lock():
            state = self._load()
            self._require_session(state, session_id)
            self._require_registered_process(state, process_key)
            if state.get("active_download") == process_key:
                raise GuardError("download do processo ainda está em andamento")
            mutation = state.get("mutation")
            if mutation and mutation.get("process_key") == process_key:
                raise GuardError("mutação pendente; conclua ou reconcilie antes do checkpoint")
            self._save(state)
            self._event(state, "process-ended", process_key=process_key, final_state=final_state)
            return {"status": "checkpointed", "process_key": process_key, "final_state": final_state}

    @staticmethod
    def _require_registered_process(state: Dict[str, Any], process_key: str) -> None:
        if process_key not in state.get("started_processes", []):
            raise GuardError("processo não registrado; execute begin-process")

    def begin_download(self, session_id: str, process_key: str) -> Dict[str, Any]:
        process_key = _safe_id(process_key, "process_key")
        with self.command_lock():
            state = self._load()
            self._require_session(state, session_id)
            self._require_registered_process(state, process_key)
            if state.get("circuit"):
                raise GuardError("circuito aberto; download proibido")
            active = state.get("active_download")
            if active:
                if active == process_key:
                    return {"status": "already-active", "process_key": process_key}
                raise GuardError("outro download está em andamento")
            state["active_download"] = process_key
            self._save(state)
            self._event(state, "download-begun", process_key=process_key)
            return {"status": "download-active", "process_key": process_key}

    def end_download(self, session_id: str, process_key: str) -> Dict[str, Any]:
        process_key = _safe_id(process_key, "process_key")
        with self.command_lock():
            state = self._load()
            self._require_session(state, session_id)
            if state.get("active_download") != process_key:
                raise GuardError("download não pertence ao processo informado")
            state["active_download"] = None
            self._save(state)
            self._event(state, "download-ended", process_key=process_key)
            return {"status": "download-finished", "process_key": process_key}

    def begin_mutation(
        self, session_id: str, process_key: str, operation_id: str
    ) -> Dict[str, Any]:
        process_key = _safe_id(process_key, "process_key")
        operation_id = _safe_id(operation_id, "operation_id")
        with self.command_lock():
            state = self._load()
            self._require_session(state, session_id)
            if state.get("circuit"):
                raise GuardError("circuito aberto; mutação proibida")
            blocked_until = state.get("rate_blocked_until_epoch")
            if blocked_until and time.time() < float(blocked_until):
                wait = round(float(blocked_until) - time.time(), 3)
                raise GuardError(f"cooldown de taxa ativo; aguarde {wait} segundos")
            if not self._usage_allows_work(state):
                raise GuardError("uso ou quota impede iniciar mutação")
            self._require_registered_process(state, process_key)
            if process_key in state.get("write_blocked_processes", []):
                raise GuardError("escrita bloqueada para este processo nesta sessão")
            if state.get("mutation"):
                raise GuardError("já existe uma mutação em andamento")
            if operation_id in state["mutation_operations"]:
                raise GuardError("operation_id já tentado; mutação não admite repetição")
            count = int(state["request_counts"].get(process_key, 0))
            maximum = int(state["request_policy"]["max_operations_per_item"])
            if count >= maximum:
                raise GuardError("orçamento de operações PJe deste item esgotado")
            state["request_counts"][process_key] = count + 1
            state["last_request_epoch"] = time.time()
            state["mutation_operations"].append(operation_id)
            state["mutation"] = {
                "operation_id": operation_id,
                "process_key": process_key,
                "started_at": _now(),
                "status": "in-progress",
            }
            self._save(state)
            self._event(
                state, "mutation-begun", process_key=process_key, operation_id=operation_id
            )
            return {"status": "mutation-in-progress", "operation_id": operation_id}

    def begin_read(
        self,
        session_id: str,
        process_key: str,
        action_id: str,
        reconciliation_only: bool = False,
        operation_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        process_key = _safe_id(process_key, "process_key")
        action_id = _safe_id(action_id, "action_id")
        if operation_id is not None:
            operation_id = _safe_id(operation_id, "operation_id")
        with self.command_lock():
            state = self._load()
            self._require_session(state, session_id)
            self._require_registered_process(state, process_key)
            circuit = state.get("circuit")
            if circuit and circuit.get("reason") != "salvamento-incerto":
                raise GuardError("circuito de autenticação ou taxa não admite leitura remota")
            blocked_until = state.get("rate_blocked_until_epoch")
            if blocked_until and time.time() < float(blocked_until):
                return {
                    "status": "wait",
                    "reason": "rate-backoff",
                    "wait_seconds": round(float(blocked_until) - time.time(), 3),
                    "interruptible": True,
                }
            if reconciliation_only:
                mutation = state.get("mutation")
                if (
                    not mutation
                    or mutation.get("status") != "salvamento-incerto"
                    or mutation.get("process_key") != process_key
                    or mutation.get("operation_id") != operation_id
                ):
                    raise GuardError("leitura de reconciliação não corresponde à mutação incerta")
                counters = state["reconciliation_read_counts"]
                counter_key = operation_id
                maximum = 10
            else:
                if circuit:
                    raise GuardError("circuito aberto; leitura remota não admitida")
                mutation = state.get("mutation")
                if mutation and mutation.get("status") == "salvamento-incerto":
                    raise GuardError("mutação incerta admite somente leitura de reconciliação")
                counters = state["request_counts"]
                counter_key = process_key
                maximum = int(state["request_policy"]["max_operations_per_item"])
            count = int(counters.get(counter_key, 0))
            if count >= maximum:
                raise GuardError("orçamento de operações PJe desta finalidade esgotado")
            now = time.time()
            last = state.get("last_request_epoch")
            minimum = float(state["request_policy"]["min_interval_seconds"])
            remaining = 0.0 if last is None else max(0.0, minimum - (now - float(last)))
            if remaining > 0:
                return {
                    "status": "wait",
                    "wait_seconds": round(remaining, 3),
                    "interruptible": True,
                }
            counters[counter_key] = count + 1
            state["last_request_epoch"] = now
            self._save(state)
            self._event(
                state,
                "remote-read-admitted",
                process_key=process_key,
                action_id=action_id,
                operation_number=count + 1,
                reconciliation_only=reconciliation_only,
            )
            return {
                "status": "allowed",
                "operation_number": count + 1,
                "remaining_operations": maximum - count - 1,
            }

    def finish_mutation(
        self, session_id: str, operation_id: str, result: str
    ) -> Dict[str, Any]:
        operation_id = _safe_id(operation_id, "operation_id")
        allowed = {"salvo-verificado", "nao-aplicado", "salvamento-incerto"}
        if result not in allowed:
            raise GuardError("resultado de mutação inválido")
        with self.command_lock():
            state = self._load()
            self._require_session(state, session_id)
            mutation = state.get("mutation")
            if not mutation or mutation.get("operation_id") != operation_id:
                raise GuardError("mutação não corresponde à operação em andamento")
            process_key = mutation["process_key"]
            if result == "salvamento-incerto":
                mutation["status"] = result
            else:
                state["mutation"] = None
            self._save(state)
            self._event(
                state,
                "mutation-finished",
                process_key=process_key,
                operation_id=operation_id,
                result=result,
            )
            return {"status": result, "requires_reconciliation": result == "salvamento-incerto"}

    def mark_uncertain(self, session_id: str, operation_id: str) -> Dict[str, Any]:
        operation_id = _safe_id(operation_id, "operation_id")
        with self.command_lock():
            state = self._load()
            self._require_session(state, session_id)
            mutation = state.get("mutation")
            if not mutation or mutation.get("operation_id") != operation_id:
                raise GuardError("mutação em andamento não corresponde à operação")
            if mutation.get("status") != "in-progress":
                raise GuardError("mark-uncertain exige mutação ainda em andamento")
            mutation["status"] = "salvamento-incerto"
            self._save(state)
            self._event(
                state,
                "mutation-marked-uncertain",
                process_key=mutation["process_key"],
                operation_id=operation_id,
            )
            return {"status": "salvamento-incerto", "requires_reconciliation": True}

    def reconcile(self, session_id: str, operation_id: str, result: str) -> Dict[str, Any]:
        operation_id = _safe_id(operation_id, "operation_id")
        allowed = {"salvo-verificado", "nao-aplicado", "versao-divergente"}
        if result not in allowed:
            raise GuardError("resultado de reconciliação inválido")
        with self.command_lock():
            state = self._load()
            self._require_session(state, session_id)
            mutation = state.get("mutation")
            if not mutation or mutation.get("operation_id") != operation_id:
                raise GuardError("não há salvamento incerto correspondente")
            if mutation.get("status") != "salvamento-incerto":
                raise GuardError("reconciliação só se aplica a salvamento incerto")
            process_key = mutation["process_key"]
            state["mutation"] = None
            if result == "versao-divergente":
                if process_key not in state["write_blocked_processes"]:
                    state["write_blocked_processes"].append(process_key)
            if (state.get("circuit") or {}).get("reason") == "salvamento-incerto":
                state["circuit"] = None
            self._save(state)
            self._event(
                state,
                "mutation-reconciled",
                process_key=process_key,
                operation_id=operation_id,
                result=result,
            )
            return {"status": "reconciled", "result": result, "write_blocked": result == "versao-divergente"}

    def read_failure(
        self,
        session_id: str,
        action_id: str,
        kind: str,
        read_only: bool,
        retry_after: Optional[float] = None,
    ) -> Dict[str, Any]:
        action_id = _safe_id(action_id, "action_id")
        if kind not in {"429", "503", "auth", "other"}:
            raise GuardError("tipo de falha de leitura inválido")
        if retry_after is not None and retry_after < 0:
            raise GuardError("retry_after não pode ser negativo")
        with self.command_lock():
            state = self._load()
            self._require_session(state, session_id)
            failures = state["read_failures"]
            count = int(failures.get(action_id, 0)) + 1
            failures[action_id] = count
            retry = False
            wait_seconds = 0
            if kind in {"429", "503"}:
                if not read_only:
                    raise GuardError("backoff só existe para operação de leitura")
                if count <= len(RETRY_DELAYS):
                    retry = True
                    wait_seconds = max(RETRY_DELAYS[count - 1], retry_after or 0)
                    state["rate_blocked_until_epoch"] = time.time() + wait_seconds
                else:
                    state["circuit"] = {
                        "reason": f"rate-{kind}",
                        "scope": "session",
                        "opened_at": _now(),
                    }
            elif kind == "auth":
                state["circuit"] = {
                    "reason": "authentication",
                    "scope": "session",
                    "opened_at": _now(),
                }
            elif count >= 2:
                state["circuit"] = {
                    "reason": "repeated-read-error",
                    "scope": "session",
                    "opened_at": _now(),
                }
            self._save(state)
            self._event(
                state,
                "read-failure",
                action_id=action_id,
                kind=kind,
                count=count,
                retry=retry,
                wait_seconds=wait_seconds,
            )
            return {
                "status": "retry" if retry else "stop",
                "count": count,
                "wait_seconds": wait_seconds,
                "circuit": state.get("circuit"),
            }

    def read_success(self, session_id: str, action_id: str) -> Dict[str, Any]:
        action_id = _safe_id(action_id, "action_id")
        with self.command_lock():
            state = self._load()
            self._require_session(state, session_id)
            state["read_failures"].pop(action_id, None)
            self._save(state)
            self._event(state, "read-success", action_id=action_id)
            return {"status": "recorded", "action_id": action_id}

    def release(self, session_id: str) -> Dict[str, Any]:
        with self.command_lock():
            state = self._load()
            self._require_session(state, session_id)
            if state.get("mutation"):
                raise GuardError("mutação pendente; lock permanece até reconciliação")
            if state.get("active_download"):
                raise GuardError("download ativo; encerre-o antes de liberar")
            self._event(state, "session-released", circuit=state.get("circuit"))
            self.session_path.unlink()
            return {"status": "released", "session_id": session_id}

    def status(self) -> Dict[str, Any]:
        with self.command_lock():
            return self._resume_status(self._load())


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Controla concorrência e orçamento da sessão PJe.")
    parser.add_argument("--state-dir", required=True, type=Path)
    sub = parser.add_subparsers(dest="command", required=True)

    acquire = sub.add_parser("acquire")
    acquire.add_argument("--session-id", required=True)
    acquire.add_argument("--item-cap", required=True, type=int)
    acquire.add_argument("--min-request-interval", type=float, default=2.0)
    acquire.add_argument("--max-operations-per-item", type=int, default=300)

    usage = sub.add_parser("usage")
    usage.add_argument("--session-id", required=True)
    usage.add_argument("--weekly-remaining", type=float)
    usage.add_argument("--five-hour-remaining", type=float)
    usage.add_argument("--quota-429", action="store_true")

    begin = sub.add_parser("begin-process")
    begin.add_argument("--session-id", required=True)
    begin.add_argument("--process-key", required=True)

    end = sub.add_parser("end-process")
    end.add_argument("--session-id", required=True)
    end.add_argument("--process-key", required=True)
    end.add_argument("--final-state", required=True)

    download = sub.add_parser("begin-download")
    download.add_argument("--session-id", required=True)
    download.add_argument("--process-key", required=True)

    download_end = sub.add_parser("end-download")
    download_end.add_argument("--session-id", required=True)
    download_end.add_argument("--process-key", required=True)

    mutation = sub.add_parser("begin-mutation")
    mutation.add_argument("--session-id", required=True)
    mutation.add_argument("--process-key", required=True)
    mutation.add_argument("--operation-id", required=True)

    read = sub.add_parser("begin-read")
    read.add_argument("--session-id", required=True)
    read.add_argument("--process-key", required=True)
    read.add_argument("--action-id", required=True)
    read.add_argument("--reconciliation-only", action="store_true")
    read.add_argument("--operation-id")

    finish = sub.add_parser("finish-mutation")
    finish.add_argument("--session-id", required=True)
    finish.add_argument("--operation-id", required=True)
    finish.add_argument(
        "--result", required=True,
        choices=("salvo-verificado", "nao-aplicado", "salvamento-incerto"),
    )

    uncertain = sub.add_parser("mark-uncertain")
    uncertain.add_argument("--session-id", required=True)
    uncertain.add_argument("--operation-id", required=True)

    reconcile = sub.add_parser("reconcile")
    reconcile.add_argument("--session-id", required=True)
    reconcile.add_argument("--operation-id", required=True)
    reconcile.add_argument(
        "--result", required=True,
        choices=("salvo-verificado", "nao-aplicado", "versao-divergente"),
    )

    failure = sub.add_parser("read-failure")
    failure.add_argument("--session-id", required=True)
    failure.add_argument("--action-id", required=True)
    failure.add_argument("--kind", required=True, choices=("429", "503", "auth", "other"))
    failure.add_argument("--read-only", action="store_true")
    failure.add_argument("--retry-after", type=float)

    success = sub.add_parser("read-success")
    success.add_argument("--session-id", required=True)
    success.add_argument("--action-id", required=True)

    release = sub.add_parser("release")
    release.add_argument("--session-id", required=True)
    sub.add_parser("status")
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    args = _parser().parse_args(sys.argv[1:] if argv is None else argv)
    guard = PjeGuard(args.state_dir)
    try:
        if args.command == "acquire":
            result = guard.acquire(
                args.session_id,
                args.item_cap,
                args.min_request_interval,
                args.max_operations_per_item,
            )
        elif args.command == "usage":
            result = guard.usage(
                args.session_id, args.weekly_remaining, args.five_hour_remaining, args.quota_429
            )
        elif args.command == "begin-process":
            result = guard.begin_process(args.session_id, args.process_key)
        elif args.command == "end-process":
            result = guard.end_process(args.session_id, args.process_key, args.final_state)
        elif args.command == "begin-download":
            result = guard.begin_download(args.session_id, args.process_key)
        elif args.command == "end-download":
            result = guard.end_download(args.session_id, args.process_key)
        elif args.command == "begin-mutation":
            result = guard.begin_mutation(args.session_id, args.process_key, args.operation_id)
        elif args.command == "begin-read":
            result = guard.begin_read(
                args.session_id,
                args.process_key,
                args.action_id,
                args.reconciliation_only,
                args.operation_id,
            )
        elif args.command == "finish-mutation":
            result = guard.finish_mutation(args.session_id, args.operation_id, args.result)
        elif args.command == "mark-uncertain":
            result = guard.mark_uncertain(args.session_id, args.operation_id)
        elif args.command == "reconcile":
            result = guard.reconcile(args.session_id, args.operation_id, args.result)
        elif args.command == "read-failure":
            result = guard.read_failure(
                args.session_id,
                args.action_id,
                args.kind,
                args.read_only,
                args.retry_after,
            )
        elif args.command == "read-success":
            result = guard.read_success(args.session_id, args.action_id)
        elif args.command == "release":
            result = guard.release(args.session_id)
        else:
            result = guard.status()
    except GuardError as error:
        print(json.dumps({"status": "blocked", "reason": str(error)}, ensure_ascii=False))
        return 2
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
