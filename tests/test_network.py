from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from src.network.demo import build_demo_snapshot
from src.network.manager import assign_jobs, manager_is_stale, refresh_manager_heartbeat
from src.network.registry import ensure_worker_identity, register_worker
from src.network.shared_state import LocalSharedState
from src.network.worker import execute_assigned_job, maybe_take_manager_role
from src.update.update_client import request_update


class HsnNetworkTests(unittest.TestCase):
    def test_identity_is_stable_once_created(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            identity_path = Path(temp_dir) / "worker.txt"
            first = ensure_worker_identity(identity_path, "alpha")
            second = ensure_worker_identity(identity_path, "alpha")
            self.assertEqual(first, second)

    def test_worker_registration_and_election(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            state = LocalSharedState(root / "state")
            worker = register_worker(state, root / "identity.txt", "alpha")
            elected = maybe_take_manager_role(state, worker["worker_id"], stale_after_seconds=0)
            self.assertEqual(elected, worker["worker_id"])
            self.assertFalse(manager_is_stale(state, stale_after_seconds=300))

    def test_manager_assigns_jobs_to_available_workers(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            state = LocalSharedState(root / "state")
            alpha = register_worker(state, root / "alpha.txt", "alpha")
            beta = register_worker(state, root / "beta.txt", "beta")
            refresh_manager_heartbeat(state, alpha["worker_id"])
            state.queue_job("example_job", {"message": "first"})
            state.queue_job("health_check", {"target": "queue"})
            assignments = assign_jobs(state)
            self.assertEqual(len(assignments), 2)
            self.assertEqual(state.list_queued_jobs(), [])
            active_workers = sorted(item["worker_id"] for item in assignments)
            self.assertEqual(active_workers, sorted([alpha["worker_id"], beta["worker_id"]]))

    def test_worker_executes_job_and_returns_to_idle(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            state = LocalSharedState(root / "state")
            worker = register_worker(state, root / "alpha.txt", "alpha")
            state.queue_job("example_job", {"message": "cycle"})
            assign_jobs(state)
            completion = execute_assigned_job(state, worker["worker_id"])
            self.assertIsNotNone(completion)
            worker_record = state.read_json(state.worker_path(worker["worker_id"]))
            self.assertEqual(worker_record["status"], "available")
            self.assertIsNone(worker_record["assigned_job"])

    def test_update_request_is_recorded(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            state = LocalSharedState(root / "state")
            worker = register_worker(state, root / "alpha.txt", "alpha")
            payload = request_update(state, worker["worker_id"], "0.2.0")
            self.assertEqual(payload["target_version"], "0.2.0")

    def test_demo_snapshot_runs_end_to_end(self) -> None:
        snapshot = build_demo_snapshot()
        self.assertEqual(len(snapshot["workers"]), 2)
        self.assertEqual(len(snapshot["assignments"]), 2)
        self.assertEqual(len(snapshot["completions"]), 2)
        self.assertEqual(snapshot["queued_jobs"], [])


if __name__ == "__main__":
    unittest.main()
