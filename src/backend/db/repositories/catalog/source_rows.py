from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping, Sequence
from typing import Any

from sqlalchemy import text
from sqlalchemy.engine import Connection

SITE_DATA_FIELD_MAP: tuple[tuple[str, str], ...] = (
    ("site_data_program_name", "program_name"),
    ("site_data_updated_at", "updated_at"),
    ("site_data_has_prerequisite_coursework", "has_prerequisite_coursework"),
    ("site_data_prerequisite_policy_note", "prerequisite_policy_note"),
    ("site_data_gpa_min", "gpa_min"),
    ("site_data_science_gpa_min", "science_gpa_min"),
    ("site_data_icu_years_min", "icu_years_min"),
    ("site_data_credits", "credits"),
    ("site_data_duration_months", "duration_months"),
    ("site_data_gre_requirement", "gre_requirement"),
    ("site_data_gre_min_total", "gre_min_total"),
    ("site_data_gre_min_verbal", "gre_min_verbal"),
    ("site_data_gre_min_quantitative", "gre_min_quantitative"),
    ("site_data_gre_min_writing", "gre_min_writing"),
    ("site_data_gre_valid_within_years", "gre_valid_within_years"),
    ("site_data_english_requirement", "english_requirement"),
    ("site_data_shadowing_requirement", "shadowing_requirement"),
    ("site_data_shadowing_hours", "shadowing_hours"),
    ("site_data_recommendation_count", "recommendation_count"),
    ("site_data_application_open", "application_open"),
    ("site_data_application_open_note", "application_open_note"),
    ("site_data_final_deadline", "final_deadline"),
    ("site_data_final_deadline_note", "final_deadline_note"),
    ("site_data_interview_start_date", "interview_start_date"),
    ("site_data_interview_end_date", "interview_end_date"),
    ("site_data_cohort_start_date", "cohort_start_date"),
    ("site_data_cohort_start_term", "cohort_start_term"),
    ("site_data_closure_effective_date", "closure_effective_date"),
    ("site_data_cost_structure", "cost_structure"),
    ("site_data_total_cost", "total_cost"),
    ("site_data_total_cost_note", "total_cost_note"),
)


def load_catalog_program_rows(
    conn: Connection,
    *,
    program_ids: Sequence[str] | None = None,
) -> list[dict[str, Any]]:
    where_clause = ""
    params: dict[str, Any] = {}
    if program_ids is not None:
        where_clause = "WHERE sp.id = ANY(CAST(:program_ids AS uuid[]))"
        params["program_ids"] = list(program_ids)

    rows = conn.execute(
        text(
            f"""
            SELECT
              sp.id,
              sp.state,
              sp.location,
              sp.school_name,
              sp.slug,
              sp.latitude,
              sp.longitude,
              sp.geo_confidence,
              sp.crna_lifecycle_status,
              sp.status_reason,
              sp.created_at,
              ss.school_search_id,
              ss.payload_json AS school_search_payload_json,
              ss.source_url AS school_search_source_url,
              ss.detail_url AS school_search_detail_url,
              ss.fetched_at AS school_search_fetched_at,
              coa.payload_json AS coa_payload_json,
              coa.source_url AS coa_source_url,
              coa.decision_pdf_url AS coa_decision_pdf_url,
              coa.fetched_at AS coa_fetched_at,
              sdp.program_name AS site_data_program_name,
              sdp.updated_at AS site_data_updated_at,
              sdp.has_prerequisite_coursework AS site_data_has_prerequisite_coursework,
              sdp.prerequisite_policy_note AS site_data_prerequisite_policy_note,
              sdp.gpa_min AS site_data_gpa_min,
              sdp.science_gpa_min AS site_data_science_gpa_min,
              sdp.icu_years_min AS site_data_icu_years_min,
              sdp.credits AS site_data_credits,
              sdp.duration_months AS site_data_duration_months,
              sdp.gre_requirement AS site_data_gre_requirement,
              sdp.gre_min_total AS site_data_gre_min_total,
              sdp.gre_min_verbal AS site_data_gre_min_verbal,
              sdp.gre_min_quantitative AS site_data_gre_min_quantitative,
              sdp.gre_min_writing AS site_data_gre_min_writing,
              sdp.gre_valid_within_years AS site_data_gre_valid_within_years,
              sdp.english_requirement AS site_data_english_requirement,
              sdp.shadowing_requirement AS site_data_shadowing_requirement,
              sdp.shadowing_hours AS site_data_shadowing_hours,
              sdp.recommendation_count AS site_data_recommendation_count,
              sdp.application_open AS site_data_application_open,
              sdp.application_open_note AS site_data_application_open_note,
              sdp.final_deadline AS site_data_final_deadline,
              sdp.final_deadline_note AS site_data_final_deadline_note,
              sdp.interview_start_date AS site_data_interview_start_date,
              sdp.interview_end_date AS site_data_interview_end_date,
              sdp.cohort_start_date AS site_data_cohort_start_date,
              sdp.cohort_start_term AS site_data_cohort_start_term,
              sdp.closure_effective_date AS site_data_closure_effective_date,
              sdp.cost_structure AS site_data_cost_structure,
              sdp.total_cost AS site_data_total_cost,
              sdp.total_cost_note AS site_data_total_cost_note
            FROM public.school_programs sp
            LEFT JOIN public.school_search_current ss
              ON ss.program_id = sp.id
            LEFT JOIN public.coa_current coa
              ON coa.program_id = sp.id
            LEFT JOIN public.site_data_programs sdp
              ON sdp.program_id = sp.id
            {where_clause}
            ORDER BY sp.school_name
            """
        ),
        params,
    ).mappings().all()
    return [dict(row) for row in rows]


