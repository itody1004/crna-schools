from __future__ import annotations

import re
from datetime import date, datetime
from decimal import Decimal
from typing import Any

from ....ingest.coa.table import parse_coa_date
from ....normalization import clean_text, normalize_gre, parse_float, parse_int


def normalize_degree_label(value: str | None) -> str | None:
    text = clean_text(value)
    if not text:
        return None

    normalized = text
    def replace_preserving_case(match: re.Match[str]) -> str:
        token = match.group(0)
        return "Practice" if token[:1].isupper() else "practice"

    normalized = re.sub(r"practitce", replace_preserving_case, normalized, flags=re.IGNORECASE)
    return normalized


def school_search_details_map(payload: dict[str, Any] | None) -> dict[str, str]:
    detail = (payload or {}).get("detail") or {}
    return _items_to_dict(detail.get("details"))


def school_search_contacts_map(payload: dict[str, Any] | None) -> dict[str, str]:
    detail = (payload or {}).get("detail") or {}
    return _items_to_dict(detail.get("contacts"))


def school_search_highlights(payload: dict[str, Any] | None) -> str | None:
    detail = (payload or {}).get("detail") or {}
    value = clean_text(detail.get("program_highlights"))
    return value or None


def school_search_degree_options(payload: dict[str, Any] | None) -> list[dict[str, Any]]:
    detail = (payload or {}).get("detail") or {}
    options: list[dict[str, Any]] = []
    for idx, raw_option in enumerate(detail.get("degree_options") or [], start=1):
        sections: dict[str, dict[str, str]] = {}
        for raw_section in raw_option.get("sections") or []:
            sections[str(raw_section.get("title") or "")] = _items_to_dict(raw_section.get("items"))
        di = sections.get("Degree Information", {})
        ar = sections.get("Admission Requirements", {})
        tf = sections.get("Tuition and Fees", {})
        ai = sections.get("Additional Information", {})
        options.append(
            {
                "degree_option_key": f"option-{idx}",
                "degree_option_title": normalize_degree_label(str(raw_option.get("title") or "Option")) or "Option",
                "full_time_part_time": di.get("Full Time / Part Time"),
                "degree_awarded": normalize_degree_label(di.get("Degree Awarded (as it appears on diploma)")),
                "degree_type_raw": normalize_degree_label(di.get("Degree Type")),
                "degree_structure": normalize_degree_label(di.get("Degree Structure")),
                "program_design": di.get("Program Design"),
                "program_design_other": di.get("Program Design Other"),
                "academic_unit": di.get("Academic Unit"),
                "academic_unit_other": di.get("Academic Unit Other"),
                "duration_months": parse_int(di.get("Duration (in months)")),
                "start_month": clean_text(di.get("Start Month")) or None,
                "end_month": clean_text(di.get("End Month")) or None,
                "credit_hours": parse_float(di.get("Credit Hours for Degree")),
                "distance_education_status": di.get("Courses Offered via Distance Education"),
                "didactic_methods_raw": di.get("Methods of Didactic Instruction"),
                "comments_raw": di.get("Comments"),
                "degree_required_for_admission_raw": ar.get("Degree Required For Admission"),
                "suggested_gre_raw": ar.get("Suggested GRE"),
                "prerequisite_courses_required_raw": ar.get("Prerequisite Course(s) Requirement"),
                "other_admission_requirements_raw": ar.get("Other Admission Requirements"),
                "application_deadline_month": ar.get("Application Deadline to Program"),
                "avg_qualified_applicants": parse_int(ar.get("Average Number of Qualified Applicants")),
                "avg_class_size": parse_int(ar.get("Average Class Size")),
                "tuition_in_state_usd": _parse_money(tf.get("Tuition - In State (entire program)")),
                "tuition_out_state_usd": _parse_money(tf.get("Tuition - Out of State (entire program)")),
                "other_fees_usd": _parse_money(tf.get("Other Fees")),
                "other_fees_description_raw": tf.get("Other Fees Description"),
                "attrition_rate_pct": _parse_percent(ai.get("Attrition (Last Graduating Class)")),
                "cert_pass_rate_pct": _parse_percent(ai.get("Cert Pass Rate (Last Graduating Class) 1st Time Takers")),
                "employment_rate_pct": _parse_percent(ai.get("Employment Rate (Last Graduating Class)")),
                "total_clinical_sites": parse_int(ai.get("Total Number Of Clinical Sites")),
                "clinical_sites_summary_raw": ai.get("Clinical Sites Summary"),
                "avg_cases": parse_int(ai.get("Average Number of Cases For Last Graduating Class")),
                "avg_anesthesia_hours": parse_float(ai.get("Average Anesthesia Hours For Last Graduating Class")),
                "certifications_required_raw": ar.get("Certifications Required"),
                "critical_care_years_required": parse_float(ar.get("Years of Critical Care Experience Required")),
                "suggested_gpa": parse_float(ar.get("Suggested GPA")),
                "suggested_science_gpa": parse_float(ar.get("Suggested Science GPA")),
                "raw_sections": sections,
            }
        )
    return options


