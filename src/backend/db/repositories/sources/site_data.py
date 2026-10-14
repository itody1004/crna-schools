from __future__ import annotations

import json
import re
from datetime import UTC, date, datetime
from typing import Any

from sqlalchemy import text
from sqlalchemy.engine import Connection

from ....ingest.site_data.source_files import maybe_store_source_file

_PREREQUISITE_V2_SUBJECT_KEY_MAP: dict[str, str] = {
    "chemistry_general": "general_chemistry",
    "chemistry_organic": "organic_chemistry",
}


def list_site_data_seed_rows(
    conn: Connection,
    *,
    limit: int,
    offset: int = 0,
    program_id: str | None = None,
) -> list[dict[str, Any]]:
    if program_id:
        rows = conn.execute(
            text(
                """
                SELECT
                  sp.id AS program_id,
                  sp.school_name,
                  sp.state,
                  sp.location,
                  sp.slug,
                  sp.created_at,
                  ss.payload_json AS school_search_payload_json
                FROM public.school_programs sp
                JOIN public.school_search_current ss
                  ON ss.program_id = sp.id
                WHERE sp.id = :program_id
                """
            ),
            {"program_id": program_id},
        ).mappings().all()
    else:
        rows = conn.execute(
            text(
                """
                SELECT
                  sp.id AS program_id,
                  sp.school_name,
                  sp.state,
                  sp.location,
                  sp.slug,
                  sp.created_at,
                  ss.payload_json AS school_search_payload_json
                FROM public.school_programs sp
                JOIN public.school_search_current ss
                  ON ss.program_id = sp.id
                ORDER BY sp.created_at, sp.id
                LIMIT :limit
                OFFSET :offset
                """
            ),
            {"limit": limit, "offset": offset},
        ).mappings().all()
    return [dict(row) for row in rows]


def list_site_data_pages_for_program(conn: Connection, *, program_id: str) -> list[dict[str, Any]]:
    rows = conn.execute(
        text(
            """
            SELECT
              id,
              page_url,
              page_type,
              is_seed,
              discovered_from_page_id,
              discovery_method,
              is_active,
              fetch_status,
              title,
              http_status,
              content_type,
              fetch_method,
              crawl_note,
              html_hash,
              text_hash,
              source_file_path,
              source_file_url,
              source_file_sha256,
              page_meta_json,
              fetched_at,
              created_at,
              updated_at
            FROM public.site_data_pages_current
            WHERE program_id = :program_id
            ORDER BY created_at, id
            """
        ),
        {"program_id": program_id},
    ).mappings().all()
    return [dict(row) for row in rows]


def backfill_site_data_source_files(
    conn: Connection,
    *,
    program_id: str | None = None,
) -> dict[str, int | str | None]:
    summary: dict[str, int | str | None] = {
        "program_id": program_id,
        "pages_current_scanned": 0,
        "pages_current_updated": 0,
        "pages_current_skipped": 0,
        "page_snapshots_scanned": 0,
        "page_snapshots_updated": 0,
        "page_snapshots_skipped": 0,
    }

    current_sql = """
        SELECT
          id,
          program_id,
          page_url,
          content_type,
          raw_html
        FROM public.site_data_pages_current
        WHERE (
          content_type ILIKE '%pdf%'
          OR page_url ILIKE '%.pdf%'
        )
    """
    current_params: dict[str, Any] = {}
    if program_id is not None:
        current_sql += " AND program_id = :program_id"
        current_params["program_id"] = program_id
    current_sql += " ORDER BY program_id, page_url"
    current_rows = conn.execute(text(current_sql), current_params).mappings().all()

    for row in current_rows:
        summary["pages_current_scanned"] += 1
        source_file_meta = maybe_store_source_file(
            program_id=str(row["program_id"]),
            page_url=str(row["page_url"]),
            content_type=str(row["content_type"] or ""),
            raw_html=str(row["raw_html"] or ""),
        )
        if source_file_meta is None:
            summary["pages_current_skipped"] += 1
            continue
        conn.execute(
            text(
                """
                UPDATE public.site_data_pages_current
                SET
                  source_file_path = :source_file_path,
                  source_file_url = :source_file_url,
                  source_file_sha256 = :source_file_sha256
                WHERE id = :id
                """
            ),
            {
                "id": row["id"],
                "source_file_path": source_file_meta.source_file_path,
                "source_file_url": source_file_meta.source_file_url,
                "source_file_sha256": source_file_meta.source_file_sha256,
            },
        )
        summary["pages_current_updated"] += 1

    snapshot_sql = """
        SELECT
          s.id,
          c.program_id,
          s.page_url,
          c.content_type,
          s.raw_html
        FROM public.site_data_page_snapshots s
        JOIN public.site_data_pages_current c
          ON c.id = s.page_current_id
        WHERE (
          c.content_type ILIKE '%pdf%'
          OR s.page_url ILIKE '%.pdf%'
        )
    """
    snapshot_params: dict[str, Any] = {}
    if program_id is not None:
        snapshot_sql += " AND c.program_id = :program_id"
        snapshot_params["program_id"] = program_id
    snapshot_sql += " ORDER BY c.program_id, s.page_url, s.fetched_at"
    snapshot_rows = conn.execute(text(snapshot_sql), snapshot_params).mappings().all()

    for row in snapshot_rows:
        summary["page_snapshots_scanned"] += 1
        source_file_meta = maybe_store_source_file(
            program_id=str(row["program_id"]),
            page_url=str(row["page_url"]),
            content_type=str(row["content_type"] or ""),
            raw_html=str(row["raw_html"] or ""),
        )
        if source_file_meta is None:
            summary["page_snapshots_skipped"] += 1
            continue
        conn.execute(
            text(
                """
                UPDATE public.site_data_page_snapshots
                SET
                  source_file_path = :source_file_path,
                  source_file_url = :source_file_url,
                  source_file_sha256 = :source_file_sha256
                WHERE id = :id
                """
            ),
            {
                "id": row["id"],
                "source_file_path": source_file_meta.source_file_path,
                "source_file_url": source_file_meta.source_file_url,
                "source_file_sha256": source_file_meta.source_file_sha256,
            },
        )
        summary["page_snapshots_updated"] += 1

    return summary


