from __future__ import annotations

from datetime import UTC
from datetime import datetime
import json
import os
from typing import Any

from backend.db.sqlalchemy.connection import connect
from backend.db.repositories.catalog.detail import get_school_detail
from backend.db.repositories.catalog.detail import get_program_id_by_name
from backend.db.repositories.ops.summary import fetch_migration_table_counts
from backend.db.repositories.ops.summary import fetch_ops_summary

from tools.migration.common import SAMPLE_SCHOOLS


def _canonicalize(value: Any) -> Any:
    json_ready = json.loads(json.dumps(value, ensure_ascii=True, sort_keys=True, default=str))
    return _normalize_datetimes(json_ready)


def _normalize_datetimes(value: Any) -> Any:
    if isinstance(value, dict):
        return {key: _normalize_datetimes(inner_value) for key, inner_value in value.items()}
    if isinstance(value, list):
        return [_normalize_datetimes(item) for item in value]
    if isinstance(value, str):
        try:
            parsed = datetime.fromisoformat(value)
        except ValueError:
            return value
        if parsed.tzinfo is None:
            return value
        return parsed.astimezone(UTC).isoformat()
    return value


def _load_database_urls() -> tuple[str, str]:
    source_url = (os.getenv("SOURCE_DATABASE_URL") or "").strip()
    target_url = os.getenv("TARGET_DATABASE_URL") or os.getenv("SUPABASE_SESSION_DATABASE_URL", "").strip()
    if not source_url:
        raise RuntimeError("SOURCE_DATABASE_URL is required")
    if not target_url:
        raise RuntimeError("TARGET_DATABASE_URL or SUPABASE_SESSION_DATABASE_URL is required")
    return source_url, target_url


def _collect_school_detail(database_url: str, school_name: str) -> dict[str, Any]:
    with connect(database_url=database_url) as conn:
        program_id = get_program_id_by_name(conn, school_name=school_name)
    if program_id is None:
        return {"found": False}
    return {"found": True, "detail": get_school_detail(program_id, database_url=database_url)}


def _collect_verification_state(database_url: str) -> dict[str, Any]:
    with connect(database_url=database_url) as conn:
        counts = fetch_migration_table_counts(conn)

    ops_summary = fetch_ops_summary(database_url=database_url)
    sample_details = {school_name: _collect_school_detail(database_url, school_name) for school_name in SAMPLE_SCHOOLS}
    return {
        "counts": counts,
        "ops_summary": {
            "lifecycle_counts": ops_summary["lifecycle_counts"],
            "geo": ops_summary["geo"],
            "sources": ops_summary["sources"],
            "reviews": ops_summary["reviews"],
        },
        "sample_details": sample_details,
    }


def run_verify_supabase_cutover() -> dict[str, Any]:
    source_url, target_url = _load_database_urls()
    source_state = _canonicalize(_collect_verification_state(source_url))
    target_state = _canonicalize(_collect_verification_state(target_url))
    return {
        "source": source_state,
        "target": target_state,
        "counts_match": source_state["counts"] == target_state["counts"],
        "ops_summary_match": source_state["ops_summary"] == target_state["ops_summary"],
        "sample_details_match": source_state["sample_details"] == target_state["sample_details"],
        "ok": (
            source_state["counts"] == target_state["counts"]
            and source_state["ops_summary"] == target_state["ops_summary"]
            and source_state["sample_details"] == target_state["sample_details"]
        ),
    }


if __name__ == "__main__":
    print(json.dumps(run_verify_supabase_cutover(), ensure_ascii=True, indent=2, default=str))
