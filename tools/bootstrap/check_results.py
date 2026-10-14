from __future__ import annotations

import json

from backend.db.sqlalchemy.connection import connect
from backend.db.repositories.catalog.detail import get_program_id_by_name
from backend.db.repositories.catalog.detail import get_school_detail
from backend.db.repositories.ops.summary import fetch_bootstrap_counts


def _program_id_by_name(conn, school_name: str) -> str | None:
    return get_program_id_by_name(conn, school_name=school_name)


def _print_school_detail(conn, school_name: str) -> None:
    program_id = _program_id_by_name(conn, school_name)
    if program_id is None:
        print(json.dumps({"school_name": school_name, "found": False}, ensure_ascii=True, indent=2))
        return
    detail = get_school_detail(program_id)
    print(json.dumps({"school_name": school_name, "found": True, "detail": detail}, ensure_ascii=True, indent=2, default=str))


def run_query_bootstrap_results() -> None:
    with connect() as conn:
        counts = fetch_bootstrap_counts(conn)
        print(json.dumps({"counts": counts}, ensure_ascii=True, indent=2, default=str))
        _print_school_detail(conn, "AdventHealth University Nurse Anesthesia Program")
        _print_school_detail(conn, "Clarkson College Nurse Anesthesia Program")


if __name__ == "__main__":
    run_query_bootstrap_results()