def enqueue_site_data_page(
    conn: Connection,
    *,
    program_id: str,
    page_url: str,
    page_type: str,
    discovery_method: str,
    is_seed: bool = False,
    discovered_from_page_id: str | None = None,
    fetch_method: str | None = None,
    crawl_note: str | None = None,
    page_meta_json: dict[str, Any] | None = None,
) -> tuple[str, bool]:
    return upsert_site_data_page_current(
        conn,
        program_id=program_id,
        page_url=page_url,
        page_type=page_type,
        is_seed=is_seed,
        discovered_from_page_id=discovered_from_page_id,
        discovery_method=discovery_method,
        is_active=True,
        fetch_status="queued",
        title=None,
        http_status=None,
        content_type=None,
        fetch_method=fetch_method,
        crawl_note=crawl_note,
        html_hash=None,
        text_hash=None,
        raw_html=None,
        normalized_text=None,
        page_meta_json=page_meta_json or {},
        fetched_at=None,
    )


def upsert_site_data_page_current(
    conn: Connection,
    *,
    program_id: str,
    page_url: str,
    page_type: str,
    is_seed: bool,
    discovered_from_page_id: str | None,
    discovery_method: str,
    is_active: bool,
    fetch_status: str,
    title: str | None,
    http_status: int | None,
    content_type: str | None,
    fetch_method: str | None,
    crawl_note: str | None,
    html_hash: str | None,
    text_hash: str | None,
    raw_html: str | None,
    normalized_text: str | None,
    page_meta_json: dict[str, Any] | None,
    fetched_at: datetime | None = None,
) -> tuple[str, bool]:
    fetched_value = fetched_at or datetime.now(UTC)
    source_file_meta = maybe_store_source_file(
        program_id=program_id,
        page_url=page_url,
        content_type=content_type,
        raw_html=raw_html,
    )
    existing = conn.execute(
        text(
            """
            SELECT
              id,
              page_type,
              is_seed,
              discovered_from_page_id,
              discovery_method,
              is_active,
              fetch_status,
              title,
              http_status,
              content_type,
              fetch_method,
              crawl_note,
              html_hash,
              text_hash,
              source_file_path,
              source_file_url,
              source_file_sha256,
              raw_html,
              normalized_text,
              page_meta_json
            FROM public.site_data_pages_current
            WHERE program_id = :program_id
              AND page_url = :page_url
            """
        ),
        {"program_id": program_id, "page_url": page_url},
    ).mappings().first()

    merged_meta = dict(existing.get("page_meta_json") or {}) if existing else {}
    merged_meta.update(page_meta_json or {})
    meta_text = json.dumps(merged_meta, ensure_ascii=True, sort_keys=True)

    effective_fetch_method = fetch_method if fetch_method is not None else (str(existing.get("fetch_method")) if existing and existing.get("fetch_method") else None)
    effective_crawl_note = crawl_note if crawl_note is not None else (str(existing.get("crawl_note")) if existing and existing.get("crawl_note") else None)
    effective_source_file_path = (
        source_file_meta.source_file_path
        if source_file_meta is not None
        else (str(existing.get("source_file_path")) if existing and existing.get("source_file_path") else None)
    )
    effective_source_file_url = (
        source_file_meta.source_file_url
        if source_file_meta is not None
        else (str(existing.get("source_file_url")) if existing and existing.get("source_file_url") else None)
    )
    effective_source_file_sha256 = (
        source_file_meta.source_file_sha256
        if source_file_meta is not None
        else (str(existing.get("source_file_sha256")) if existing and existing.get("source_file_sha256") else None)
    )

    changed = existing is None or any(
        [
            str(existing.get("page_type") or "") != page_type,
            bool(existing.get("is_seed")) != is_seed,
            (str(existing.get("discovered_from_page_id")) if existing.get("discovered_from_page_id") else None)
            != discovered_from_page_id,
            str(existing.get("discovery_method") or "") != discovery_method,
            bool(existing.get("is_active")) != is_active,
            str(existing.get("fetch_status") or "") != fetch_status,
            str(existing.get("title") or "") != str(title or ""),
            existing.get("http_status") != http_status,
            str(existing.get("content_type") or "") != str(content_type or ""),
            str(existing.get("fetch_method") or "") != str(effective_fetch_method or ""),
            str(existing.get("crawl_note") or "") != str(effective_crawl_note or ""),
            str(existing.get("html_hash") or "") != str(html_hash or ""),
            str(existing.get("text_hash") or "") != str(text_hash or ""),
            str(existing.get("source_file_path") or "") != str(effective_source_file_path or ""),
            str(existing.get("source_file_url") or "") != str(effective_source_file_url or ""),
            str(existing.get("source_file_sha256") or "") != str(effective_source_file_sha256 or ""),
            str(existing.get("raw_html") or "") != str(raw_html or ""),
            str(existing.get("normalized_text") or "") != str(normalized_text or ""),
            json.dumps(existing.get("page_meta_json") or {}, ensure_ascii=True, sort_keys=True) != meta_text,
        ]
    )

    if existing is None:
        current_id = str(
            conn.execute(
                text(
                    """
                    INSERT INTO public.site_data_pages_current
                      (program_id, page_url, page_type, is_seed, discovered_from_page_id, discovery_method,
                       is_active, fetch_status, title, http_status, content_type, fetch_method, crawl_note, html_hash, text_hash,
                       source_file_path, source_file_url, source_file_sha256, raw_html, normalized_text, page_meta_json, fetched_at)
                    VALUES
                      (:program_id, :page_url, :page_type, :is_seed, :discovered_from_page_id, :discovery_method,
                       :is_active, :fetch_status, :title, :http_status, :content_type, :fetch_method, :crawl_note, :html_hash, :text_hash,
                       :source_file_path, :source_file_url, :source_file_sha256, :raw_html, :normalized_text, CAST(:page_meta_json AS jsonb), :fetched_at)
                    RETURNING id
                    """
                ),
                {
                    "program_id": program_id,
                    "page_url": page_url,
                    "page_type": page_type,
                    "is_seed": is_seed,
                    "discovered_from_page_id": discovered_from_page_id,
                    "discovery_method": discovery_method,
                    "is_active": is_active,
                    "fetch_status": fetch_status,
                    "title": title,
                    "http_status": http_status,
                    "content_type": content_type,
                    "fetch_method": effective_fetch_method,
                    "crawl_note": effective_crawl_note,
                    "html_hash": html_hash,
                    "text_hash": text_hash,
                    "source_file_path": effective_source_file_path,
                    "source_file_url": effective_source_file_url,
                    "source_file_sha256": effective_source_file_sha256,
                    "raw_html": raw_html,
                    "normalized_text": normalized_text,
                    "page_meta_json": meta_text,
                    "fetched_at": fetched_value,
                },
            ).scalar_one()
        )
    else:
        current_id = str(existing["id"])
        conn.execute(
            text(
                """
                UPDATE public.site_data_pages_current
                SET
                  page_type = :page_type,
                  is_seed = :is_seed,
                  discovered_from_page_id = :discovered_from_page_id,
                  discovery_method = :discovery_method,
                  is_active = :is_active,
                  fetch_status = :fetch_status,
                  title = :title,
                  http_status = :http_status,
                  content_type = :content_type,
                  fetch_method = :fetch_method,
                  crawl_note = :crawl_note,
                  html_hash = :html_hash,
                  text_hash = :text_hash,
                  source_file_path = :source_file_path,
                  source_file_url = :source_file_url,
                  source_file_sha256 = :source_file_sha256,
                  raw_html = :raw_html,
                  normalized_text = :normalized_text,
                  page_meta_json = CAST(:page_meta_json AS jsonb),
                  fetched_at = :fetched_at
                WHERE id = :current_id
                """
            ),
            {
                "current_id": current_id,
                "page_type": page_type,
                "is_seed": is_seed,
                "discovered_from_page_id": discovered_from_page_id,
                "discovery_method": discovery_method,
                "is_active": is_active,
                "fetch_status": fetch_status,
                "title": title,
                "http_status": http_status,
                "content_type": content_type,
                "fetch_method": effective_fetch_method,
                "crawl_note": effective_crawl_note,
                "html_hash": html_hash,
                "text_hash": text_hash,
                "source_file_path": effective_source_file_path,
                "source_file_url": effective_source_file_url,
                "source_file_sha256": effective_source_file_sha256,
                "raw_html": raw_html,
                "normalized_text": normalized_text,
                "page_meta_json": meta_text,
                "fetched_at": fetched_value,
            },
        )

    return current_id, changed


