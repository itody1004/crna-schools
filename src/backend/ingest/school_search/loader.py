from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
import hashlib
import json
from typing import Any

from ..coa.table import program_name_norm
from .client import ResultCard
from .client import SchoolSearchClient
from .client import parse_detail_record
from .client import parse_result_cards
from .payloads import build_school_search_payload
from ...db.repositories.catalog.program_aliases import upsert_program_alias
from ...db.repositories.catalog.school_programs import (
    upsert_school_program,
    update_school_program_identity,
)
from ...db.repositories.ops.advisory_lock import try_advisory_xact_lock
from ...db.repositories.sources.school_search import get_program_id_by_school_search_id
from ...db.repositories.sources.school_search import get_school_search_current_rows
from ...db.repositories.sources.school_search import upsert_school_search_current
from ...db.sqlalchemy.connection import connect

SOURCE_URL = "https://www.coacrna.org/programs-fellowships/crna-school-search/"
LOCK_KEY = 772004101


@dataclass
class SchoolSearchLoadStats:
    state_count: int = 0
    source_rows: int = 0
    loaded_rows: int = 0
    changed_rows: int = 0
    warning_count: int = 0
    skipped_due_to_lock: bool = False


def run_school_search_current_load(*, run_type: str = "manual", triggered_by: str = "school_search_current") -> SchoolSearchLoadStats:
    _ = triggered_by
    stats = SchoolSearchLoadStats()
    client = SchoolSearchClient()
    with connect() as conn:
        if not try_advisory_xact_lock(conn, lock_key=LOCK_KEY):
            stats.skipped_due_to_lock = True
            return stats

        opener = client.new_session()
        root_html, action_url = client.fetch_root_and_action(opener)
        saved_rows = get_school_search_current_rows(conn) if run_type != "bootstrap" else []

        if saved_rows:
            _refresh_school_search_from_saved_rows(
                conn=conn,
                client=client,
                opener=opener,
                saved_rows=saved_rows,
                stats=stats,
            )
        else:
            state_codes = client.extract_state_values(root_html)
            stats.state_count = len(state_codes)
            _discover_school_search_by_state_sweep(
                conn=conn,
                client=client,
                opener=opener,
                action_url=action_url,
                state_codes=state_codes,
                stats=stats,
                run_type=run_type,
            )
    return stats


def _ensure_program_for_school_search(
    conn,
    *,
    school_search_id: str,
    state: str,
    city: str,
    school_name: str,
) -> str:
    linked_program_id = get_program_id_by_school_search_id(conn, school_search_id=school_search_id)
    if linked_program_id:
        update_school_program_identity(
            conn,
            program_id=linked_program_id,
            state=state or "NA",
            location=city or "Unknown",
            name=school_name,
        )
        return linked_program_id

    return upsert_school_program(
        conn,
        state=state or "NA",
        location=city or "Unknown",
        school_name=school_name,
    )


def _discover_school_search_by_state_sweep(
    *,
    conn,
    client: SchoolSearchClient,
    opener,
    action_url: str,
    state_codes: list[str],
    stats: SchoolSearchLoadStats,
    run_type: str,
) -> None:
    seen_school_search_ids: set[str] = set()
    for state_code in state_codes:
        results_html = client.search_results_html(opener, action_url, location_state=state_code)
        cards = parse_result_cards(results_html)
        for card in cards:
            if card.school_search_id in seen_school_search_ids:
                continue
            seen_school_search_ids.add(card.school_search_id)
            stats.source_rows += 1
            try:
                _upsert_school_search_card(
                    conn=conn,
                    client=client,
                    opener=opener,
                    card=card,
                    run_type=run_type,
                    stats=stats,
                )
            except Exception:
                stats.warning_count += 1


def _refresh_school_search_from_saved_rows(
    *,
    conn,
    client: SchoolSearchClient,
    opener,
    saved_rows: list[dict[str, Any]],
    stats: SchoolSearchLoadStats,
) -> None:
    for row in saved_rows:
        card = _build_saved_result_card(row)
        if card is None:
            stats.warning_count += 1
            continue
        stats.source_rows += 1
        try:
            _upsert_school_search_card(
                conn=conn,
                client=client,
                opener=opener,
                card=card,
                run_type="daily_full",
                stats=stats,
            )
        except Exception:
            stats.warning_count += 1


def _build_saved_result_card(row: dict[str, Any]) -> ResultCard | None:
    payload = dict(row.get("payload_json") or {})
    saved_card = dict(payload.get("result_card") or {})
    detail_action_rel = str(row.get("detail_url") or saved_card.get("detail_action_rel") or "").strip()
    if not detail_action_rel:
        return None
    return ResultCard(
        school_search_id=str(row["school_search_id"]),
        program_name=str(row.get("program_name_raw") or saved_card.get("program_name") or ""),
        detail_action_rel=detail_action_rel,
        address_raw=str(saved_card.get("address_raw") or ""),
        city=str(row.get("city_raw") or saved_card.get("city") or "Unknown"),
        state=str(row.get("state_code") or saved_card.get("state") or "NA"),
        postal_code=saved_card.get("postal_code"),
        accreditation_status=str(saved_card.get("accreditation_status") or ""),
        dlr_raw=str(saved_card.get("dlr_raw") or ""),
        dlr_date=None,
        nrd_raw=str(saved_card.get("nrd_raw") or ""),
        nrd_date=None,
    )


def _upsert_school_search_card(
    *,
    conn,
    client: SchoolSearchClient,
    opener,
    card: ResultCard,
    run_type: str,
    stats: SchoolSearchLoadStats,
) -> None:
    detail_html = client.submit_detail_html(opener, card.detail_action_rel, card.school_search_id)
    detail = parse_detail_record(detail_html, school_search_id=card.school_search_id)
    normalized_name = program_name_norm(detail.program_name)
    program_id = _ensure_program_for_school_search(
        conn,
        school_search_id=card.school_search_id,
        state=card.state,
        city=card.city,
        school_name=detail.program_name,
    )
    refreshed_card = ResultCard(
        school_search_id=card.school_search_id,
        program_name=detail.program_name,
        detail_action_rel=card.detail_action_rel,
        address_raw=card.address_raw,
        city=card.city,
        state=card.state,
        postal_code=card.postal_code,
        accreditation_status=card.accreditation_status,
        dlr_raw=card.dlr_raw,
        dlr_date=card.dlr_date,
        nrd_raw=card.nrd_raw,
        nrd_date=card.nrd_date,
    )
    payload = build_school_search_payload(refreshed_card, detail)
    payload_hash = _payload_hash(payload)
    _current_id, changed = upsert_school_search_current(
        conn,
        program_id=program_id,
        school_search_id=card.school_search_id,
        program_name_raw=detail.program_name,
        program_name_norm=normalized_name,
        state_code=card.state,
        city_raw=card.city,
        detail_url=card.detail_action_rel,
        source_url=SOURCE_URL,
        payload_json=payload,
        payload_hash=payload_hash,
        fetched_at=datetime.now(UTC),
    )
    upsert_program_alias(
        conn,
        program_id=program_id,
        source_system="school_search",
        alias_raw=detail.program_name,
        alias_norm=normalized_name,
        alias_type="official",
    )
    stats.loaded_rows += 1
    if changed:
        stats.changed_rows += 1


def _payload_hash(payload: dict[str, Any]) -> str:
    body = json.dumps(payload, ensure_ascii=True, sort_keys=True)
    return hashlib.sha256(body.encode("utf-8")).hexdigest()
