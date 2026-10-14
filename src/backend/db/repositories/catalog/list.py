from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable
from typing import Any

from sqlalchemy import text

from ...contracts.catalog import SchoolListQuery
from ...sqlalchemy.connection import connect
from .extractors import month_sort_key, numeric_value_or_none
from .projections import build_list_item, build_program_api_record
from .prerequisite_v2 import apply_prerequisite_policy, load_prerequisites_v2_by_program
from .source_rows import (
    build_program_api_inputs_from_source_row,
    build_school_row_from_source_row,
    load_catalog_program_rows,
    load_certifications_by_program,
)


def list_schools(query: SchoolListQuery) -> dict[str, Any]:
    filtered = _load_filtered_school_items(query)

    total = len(filtered)
    start = (query.page - 1) * query.page_size
    end = start + query.page_size
    return {"items": [_serialize_list_item(item) for item in filtered[start:end]], "total": total}


def list_school_map(query: SchoolListQuery) -> dict[str, Any]:
    filtered = _load_filtered_school_items(query)
    points: list[dict[str, Any]] = []
    active_count = 0
    closing_count = 0
    inactive_count = 0

    for item in filtered:
        lifecycle = str(item.get("crna_lifecycle_status") or "active")
        if lifecycle == "closing_announced":
            closing_count += 1
        elif lifecycle == "inactive":
            inactive_count += 1
        else:
            active_count += 1

        latitude = item.get("latitude")
        longitude = item.get("longitude")
        if latitude is None or longitude is None:
            continue

        points.append(
            {
                "id": item.get("id"),
                "name": item.get("school_name"),
                "city": item.get("location"),
                "state": item.get("state"),
                "lat": latitude,
                "lng": longitude,
                "status": lifecycle,
            }
        )

    return {
        "points": points,
        "summary": {
            "total_filtered": len(filtered),
            "coordinates_ready": len(points),
            "active_count": active_count,
            "closing_count": closing_count,
            "inactive_count": inactive_count,
        },
    }


def list_school_explorer_dataset() -> dict[str, Any]:
    items = _load_school_items()
    items.sort(key=lambda item: _sort_key(item, "name"))
    return {"items": [_serialize_explorer_item(item) for item in items], "total": len(items)}


def _load_filtered_school_items(query: SchoolListQuery) -> list[dict[str, Any]]:
    items = _load_school_items()
    filtered = [item for item in items if _matches_filters(item, query)]
    if query.q and query.sort == "name":
        filtered.sort(key=lambda item: (_search_sort_key(item, query.q or ""), item.get("school_name") or ""))
    else:
        filtered.sort(key=lambda item: _sort_key(item, query.sort), reverse=query.sort == "updated")
    return filtered


