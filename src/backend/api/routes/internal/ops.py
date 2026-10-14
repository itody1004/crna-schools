from __future__ import annotations

from typing import Any

from fastapi import APIRouter

from ....application.queries import get_ops_summary_payload
from ....application.workflows import run_daily_source_sync

router = APIRouter()


@router.post("/internal/tasks/daily-sync")
def trigger_daily_sync() -> dict[str, Any]:
    return run_daily_source_sync()


@router.get("/internal/ops/summary")
def ops_summary() -> dict[str, Any]:
    return get_ops_summary_payload()