def insert_site_data_page_snapshot(
    conn: Connection,
    *,
    page_current_id: str,
    page_url: str,
    http_status: int | None,
    fetch_method: str | None,
    crawl_note: str | None,
    html_hash: str | None,
    text_hash: str | None,
    raw_html: str | None,
    normalized_text: str | None,
    page_meta_json: dict[str, Any] | None,
    content_type: str | None = None,
    program_id: str | None = None,
    fetched_at: datetime | None = None,
) -> None:
    fetched_value = fetched_at or datetime.now(UTC)
    effective_program_id = program_id
    if effective_program_id is None:
        effective_program_id = conn.execute(
            text("SELECT program_id FROM public.site_data_pages_current WHERE id = :page_current_id"),
            {"page_current_id": page_current_id},
        ).scalar_one()
    source_file_meta = maybe_store_source_file(
        program_id=str(effective_program_id),
        page_url=page_url,
        content_type=content_type,
        raw_html=raw_html,
    )
    conn.execute(
        text(
            """
            INSERT INTO public.site_data_page_snapshots
              (page_current_id, page_url, http_status, fetch_method, crawl_note, html_hash, text_hash,
               source_file_path, source_file_url, source_file_sha256, raw_html, normalized_text, page_meta_json, fetched_at)
            VALUES
              (:page_current_id, :page_url, :http_status, :fetch_method, :crawl_note, :html_hash, :text_hash,
               :source_file_path, :source_file_url, :source_file_sha256, :raw_html, :normalized_text,
               CAST(:page_meta_json AS jsonb), :fetched_at)
            ON CONFLICT (page_current_id, html_hash, text_hash)
            DO NOTHING
            """
        ),
        {
            "page_current_id": page_current_id,
            "page_url": page_url,
            "http_status": http_status,
            "fetch_method": fetch_method,
            "crawl_note": crawl_note,
            "html_hash": html_hash,
            "text_hash": text_hash,
            "source_file_path": source_file_meta.source_file_path if source_file_meta else None,
            "source_file_url": source_file_meta.source_file_url if source_file_meta else None,
            "source_file_sha256": source_file_meta.source_file_sha256 if source_file_meta else None,
            "raw_html": raw_html,
            "normalized_text": normalized_text,
            "page_meta_json": json.dumps(page_meta_json or {}, ensure_ascii=True, sort_keys=True),
            "fetched_at": fetched_value,
        },
    )


def upsert_site_data_program_application_item(
    conn: Connection,
    *,
    program_id: str,
    item_key: str,
    value_text: str | None,
    value_number: float | None,
    value_date: date | None,
    value_json: dict[str, Any] | None,
    note: str | None,
    evidence_snippet: str | None,
    source_url: str,
) -> None:
    raw_value = _format_application_value(
        value_text=value_text,
        value_number=value_number,
        value_date=value_date,
        value_json=value_json,
    )
    if item_key == "interview_period":
        updates = _parse_interview_period_value(raw_value)
        updates["interview_note"] = _format_note(note=note, evidence_snippet=evidence_snippet, source_url=source_url) or raw_value
        _merge_site_data_program_updates(
            conn,
            program_id=program_id,
            updates=updates,
            merge_fields={"interview_note"},
        )
        return

    if item_key not in {
        "application_open",
        "final_deadline",
        "cohort_start_date",
        "cohort_start_month",
        "cohort_start_term",
    }:
        raise ValueError(f"Unsupported application item_key: {item_key}")

    existing_row = _get_site_data_program_row(conn, program_id=program_id) or {}
    updates = _derive_application_normalized_updates(
        item_key=item_key,
        raw_value=raw_value,
        manual_note=note,
        evidence_snippet=evidence_snippet,
        existing_row=existing_row,
    )
    _merge_site_data_program_updates(
        conn,
        program_id=program_id,
        updates=updates,
        merge_fields=set(),
    )


