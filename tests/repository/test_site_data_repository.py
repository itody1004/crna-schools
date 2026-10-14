from __future__ import annotations

from datetime import date

from backend.db.repositories.sources.site_data import (
    _format_note,
    _format_requirement_note,
    _normalize_prerequisite_v2_subject_key,
    _parse_gre_details,
    _parse_interview_period_value,
    _parse_schedule_date_value,
)


def test_format_requirement_note_prefers_manual_note_without_pipe_payload() -> None:
    value = _format_requirement_note(
        requirement_level="required",
        stage="application",
        unit="years",
        applies_to=None,
        note="One year of ICU experience is required.",
        evidence_snippet="A minimum of one year of ICU experience is required.",
        source_url="https://example.edu/admissions",
    )
    assert value == "One year of ICU experience is required."


def test_format_requirement_note_falls_back_to_evidence_without_source_url() -> None:
    value = _format_requirement_note(
        requirement_level="required",
        stage="application",
        unit=None,
        applies_to=None,
        note=None,
        evidence_snippet="Three letters of recommendation are required.",
        source_url="https://example.edu/admissions",
    )
    assert value == "Three letters of recommendation are required."


def test_format_note_prefers_manual_note_and_never_appends_source_url() -> None:
    value = _format_note(
        note="Travel to distant clinical sites may be required.",
        evidence_snippet="Some travel is required.",
        source_url="https://example.edu/program",
    )
    assert value == "Travel to distant clinical sites may be required."


def test_parse_interview_period_value_explicit_multiple_dates() -> None:
    value = _parse_interview_period_value("Aug. 11, Aug. 13 and Aug. 15, 2026 (in-person)")
    assert value == {
        "interview_start_date": date(2026, 8, 11),
        "interview_end_date": date(2026, 8, 15),
    }


def test_parse_interview_period_value_month_range_returns_empty_without_exact_dates() -> None:
    assert _parse_interview_period_value("March/April 2026") == {}


def test_parse_schedule_date_value_annual_month_day() -> None:
    value = _parse_schedule_date_value(
        "June 1 each year",
        prefix="final_deadline",
        manual_note=None,
        evidence_snippet=None,
        existing_row={},
        reference_date=date(2026, 3, 9),
    )
    assert value == {
        "final_deadline": date(2026, 6, 1),
        "final_deadline_note": "Original recurring month-day source value: 06-01.",
    }


def test_parse_schedule_date_value_exact_date_with_context() -> None:
    value = _parse_schedule_date_value(
        "December 15, 2025 for Fall 2026 full consideration",
        prefix="final_deadline",
        manual_note=None,
        evidence_snippet=None,
        existing_row={},
    )
    assert value == {
        "final_deadline": date(2025, 12, 15),
        "final_deadline_note": "for Fall 2026 full consideration",
    }


def test_parse_schedule_date_value_uses_existing_deadline_year_for_application_open() -> None:
    value = _parse_schedule_date_value(
        "February 1 each year",
        prefix="application_open",
        manual_note=None,
        evidence_snippet=None,
        existing_row={"final_deadline": date(2026, 6, 1)},
    )
    assert value == {
        "application_open": date(2026, 2, 1),
        "application_open_note": "Original recurring month-day source value: 02-01.",
    }


def test_parse_gre_details_preserves_note_for_not_required() -> None:
    value = _parse_gre_details(
        raw_value="GRE not required",
        note_value="Program FAQ states the GRE is not required and has been replaced by CCRN certification.",
        requirement_level="not_required",
    )

    assert value["gre_requirement_note"] == (
        "Program FAQ states the GRE is not required and has been replaced by CCRN certification."
    )


def test_parse_gre_details_preserves_note_for_required() -> None:
    value = _parse_gre_details(
        raw_value="GRE required",
        note_value="GRE required; official source does not publish a minimum score.",
        requirement_level="required",
    )

    assert value["gre_requirement_note"] == (
        "GRE required; official source does not publish a minimum score."
    )


def test_normalize_prerequisite_v2_subject_key_uses_canonical_course_titles() -> None:
    assert _normalize_prerequisite_v2_subject_key("chemistry_general") == "general_chemistry"
    assert _normalize_prerequisite_v2_subject_key("chemistry_organic") == "organic_chemistry"
    assert _normalize_prerequisite_v2_subject_key("biochemistry") == "biochemistry"
