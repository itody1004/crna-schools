from __future__ import annotations

import json

from sqlalchemy import text
from sqlalchemy.engine import Connection


def resolve_open_reviews_for_source(conn: Connection, *, source_system: str) -> int:
    result = conn.execute(
        text(
            """
            UPDATE public.match_review_queue
            SET status = 'resolved', resolved_at = COALESCE(resolved_at, NOW())
            WHERE source_system = :source_system
              AND status = 'open'
            """
        ),
        {"source_system": source_system},
    )
    return int(result.rowcount or 0)


def get_open_review_source_record_id_by_name(
    conn: Connection,
    *,
    source_system: str,
    source_name_raw: str,
) -> str | None:
    row = conn.execute(
        text(
            """
            SELECT source_record_id
            FROM public.match_review_queue
            WHERE source_system = :source_system
              AND source_name_raw = :source_name_raw
              AND status = 'open'
            """
        ),
        {
            "source_system": source_system,
            "source_name_raw": source_name_raw,
        },
    ).scalar_one_or_none()
    return None if row is None else str(row)


def upsert_open_review(
    conn: Connection,
    *,
    source_system: str,
    source_record_id: str,
    source_name_raw: str,
    source_name_norm: str,
    state_code: str,
    candidate_program_ids: list[str],
    candidate_scores: dict[str, float],
    note: str | None = None,
) -> None:
    conn.execute(
        text(
            """
            INSERT INTO public.match_review_queue
              (source_system, source_record_id, source_name_raw, source_name_norm,
               state_code, candidate_program_ids, candidate_scores, status, resolution_program_id, note, resolved_at)
            VALUES
              (:source_system, :source_record_id, :source_name_raw, :source_name_norm,
               :state_code, CAST(:candidate_program_ids AS jsonb), CAST(:candidate_scores AS jsonb),
               'open', NULL, :note, NULL)
            ON CONFLICT (source_system, source_record_id)
            DO UPDATE SET
              source_name_raw = EXCLUDED.source_name_raw,
              source_name_norm = EXCLUDED.source_name_norm,
              state_code = EXCLUDED.state_code,
              candidate_program_ids = EXCLUDED.candidate_program_ids,
              candidate_scores = EXCLUDED.candidate_scores,
              status = 'open',
              resolution_program_id = NULL,
              note = EXCLUDED.note,
              resolved_at = NULL
            """
        ),
        {
            "source_system": source_system,
            "source_record_id": source_record_id,
            "source_name_raw": source_name_raw,
            "source_name_norm": source_name_norm,
            "state_code": state_code,
            "candidate_program_ids": json.dumps(candidate_program_ids, ensure_ascii=True),
            "candidate_scores": json.dumps(candidate_scores, ensure_ascii=True),
            "note": note,
        },
    )


def resolve_review_match(
    conn: Connection,
    *,
    source_system: str,
    source_record_id: str,
    program_id: str,
) -> int:
    result = conn.execute(
        text(
            """
            UPDATE public.match_review_queue
            SET
              status = 'resolved',
              resolution_program_id = :program_id,
              resolved_at = NOW()
            WHERE source_system = :source_system
              AND source_record_id = :source_record_id
              AND status = 'open'
            """
        ),
        {
            "program_id": program_id,
            "source_system": source_system,
            "source_record_id": source_record_id,
        },
    )
    return int(result.rowcount or 0)