def upsert_site_data_program_requirement_item(
    conn: Connection,
    *,
    program_id: str,
    item_key: str,
    requirement_level: str,
    stage: str,
    value_text: str | None,
    value_number: float | None,
    value_bool: bool | None,
    value_json: dict[str, Any] | None,
    unit: str | None,
    applies_to: str | None,
    note: str | None,
    evidence_snippet: str | None,
    source_url: str,
) -> None:
    note_value = _format_requirement_note(
        requirement_level=requirement_level,
        stage=stage,
        unit=unit,
        applies_to=applies_to,
        note=note,
        evidence_snippet=evidence_snippet,
        source_url=source_url,
    )
    raw_value = _format_requirement_value(
        value_text=value_text,
        value_number=value_number,
        value_bool=value_bool,
        value_json=value_json,
        unit=unit,
        applies_to=applies_to,
    )

    updates: dict[str, Any]
    merge_fields: set[str]

    if item_key == "gpa_min":
        updates = {
            "gpa_min": _extract_first_numeric(raw_value or note_value),
        }
        merge_fields = set()
    elif item_key == "science_gpa_min":
        updates = {
            "science_gpa_min": _extract_first_numeric(raw_value or note_value),
        }
        merge_fields = set()
    elif item_key == "english_requirement":
        updates = {
            "english_requirement": requirement_level,
        }
        merge_fields = set()
    elif item_key == "gre":
        gre_details = _parse_gre_details(raw_value=raw_value, note_value=note_value, requirement_level=requirement_level)
        updates = {
            "gre_requirement": requirement_level,
            "gre_min_total": gre_details["gre_min_total"],
            "gre_min_verbal": gre_details["gre_min_verbal"],
            "gre_min_quantitative": gre_details["gre_min_quantitative"],
            "gre_min_writing": gre_details["gre_min_writing"],
            "gre_valid_within_years": gre_details["gre_valid_within_years"],
            "gre_requirement_note": gre_details["gre_requirement_note"],
        }
        merge_fields = {"gre_requirement_note"}
    elif item_key == "icu_years":
        updates = {
            "icu_years_min": _extract_first_numeric(raw_value),
            "icu_requirement_note": note_value or raw_value,
        }
        merge_fields = {"icu_requirement_note"}
    elif item_key == "shadowing":
        shadowing_number = _extract_first_numeric(raw_value)
        updates = {
            "shadowing_requirement": requirement_level,
            "shadowing_hours": shadowing_number if unit == "hours" else None,
            "shadowing_note": note_value or raw_value,
        }
        merge_fields = {"shadowing_note"}
    elif item_key == "recommendation":
        updates = {
            "recommendation_count": _extract_first_integer(raw_value),
            "recommendation_note": note_value,
        }
        merge_fields = {"recommendation_note"}
    elif item_key == "interview":
        updates = {
            "interview_note": note_value,
        }
        merge_fields = {"interview_note"}
    elif item_key == "rn_license":
        updates = {
            "rn_license_note": note_value,
        }
        merge_fields = {"rn_license_note"}
    elif item_key == "essay":
        updates = {
            "essay_note": note_value,
        }
        merge_fields = {"essay_note"}
    elif item_key == "resume_cv":
        updates = {
            "resume_cv_note": note_value,
        }
        merge_fields = {"resume_cv_note"}
    else:
        raise ValueError(f"Unsupported requirement item_key: {item_key}")

    _merge_site_data_program_updates(
        conn,
        program_id=program_id,
        updates=updates,
        merge_fields=merge_fields,
    )


def upsert_site_detail_english_score(
    conn: Connection,
    *,
    program_id: str,
    page_current_id: str | None,
    exam_key: str,
    stage: str,
    applies_to: str | None,
    overall_score_text: str | None,
    overall_score_numeric: float | None,
    speaking_score_text: str | None,
    speaking_score_numeric: float | None,
    writing_score_text: str | None,
    writing_score_numeric: float | None,
    reading_score_text: str | None,
    reading_score_numeric: float | None,
    listening_score_text: str | None,
    listening_score_numeric: float | None,
    note: str | None,
    waiver_note: str | None,
    evidence_snippet: str | None,
    source_url: str,
) -> None:
    _ensure_site_data_program(conn, program_id=program_id)
    conn.execute(
        text(
            """
            INSERT INTO public.site_detail_english_scores
              (program_id, page_current_id, exam_key, stage, applies_to, overall_score_text, overall_score_numeric,
               speaking_score_text, speaking_score_numeric, writing_score_text, writing_score_numeric,
               reading_score_text, reading_score_numeric, listening_score_text, listening_score_numeric,
               note, waiver_note, evidence_snippet, source_url)
            VALUES
              (:program_id, :page_current_id, :exam_key, :stage, :applies_to, :overall_score_text, :overall_score_numeric,
               :speaking_score_text, :speaking_score_numeric, :writing_score_text, :writing_score_numeric,
               :reading_score_text, :reading_score_numeric, :listening_score_text, :listening_score_numeric,
               :note, :waiver_note, :evidence_snippet, :source_url)
            ON CONFLICT (program_id, exam_key, applies_to, source_url)
            DO UPDATE SET
              page_current_id = EXCLUDED.page_current_id,
              stage = EXCLUDED.stage,
              overall_score_text = EXCLUDED.overall_score_text,
              overall_score_numeric = EXCLUDED.overall_score_numeric,
              speaking_score_text = EXCLUDED.speaking_score_text,
              speaking_score_numeric = EXCLUDED.speaking_score_numeric,
              writing_score_text = EXCLUDED.writing_score_text,
              writing_score_numeric = EXCLUDED.writing_score_numeric,
              reading_score_text = EXCLUDED.reading_score_text,
              reading_score_numeric = EXCLUDED.reading_score_numeric,
              listening_score_text = EXCLUDED.listening_score_text,
              listening_score_numeric = EXCLUDED.listening_score_numeric,
              note = EXCLUDED.note,
              waiver_note = EXCLUDED.waiver_note,
              evidence_snippet = EXCLUDED.evidence_snippet
            """
        ),
        {
            "program_id": program_id,
            "page_current_id": page_current_id,
            "exam_key": exam_key,
            "stage": stage,
            "applies_to": applies_to,
            "overall_score_text": overall_score_text,
            "overall_score_numeric": overall_score_numeric,
            "speaking_score_text": speaking_score_text,
            "speaking_score_numeric": speaking_score_numeric,
            "writing_score_text": writing_score_text,
            "writing_score_numeric": writing_score_numeric,
            "reading_score_text": reading_score_text,
            "reading_score_numeric": reading_score_numeric,
            "listening_score_text": listening_score_text,
            "listening_score_numeric": listening_score_numeric,
            "note": note,
            "waiver_note": waiver_note,
            "evidence_snippet": evidence_snippet,
            "source_url": source_url,
        },
    )


