from __future__ import annotations

from typing import Any

from sqlalchemy import text

from ...sqlalchemy.connection import connect


def fetch_health_snapshot() -> dict[str, Any]:
    with connect() as conn:
        db_ok = conn.execute(text("SELECT 1")).scalar_one() == 1
        source_row = conn.execute(
            text(
                """
                SELECT
                  (SELECT COUNT(*) FROM public.school_search_current) AS school_search_rows,
                  (SELECT MAX(fetched_at) FROM public.school_search_current) AS school_search_latest_fetched_at,
                  (SELECT COUNT(*) FROM public.coa_current) AS coa_rows,
                  (SELECT MAX(fetched_at) FROM public.coa_current) AS coa_latest_fetched_at
                """
            )
        ).mappings().one()
    return {"db_ok": db_ok, "sources": dict(source_row)}


def fetch_readiness_snapshot() -> dict[str, Any]:
    snapshot = fetch_health_snapshot()
    sources = snapshot["sources"]
    school_search_ready = int(sources["school_search_rows"] or 0) > 0
    coa_ready = int(sources["coa_rows"] or 0) > 0
    return {
        "db_ok": bool(snapshot["db_ok"]),
        "school_search_ready": school_search_ready,
        "coa_ready": coa_ready,
        "sources": sources,
    }
