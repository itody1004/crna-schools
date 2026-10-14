from __future__ import annotations

import re
from datetime import date
from typing import Any

from .extractors import (
    coa_value,
    date_to_iso,
    derive_degree_type,
    format_date_for_display,
    iso_date_or_none,
    latest_timestamp_or_none,
    numeric_value_or_none,
    normalize_gre_requirement,
    rolling_status_from_site_data,
    rolling_status_from_deadline,
    school_search_contacts_map,
    school_search_degree_options,
    school_search_details_map,
    school_search_highlights,
)


def build_program_api_record(
    *,
    program_row: dict[str, Any],
    school_search_row: dict[str, Any] | None,
    coa_row: dict[str, Any] | None,
    site_data_row: dict[str, Any] | None = None,
    certification_details: dict[str, str] | None = None,
    prerequisite_details: dict[str, Any] | None = None,
) -> dict[str, Any]:
    ss_payload = (school_search_row or {}).get("payload_json") or {}
    coa_payload = (coa_row or {}).get("payload_json") or {}
    site_data = site_data_row or {}
    details = school_search_details_map(ss_payload)
    contacts = school_search_contacts_map(ss_payload)
    degree_options = school_search_degree_options(ss_payload)
    primary_option = degree_options[0] if degree_options else None

    profile_dlr_raw = details.get("Date of Last Review")
    profile_nrd_raw = details.get("Date of Next Review")
    coa_dlr_raw = coa_value(coa_payload, "dlr_raw")
    coa_nrd_raw = coa_value(coa_payload, "nrd_raw")

    suggested_gre_raw = primary_option.get("suggested_gre_raw") if primary_option else None
    school_search_deadline_month = primary_option.get("application_deadline_month") if primary_option else None
    fallback_rolling_status = rolling_status_from_deadline(school_search_deadline_month)
    site_data_deadline = site_data.get("final_deadline")
    closure_effective_raw = coa_value(coa_payload, "closure_effective_raw")
    site_data_gre_requirement = site_data.get("gre_requirement")
    normalized_site_gre = str(site_data_gre_requirement) if site_data_gre_requirement else None
    site_data_program_name = str(site_data.get("program_name") or "") or None
    site_data_gpa_min = numeric_value_or_none(site_data.get("gpa_min"))
    site_data_science_gpa_min = numeric_value_or_none(site_data.get("science_gpa_min"))
    site_data_icu_years = numeric_value_or_none(site_data.get("icu_years_min"))
    site_data_credits = numeric_value_or_none(site_data.get("credits"))
    site_data_duration = numeric_value_or_none(site_data.get("duration_months"))
    site_data_gre_min_total = numeric_value_or_none(site_data.get("gre_min_total"))
    site_data_gre_min_verbal = numeric_value_or_none(site_data.get("gre_min_verbal"))
    site_data_gre_min_quantitative = numeric_value_or_none(site_data.get("gre_min_quantitative"))
    site_data_gre_min_writing = numeric_value_or_none(site_data.get("gre_min_writing"))
    site_data_gre_valid_within_years = numeric_value_or_none(site_data.get("gre_valid_within_years"))
    site_data_shadowing_requirement = str(site_data.get("shadowing_requirement") or "") or None
    site_data_shadowing_hours = numeric_value_or_none(site_data.get("shadowing_hours"))
    site_data_recommendation_count = numeric_value_or_none(site_data.get("recommendation_count"))
    site_data_total_cost = numeric_value_or_none(site_data.get("total_cost"))
    site_data_total_cost_note = str(site_data.get("total_cost_note") or "") or None
    site_data_cost_structure = str(site_data.get("cost_structure") or "") or None
    certifications = certification_details or {}
    prerequisites = prerequisite_details or {}

    total_cost = None
    total_cost_raw = None
    if site_data_cost_structure == "total_program" and site_data_total_cost is not None:
        total_cost = site_data_total_cost
        total_cost_raw = site_data_total_cost_note or f"${site_data_total_cost:,.2f}"
    elif site_data_cost_structure == "rate_only":
        total_cost = None
        total_cost_raw = site_data_total_cost_note
    elif primary_option:
        total_cost = primary_option.get("tuition_in_state_usd")
        total_cost_raw = (
            primary_option["raw_sections"].get("Tuition and Fees", {}).get("Tuition - In State (entire program)")
            if primary_option.get("raw_sections")
            else None
        )
        if total_cost is None:
            total_cost = primary_option.get("tuition_out_state_usd")
            total_cost_raw = (
                primary_option["raw_sections"].get("Tuition and Fees", {}).get("Tuition - Out of State (entire program)")
                if primary_option.get("raw_sections")
                else None
            )
    rolling_status = rolling_status_from_site_data(
        application_open_note=site_data.get("application_open_note"),
        final_deadline_note=site_data.get("final_deadline_note"),
        final_deadline=site_data_deadline,
        fallback=fallback_rolling_status,
    )
    application_deadline_raw = format_date_for_display(site_data_deadline) or school_search_deadline_month
    if _should_suppress_school_search_deadline_fallback(
        lifecycle_status=program_row.get("crna_lifecycle_status"),
        rolling_status=rolling_status,
        site_data_deadline=site_data_deadline,
        school_search_deadline_month=school_search_deadline_month,
        application_open_note=site_data.get("application_open_note"),
        final_deadline_note=site_data.get("final_deadline_note"),
    ):
        application_deadline_raw = None

    return {
        "id": str(program_row["id"]),
        "degree_type": derive_degree_type(primary_option),
        "total_cost_usd": total_cost,
        "total_cost_raw": total_cost_raw,
        "credit_hours": site_data_credits if site_data_credits is not None else (primary_option.get("credit_hours") if primary_option else None),
        "starting_month": (
            (primary_option.get("start_month") if primary_option else None)
            or _site_data_starting_month(site_data)
        ),
        "web_url": details.get("Website"),
        "last_verified_at": latest_timestamp_or_none(
            program_row.get("created_at"),
            (school_search_row or {}).get("fetched_at"),
            (coa_row or {}).get("fetched_at"),
            site_data.get("updated_at"),
        ),
        "school_search_id": (school_search_row or {}).get("school_search_id"),
        "crna_lifecycle_status": program_row.get("crna_lifecycle_status"),
        "status_reason": program_row.get("status_reason"),
        "gre_requirement_type": normalized_site_gre or normalize_gre_requirement(suggested_gre_raw),
        "gre_min_total": site_data_gre_min_total,
        "gre_min_verbal": site_data_gre_min_verbal,
        "gre_min_quantitative": site_data_gre_min_quantitative,
        "gre_min_writing": site_data_gre_min_writing,
        "gre_valid_within_years": site_data_gre_valid_within_years,
        "gpa_min": site_data_gpa_min if site_data_gpa_min is not None else (primary_option.get("suggested_gpa") if primary_option else None),
        "science_gpa_min": site_data_science_gpa_min if site_data_science_gpa_min is not None else (
            primary_option.get("suggested_science_gpa") if primary_option else None
        ),
        "english_requirement_status": str(site_data.get("english_requirement") or "") or None,
        "icu_years_min": site_data_icu_years if site_data_icu_years is not None else (
            primary_option.get("critical_care_years_required") if primary_option else None
        ),
        "bls_status": certifications.get("bls"),
        "acls_status": certifications.get("acls"),
        "pals_status": certifications.get("pals"),
        "ccrn_status": certifications.get("ccrn"),
        "shadowing_status": site_data_shadowing_requirement,
        "shadowing_hours": site_data_shadowing_hours,
        "recommendation_count": site_data_recommendation_count,
        "has_prerequisite_coursework": site_data.get("has_prerequisite_coursework"),
        "prerequisite_policy_note": str(site_data.get("prerequisite_policy_note") or "") or None,
        "prerequisite_overview": prerequisites.get("prerequisite_overview"),
        "detail_program_name": ((ss_payload.get("detail") or {}).get("program_name") if ss_payload else None),
        "site_data_program_name": site_data_program_name,
        "detail_address_raw": details.get("Address"),
        "detail_phone_raw": details.get("Phone"),
        "detail_website_url": details.get("Website"),
        "detail_email": details.get("Email"),
        "profile_accreditation_status": details.get("Accreditation Status"),
        "profile_dlr_raw": profile_dlr_raw,
        "profile_dlr_date": iso_date_or_none(profile_dlr_raw),
        "profile_nrd_raw": profile_nrd_raw,
        "profile_nrd_date": iso_date_or_none(profile_nrd_raw),
        "program_administrator_raw": contacts.get("Program Administrator"),
        "program_highlights_raw": school_search_highlights(ss_payload),
        "contacts_raw": contacts,
        "coa_program_name": coa_value(coa_payload, "program_name"),
        "nrd_raw": coa_nrd_raw,
        "dlr_raw": coa_dlr_raw,
        "decision": coa_value(coa_payload, "decision"),
        "dlr_date": iso_date_or_none(coa_dlr_raw),
        "nrd_date": iso_date_or_none(coa_nrd_raw),
        "decision_pdf_url": (coa_row or {}).get("decision_pdf_url") or coa_value(coa_payload, "decision_pdf_url"),
        "closure_effective_raw": closure_effective_raw,
        "closure_effective_date": date_to_iso(site_data.get("closure_effective_date")) or iso_date_or_none(closure_effective_raw),
        "source_table_url": (coa_row or {}).get("source_url"),
        "application_open_raw": format_date_for_display(site_data.get("application_open")),
        "application_open_date": date_to_iso(site_data.get("application_open")),
        "application_deadline_raw": application_deadline_raw,
        "application_deadline_date": date_to_iso(site_data_deadline),
        "interview_start_date": date_to_iso(site_data.get("interview_start_date")),
        "interview_end_date": date_to_iso(site_data.get("interview_end_date")),
        "cohort_start_date": date_to_iso(site_data.get("cohort_start_date")),
        "cohort_start_term": str(site_data.get("cohort_start_term") or "") or None,
        "rolling_status": rolling_status,
        "prerequisites": list(prerequisites.get("rows") or []),
        "prerequisite_rule_groups": list(prerequisites.get("rule_groups") or []),
        "prerequisite_summary": list(prerequisites.get("summary") or []),
        "degree_options": degree_options,
        "duration_months": site_data_duration,
    }