def upsert_site_detail_certification(
    conn: Connection,
    *,
    program_id: str,
    page_current_id: str | None,
    cert_key: str,
    requirement_level: str,
    stage_raw: str | None,
    note: str | None,
    evidence_snippet: str | None,
    source_url: str,
) -> None:
    _ensure_site_data_program(conn, program_id=program_id)
    conn.execute(
        text(
            """
            INSERT INTO public.site_detail_certifications
              (program_id, page_current_id, cert_key, requirement_level, stage_raw,
               note, evidence_snippet, source_url)
            VALUES
              (:program_id, :page_current_id, :cert_key, :requirement_level, :stage_raw,
               :note, :evidence_snippet, :source_url)
            ON CONFLICT (program_id, cert_key, stage_raw, source_url)
            DO UPDATE SET
              page_current_id = EXCLUDED.page_current_id,
              requirement_level = EXCLUDED.requirement_level,
              note = EXCLUDED.note,
              evidence_snippet = EXCLUDED.evidence_snippet
            """
        ),
        {
            "program_id": program_id,
            "page_current_id": page_current_id,
            "cert_key": cert_key,
            "requirement_level": requirement_level,
            "stage_raw": stage_raw,
            "note": note,
            "evidence_snippet": evidence_snippet,
            "source_url": source_url,
        },
    )


def insert_site_detail_prerequisite(
    conn: Connection,
    *,
    program_id: str,
    page_current_id: str | None,
    subject_key: str,
    requirement_level: str,
    min_credits: float | None,
    min_grade: str | None,
    lab_required: bool | None,
    recency_note: str | None,
    equivalency_note: str | None,
    note: str | None,
    evidence_snippet: str | None,
    source_url: str,
) -> None:
    _ensure_site_data_program(conn, program_id=program_id)
    conn.execute(
        text(
            """
            INSERT INTO public.site_detail_prerequisites
              (program_id, page_current_id, subject_key, requirement_level, min_credits, min_grade,
               lab_required, recency_note, equivalency_note, note, evidence_snippet, source_url)
            VALUES
              (:program_id, :page_current_id, :subject_key, :requirement_level, :min_credits, :min_grade,
               :lab_required, :recency_note, :equivalency_note, :note, :evidence_snippet, :source_url)
            """
        ),
        {
            "program_id": program_id,
            "page_current_id": page_current_id,
            "subject_key": subject_key,
            "requirement_level": requirement_level,
            "min_credits": min_credits,
            "min_grade": min_grade,
            "lab_required": lab_required,
            "recency_note": recency_note,
            "equivalency_note": equivalency_note,
            "note": note,
            "evidence_snippet": evidence_snippet,
            "source_url": source_url,
        },
    )


def delete_site_detail_prerequisite_v2_rows(
    conn: Connection,
    *,
    program_id: str,
) -> None:
    conn.execute(
        text(
            """
            DELETE FROM public.site_detail_prerequisites_v2
            WHERE program_id = :program_id
            """
        ),
        {"program_id": program_id},
    )


def insert_site_detail_prerequisite_v2(
    conn: Connection,
    *,
    program_id: str,
    page_current_id: str | None,
    rule_no: int,
    branch_no: int,
    row_no: int,
    subject_key: str | None,
    subject_form: str | None,
    display_label: str,
    tooltip_note: str | None,
    requirement_level: str,
    min_credits: float | None,
    min_grade: str | None,
    lab_required: bool | None,
    recency_note: str | None,
    equivalency_note: str | None,
    note: str | None,
    evidence_snippet: str | None,
    source_url: str,
) -> None:
    _ensure_site_data_program(conn, program_id=program_id)
    normalized_subject_key = _normalize_prerequisite_v2_subject_key(subject_key)
    conn.execute(
        text(
            """
            INSERT INTO public.site_detail_prerequisites_v2
              (program_id, page_current_id, rule_no, branch_no, row_no, subject_key, subject_form,
               display_label, tooltip_note, requirement_level, min_credits, min_grade, lab_required,
               recency_note, equivalency_note, note, evidence_snippet, source_url)
            VALUES
              (:program_id, :page_current_id, :rule_no, :branch_no, :row_no, :subject_key, :subject_form,
               :display_label, :tooltip_note, :requirement_level, :min_credits, :min_grade, :lab_required,
               :recency_note, :equivalency_note, :note, :evidence_snippet, :source_url)
            ON CONFLICT (program_id, rule_no, branch_no, row_no, subject_key, display_label, source_url)
            DO UPDATE SET
              page_current_id = EXCLUDED.page_current_id,
              subject_form = EXCLUDED.subject_form,
              tooltip_note = EXCLUDED.tooltip_note,
              requirement_level = EXCLUDED.requirement_level,
              min_credits = EXCLUDED.min_credits,
              min_grade = EXCLUDED.min_grade,
              lab_required = EXCLUDED.lab_required,
              recency_note = EXCLUDED.recency_note,
              equivalency_note = EXCLUDED.equivalency_note,
              note = EXCLUDED.note,
              evidence_snippet = EXCLUDED.evidence_snippet
            """
        ),
        {
            "program_id": program_id,
            "page_current_id": page_current_id,
            "rule_no": rule_no,
            "branch_no": branch_no,
            "row_no": row_no,
            "subject_key": normalized_subject_key,
            "subject_form": subject_form,
            "display_label": display_label,
            "tooltip_note": tooltip_note,
            "requirement_level": requirement_level,
            "min_credits": min_credits,
            "min_grade": min_grade,
            "lab_required": lab_required,
            "recency_note": recency_note,
            "equivalency_note": equivalency_note,
            "note": note,
            "evidence_snippet": evidence_snippet,
            "source_url": source_url,
        },
    )


def _normalize_prerequisite_v2_subject_key(subject_key: str | None) -> str | None:
    raw = str(subject_key or "").strip()
    if not raw:
        return None
    return _PREREQUISITE_V2_SUBJECT_KEY_MAP.get(raw, raw)


