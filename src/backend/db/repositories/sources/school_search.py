from __future__ import annotations

import json
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import text
from sqlalchemy.engine import Connection


def get_program_id_by_school_search_id(conn: Connection, *, school_search_id: str) -> str | None:
    row = conn.execute(
        text(
            """
            SELECT program_id
            FROM public.school_search_current
            WHERE school_search_id = :school_search_id
            """
        ),
        {"school_search_id": school_search_id},
    ).scalar_one_or_none()
    return None if row is None else str(row)


def upsert_school_search_current(
    conn: Connection,
    *,
    program_id: str,
    school_search_id: str,
    program_name_raw: str,
    program_name_norm: str,
    state_code: str,
    city_raw: str,
    detail_url: str,
    source_url: str,
    payload_json: dict[str, Any],
    payload_hash: str,
    fetched_at: datetime | None = None,
) -> tuple[str, bool]:
    fetched_value = fetched_at or datetime.now(UTC)
    existing = conn.execute(
        text(
            """
            SELECT id, payload_hash
            FROM public.school_search_current
            WHERE school_search_id = :school_search_id
               OR program_id = :program_id
            ORDER BY CASE WHEN school_search_id = :school_search_id THEN 0 ELSE 1 END
            LIMIT 1
            """
        ),
        {
            "school_search_id": school_search_id,
            "program_id": program_id,
        },
    ).mappings().first()

    payload_text = json.dumps(payload_json, ensure_ascii=True)
    changed = existing is None or str(existing["payload_hash"]) != payload_hash

    if existing is None:
        current_id = str(
            conn.execute(
                text(
                    """
                    INSERT INTO public.school_search_current
                      (program_id, school_search_id, program_name_raw, program_name_norm, state_code, city_raw,
                       detail_url, source_url, payload_json, payload_hash, fetched_at)
                    VALUES
                      (:program_id, :school_search_id, :program_name_raw, :program_name_norm, :state_code, :city_raw,
                       :detail_url, :source_url, CAST(:payload_json AS jsonb), :payload_hash, :fetched_at)
                    RETURNING id
                    """
                ),
                {
                    "program_id": program_id,
                    "school_search_id": school_search_id,
                    "program_name_raw": program_name_raw,
                    "program_name_norm": program_name_norm,
                    "state_code": state_code,
                    "city_raw": city_raw,
                    "detail_url": detail_url,
                    "source_url": source_url,
                    "payload_json": payload_text,
                    "payload_hash": payload_hash,
                    "fetched_at": fetched_value,
                },
            ).scalar_one()
        )
    else:
        current_id = str(existing["id"])
        conn.execute(
            text(
                """
                UPDATE public.school_search_current
                SET
                  program_id = :program_id,
                  school_search_id = :school_search_id,
                  program_name_raw = :program_name_raw,
                  program_name_norm = :program_name_norm,
                  state_code = :state_code,
                  city_raw = :city_raw,
                  detail_url = :detail_url,
                  source_url = :source_url,
                  payload_json = CAST(:payload_json AS jsonb),
                  payload_hash = :payload_hash,
                  fetched_at = :fetched_at
                WHERE id = :current_id
                """
            ),
            {
                "current_id": current_id,
                "program_id": program_id,
                "school_search_id": school_search_id,
                "program_name_raw": program_name_raw,
                "program_name_norm": program_name_norm,
                "state_code": state_code,
                "city_raw": city_raw,
                "detail_url": detail_url,
                "source_url": source_url,
                "payload_json": payload_text,
                "payload_hash": payload_hash,
                "fetched_at": fetched_value,
            },
        )

    if changed:
        conn.execute(
            text(
                """
                INSERT INTO public.school_search_snapshots
                  (school_search_current_id, payload_json, payload_hash, fetched_at)
                VALUES
                  (:school_search_current_id, CAST(:payload_json AS jsonb), :payload_hash, :fetched_at)
                ON CONFLICT (school_search_current_id, payload_hash)
                DO NOTHING
                """
            ),
            {
                "school_search_current_id": current_id,
                "payload_json": payload_text,
                "payload_hash": payload_hash,
                "fetched_at": fetched_value,
            },
        )

    return current_id, changed


def get_school_search_current_rows(conn: Connection) -> list[dict[str, Any]]:
    rows = conn.execute(
        text(
            """
            SELECT
              id,
              program_id,
              school_search_id,
              program_name_raw,
              program_name_norm,
              state_code,
              city_raw,
              detail_url,
              source_url,
              payload_json,
              payload_hash,
              fetched_at
            FROM public.school_search_current
            ORDER BY state_code, city_raw, program_name_raw
            """
        )
    ).mappings().all()
    return [dict(row) for row in rows]
