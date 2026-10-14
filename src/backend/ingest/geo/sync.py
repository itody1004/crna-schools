from __future__ import annotations

import os
import re
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from ...db.repositories.catalog.geo import (
    list_school_geocode_inputs,
    mark_school_geocode_failed,
    update_school_geocode,
)
from ...db.sqlalchemy.connection import connect
from .provider import NominatimGeocoder


@dataclass
class SchoolLocationSyncStats:
    scanned_rows: int = 0
    geocoded_rows: int = 0
    skipped_rows: int = 0
    failed_rows: int = 0


def _normalize_address(value: str | None) -> str:
    if not value:
        return ""
    return " ".join(value.replace("\n", " ").replace("\r", " ").split())


def _build_geocode_query(row: dict[str, object]) -> tuple[str, str] | None:
    detail_address = _normalize_address(row.get("detail_address_raw"))
    if not detail_address:
        return None
    full_query = detail_address if "usa" in detail_address.lower() else f"{detail_address}, USA"
    return (full_query, "high")


def _split_address_lines(value: object) -> list[str]:
    raw_value = str(value or "")
    return [line for line in (_normalize_address(part) for part in raw_value.splitlines()) if line]


def _looks_like_city_state_postal(line: str) -> bool:
    return bool(re.search(r"\b[A-Z]{2}\s+\d{5}(?:-\d{4})?\b", line))


def _looks_like_street_line(line: str) -> bool:
    lowered = line.lower()
    if "p.o. box" in lowered or "po box" in lowered:
        return False
    has_street_token = any(
        token in lowered
        for token in (
            " avenue",
            " ave",
            " road",
            " rd",
            " street",
            " st",
            " drive",
            " dr",
            " boulevard",
            " blvd",
            " lane",
            " ln",
            " plaza",
            " way",
            " court",
            " ct",
            " circle",
            " cir",
            " highway",
            " hwy",
            " parkway",
            " pkwy",
            " trail",
            " terrace",
            " place",
            " center",
            " centre",
        )
    )
    if has_street_token:
        return True
    return bool(re.match(r"^\d{1,6}\s+[A-Za-z]", line))


def _normalize_street_line(line: str) -> str:
    value = line.strip(" ,")
    number_words = {
        "one": "1",
        "two": "2",
        "three": "3",
        "four": "4",
        "five": "5",
        "six": "6",
        "seven": "7",
        "eight": "8",
        "nine": "9",
        "ten": "10",
    }
    for word, digit in number_words.items():
        value = re.sub(rf"^{word}\b", digit, value, flags=re.IGNORECASE)
    value = re.sub(r"^(?:box|p\.?\s*o\.?\s*box)\s+\d+\s+", "", value, flags=re.IGNORECASE)
    street_type_pattern = (
        r"(?:avenue|ave|road|rd|street|st|drive|dr|boulevard|blvd|lane|ln|plaza|way|court|ct|circle|cir|highway|hwy|parkway|pkwy|trail|terrace|place|center|centre)"
    )
    numbered_street = re.search(
        rf"\b(\d{{1,6}}[A-Za-z-]*\s+[\w.'-]+(?:\s+[\w.'-]+){{0,8}}\s+{street_type_pattern}\.?(?:\s+(?:n|s|e|w|nw|ne|sw|se|north|south|east|west|n\.e\.|n\.w\.|s\.e\.|s\.w\.))?)",
        value,
        flags=re.IGNORECASE,
    )
    if numbered_street:
        value = numbered_street.group(1)
    else:
        street_match = re.search(r"\b(\d{1,6}\s+[A-Za-z][^,]*)", value)
        if street_match:
            value = street_match.group(1)
    value = re.sub(
        r"\b(?:suite|ste|room|rm|building|bldg|hall|floor|fl|office|attn?|department|dept|mailstop|mail stop|msc|mc|stop)\b.*$",
        "",
        value,
        flags=re.IGNORECASE,
    ).strip(" ,")
    value = re.sub(r"\b(?:mailstop|mail stop)\b.*$", "", value, flags=re.IGNORECASE).strip(" ,")
    if "," in value:
        value = value.split(",", 1)[0].strip()
    return value