def upsert_site_detail_cost_item(
    conn: Connection,
    *,
    program_id: str,
    page_current_id: str | None,
    item_key: str,
    amount_text: str | None,
    amount_number: float | None,
    currency: str | None,
    cadence: str | None,
    residency_scope: str | None,
    delivery_scope: str | None,
    location_scope: str | None,
    track_scope: str | None,
    applies_to: str | None,
    effective_period_text: str | None,
    note: str | None,
    evidence_snippet: str | None,
    source_url: str,
) -> None:
    _ensure_site_data_program(conn, program_id=program_id)
    conn.execute(
        text(
            """
            INSERT INTO public.site_detail_cost_items
              (program_id, page_current_id, item_key, amount_text, amount_numeric, currency, cadence,
               residency_scope, delivery_scope, location_scope, track_scope, applies_to, effective_period_text,
               note, evidence_snippet, source_url)
            VALUES
              (:program_id, :page_current_id, :item_key, :amount_text, :amount_numeric, :currency, :cadence,
               :residency_scope, :delivery_scope, :location_scope, :track_scope, :applies_to, :effective_period_text,
               :note, :evidence_snippet, :source_url)
            ON CONFLICT (program_id, item_key, amount_text, cadence, residency_scope, delivery_scope, location_scope, track_scope, source_url)
            DO UPDATE SET
              page_current_id = EXCLUDED.page_current_id,
              amount_numeric = EXCLUDED.amount_numeric,
              currency = EXCLUDED.currency,
              applies_to = EXCLUDED.applies_to,
              effective_period_text = EXCLUDED.effective_period_text,
              note = EXCLUDED.note,
              evidence_snippet = EXCLUDED.evidence_snippet
            """
        ),
        {
            "program_id": program_id,
            "page_current_id": page_current_id,
            "item_key": item_key,
            "amount_text": amount_text,
            "amount_numeric": amount_number,
            "currency": currency,
            "cadence": cadence,
            "residency_scope": residency_scope,
            "delivery_scope": delivery_scope,
            "location_scope": location_scope,
            "track_scope": track_scope,
            "applies_to": applies_to,
            "effective_period_text": effective_period_text,
            "note": note,
            "evidence_snippet": evidence_snippet,
            "source_url": source_url,
        },
    )


def upsert_site_data_program_outcome_item(
    conn: Connection,
    *,
    program_id: str,
    item_key: str,
    value_number: float | None,
    value_bool: bool | None,
    value_text: str | None,
    unit: str | None,
    note: str | None,
    evidence_snippet: str | None,
    source_url: str,
) -> None:
    raw_value = _format_outcome_value(
        value_number=value_number,
        value_bool=value_bool,
        value_text=value_text,
        unit=unit,
    )
    note_value = _format_note(note=note, evidence_snippet=evidence_snippet, source_url=source_url)

    if item_key == "credits":
        updates = {"credits": _extract_first_numeric(raw_value)}
        merge_fields = set()
    elif item_key == "duration_months":
        updates = {"duration_months": _extract_first_integer(raw_value)}
        merge_fields = set()
    elif item_key == "class_size":
        range_values = _extract_numeric_range(raw_value)
        updates = {
            "class_size_min": int(range_values[0]) if range_values[0] is not None else None,
            "class_size_max": int(range_values[1]) if range_values[1] is not None else None,
        }
        merge_fields = set()
    elif item_key == "attrition_rate":
        updates = {"attrition_rate": _extract_first_numeric(raw_value)}
        merge_fields = set()
    elif item_key == "employment_rate":
        updates = {"employment_rate": _extract_first_numeric(raw_value)}
        merge_fields = set()
    elif item_key == "nce_first_time_pass_rate":
        updates = {"nce_first_time_pass_rate": _extract_first_numeric(raw_value)}
        merge_fields = set()
    else:
        raise ValueError(f"Unsupported outcome item_key: {item_key}")

    _merge_site_data_program_updates(
        conn,
        program_id=program_id,
        updates=updates,
        merge_fields=merge_fields,
    )


def _ensure_site_data_program(conn: Connection, *, program_id: str) -> None:
    conn.execute(
        text(
            """
            INSERT INTO public.site_data_programs (program_id)
            VALUES (:program_id)
            ON CONFLICT (program_id) DO NOTHING
            """
        ),
        {"program_id": program_id},
    )


def _get_site_data_program_row(conn: Connection, *, program_id: str) -> dict[str, Any] | None:
    row = conn.execute(
        text("SELECT * FROM public.site_data_programs WHERE program_id = :program_id"),
        {"program_id": program_id},
    ).mappings().first()
    return dict(row) if row else None


def _update_site_data_program_row(
    conn: Connection,
    *,
    program_id: str,
    updates: dict[str, Any],
) -> None:
    filtered_updates = {key: value for key, value in updates.items() if value is not None}
    if not filtered_updates:
        return
    assignments = ", ".join(f"{column} = :{column}" for column in filtered_updates)
    params = {"program_id": program_id, **filtered_updates}
    conn.execute(
        text(f"UPDATE public.site_data_programs SET {assignments} WHERE program_id = :program_id"),
        params,
    )


def _merge_site_data_program_updates(
    conn: Connection,
    *,
    program_id: str,
    updates: dict[str, Any],
    merge_fields: set[str],
) -> None:
    _ensure_site_data_program(conn, program_id=program_id)
    existing = _get_site_data_program_row(conn, program_id=program_id)
    assert existing is not None

    final_updates: dict[str, Any] = {}
    for key, new_value in updates.items():
        if new_value is None:
            continue
        current_value = existing.get(key)
        if key in merge_fields:
            final_updates[key] = _merge_text(current_value, new_value)
        elif isinstance(new_value, bool):
            final_updates[key] = new_value
        else:
            final_updates[key] = new_value

    if not final_updates:
        return

    _update_site_data_program_row(conn, program_id=program_id, updates=final_updates)


def _format_application_value(
    *,
    value_text: str | None,
    value_number: float | None,
    value_date: date | None,
    value_json: dict[str, Any] | None,
) -> str | None:
    if value_text:
        return value_text.strip()
    if value_date:
        return value_date.isoformat()
    if value_number is not None:
        return _format_float(value_number)
    if value_json:
        return json.dumps(value_json, ensure_ascii=True, sort_keys=True)
    return None


