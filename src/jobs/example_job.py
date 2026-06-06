"""Example payload job for the reconstructed worker network."""

from __future__ import annotations


def run(payload: dict) -> dict:
    message = payload.get("message", "no message provided")
    return {
        "status": "completed",
        "summary": f"example job handled: {message}",
    }
