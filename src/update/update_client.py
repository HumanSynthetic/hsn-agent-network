"""Minimal fleet update helper inspired by HSupdate."""

from __future__ import annotations

from src.network.shared_state import LocalSharedState


def request_update(state: LocalSharedState, worker_id: str, target_version: str) -> dict:
    return state.mark_update_target(worker_id, target_version)