def _format_requirement_value(
    *,
    value_text: str | None,
    value_number: float | None,
    value_bool: bool | None,
    value_json: dict[str, Any] | None,
    unit: str | None,
    applies_to: str | None,
) -> str | None:
    base = value_text.strip() if value_text else None
    if base is None and value_number is not None:
        base = _format_float(value_number)
    if base is None and value_bool is not None:
        base = "yes" if value_bool else "no"
    if base is None and value_json:
        base = json.dumps(value_json, ensure_ascii=True, sort_keys=True)
    if base is None:
        return None
    extras = []
    if unit:
        extras.append(unit)
    if applies_to:
        extras.append(applies_to)
    return " ".join([base, *extras]).strip()


def _format_outcome_value(
    *,
    value_number: float | None,
    value_bool: bool | None,
    value_text: str | None,
    unit: str | None,
) -> str | None:
    base = value_text.strip() if value_text else None
    if base is None and value_number is not None:
        base = _format_float(value_number)
    if base is None and value_bool is not None:
        base = "yes" if value_bool else "no"
    if base is None:
        return None
    return f"{base} {unit}".strip() if unit else base


def _format_requirement_note(
    *,
    requirement_level: str,
    stage: str,
    unit: str | None,
    applies_to: str | None,
    note: str | None,
    evidence_snippet: str | None,
    source_url: str,
) -> str | None:
    if note:
        return note.strip()
    if evidence_snippet:
        return evidence_snippet.strip()
    return None


def _format_note(*, note: str | None, evidence_snippet: str | None, source_url: str) -> str | None:
    if note:
        return note.strip()
    if evidence_snippet:
        return evidence_snippet.strip()
    return None


def _format_float(value: float) -> str:
    formatted = f"{value:.2f}".rstrip("0").rstrip(".")
    return formatted


def _extract_first_numeric(value: str | None) -> float | None:
    if not value:
        return None
    match = re.search(r"(?<![A-Za-z0-9])(\d+(?:\.\d+)?)", value.replace(",", ""))
    if not match:
        return None
    return float(match.group(1))


def _extract_first_integer(value: str | None) -> int | None:
    parsed = _extract_first_numeric(value)
    if parsed is None:
        return None
    return int(parsed)


def _extract_numeric_range(value: str | None) -> tuple[float | None, float | None]:
    if not value:
        return (None, None)
    cleaned = value.replace(",", "")
    range_match = re.search(r"(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)", cleaned)
    if range_match:
        return (float(range_match.group(1)), float(range_match.group(2)))
    first = _extract_first_numeric(value)
    if first is None:
        return (None, None)
    return (first, first)


def _extract_quantity_shape(value: str | None) -> tuple[float | None, float | None, str | None]:
    if not value:
        return (None, None, None)
    cleaned = value.strip().lower()
    min_value, max_value = _extract_numeric_range(value)
    if min_value is None:
        return (None, None, None)
    if re.search(r"\d+\s*-\s*\d+", value.replace(",", "")):
        return (min_value, max_value, "range")
    if "more than" in cleaned:
        return (min_value, None, "more_than")
    if "at least" in cleaned or "minimum" in cleaned:
        return (min_value, None, "at_least")
    if "about" in cleaned or "approximately" in cleaned or "approx" in cleaned:
        return (min_value, None, "approximate")
    return (min_value, max_value, "exact")


def _parse_gre_details(
    *,
    raw_value: str | None,
    note_value: str | None,
    requirement_level: str,
) -> dict[str, Any]:
    text_value = " ".join(part for part in [raw_value, note_value] if part).strip()
    normalized = re.sub(r"\s+", " ", text_value)
    note_text = note_value or normalized or None

    def capture(pattern: str) -> float | None:
        match = re.search(pattern, normalized, re.IGNORECASE)
        if not match:
            return None
        return float(match.group(1))

    years_match = re.search(r"within the past (\d+) years", normalized, re.IGNORECASE)

    return {
        "gre_min_total": capture(r"(?:total score (?:above|over|of|at least|minimum of)|total)\s+(\d+(?:\.\d+)?)"),
        "gre_min_verbal": capture(r"(\d+(?:\.\d+)?)\s+verbal"),
        "gre_min_quantitative": capture(r"(\d+(?:\.\d+)?)\s+quantitative"),
        "gre_min_writing": capture(r"(\d+(?:\.\d+)?)\s+(?:analytical writing|writing)"),
        "gre_valid_within_years": int(years_match.group(1)) if years_match else None,
        "gre_requirement_note": note_text,
    }
def _derive_application_normalized_updates(
    *,
    item_key: str,
    raw_value: str | None,
    manual_note: str | None,
    evidence_snippet: str | None,
    existing_row: dict[str, Any],
) -> dict[str, Any]:
    if not raw_value:
        return {}

    if item_key == "application_open":
        return _parse_schedule_date_value(
            raw_value,
            prefix="application_open",
            manual_note=manual_note,
            evidence_snippet=evidence_snippet,
            existing_row=existing_row,
        )
    if item_key == "final_deadline":
        return _parse_schedule_date_value(
            raw_value,
            prefix="final_deadline",
            manual_note=manual_note,
            evidence_snippet=evidence_snippet,
            existing_row=existing_row,
        )
    if item_key == "cohort_start_date":
        parsed_date = _parse_explicit_date(raw_value)
        return {
            "cohort_start_date": parsed_date,
            "cohort_start_note": _first_nonempty(
                manual_note,
                _extract_schedule_context(raw_value, exact_date=parsed_date),
                evidence_snippet,
            ),
        }
    if item_key == "cohort_start_month":
        return {
            "cohort_start_note": _first_nonempty(manual_note, raw_value, evidence_snippet),
        }
    if item_key == "cohort_start_term":
        return {
            "cohort_start_term": raw_value,
            "cohort_start_note": _first_nonempty(manual_note, evidence_snippet),
        }
    return {}


