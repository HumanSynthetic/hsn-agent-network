"""Health check payload job."""

from __future__ import annotations


def run(payload: dict) -> dict:
    target = payload.get("target", "unknown-target")
    return {
        "status": "healthy",
        "summary": f"{target} responded to a simulated health check",
    }