def _load_school_items() -> list[dict[str, Any]]:
    with connect() as conn:
        rows = load_catalog_program_rows(conn)
        aliases_by_program = _load_aliases_by_program(conn)
        certifications_by_program = load_certifications_by_program(conn)
        english_details_by_program = _load_english_details_by_program(conn)
        prerequisites_by_program = load_prerequisites_v2_by_program(conn)

    items: list[dict[str, Any]] = []
    for row in rows:
        program_id = str(row["id"])
        prerequisite_details = apply_prerequisite_policy(
            prerequisites_by_program.get(program_id),
            has_prerequisite_coursework=row.get("site_data_has_prerequisite_coursework"),
            prerequisite_policy_note=row.get("site_data_prerequisite_policy_note"),
        )
        school_row = build_school_row_from_source_row(
            row,
            aliases=aliases_by_program.get(program_id, []),
        )
        program_api = build_program_api_record(
            **build_program_api_inputs_from_source_row(row),
            certification_details=certifications_by_program.get(program_id),
            prerequisite_details=prerequisite_details,
        )
        item = build_list_item(school_row=school_row, program_api=program_api)
        english_details = english_details_by_program.get(
            program_id,
            {
                "exam_keys": [],
                "overall_scores": {},
                "section_scores": {"speaking": {}, "writing": {}, "reading": {}, "listening": {}},
                "best_scores": {
                    "overall": None,
                    "speaking": None,
                    "writing": None,
                    "reading": None,
                    "listening": None,
                },
                "has_waiver": False,
                "score_summary": [],
            },
        )
        item["has_prerequisite_coursework"] = prerequisite_details.get("has_prerequisite_coursework")
        item["prerequisite_policy_note"] = prerequisite_details.get("prerequisite_policy_note")
        item["prerequisite_overview"] = prerequisite_details.get("prerequisite_overview")
        item["english_exam_keys"] = list(english_details["exam_keys"])
        item["prerequisite_count"] = int(prerequisite_details["count"])
        item["english_has_waiver"] = bool(english_details["has_waiver"])
        item["english_score_summary"] = list(english_details["score_summary"])
        item["prerequisite_summary"] = list(prerequisite_details["summary"])
        item["_english_exam_keys"] = list(english_details["exam_keys"])
        item["_english_overall_scores"] = dict(english_details["overall_scores"])
        item["_english_section_scores"] = {
            key: dict(value)
            for key, value in english_details["section_scores"].items()
        }
        item["_english_best_scores"] = dict(english_details["best_scores"])
        item["_english_best_overall_score"] = english_details["best_scores"].get("overall")
        item["_prerequisite_subject_keys"] = list(prerequisite_details["subject_keys"])
        item["_prerequisite_required_subject_keys"] = list(prerequisite_details["required_subject_keys"])
        item["_prerequisite_alternative_subject_keys"] = list(prerequisite_details["alternative_subject_keys"])
        item["_prerequisite_subject_cell_meta"] = {
            key: dict(value)
            for key, value in prerequisite_details["subject_cell_meta"].items()
        }
        item["_prerequisite_subject_tooltips"] = {
            key: value
            for key, value in prerequisite_details["subject_tooltips"].items()
        }
        item["_prerequisite_status_by_subject"] = {
            key: list(value)
            for key, value in prerequisite_details["status_by_subject"].items()
        }
        item["_prerequisite_status_values"] = list(prerequisite_details["status_values"])
        item["_prerequisite_has_lab_required"] = bool(prerequisite_details["has_lab_required"])
        item["_prerequisite_has_min_grade"] = bool(prerequisite_details["has_min_grade"])
        items.append(item)
    return items


def _matches_filters(item: dict[str, Any], query: SchoolListQuery) -> bool:
    if query.q:
        if not _matches_search_query(item, query.q):
            return False
    if query.state and str(item.get("state") or "").upper() != query.state.strip().upper():
        return False
    if query.degree and item.get("degree_type") != query.degree.strip():
        return False
    if query.gre and not _matches_gre_filter(str(item.get("gre_requirement_type") or ""), query.gre):
        return False
    if query.english and not _matches_requirement_filter(str(item.get("english_requirement_status") or ""), query.english):
        return False
    if query.english_exam and not _matches_english_exam_filter(item, query.english_exam):
        return False
    if query.english_max_overall is not None and not _matches_english_score_filter(item, query.english_exam, query.english_max_overall):
        return False
    if query.prerequisite and not _matches_prerequisite_filter(item, query.prerequisite):
        return False
    if query.rolling and not _matches_rolling_filter(str(item.get("rolling_status") or "unknown"), query.rolling):
        return False
    if query.lifecycle:
        normalized = query.lifecycle.strip()
        if normalized == "active":
            if item.get("crna_lifecycle_status") not in {"active", "closing_announced"}:
                return False
        elif normalized != "all" and item.get("crna_lifecycle_status") != normalized:
            return False
    if query.cost_min is not None:
        value = item.get("total_cost_usd")
        if value is None or value < query.cost_min:
            return False
    if query.cost_max is not None:
        value = item.get("total_cost_usd")
        if value is None or value > query.cost_max:
            return False
    return True


def _sort_key(item: dict[str, Any], sort: str) -> tuple[Any, ...]:
    if sort == "cost":
        return (item.get("total_cost_usd") is None, item.get("total_cost_usd") or 0, item.get("school_name") or "")
    if sort == "deadline":
        return (
            item.get("application_deadline_date") is None,
            item.get("application_deadline_date") or "",
            month_sort_key(item.get("application_deadline_raw")),
            item.get("school_name") or "",
        )
    if sort == "updated":
        return (item.get("last_verified_at") is None, item.get("last_verified_at") or "", item.get("school_name") or "")
    return (item.get("school_name") or "", item.get("location") or "", item.get("state") or "")


def _load_aliases_by_program(conn) -> dict[str, list[str]]:
    rows = conn.execute(
        text(
            """
            SELECT program_id, alias_raw
            FROM public.program_aliases
            WHERE alias_raw IS NOT NULL
            ORDER BY program_id, alias_raw
            """
        )
    ).mappings().all()
    aliases_by_program: dict[str, list[str]] = defaultdict(list)
    for row in rows:
        program_id = str(row["program_id"])
        alias = str(row["alias_raw"] or "").strip()
        if alias and alias not in aliases_by_program[program_id]:
            aliases_by_program[program_id].append(alias)
    return aliases_by_program


