"""Local file-backed shared state inspired by the historical FTP runtime."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class LocalSharedState:
    root: Path

    def __post_init__(self) -> None:
        self.root.mkdir(parents=True, exist_ok=True)
        for relative in ("workers", "jobs/queued", "jobs/active", "jobs/completed", "manager", "update"):
            (self.root / relative).mkdir(parents=True, exist_ok=True)

    def write_json(self, path: Path, payload: dict | list) -> None:
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def read_json(self, path: Path, default: dict | list | None = None) -> dict | list:
        if not path.exists():
            if default is None:
                raise FileNotFoundError(path)
            return default
        return json.loads(path.read_text(encoding="utf-8"))

    def worker_path(self, worker_id: str) -> Path:
        return self.root / "workers" / f"{worker_id}.json"

    def register_worker(self, worker_id: str) -> dict:
        worker_record = {
            "worker_id": worker_id,
            "status": "available",
            "last_seen_at": utc_now(),
            "assigned_job": None,
        }
        self.write_json(self.worker_path(worker_id), worker_record)
        return worker_record

    def list_workers(self) -> list[dict]:
        return [
            self.read_json(path)
            for path in sorted((self.root / "workers").glob("*.json"))
        ]

    def update_worker(self, worker_id: str, **changes: object) -> dict:
        record = self.read_json(self.worker_path(worker_id))
        record.update(changes)
        record["last_seen_at"] = utc_now()
        self.write_json(self.worker_path(worker_id), record)
        return record

    def manager_heartbeat_path(self) -> Path:
        return self.root / "manager" / "heartbeat.json"

    def applicants_path(self) -> Path:
        return self.root / "manager" / "applicants.json"

    def get_manager_heartbeat(self) -> dict | None:
        if not self.manager_heartbeat_path().exists():
            return None
        return self.read_json(self.manager_heartbeat_path())

    def write_manager_heartbeat(self, manager_id: str) -> dict:
        payload = {"manager_id": manager_id, "reported_at": utc_now()}
        self.write_json(self.manager_heartbeat_path(), payload)
        return payload

    def get_applicants(self) -> list[str]:
        return list(self.read_json(self.applicants_path(), default=[]))

    def add_applicant(self, worker_id: str) -> list[str]:
        applicants = self.get_applicants()
        if worker_id not in applicants:
            applicants.append(worker_id)
        self.write_json(self.applicants_path(), applicants)
        return applicants

    def clear_applicants(self) -> None:
        self.write_json(self.applicants_path(), [])

    def queue_job(self, job_name: str, payload: dict | None = None) -> dict:
        queued_job = {
            "job_name": job_name,
            "payload": payload or {},
            "queued_at": utc_now(),
        }
        path = self.root / "jobs" / "queued" / f"{job_name}.json"
        self.write_json(path, queued_job)
        return queued_job

    def list_queued_jobs(self) -> list[dict]:
        return [
            self.read_json(path)
            for path in sorted((self.root / "jobs" / "queued").glob("*.json"))
        ]

    def assign_job(self, worker_id: str, job_name: str) -> dict:
        queued_path = self.root / "jobs" / "queued" / f"{job_name}.json"
        queued_job = self.read_json(queued_path)
        active_job = {
            **queued_job,
            "worker_id": worker_id,
            "assigned_at": utc_now(),
        }
        self.write_json(self.root / "jobs" / "active" / f"{worker_id}.json", active_job)
        queued_path.unlink(missing_ok=True)
        self.update_worker(worker_id, status="working", assigned_job=job_name)
        return active_job

    def get_assigned_job(self, worker_id: str) -> dict | None:
        path = self.root / "jobs" / "active" / f"{worker_id}.json"
        if not path.exists():
            return None
        return self.read_json(path)

    def complete_job(self, worker_id: str, result: dict) -> dict:
        active_path = self.root / "jobs" / "active" / f"{worker_id}.json"
        active_job = self.read_json(active_path)
        completed_job = {
            **active_job,
            "completed_at": utc_now(),
            "result": result,
        }
        self.write_json(self.root / "jobs" / "completed" / f"{worker_id}-{active_job['job_name']}.json", completed_job)
        active_path.unlink(missing_ok=True)
        self.update_worker(worker_id, status="available", assigned_job=None)
        return completed_job

    def mark_update_target(self, worker_id: str, target_version: str) -> dict:
        payload = {
            "worker_id": worker_id,
            "target_version": target_version,
            "requested_at": utc_now(),
        }
        self.write_json(self.root / "update" / f"{worker_id}.json", payload)
        return payload