def _parse_interview_period_value(value: str | None) -> dict[str, Any]:
    if not value:
        return {}

    year_match = re.search(r"\b(20\d{2})\b", value)
    year = int(year_match.group(1)) if year_match else None
    if year is None:
        return {}

    month_day_matches = re.findall(
        r"\b(January|February|March|April|May|June|July|August|September|October|November|December|"
        r"Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\.?\s+(\d{1,2})\b",
        value,
        flags=re.IGNORECASE,
    )
    if not month_day_matches:
        return {}

    parsed_dates: list[date] = []
    for month_text, day_text in month_day_matches:
        month = _extract_month_from_text(month_text)
        if month is None:
            continue
        parsed_dates.append(date(year, month, int(day_text)))

    if not parsed_dates:
        return {}

    parsed_dates.sort()
    return {
        "interview_start_date": parsed_dates[0],
        "interview_end_date": parsed_dates[-1],
    }


def _parse_schedule_date_value(
    value: str,
    *,
    prefix: str,
    manual_note: str | None,
    evidence_snippet: str | None,
    existing_row: dict[str, Any],
    reference_date: date | None = None,
) -> dict[str, Any]:
    parsed_date = _parse_explicit_date(value)
    if parsed_date is not None:
        return {
            prefix: parsed_date,
            f"{prefix}_note": _first_nonempty(
                manual_note,
                _extract_schedule_context(value, exact_date=parsed_date),
                evidence_snippet,
            ),
        }

    month_day = _parse_month_day_without_year(value)
    if month_day is None:
        return {
            f"{prefix}_note": _first_nonempty(manual_note, value, evidence_snippet),
        }

    month, day = month_day
    inferred_year = _infer_schedule_year(
        prefix=prefix,
        month_day=month_day,
        manual_note=manual_note,
        evidence_snippet=evidence_snippet,
        existing_row=existing_row,
        reference_date=reference_date,
    )
    recurring_note = f"Original recurring month-day source value: {month:02d}-{day:02d}."
    return {
        prefix: date(inferred_year, month, day),
        f"{prefix}_note": _merge_text(
            _first_nonempty(
                manual_note,
                _extract_schedule_context(value, month_day=month_day),
                evidence_snippet,
            ),
            recurring_note,
        ),
    }


def _infer_schedule_year(
    *,
    prefix: str,
    month_day: tuple[int, int],
    manual_note: str | None,
    evidence_snippet: str | None,
    existing_row: dict[str, Any],
    reference_date: date | None,
) -> int:
    explicit_year = _extract_year_from_text(_first_nonempty(manual_note, evidence_snippet))
    if explicit_year is not None:
        return explicit_year

    paired_prefix = "final_deadline" if prefix == "application_open" else "application_open"
    paired_value = existing_row.get(paired_prefix)
    if isinstance(paired_value, date):
        return paired_value.year

    interview_start_date = existing_row.get("interview_start_date")
    if isinstance(interview_start_date, date):
        return interview_start_date.year

    cohort_start_date = existing_row.get("cohort_start_date")
    if isinstance(cohort_start_date, date):
        candidate = date(cohort_start_date.year, month_day[0], month_day[1])
        return cohort_start_date.year if candidate < cohort_start_date else cohort_start_date.year - 1

    return (reference_date or date.today()).year


def _extract_year_from_text(value: str | None) -> int | None:
    if not value:
        return None
    match = re.search(r"\b(20\d{2})\b", value)
    if not match:
        return None
    return int(match.group(1))


def _parse_explicit_date(value: str) -> date | None:
    cleaned = " ".join(value.replace(".", "").split())
    cleaned = re.sub(r"\b(for|entry|into|the|term|of|following|year|full|consideration)\b.*$", "", cleaned, flags=re.IGNORECASE).strip(", ")
    for fmt in ("%B %d, %Y", "%b %d, %Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(cleaned, fmt).date()
        except ValueError:
            continue
    return None


def _parse_month_day_without_year(value: str) -> tuple[int, int] | None:
    cleaned = value.replace(".", "")
    match = re.search(
        r"\b(January|February|March|April|May|June|July|August|September|October|November|December|"
        r"Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\s+(\d{1,2})\b",
        cleaned,
        re.IGNORECASE,
    )
    if not match:
        return None
    month = _extract_month_from_text(match.group(1))
    if month is None:
        return None
    return month, int(match.group(2))


def _extract_schedule_context(
    value: str,
    *,
    exact_date: date | None = None,
    month_day: tuple[int, int] | None = None,
) -> str | None:
    cleaned = " ".join((value or "").split())
    if not cleaned:
        return None

    if exact_date is not None:
        patterns = [
            rf"^\s*(?:{exact_date.strftime('%B')}|{exact_date.strftime('%b')})\.?\s+{exact_date.day},\s*{exact_date.year}\s*",
        ]
    elif month_day is not None:
        month_name = date(2000, month_day[0], 1).strftime("%B")
        month_short = date(2000, month_day[0], 1).strftime("%b")
        patterns = [
            rf"^\s*(?:{month_name}|{month_short})\.?\s+{month_day[1]}\s*",
        ]
    else:
        patterns = []

    remainder = cleaned
    for pattern in patterns:
        remainder = re.sub(pattern, "", remainder, count=1, flags=re.IGNORECASE).strip(" ,;-")
    remainder = re.sub(r"\b(each year|every year|annually|annual)\b", "", remainder, flags=re.IGNORECASE).strip(" ,;-")
    return remainder or None


def _first_nonempty(*values: str | None) -> str | None:
    for value in values:
        if value is None:
            continue
        stripped = value.strip()
        if stripped:
            return stripped
    return None


def _extract_month_from_text(value: str | None) -> int | None:
    if not value:
        return None
    lowered = value.strip().lower().replace(".", "")
    months = {
        "january": 1,
        "jan": 1,
        "february": 2,
        "feb": 2,
        "march": 3,
        "mar": 3,
        "april": 4,
        "apr": 4,
        "may": 5,
        "june": 6,
        "jun": 6,
        "july": 7,
        "jul": 7,
        "august": 8,
        "aug": 8,
        "september": 9,
        "sep": 9,
        "sept": 9,
        "october": 10,
        "oct": 10,
        "november": 11,
        "nov": 11,
        "december": 12,
        "dec": 12,
    }
    return months.get(lowered)


def _merge_text(existing: Any, new_value: Any) -> str:
    existing_text = str(existing or "").strip()
    new_text = str(new_value or "").strip()
    if not existing_text:
        return new_text
    if not new_text or new_text == existing_text:
        return existing_text
    existing_lines = [line.strip() for line in existing_text.splitlines() if line.strip()]
    if new_text in existing_lines:
        return existing_text
    return "\n".join([*existing_lines, new_text])
