from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from datetime import UTC, datetime
import hashlib
from typing import Any

from .discovery import fetch_page
from .rules import infer_page_type, normalize_seed_url, should_follow_discovered_url
from ...db.repositories.catalog.extractors import school_search_details_map
from ...db.repositories.ops.advisory_lock import try_advisory_xact_lock
from ...db.repositories.sources.site_data import (
    insert_site_data_page_snapshot,
    list_site_data_pages_for_program,
    list_site_data_seed_rows,
    upsert_site_data_page_current,
)
from ...db.sqlalchemy.connection import connect


LOCK_KEY = 772004104


@dataclass
class SiteDataPilotStats:
    selected_programs: int = 0
    skipped_no_seed: int = 0
    discovered_pages: int = 0
    fetched_pages: int = 0
    changed_pages: int = 0
    failed_pages: int = 0
    ignored_pages: int = 0
    skipped_due_to_lock: bool = False


def run_site_data_pilot(
    *,
    limit: int = 5,
    offset: int = 0,
    max_depth: int = 10,
    max_pages_per_program: int = 20,
    program_id: str | None = None,
) -> SiteDataPilotStats:
    stats = SiteDataPilotStats()
    with connect() as conn:
        if not try_advisory_xact_lock(conn, lock_key=LOCK_KEY):
            stats.skipped_due_to_lock = True
            return stats

        seed_rows = list_site_data_seed_rows(conn, limit=limit, offset=offset, program_id=program_id)
        stats.selected_programs = len(seed_rows)
        for row in seed_rows:
            website = _seed_url_from_school_search_payload(dict(row.get("school_search_payload_json") or {}))
            normalized_seed = normalize_seed_url(website)
            if not normalized_seed:
                stats.skipped_no_seed += 1
                continue
            _crawl_program_site_data(
                conn=conn,
                program_id=str(row["program_id"]),
                seed_url=normalized_seed,
                max_depth=max_depth,
                max_pages_per_program=max_pages_per_program,
                stats=stats,
            )
    return stats


