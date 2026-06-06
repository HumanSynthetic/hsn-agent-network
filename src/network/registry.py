"""Worker identity and registration helpers."""

from __future__ import annotations

from pathlib import Path
from uuid import uuid4

from src.network.shared_state import LocalSharedState


def ensure_worker_identity(identity_path: Path, label: str) -> str:
    if identity_path.exists():
        return identity_path.read_text(encoding="utf-8").strip()
    worker_id = f"{label}-{uuid4().hex[:8]}"
    identity_path.parent.mkdir(parents=True, exist_ok=True)
    identity_path.write_text(worker_id, encoding="utf-8")
    return worker_id


def register_worker(state: LocalSharedState, identity_path: Path, label: str) -> dict:
    worker_id = ensure_worker_identity(identity_path, label)
    return state.register_worker(worker_id)