def _load_english_details_by_program(conn) -> dict[str, dict[str, Any]]:
    rows = conn.execute(
        text(
            """
            SELECT
              program_id,
              exam_key,
              overall_score_numeric,
              speaking_score_numeric,
              writing_score_numeric,
              reading_score_numeric,
              listening_score_numeric,
              waiver_note
            FROM public.site_detail_english_scores
            ORDER BY program_id, exam_key
            """
        )
    ).mappings().all()
    details_by_program: dict[str, dict[str, Any]] = {}
    for row in rows:
        program_id = str(row["program_id"])
        details = details_by_program.setdefault(
            program_id,
            {
                "exam_keys": [],
                "overall_scores": {},
                "section_scores": {"speaking": {}, "writing": {}, "reading": {}, "listening": {}},
                "best_scores": {
                    "overall": None,
                    "speaking": None,
                    "writing": None,
                    "reading": None,
                    "listening": None,
                },
                "has_waiver": False,
                "score_summary": [],
            },
        )
        exam_key = str(row["exam_key"] or "").strip()
        if exam_key and exam_key not in details["exam_keys"]:
            details["exam_keys"].append(exam_key)
        if str(row["waiver_note"] or "").strip():
            details["has_waiver"] = True
        if not exam_key:
            continue
        _merge_score_value(
            details["overall_scores"],
            details["best_scores"],
            exam_key,
            "overall",
            numeric_value_or_none(row["overall_score_numeric"]),
        )
        for section in ("speaking", "writing", "reading", "listening"):
            _merge_section_score(
                details["section_scores"][section],
                details["best_scores"],
                exam_key,
                section,
                numeric_value_or_none(row[f"{section}_score_numeric"]),
            )
    for details in details_by_program.values():
        details["score_summary"] = _build_english_score_summary(details)
    return details_by_program


def _merge_score_value(
    score_map: dict[str, float],
    best_scores: dict[str, float | None],
    exam_key: str,
    score_key: str,
    value: float | None,
) -> None:
    if value is None:
        return
    current = score_map.get(exam_key)
    if current is None or value > current:
        score_map[exam_key] = value
    best = best_scores.get(score_key)
    if best is None or value < best:
        best_scores[score_key] = value


def _merge_section_score(
    score_map: dict[str, float],
    best_scores: dict[str, float | None],
    exam_key: str,
    score_key: str,
    value: float | None,
) -> None:
    _merge_score_value(score_map, best_scores, exam_key, score_key, value)


def _build_english_score_summary(details: dict[str, Any]) -> list[str]:
    summary: list[str] = []
    for exam_key in details["exam_keys"]:
        parts: list[str] = []
        overall = details["overall_scores"].get(exam_key)
        if overall is not None:
            parts.append(f"overall {overall:g}")
        for section in ("speaking", "writing", "reading", "listening"):
            value = details["section_scores"][section].get(exam_key)
            if value is not None:
                parts.append(f"{section} {value:g}")
        if parts:
            summary.append(f"{exam_key.replace('_', ' ').upper()}: {', '.join(parts)}")
        else:
            summary.append(exam_key.replace("_", " ").upper())
    return summary

