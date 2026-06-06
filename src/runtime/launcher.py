"""Safe runtime launcher that replaces the historical UI-driven flow."""

from __future__ import annotations

from src.jobs.example_job import run as run_example_job
from src.jobs.health_check import run as run_health_check


JOB_REGISTRY = {
    "example_job": run_example_job,
    "health_check": run_health_check,
}


def run_job(job_name: str, payload: dict) -> dict:
    try:
        job = JOB_REGISTRY[job_name]
    except KeyError as exc:
        raise ValueError(f"Unknown job: {job_name}") from exc
    return job(payload)