def _crawl_program_site_data(
    *,
    conn,
    program_id: str,
    seed_url: str,
    max_depth: int,
    max_pages_per_program: int,
    stats: SiteDataPilotStats,
) -> None:
    existing_pages = list_site_data_pages_for_program(conn, program_id=program_id)
    seen_urls: set[str] = set()
    queue: deque[tuple[str, int, str | None, bool, str, str | None]] = deque()

    for row in existing_pages:
        page_url = str(row["page_url"])
        seen_urls.add(page_url)
        fetch_status = str(row.get("fetch_status") or "")
        if fetch_status not in {"queued", "failed"}:
            continue
        queue.append(
            (
                page_url,
                int((row.get("page_meta_json") or {}).get("depth", 0)),
                str(row["discovered_from_page_id"]) if row.get("discovered_from_page_id") else None,
                bool(row.get("is_seed")),
                str(row.get("discovery_method") or "manual"),
                str(row.get("page_type") or "other"),
            )
        )

    if seed_url not in seen_urls:
        queue.append((seed_url, 0, None, True, "seed", "main_program"))
        seen_urls.add(seed_url)

    processed_pages = 0
    while queue and processed_pages < max_pages_per_program:
        page_url, depth, discovered_from_page_id, is_seed, discovery_method, page_type_hint = queue.popleft()
        current_id, _ = upsert_site_data_page_current(
            conn,
            program_id=program_id,
            page_url=page_url,
            page_type=page_type_hint or "other",
            is_seed=is_seed,
            discovered_from_page_id=discovered_from_page_id,
            discovery_method=discovery_method,
            is_active=True,
            fetch_status="queued",
            title=None,
            http_status=None,
            content_type=None,
            fetch_method=None,
            crawl_note=None,
            html_hash=None,
            text_hash=None,
            raw_html=None,
            normalized_text=None,
            page_meta_json={"depth": depth},
            fetched_at=None,
        )
        stats.discovered_pages += 1

        fetch_time = datetime.now(UTC)
        try:
            fetched = fetch_page(page_url)
        except Exception as exc:
            upsert_site_data_page_current(
                conn,
                program_id=program_id,
                page_url=page_url,
                page_type=page_type_hint or "other",
                is_seed=is_seed,
                discovered_from_page_id=discovered_from_page_id,
                discovery_method=discovery_method,
                is_active=True,
                fetch_status="failed",
                title=None,
                http_status=None,
                content_type=None,
                fetch_method="http_simple",
                crawl_note=str(exc),
                html_hash=None,
                text_hash=None,
                raw_html=None,
                normalized_text=None,
                page_meta_json={"depth": depth, "error": str(exc), "profile_status": "blocked"},
                fetched_at=fetch_time,
            )
            stats.failed_pages += 1
            processed_pages += 1
            continue

        page_type = infer_page_type(page_url=fetched.final_url, title=fetched.title, link_text=page_type_hint)
        content_type = fetched.content_type or ""
        content_type_lower = content_type.lower()
        fetch_status = (
            "fetched"
            if fetched.http_status < 400 and ("html" in content_type_lower or "pdf" in content_type_lower)
            else "ignored"
        )
        html_hash = _sha256_text(fetched.raw_html)
        text_hash = _sha256_text(fetched.normalized_text)
        page_meta = {
            "depth": depth,
            "final_url": fetched.final_url,
            "link_count": len(fetched.links),
            "page_type_hint": page_type_hint,
            "profile_status": "active" if fetch_status == "fetched" else ("needs_browser" if fetched.http_status == 403 else "blocked"),
        }
        crawl_note = fetched.final_url if fetched.final_url != page_url else None
        _current_id, changed = upsert_site_data_page_current(
            conn,
            program_id=program_id,
            page_url=page_url,
            page_type=page_type,
            is_seed=is_seed,
            discovered_from_page_id=discovered_from_page_id,
            discovery_method=discovery_method,
            is_active=True,
            fetch_status=fetch_status,
            title=fetched.title,
            http_status=fetched.http_status,
            content_type=fetched.content_type,
            fetch_method="http_simple",
            crawl_note=crawl_note,
            html_hash=html_hash,
            text_hash=text_hash,
            raw_html=fetched.raw_html,
            normalized_text=fetched.normalized_text,
            page_meta_json=page_meta,
            fetched_at=fetch_time,
        )
        insert_site_data_page_snapshot(
            conn,
            page_current_id=current_id,
            page_url=page_url,
            http_status=fetched.http_status,
            fetch_method="http_simple",
            crawl_note=crawl_note,
            html_hash=html_hash,
            text_hash=text_hash,
            raw_html=fetched.raw_html,
            normalized_text=fetched.normalized_text,
            page_meta_json=page_meta,
            content_type=fetched.content_type,
            program_id=program_id,
            fetched_at=fetch_time,
        )
        if fetch_status == "fetched":
            if depth < max_depth:
                for link in fetched.links:
                    normalized_link = normalize_seed_url(link.url)
                    if not normalized_link or normalized_link in seen_urls:
                        continue
                    if not should_follow_discovered_url(
                        seed_url=seed_url,
                        candidate_url=normalized_link,
                        link_text=link.link_text,
                        depth=depth,
                        max_depth=max_depth,
                    ):
                        continue
                    seen_urls.add(normalized_link)
                    queue.append(
                        (
                            normalized_link,
                            depth + 1,
                            current_id,
                            False,
                            "link",
                            infer_page_type(page_url=normalized_link, link_text=link.link_text),
                        )
                    )
            stats.fetched_pages += 1
        else:
            stats.ignored_pages += 1

        if changed:
            stats.changed_pages += 1
        processed_pages += 1


def _seed_url_from_school_search_payload(payload_json: dict[str, Any]) -> str | None:
    details = school_search_details_map(payload_json)
    return details.get("Website") or None


def _sha256_text(value: str | None) -> str | None:
    if value is None:
        return None
    return hashlib.sha256(value.encode("utf-8")).hexdigest()
