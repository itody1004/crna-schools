from __future__ import annotations

from typing import Any

from ...db.repositories.ops.system_status import fetch_health_snapshot, fetch_readiness_snapshot
from ...db.repositories.ops.summary import fetch_ops_summary


def get_health_payload() -> dict[str, Any]:
    snapshot = fetch_health_snapshot()
    return {
        "status": "ok" if snapshot["db_ok"] else "degraded",
        "db": "ok" if snapshot["db_ok"] else "error",
        "sources": snapshot["sources"],
    }


def get_readiness_payload() -> dict[str, Any]:
    snapshot = fetch_readiness_snapshot()
    db_ok = bool(snapshot["db_ok"])
    school_search_ready = bool(snapshot["school_search_ready"])
    coa_ready = bool(snapshot["coa_ready"])
    status = "ok" if db_ok and school_search_ready and coa_ready else "degraded"
    return {
        "status": status,
        "db_ok": db_ok,
        "school_search_ready": school_search_ready,
        "coa_ready": coa_ready,
        "sources": snapshot["sources"],
    }


def get_ops_summary_payload() -> dict[str, Any]:
    return fetch_ops_summary()
