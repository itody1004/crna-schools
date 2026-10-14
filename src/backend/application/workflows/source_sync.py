from __future__ import annotations

from dataclasses import asdict, is_dataclass
from datetime import UTC, datetime
import os
from typing import Any, Literal

from ...ingest.registry import get_source, iter_daily_sources


SourceSyncMode = Literal["daily", "bootstrap"]


def serialize_workflow_result(value: Any) -> Any:
    if is_dataclass(value):
        return asdict(value)
    if hasattr(value, "__dict__"):
        return value.__dict__
    return value


def run_source_load(source_key: str, *, mode: SourceSyncMode) -> Any:
    source = get_source(source_key)
    if mode == "bootstrap" and not source.include_in_bootstrap:
        raise ValueError(f"Source '{source_key}' is not enabled for bootstrap")
    if mode == "daily" and not source.include_in_daily:
        raise ValueError(f"Source '{source_key}' is not enabled for daily sync")

    if source_key == "school_search":
        from ...ingest.school_search.loader import run_school_search_current_load

        run_type = "bootstrap" if mode == "bootstrap" else "daily_full"
        triggered_by = "bootstrap_school_search" if mode == "bootstrap" else "daily_school_search"
        return run_school_search_current_load(run_type=run_type, triggered_by=triggered_by)

    if source_key == "coa":
        from ...ingest.coa.loader import run_coa_current_load

        run_type = "bootstrap" if mode == "bootstrap" else "daily_full"
        triggered_by = "bootstrap_coa" if mode == "bootstrap" else "daily_coa"
        return run_coa_current_load(run_type=run_type, triggered_by=triggered_by)

    if source_key == "geo":
        from ...ingest.geo.sync import run_school_location_sync

        sync_limit = int(os.getenv("CRNA_GEOCODER_BATCH_LIMIT", "250"))
        return run_school_location_sync(limit=sync_limit)

    raise KeyError(f"Unknown source: {source_key}")


def run_daily_source_sync() -> dict[str, Any]:
    payload: dict[str, Any] = {
        "task": "daily_raw_source_sync",
        "executed_at_utc": datetime.now(UTC).isoformat(),
    }
    for source in iter_daily_sources():
        payload[source.key] = serialize_workflow_result(run_source_load(source.key, mode="daily"))
    return payload
