from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.engine import Connection


def try_advisory_xact_lock(conn: Connection, *, lock_key: int) -> bool:
    value = conn.execute(
        text("SELECT pg_try_advisory_xact_lock(:lock_key)"),
        {"lock_key": lock_key},
    ).scalar_one()
    return bool(value)
