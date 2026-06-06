"""Worker-side network participation logic."""

from __future__ import annotations

from src.network.manager import elect_manager
from src.network.shared_state import LocalSharedState
from src.runtime.launcher import run_job


def publish_availability(state: LocalSharedState, worker_id: str) -> dict:
    return state.update_worker(worker_id, status="available", assigned_job=None)


def maybe_take_manager_role(state: LocalSharedState, worker_id: str, stale_after_seconds: int = 300) -> str | None:
    return elect_manager(state, worker_id, stale_after_seconds=stale_after_seconds)


def execute_assigned_job(state: LocalSharedState, worker_id: str) -> dict | None:
    assigned = state.get_assigned_job(worker_id)
    if assigned is None:
        publish_availability(state, worker_id)
        return None
    result = run_job(assigned["job_name"], assigned.get("payload", {}))
    return state.complete_job(worker_id, result)