def _serialize_list_item(item: dict[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in item.items() if not key.startswith("_")}


def _serialize_explorer_item(item: dict[str, Any]) -> dict[str, Any]:
    payload = _serialize_list_item(item)
    payload["aliases"] = list(item.get("_aliases") or [])
    payload["search_text"] = str(item.get("_search_text") or "")
    payload["english_overall_scores"] = {
        str(key): value
        for key, value in (item.get("_english_overall_scores") or {}).items()
    }
    payload["english_section_scores"] = {
        str(section): {
            str(key): value
            for key, value in (values or {}).items()
        }
        for section, values in (item.get("_english_section_scores") or {}).items()
    }
    payload["prerequisite_subject_keys"] = list(item.get("_prerequisite_subject_keys") or [])
    payload["prerequisite_alternative_subject_keys"] = list(item.get("_prerequisite_alternative_subject_keys") or [])
    payload["prerequisite_subject_cell_meta"] = {
        str(key): dict(value)
        for key, value in (item.get("_prerequisite_subject_cell_meta") or {}).items()
    }
    payload["prerequisite_subject_tooltips"] = {
        str(key): str(value)
        for key, value in (item.get("_prerequisite_subject_tooltips") or {}).items()
    }
    payload["prerequisite_status_by_subject"] = {
        str(key): list(values)
        for key, values in (item.get("_prerequisite_status_by_subject") or {}).items()
    }
    payload["prerequisite_status_values"] = list(item.get("_prerequisite_status_values") or [])
    return payload


def _matches_search_query(item: dict[str, Any], raw_query: str) -> bool:
    normalized_query = " ".join(part for part in raw_query.strip().lower().split() if part)
    if not normalized_query:
        return True
    search_text = str(item.get("_search_text") or "")
    if normalized_query in search_text:
        return True
    return all(token in search_text for token in normalized_query.split())


def _matches_gre_filter(value: str, raw_filter: str) -> bool:
    filter_value = raw_filter.strip().lower()
    normalized_value = value.strip().lower() or "unknown"
    if filter_value == "required_or_conditional":
        return normalized_value in {"required", "conditional"}
    if filter_value == "unknown":
        return normalized_value in {"", "unknown"}
    return normalized_value == filter_value


def _matches_requirement_filter(value: str, raw_filter: str) -> bool:
    filter_value = raw_filter.strip().lower()
    normalized_value = value.strip().lower() or "unknown"
    if filter_value == "required_or_conditional":
        return normalized_value in {"required", "conditional"}
    if filter_value == "unknown":
        return normalized_value in {"", "unknown"}
    return normalized_value == filter_value


def _matches_rolling_filter(value: str, raw_filter: str) -> bool:
    filter_value = raw_filter.strip().lower()
    if filter_value == "true":
        filter_value = "rolling"
    elif filter_value == "false":
        filter_value = "dated"
    normalized_value = value.strip().lower() or "unknown"
    return normalized_value == filter_value


def _matches_english_exam_filter(item: dict[str, Any], raw_filter: str) -> bool:
    target = raw_filter.strip().lower()
    return target in {str(value).lower() for value in item.get("_english_exam_keys") or []}


def _matches_english_score_filter(item: dict[str, Any], exam_key: str | None, max_overall: float) -> bool:
    scores = item.get("_english_overall_scores") or {}
    if exam_key:
        value = scores.get(exam_key.strip().lower())
        return value is not None and value <= max_overall
    best_score = (item.get("_english_best_scores") or {}).get("overall")
    if best_score is None:
        best_score = item.get("_english_best_overall_score")
    return best_score is not None and best_score <= max_overall


def _matches_prerequisite_filter(item: dict[str, Any], raw_filter: str) -> bool:
    target = raw_filter.strip().lower()
    return target in {str(value).lower() for value in item.get("_prerequisite_subject_keys") or []}


def _search_sort_key(item: dict[str, Any], raw_query: str) -> tuple[int, int, str]:
    normalized_query = " ".join(part for part in raw_query.strip().lower().split() if part)
    score = _suggestion_score(
        {
            "school_name": item.get("school_name"),
            "program_name": item.get("program_name"),
            "location": item.get("location"),
            "state": item.get("state"),
            "aliases": item.get("_aliases") or [],
        },
        normalized_query,
    )
    return score or (9, 99, str(item.get("school_name") or "").lower())


def _suggestion_score(item: dict[str, Any], normalized_query: str) -> tuple[int, int, str] | None:
    candidates = _candidate_texts(item)
    tokens = normalized_query.split()
    best_score: tuple[int, int, str] | None = None

    for index, candidate in enumerate(candidates):
        candidate_normalized = " ".join(part for part in candidate.lower().split() if part)
        if not candidate_normalized:
            continue
        if candidate_normalized == normalized_query:
            score = (0, index, candidate_normalized)
        elif candidate_normalized.startswith(normalized_query):
            score = (1, index, candidate_normalized)
        elif all(token in candidate_normalized for token in tokens):
            score = (2, index, candidate_normalized)
        else:
            continue
        if best_score is None or score < best_score:
            best_score = score

    if best_score is not None:
        return best_score

    search_text = " ".join(" ".join(part for part in candidate.lower().split() if part) for candidate in candidates)
    if search_text and all(token in search_text for token in tokens):
        return (3, 99, str(item.get("school_name") or "").lower())
    return None


def _candidate_texts(item: dict[str, Any]) -> Iterable[str]:
    program_name = str(item.get("program_name") or "")
    yield str(item.get("school_name") or "")
    if program_name and program_name != item.get("school_name"):
        yield program_name
    yield str(item.get("location") or "")
    yield str(item.get("state") or "")
    for alias in item.get("aliases") or []:
        yield str(alias)
