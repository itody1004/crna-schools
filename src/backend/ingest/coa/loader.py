from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
import hashlib
import json
import urllib.request
from typing import Any

from .table import (
    COA_TABLE_URL,
    dedupe_coa_rows,
    extract_city_state,
    parse_coa_rows_from_html,
)
from .matching import (
    build_program_match_index,
    find_direct_candidates,
    score_candidate_program_ids,
    suggest_program_candidates,
)
from .payloads import build_coa_payload
from ...db.repositories.catalog.program_aliases import list_program_match_rows
from ...db.repositories.catalog.program_aliases import upsert_program_alias
from ...db.repositories.catalog.school_programs import (
    update_program_lifecycle,
)
from ...db.repositories.ops.advisory_lock import try_advisory_xact_lock
from ...db.repositories.ops.match_review_queue import (
    resolve_open_reviews_for_source,
    resolve_review_match,
    upsert_open_review,
)
from ...db.repositories.sources.coa import assign_coa_program_match
from ...db.repositories.sources.coa import get_program_id_by_coa_current_id
from ...db.repositories.sources.coa import upsert_coa_current
from ...db.sqlalchemy.connection import connect

LOCK_KEY = 772004102


@dataclass
class COALoadStats:
    source_rows: int = 0
    dedup_rows: int = 0
    loaded_rows: int = 0
    changed_rows: int = 0
    warning_count: int = 0
    skipped_due_to_lock: bool = False


def run_coa_current_load(*, run_type: str = "manual", triggered_by: str = "coa_current") -> COALoadStats:
    _ = triggered_by
    stats = COALoadStats()
    with connect() as conn:
        if not try_advisory_xact_lock(conn, lock_key=LOCK_KEY):
            stats.skipped_due_to_lock = True
            return stats

        resolve_open_reviews_for_source(conn, source_system="coa")
        html_text = _fetch_html(COA_TABLE_URL)
        rows = parse_coa_rows_from_html(html_text, source_url=COA_TABLE_URL)
        deduped, _duplicates = dedupe_coa_rows(rows)
        stats.source_rows = len(rows)
        stats.dedup_rows = len(deduped)

        index = build_program_match_index(list_program_match_rows(conn))
        for row in deduped:
            _city, state = extract_city_state(row.coa_program_name)
            payload = build_coa_payload(row)
            payload_hash = _payload_hash(payload)
            current_id, changed = upsert_coa_current(
                conn,
                coa_program_name_raw=row.coa_program_name,
                coa_program_name_norm=row.coa_program_name_norm,
                source_url=COA_TABLE_URL,
                decision_pdf_url=row.decision_pdf_url,
                payload_json=payload,
                payload_hash=payload_hash,
                fetched_at=datetime.now(UTC),
            )
            if changed:
                stats.changed_rows += 1

            program_id = get_program_id_by_coa_current_id(conn, coa_current_id=current_id)
            if program_id is None:
                candidate_program_ids = find_direct_candidates(
                    coa_program_name=row.coa_program_name,
                    state=state,
                    index=index,
                )
                if len(candidate_program_ids) == 1:
                    program_id = candidate_program_ids[0]
                    matched = assign_coa_program_match(
                        conn,
                        program_id=program_id,
                        coa_current_id=current_id,
                        match_method="bootstrap" if run_type == "bootstrap" else "auto_exact",
                        confidence=1.0,
                    )
                    if not matched:
                        stats.warning_count += 1
                        continue
                elif len(candidate_program_ids) > 1:
                    candidate_scores = score_candidate_program_ids(
                        coa_program_name_norm=row.coa_program_name_norm,
                        candidate_program_ids=candidate_program_ids,
                        index=index,
                    )
                    upsert_open_review(
                        conn,
                        source_system="coa",
                        source_record_id=current_id,
                        source_name_raw=row.coa_program_name,
                        source_name_norm=row.coa_program_name_norm,
                        state_code=state if state != "NA" else "",
                        candidate_program_ids=candidate_program_ids,
                        candidate_scores=candidate_scores,
                        note="Multiple candidate programs matched",
                    )
                    stats.warning_count += 1
                    continue
                else:
                    suggestions = suggest_program_candidates(
                        coa_program_name_norm=row.coa_program_name_norm,
                        state_code=state,
                        index=index,
                    )
                    suggested_ids = [program_id for program_id, _score in suggestions]
                    suggested_scores = {program_id: round(score, 4) for program_id, score in suggestions}
                    upsert_open_review(
                        conn,
                        source_system="coa",
                        source_record_id=current_id,
                        source_name_raw=row.coa_program_name,
                        source_name_norm=row.coa_program_name_norm,
                        state_code=state if state != "NA" else "",
                        candidate_program_ids=suggested_ids,
                        candidate_scores=suggested_scores,
                        note="No deterministic match; manual review required",
                    )
                    stats.warning_count += 1
                    continue

            update_program_lifecycle(
                conn,
                program_id=program_id,
                lifecycle_status="closing_announced" if row.closure_effective_raw else "active",
                status_reason=row.closure_effective_raw,
            )
            upsert_program_alias(
                conn,
                program_id=program_id,
                source_system="coa",
                alias_raw=row.coa_program_name,
                alias_norm=row.coa_program_name_norm,
                alias_type="official",
            )
            resolve_review_match(
                conn,
                source_system="coa",
                source_record_id=current_id,
                program_id=program_id,
            )
            stats.loaded_rows += 1
    return stats


def _fetch_html(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = resp.read()
    return body.decode("utf-8", errors="ignore")


def _payload_hash(payload: dict[str, Any]) -> str:
    body = json.dumps(payload, ensure_ascii=True, sort_keys=True)
    return hashlib.sha256(body.encode("utf-8")).hexdigest()
