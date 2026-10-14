from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.engine import Connection


def upsert_program_alias(
    conn: Connection,
    *,
    program_id: str,
    source_system: str,
    alias_raw: str,
    alias_norm: str,
    alias_type: str,
) -> None:
    conn.execute(
        text(
            """
            INSERT INTO public.program_aliases
              (program_id, source_system, alias_raw, alias_norm, alias_type)
            VALUES
              (:program_id, :source_system, :alias_raw, :alias_norm, :alias_type)
            ON CONFLICT (program_id, source_system, alias_norm)
            DO UPDATE SET
              alias_raw = EXCLUDED.alias_raw,
              alias_type = EXCLUDED.alias_type
            """
        ),
        {
            "program_id": program_id,
            "source_system": source_system,
            "alias_raw": alias_raw,
            "alias_norm": alias_norm,
            "alias_type": alias_type,
        },
    )


def list_program_match_rows(conn: Connection) -> list[dict[str, str]]:
    rows = conn.execute(
        text(
            """
            SELECT
              sp.id,
              sp.state,
              sp.school_name,
              pa.alias_raw,
              pa.alias_norm
            FROM public.school_programs sp
            LEFT JOIN public.program_aliases pa
              ON pa.program_id = sp.id
            ORDER BY sp.school_name, pa.source_system, pa.alias_raw
            """
        )
    ).mappings().all()
    return [
        {
            "id": str(row["id"]),
            "state": str(row["state"] or "NA"),
            "school_name": str(row["school_name"] or ""),
            "alias_raw": str(row["alias_raw"] or ""),
            "alias_norm": str(row["alias_norm"] or ""),
        }
        for row in rows
    ]
