from __future__ import annotations

import json
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import text
from sqlalchemy.engine import Connection


def get_program_id_by_coa_current_id(conn: Connection, *, coa_current_id: str) -> str | None:
    row = conn.execute(
        text(
            """
            SELECT program_id
            FROM public.coa_current
            WHERE id = :coa_current_id
            """
        ),
        {"coa_current_id": coa_current_id},
    ).scalar_one_or_none()
    return None if row is None else str(row)


def upsert_coa_current(
    conn: Connection,
    *,
    coa_program_name_raw: str,
    coa_program_name_norm: str,
    source_url: str,
    decision_pdf_url: str | None,
    payload_json: dict[str, Any],
    payload_hash: str,
    fetched_at: datetime | None = None,
) -> tuple[str, bool]:
    fetched_value = fetched_at or datetime.now(UTC)
    existing = conn.execute(
        text(
            """
            SELECT id, payload_hash
            FROM public.coa_current
            WHERE coa_program_name_norm = :coa_program_name_norm
            """
        ),
        {"coa_program_name_norm": coa_program_name_norm},
    ).mappings().first()

    payload_text = json.dumps(payload_json, ensure_ascii=True)
    changed = existing is None or str(existing["payload_hash"]) != payload_hash

    if existing is None:
        current_id = str(
            conn.execute(
                text(
                    """
                    INSERT INTO public.coa_current
                      (coa_program_name_raw, coa_program_name_norm, source_url,
                       decision_pdf_url, payload_json, payload_hash, fetched_at)
                    VALUES
                      (:coa_program_name_raw, :coa_program_name_norm, :source_url,
                       :decision_pdf_url, CAST(:payload_json AS jsonb), :payload_hash, :fetched_at)
                    RETURNING id
                    """
                ),
                {
                    "coa_program_name_raw": coa_program_name_raw,
                    "coa_program_name_norm": coa_program_name_norm,
                    "source_url": source_url,
                    "decision_pdf_url": decision_pdf_url,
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
                UPDATE public.coa_current
                SET
                  coa_program_name_raw = :coa_program_name_raw,
                  coa_program_name_norm = :coa_program_name_norm,
                  source_url = :source_url,
                  decision_pdf_url = :decision_pdf_url,
                  payload_json = CAST(:payload_json AS jsonb),
                  payload_hash = :payload_hash,
                  fetched_at = :fetched_at
                WHERE id = :current_id
                """
            ),
            {
                "current_id": current_id,
                "coa_program_name_raw": coa_program_name_raw,
                "coa_program_name_norm": coa_program_name_norm,
                "source_url": source_url,
                "decision_pdf_url": decision_pdf_url,
                "payload_json": payload_text,
                "payload_hash": payload_hash,
                "fetched_at": fetched_value,
            },
        )

    if changed:
        conn.execute(
            text(
                """
                INSERT INTO public.coa_snapshots
                  (coa_current_id, payload_json, payload_hash, fetched_at)
                VALUES
                  (:coa_current_id, CAST(:payload_json AS jsonb), :payload_hash, :fetched_at)
                ON CONFLICT (coa_current_id, payload_hash)
                DO NOTHING
                """
            ),
            {
                "coa_current_id": current_id,
                "payload_json": payload_text,
                "payload_hash": payload_hash,
                "fetched_at": fetched_value,
            },
        )

    return current_id, changed


def assign_coa_program_match(
    conn: Connection,
    *,
    coa_current_id: str,
    program_id: str,
    match_method: str,
    confidence: float,
    manual_locked: bool = False,
    note: str | None = None,
) -> bool:
    locked = conn.execute(
        text(
            """
            SELECT 1
            FROM public.coa_current
            WHERE (id = :coa_current_id OR program_id = :program_id)
              AND manual_locked = TRUE
              AND id <> :coa_current_id
            LIMIT 1
            """
        ),
        {
            "coa_current_id": coa_current_id,
            "program_id": program_id,
        },
    ).scalar_one_or_none()
    if locked is not None:
        return False

    conn.execute(
        text(
            """
            UPDATE public.coa_current
            SET
              program_id = NULL,
              match_method = NULL,
              confidence = NULL,
              note = NULL,
              manual_locked = FALSE
            WHERE program_id = :program_id
              AND id <> :coa_current_id
              AND manual_locked = FALSE
            """
        ),
        {
            "coa_current_id": coa_current_id,
            "program_id": program_id,
        },
    )
    conn.execute(
        text(
            """
            UPDATE public.coa_current
            SET
              program_id = :program_id,
              match_method = :match_method,
              confidence = :confidence,
              manual_locked = :manual_locked,
              note = :note
            WHERE id = :coa_current_id
            """
        ),
        {
            "coa_current_id": coa_current_id,
            "program_id": program_id,
            "match_method": match_method,
            "confidence": confidence,
            "manual_locked": manual_locked,
            "note": note,
        },
    )
    return True


def get_coa_current_row_by_name(conn: Connection, *, coa_program_name_raw: str) -> dict[str, Any] | None:
    row = conn.execute(
        text(
            """
            SELECT id, program_id, payload_json, payload_hash, fetched_at, manual_locked, match_method, confidence, note
            FROM public.coa_current
            WHERE coa_program_name_raw = :coa_program_name_raw
            """
        ),
        {"coa_program_name_raw": coa_program_name_raw},
    ).mappings().first()
    return None if row is None else dict(row)