def build_school_row_from_source_row(
    row: Mapping[str, Any],
    *,
    aliases: list[str] | None = None,
) -> dict[str, Any]:
    return {
        "id": row["id"],
        "state": row["state"],
        "location": row["location"],
        "name": row["school_name"],
        "slug": row["slug"],
        "latitude": row["latitude"],
        "longitude": row["longitude"],
        "geo_confidence": row["geo_confidence"],
        "aliases": aliases or [],
    }


def build_program_api_inputs_from_source_row(row: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "program_row": {
            "id": row["id"],
            "crna_lifecycle_status": row["crna_lifecycle_status"],
            "status_reason": row["status_reason"],
            "created_at": row["created_at"],
        },
        "school_search_row": _optional_row(
            row,
            {
                "school_search_id": "school_search_id",
                "payload_json": "school_search_payload_json",
                "source_url": "school_search_source_url",
                "detail_url": "school_search_detail_url",
                "fetched_at": "school_search_fetched_at",
            },
            required_key="school_search_payload_json",
        ),
        "coa_row": _optional_row(
            row,
            {
                "payload_json": "coa_payload_json",
                "source_url": "coa_source_url",
                "decision_pdf_url": "coa_decision_pdf_url",
                "fetched_at": "coa_fetched_at",
            },
            required_key="coa_payload_json",
        ),
        "site_data_row": _build_site_data_row(row),
    }


def load_certifications_by_program(
    conn: Connection,
    *,
    program_ids: Sequence[str] | None = None,
) -> dict[str, dict[str, str]]:
    where_clause = ""
    params: dict[str, Any] = {}
    if program_ids is not None:
        where_clause = "WHERE program_id = ANY(CAST(:program_ids AS uuid[]))"
        params["program_ids"] = list(program_ids)

    rows = conn.execute(
        text(
            f"""
            SELECT program_id, cert_key, requirement_level
            FROM public.site_detail_certifications
            {where_clause}
            ORDER BY program_id, cert_key
            """
        ),
        params,
    ).mappings().all()

    certifications_by_program: dict[str, dict[str, str]] = defaultdict(dict)
    for row in rows:
        program_id = str(row["program_id"])
        cert_key = str(row["cert_key"] or "").strip().lower()
        requirement_level = str(row["requirement_level"] or "").strip().lower()
        if not cert_key or not requirement_level:
            continue
        current = certifications_by_program[program_id].get(cert_key)
        if current is None or _certification_rank(requirement_level) > _certification_rank(current):
            certifications_by_program[program_id][cert_key] = requirement_level
    return certifications_by_program


def _optional_row(
    row: Mapping[str, Any],
    field_map: Mapping[str, str],
    *,
    required_key: str,
) -> dict[str, Any] | None:
    if row.get(required_key) is None:
        return None
    return {target_key: row[source_key] for target_key, source_key in field_map.items()}


def _build_site_data_row(row: Mapping[str, Any]) -> dict[str, Any] | None:
    if not any(row.get(source_key) is not None for source_key, _target_key in SITE_DATA_FIELD_MAP):
        return None
    return {target_key: row[source_key] for source_key, target_key in SITE_DATA_FIELD_MAP}


def _certification_rank(value: str) -> int:
    order = {
        "required": 4,
        "conditional": 3,
        "preferred": 2,
        "unknown": 1,
    }
    return order.get(value, 0)