def derive_degree_type(primary_option: dict[str, Any] | None) -> str:
    text = " ".join(
        filter(
            None,
            [
                (primary_option or {}).get("degree_option_title"),
                (primary_option or {}).get("degree_awarded"),
                (primary_option or {}).get("degree_type_raw"),
            ],
        )
    ).lower()
    has_dnap = "doctor of nurse anesthesia practice" in text or re.search(r"\bdnap\b", text) is not None
    has_dnp = "doctor of nursing practice" in text or re.search(r"\bdnp\b", text) is not None
    has_nurse_anesthesia = "nurse anesthesia" in text or "nurse anesthesiology" in text

    if has_dnap:
        return "DNAP"
    if has_dnp and has_nurse_anesthesia:
        return "DNP_NA"
    if has_dnp:
        return "DNP"
    return "OTHER"


def month_sort_key(value: str | None) -> tuple[int, str]:
    if not value:
        return (99, "")
    lowered = value.strip().lower()
    if lowered == "rolling":
        return (98, lowered)
    months = {
        "january": 1,
        "february": 2,
        "march": 3,
        "april": 4,
        "may": 5,
        "june": 6,
        "july": 7,
        "august": 8,
        "september": 9,
        "october": 10,
        "november": 11,
        "december": 12,
    }
    return (months.get(lowered, 99), lowered)


def normalize_gre_requirement(value: str | None) -> str | None:
    text = clean_text(value)
    if not text:
        return None

    normalized = normalize_gre(text)
    if normalized == "preferred" and any(char.isdigit() for char in text):
        return None
    if normalized == "unknown" and any(char.isdigit() for char in text):
        return None
    return normalized


def iso_date_or_none(raw_value: str | None) -> str | None:
    token = (raw_value or "").replace("Voluntary Program Closure", "").strip()
    parsed = parse_coa_date(token)
    return parsed.isoformat() if isinstance(parsed, date) else None


def latest_timestamp_or_none(*values: Any) -> str | None:
    candidates: list[datetime] = []
    for value in values:
        if isinstance(value, datetime):
            candidates.append(value)
    if not candidates:
        return None
    return max(candidates).isoformat()


def rolling_status_from_deadline(value: str | None) -> str | None:
    if not value:
        return None
    return "rolling" if value.strip().lower() == "rolling" else None


def rolling_status_from_site_data(
    *,
    application_open_note: str | None,
    final_deadline_note: str | None,
    final_deadline: date | None,
    fallback: str | None,
) -> str:
    notes = " ".join(
        filter(
            None,
            [
                clean_text(application_open_note).lower(),
                clean_text(final_deadline_note).lower(),
            ],
        )
    )
    if any(
        token in notes
        for token in (
            "fixed-cycle admissions",
            "fixed cycle admissions",
            "fixed-cycle",
            "fixed cycle",
        )
    ):
        return "dated"
    if any(
        token in notes
        for token in (
            "rolling",
            "year-round",
            "year round",
            "throughout the year",
            "accepted year-round",
        )
    ):
        return "rolling"
    if isinstance(final_deadline, date):
        return "dated"
    if fallback == "rolling":
        return "rolling"
    return "unknown"


def format_date_for_display(value: date | None) -> str | None:
    if not isinstance(value, date):
        return None
    return value.strftime("%b %d, %Y").replace(" 0", " ")


def date_to_iso(value: date | None) -> str | None:
    if not isinstance(value, date):
        return None
    return value.isoformat()


def numeric_value_or_none(value: Any) -> float | int | None:
    if value is None:
        return None
    if isinstance(value, Decimal):
        as_float = float(value)
        return int(as_float) if as_float.is_integer() else as_float
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return int(value) if value.is_integer() else value
    parsed = parse_float(str(value))
    if parsed is None:
        return None
    return int(parsed) if parsed.is_integer() else parsed


def coa_value(payload: dict[str, Any], key: str) -> str | None:
    value = payload.get(key)
    if value in (None, ""):
        return None
    return clean_text(str(value))


def _items_to_dict(items: list[dict[str, Any]] | None) -> dict[str, str]:
    mapping: dict[str, str] = {}
    for item in items or []:
        label = clean_text(str(item.get("label") or ""))
        if not label:
            continue
        mapping[label] = clean_text(str(item.get("value") or ""))
    return mapping


def _parse_money(value: str | None) -> float | None:
    if value is None:
        return None
    normalized = value.replace("$", "").replace(",", "").strip()
    parsed = parse_float(normalized)
    if parsed is None:
        return None
    return int(parsed) if parsed.is_integer() else parsed


def _parse_percent(value: str | None) -> float | None:
    if not value:
        return None
    return parse_float(value.replace("%", ""))
