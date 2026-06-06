"""Small end-to-end demo for the reconstructed HSN network."""

from __future__ import annotations

import shutil
import tempfile
from pathlib import Path

from src.network.manager import assign_jobs, refresh_manager_heartbeat
from src.network.registry import register_worker
from src.network.shared_state import LocalSharedState
from src.network.worker import execute_assigned_job, maybe_take_manager_role


def build_demo_snapshot() -> dict:
    temp_root = Path(tempfile.mkdtemp(prefix="hsn-demo-"))
    try:
        state = LocalSharedState(temp_root / "state")
        identities = temp_root / "identities"
        alpha = register_worker(state, identities / "alpha.txt", "alpha")
        beta = register_worker(state, identities / "beta.txt", "beta")
        elected = maybe_take_manager_role(state, alpha["worker_id"], stale_after_seconds=0)
        if elected is not None:
            refresh_manager_heartbeat(state, elected)
        state.queue_job("example_job", {"message": "compile field summary"})
        state.queue_job("health_check", {"target": "shared-state"})
        assignments = assign_jobs(state)
        completions = [
            execute_assigned_job(state, alpha["worker_id"]),
            execute_assigned_job(state, beta["worker_id"]),
        ]
        return {
            "manager_id": elected,
            "workers": state.list_workers(),
            "assignments": assignments,
            "completions": [completion for completion in completions if completion is not None],
            "queued_jobs": state.list_queued_jobs(),
        }
    finally:
        shutil.rmtree(temp_root, ignore_errors=True)


def main() -> None:
    snapshot = build_demo_snapshot()
    print("HSN Agent Network demo run complete.")
    print(snapshot)


if __name__ == "__main__":
    main()
