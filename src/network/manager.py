"""Manager heartbeat, election, and dispatch logic."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from src.network.shared_state import LocalSharedState


def _parse_timestamp(value: str) -> datetime:
    return datetime.fromisoformat(value)


def manager_is_stale(state: LocalSharedState, stale_after_seconds: int = 300) -> bool:
    heartbeat = state.get_manager_heartbeat()
    if heartbeat is None:
        return True
    reported_at = _parse_timestamp(heartbeat["reported_at"])
    return datetime.now(timezone.utc) - reported_at > timedelta(seconds=stale_after_seconds)


def elect_manager(state: LocalSharedState, worker_id: str, stale_after_seconds: int = 300) -> str | None:
    if not manager_is_stale(state, stale_after_seconds=stale_after_seconds):
        heartbeat = state.get_manager_heartbeat()
        return None if heartbeat is None else str(heartbeat["manager_id"])
    applicants = state.add_applicant(worker_id)
    elected = applicants[0]
    if elected == worker_id:
        state.write_manager_heartbeat(worker_id)
        state.clear_applicants()
        return worker_id
    return None


def refresh_manager_heartbeat(state: LocalSharedState, manager_id: str) -> dict:
    return state.write_manager_heartbeat(manager_id)


def assign_jobs(state: LocalSharedState) -> list[dict]:
    assignments: list[dict] = []
    queued_jobs = state.list_queued_jobs()
    workers = state.list_workers()
    available_workers = [worker for worker in workers if worker["status"] == "available"]
    for job, worker in zip(queued_jobs, available_workers):
        assignments.append(state.assign_job(worker["worker_id"], job["job_name"]))
    return assignments