def _should_suppress_school_search_deadline_fallback(
    *,
    lifecycle_status: Any,
    rolling_status: str,
    site_data_deadline: date | None,
    school_search_deadline_month: str | None,
    application_open_note: Any,
    final_deadline_note: Any,
) -> bool:
    if isinstance(site_data_deadline, date):
        return False
    if not school_search_deadline_month:
        return False
    if rolling_status != "unknown":
        return False

    notes = " ".join(
        filter(
            None,
            [
                str(application_open_note or "").strip().lower(),
                str(final_deadline_note or "").strip().lower(),
            ],
        )
    )
    lifecycle = str(lifecycle_status or "").strip().lower()

    suppress_markers = (
        "no longer accepting applications",
        "final class",
        "voluntarily closing",
        "not a current active admissions cycle",
        "do not publish an active current-cycle application deadline",
        "do not publish an active current-cycle application-open date",
        "no dedicated current-cycle application deadline",
        "no dedicated current-cycle application-open date",
    )
    if lifecycle == "closing_announced":
        return True
    return any(marker in notes for marker in suppress_markers)


def build_list_item(
    *,
    school_row: dict[str, Any],
    program_api: dict[str, Any],
) -> dict[str, Any]:
    program_name = (
        program_api.get("site_data_program_name")
        or program_api.get("detail_program_name")
        or school_row["name"]
    )
    aliases = [str(alias) for alias in school_row.get("aliases") or [] if str(alias).strip()]
    search_candidates = [
        school_row["name"],
        school_row["state"],
        school_row["location"],
        str(program_name or ""),
        *aliases,
    ]
    search_text = " ".join(part.strip().lower() for part in search_candidates if str(part).strip())
    return {
        "id": str(school_row["id"]),
        "state": school_row["state"],
        "location": school_row["location"],
        "school_name": school_row["name"],
        "program_name": program_name,
        "latitude": school_row.get("latitude"),
        "longitude": school_row.get("longitude"),
        "geo_confidence": school_row.get("geo_confidence"),
        "degree_type": program_api["degree_type"],
        "total_cost_usd": program_api["total_cost_usd"],
        "credit_hours": program_api["credit_hours"],
        "duration_months": program_api.get("duration_months"),
        "starting_month": program_api["starting_month"],
        "web_url": program_api["web_url"],
        "last_verified_at": program_api["last_verified_at"],
        "crna_lifecycle_status": program_api["crna_lifecycle_status"],
        "gre_requirement_type": program_api["gre_requirement_type"],
        "gre_min_total": program_api.get("gre_min_total"),
        "gre_min_verbal": program_api.get("gre_min_verbal"),
        "gre_min_quantitative": program_api.get("gre_min_quantitative"),
        "gre_min_writing": program_api.get("gre_min_writing"),
        "gre_valid_within_years": program_api.get("gre_valid_within_years"),
        "english_requirement_status": program_api.get("english_requirement_status"),
        "gpa_min": program_api.get("gpa_min"),
        "science_gpa_min": program_api.get("science_gpa_min"),
        "icu_years_min": program_api.get("icu_years_min"),
        "shadowing_status": program_api.get("shadowing_status"),
        "shadowing_hours": program_api.get("shadowing_hours"),
        "recommendation_count": program_api.get("recommendation_count"),
        "bls_status": program_api.get("bls_status"),
        "acls_status": program_api.get("acls_status"),
        "pals_status": program_api.get("pals_status"),
        "ccrn_status": program_api.get("ccrn_status"),
        "has_prerequisite_coursework": program_api.get("has_prerequisite_coursework"),
        "prerequisite_policy_note": program_api.get("prerequisite_policy_note"),
        "prerequisite_overview": program_api.get("prerequisite_overview"),
        "accreditation_nrd_date": program_api["profile_nrd_date"] or program_api["nrd_date"],
        "accreditation_dlr_date": program_api["profile_dlr_date"] or program_api["dlr_date"],
        "accreditation_decision": program_api["decision"] or program_api["profile_accreditation_status"],
        "closure_effective_raw": program_api["closure_effective_raw"],
        "closure_effective_date": program_api["closure_effective_date"],
        "application_open_raw": program_api.get("application_open_raw"),
        "application_open_date": program_api.get("application_open_date"),
        "application_deadline_raw": program_api["application_deadline_raw"],
        "application_deadline_date": program_api.get("application_deadline_date"),
        "interview_start_date": program_api.get("interview_start_date"),
        "interview_end_date": program_api.get("interview_end_date"),
        "cohort_start_date": program_api.get("cohort_start_date"),
        "cohort_start_term": program_api.get("cohort_start_term"),
        "rolling_status": program_api["rolling_status"],
        "_aliases": aliases,
        "_search_candidates": search_candidates,
        "_search_text": search_text,
    }


def _site_data_starting_month(site_data: dict[str, Any]) -> str | None:
    cohort_start_date = site_data.get("cohort_start_date")
    if isinstance(cohort_start_date, date):
        return cohort_start_date.strftime("%B")

    note = str(site_data.get("cohort_start_note") or "").strip()
    if not note:
        return None

    match = re.search(
        r"\b(january|february|march|april|may|june|july|august|september|october|november|december)\b",
        note,
        flags=re.IGNORECASE,
    )
    if not match:
        return None
    return match.group(1).capitalize()