def _extract_precise_address_query(row: dict[str, object]) -> str | None:
    lines = _split_address_lines(row.get("detail_address_raw"))
    if not lines:
        return None

    city_line = lines[-1] if _looks_like_city_state_postal(lines[-1]) else ""
    address_lines = lines[:-1] if city_line else lines
    if not address_lines:
        return None

    scored_candidates: list[tuple[int, str]] = []
    for line in address_lines:
        normalized = _normalize_street_line(line)
        if not normalized:
            continue
        score = 0
        if _looks_like_street_line(normalized):
            score += 3
        if re.match(r"^\d{1,6}\s+[A-Za-z]", normalized):
            score += 3
        lowered = normalized.lower()
        if any(token in lowered for token in (" avenue", " ave", " road", " rd", " street", " st", " drive", " dr", " boulevard", " blvd", " lane", " ln", " way", " parkway", " pkwy")):
            score += 2
        if any(token in lowered for token in ("suite", "room", "building", "hall", "office", "department", "dept", "att:", "attn")):
            score -= 3
        if "p.o. box" in lowered or "po box" in lowered or "box " in lowered:
            score -= 4
        scored_candidates.append((score, normalized))

    if not scored_candidates:
        return None

    scored_candidates.sort(key=lambda item: (item[0], len(item[1])), reverse=True)
    best_candidate = scored_candidates[0][1]

    core = " ".join(part for part in [best_candidate, city_line] if part).strip()
    if not core:
        return None
    return core if "usa" in core.lower() else f"{core}, USA"


def _build_geocode_queries(row: dict[str, object]) -> list[tuple[str, str]]:
    queries: list[tuple[str, str]] = []
    precise_query = _extract_precise_address_query(row)
    if precise_query:
        queries.append((precise_query, "high"))

    primary = _build_geocode_query(row)
    if primary is not None and all(existing_query != primary[0] for existing_query, _ in queries):
        queries.append(primary)

    school_name = _normalize_address(row.get("school_name"))
    city_state = ", ".join(
        part for part in [_normalize_address(row.get("location")), _normalize_address(row.get("state")), "USA"] if part
    )
    if school_name and city_state:
        school_city_query = f"{school_name}, {city_state}"
        if all(existing_query != school_city_query for existing_query, _ in queries):
            queries.append((school_city_query, "medium"))

    location = _normalize_address(row.get("location"))
    state = _normalize_address(row.get("state"))
    fallback_query = ", ".join(part for part in [location, state, "USA"] if part)
    if fallback_query and all(existing_query != fallback_query for existing_query, _ in queries):
        queries.append((fallback_query, "medium"))
    return queries


def _needs_refresh(row: dict[str, object], primary_query: str, *, force_refresh: bool = False) -> bool:
    if force_refresh:
        return True
    if row.get("latitude") is None or row.get("longitude") is None:
        return True

    previous_query = str(row.get("geo_query") or "").strip()
    requery_on_change = os.getenv("CRNA_GEOCODER_REQUERY_ON_QUERY_CHANGE", "false").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }
    if requery_on_change and previous_query != primary_query:
        return True

    refresh_days = int(os.getenv("CRNA_GEOCODER_REFRESH_DAYS", "120"))
    updated_at = row.get("geo_updated_at")
    if isinstance(updated_at, datetime):
        updated_utc = updated_at if updated_at.tzinfo else updated_at.replace(tzinfo=UTC)
        if datetime.now(UTC) - updated_utc > timedelta(days=refresh_days):
            return True

    return False


def run_school_location_sync(
    limit: int = 250,
    *,
    ids: Sequence[str] | None = None,
    force_refresh: bool = False,
) -> SchoolLocationSyncStats:
    stats = SchoolLocationSyncStats()
    geocoder = NominatimGeocoder()

    with connect() as conn:
        rows = list_school_geocode_inputs(conn, limit=limit, ids=ids)
        for row in rows:
            stats.scanned_rows += 1
            query_payloads = _build_geocode_queries(row)
            if not query_payloads:
                stats.skipped_rows += 1
                continue

            primary_query, _confidence = query_payloads[0]
            if not _needs_refresh(row, primary_query, force_refresh=force_refresh):
                stats.skipped_rows += 1
                continue

            id = str(row["id"])
            point = None
            matched_query = primary_query
            matched_confidence = "unknown"
            last_error = "no geocode result"
            for query, confidence in query_payloads:
                matched_query = query
                matched_confidence = confidence
                try:
                    point = geocoder.geocode(query)
                except Exception as exc:  # noqa: BLE001
                    last_error = str(exc)
                    point = None
                    break
                if point is not None:
                    break

            if point is None:
                mark_school_geocode_failed(
                    conn,
                    id=id,
                    geo_source="nominatim",
                    geo_query=matched_query,
                    geo_last_error=last_error,
                )
                stats.failed_rows += 1
                continue

            update_school_geocode(
                conn,
                id=id,
                latitude=point.latitude,
                longitude=point.longitude,
                geo_source="nominatim",
                geo_confidence=matched_confidence,
                geo_query=matched_query,
            )
            stats.geocoded_rows += 1

    return stats
