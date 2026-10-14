from __future__ import annotations

from datetime import date

from backend.db.repositories.catalog.extractors import (
    derive_degree_type,
    normalize_degree_label,
    normalize_gre_requirement,
    rolling_status_from_site_data,
    school_search_degree_options,
)
from backend.db.repositories.catalog.projections import build_list_item, build_program_api_record


def test_school_search_degree_options_parses_money_with_decimals() -> None:
    payload = {
        "detail": {
            "degree_options": [
                {
                    "title": "Doctor of Nursing Practice in Nurse Anesthesia (Entry Level)",
                    "sections": [
                        {
                            "title": "Degree Information",
                            "items": [
                                {"label": "Degree Awarded (as it appears on diploma)", "value": "Doctor of Nursing Practice in Nurse Anesthesia"},
                                {"label": "Degree Type", "value": "Doctoral"},
                                {"label": "Start Month", "value": "January"},
                                {"label": "Credit Hours for Degree", "value": "89"},
                            ],
                        },
                        {
                            "title": "Admission Requirements",
                            "items": [
                                {"label": "Suggested GRE", "value": ""},
                                {"label": "Suggested GPA", "value": "3.00"},
                                {"label": "Other Admission Requirements", "value": "RN and Bachelor's degrees from accredited program"},
                                {"label": "Application Deadline to Program", "value": "December"},
                            ],
                        },
                        {
                            "title": "Tuition and Fees",
                            "items": [
                                {"label": "Tuition - In State (entire program)", "value": "$91,209.00"},
                                {"label": "Tuition - Out of State (entire program)", "value": "$0.00"},
                                {"label": "Other Fees", "value": "$2,230.00"},
                            ],
                        },
                    ],
                }
            ]
        }
    }

    options = school_search_degree_options(payload)

    assert options[0]["tuition_in_state_usd"] == 91209
    assert options[0]["tuition_out_state_usd"] == 0
    assert options[0]["other_fees_usd"] == 2230


def test_school_search_degree_options_preserves_fractional_money() -> None:
    payload = {
        "detail": {
            "degree_options": [
                {
                    "title": "Example",
                    "sections": [
                        {
                            "title": "Tuition and Fees",
                            "items": [
                                {"label": "Tuition - In State (entire program)", "value": "$113,788.40"},
                                {"label": "Tuition - Out of State (entire program)", "value": "$166,833.81"},
                                {"label": "Other Fees", "value": "$5,824.65"},
                            ],
                        }
                    ],
                }
            ]
        }
    }

    options = school_search_degree_options(payload)

    assert options[0]["tuition_in_state_usd"] == 113788.4
    assert options[0]["tuition_out_state_usd"] == 166833.81
    assert options[0]["other_fees_usd"] == 5824.65


def test_school_search_degree_options_normalizes_blank_start_month_to_none() -> None:
    payload = {
        "detail": {
            "degree_options": [
                {
                    "title": "Example",
                    "sections": [
                        {
                            "title": "Degree Information",
                            "items": [
                                {"label": "Start Month", "value": ""},
                                {"label": "End Month", "value": "  "},
                            ],
                        }
                    ],
                }
            ]
        }
    }

    options = school_search_degree_options(payload)

    assert options[0]["start_month"] is None
    assert options[0]["end_month"] is None


def test_build_program_api_record_does_not_infer_gre_from_other_admission_requirements() -> None:
    payload = {
        "detail": {
            "program_name": "AdventHealth University Nurse Anesthesia Program",
            "details": [
                {"label": "Address", "value": "671 Winyah Drive\nOrlando, FL 32803-1226"},
                {"label": "Phone", "value": "(407) 303-9331"},
                {"label": "Website", "value": "https://www.ahu.edu/academics/doctor-of-nurse-anesthesia-practice"},
                {"label": "Email", "value": "info.dnap@ahu.edu"},
            ],
            "contacts": [
                {"label": "Program Administrator", "value": "Dr. Jill Mason, EdD, DNAP, MSN, CRNA, APRN, COI, FAANA"},
            ],
            "program_highlights": "Program highlights here",
            "degree_options": [
                {
                    "title": "Doctor of Nurse Anesthesia Practice (Entry Level)",
                    "sections": [
                        {
                            "title": "Degree Information",
                            "items": [
                                {"label": "Degree Awarded (as it appears on diploma)", "value": "Doctor of Nurse Anesthesia Practice"},
                                {"label": "Degree Type", "value": "Doctoral"},
                            ],
                        },
                        {
                            "title": "Admission Requirements",
                            "items": [
                                {"label": "Suggested GRE", "value": ""},
                                {
                                    "label": "Other Admission Requirements",
                                    "value": "Application deadline for completed file - June 1. GRE (within 5 years).",
                                },
                            ],
                        },
                    ],
                }
            ],
        }
    }

    record = build_program_api_record(
        program_row={
            "id": "program-1",
            "crna_lifecycle_status": "unknown",
            "status_reason": None,
            "created_at": None,
        },
        school_search_row={
            "school_search_id": "school-search-1",
            "payload_json": payload,
            "source_url": "https://www.coacrna.org/programs-fellowships/crna-school-search/",
            "detail_url": None,
            "fetched_at": None,
        },
        coa_row=None,
    )

    assert record["gre_requirement_type"] is None
    assert "gre_description_raw" not in record


def test_normalize_gre_requirement_preserves_score_only_values_as_raw() -> None:
    assert normalize_gre_requirement("300") is None
    assert normalize_gre_requirement("300 preferred") is None


def test_derive_degree_type_recognizes_dnp_nurse_anesthesia_abbreviation() -> None:
    assert (
        derive_degree_type(
            {
                "degree_option_title": "DNP- Nurse Anesthesia (Entry Level)",
                "degree_awarded": "DNP- Nurse Anesthesia",
                "degree_type_raw": "Doctoral",
            }
        )
        == "DNP_NA"
    )


def test_normalize_degree_label_corrects_common_typos() -> None:
    assert normalize_degree_label("Doctor of Nurse Anesthesia Practitce") == "Doctor of Nurse Anesthesia Practice"


def test_school_search_degree_options_normalizes_degree_awarded_typo() -> None:
    payload = {
        "detail": {
            "degree_options": [
                {
                    "title": "Doctor of Nurse Anesthesia Practitce (Entry Level)",
                    "sections": [
                        {
                            "title": "Degree Information",
                            "items": [
                                {"label": "Degree Awarded (as it appears on diploma)", "value": "Doctor of Nurse Anesthesia Practitce"},
                                {"label": "Degree Type", "value": "Doctoral"},
                            ],
                        }
                    ],
                }
            ]
        }
    }

    options = school_search_degree_options(payload)

    assert options[0]["degree_option_title"] == "Doctor of Nurse Anesthesia Practice (Entry Level)"
    assert options[0]["degree_awarded"] == "Doctor of Nurse Anesthesia Practice"


def test_derive_degree_type_recognizes_dnap_when_degree_awarded_has_common_typo() -> None:
    assert (
        derive_degree_type(
            {
                "degree_option_title": "Doctor of Nurse Anesthesia Practitce (Entry Level)",
                "degree_awarded": normalize_degree_label("Doctor of Nurse Anesthesia Practitce"),
                "degree_type_raw": "Doctoral",
            }
        )
        == "DNAP"
    )


def test_build_list_item_prefers_profile_review_dates() -> None:
    item = build_list_item(
        school_row={
            "id": "school-1",
            "state": "AR",
            "location": "Jonesboro",
            "name": "Arkansas State University",
        },
        program_api={
            "degree_type": "DNP_NA",
            "total_cost_usd": None,
            "credit_hours": None,
            "starting_month": None,
            "web_url": None,
            "last_verified_at": None,
            "crna_lifecycle_status": "active",
            "gre_requirement_type": None,
            "profile_nrd_date": "2034-10-01",
            "nrd_date": "2030-05-01",
            "profile_dlr_date": "2024-10-01",
            "dlr_date": "2014-05-01",
            "decision": "Continued Accreditation",
            "profile_accreditation_status": "Continued Accreditation",
            "closure_effective_raw": None,
            "closure_effective_date": None,
            "application_deadline_raw": "October",
            "rolling_status": None,
        },
    )

    assert item["accreditation_dlr_date"] == "2024-10-01"
    assert item["accreditation_nrd_date"] == "2034-10-01"


def test_build_program_api_record_sanitizes_existing_coa_payload_text() -> None:
    record = build_program_api_record(
        program_row={
            "id": "program-1",
            "crna_lifecycle_status": "active",
            "status_reason": None,
            "created_at": None,
        },
        school_search_row=None,
        coa_row={
            "payload_json": {
                "decision": "Continued Accreditation\u200b",
                "dlr_raw": "5/1/2014",
                "nrd_raw": "10/1/2034",
            },
            "source_url": "https://www.coacrna.org/programs-fellowships/accredited-programs-next-and-last-review-dates-and-last-accreditation-decisions/",
            "decision_pdf_url": None,
            "fetched_at": None,
        },
    )

    assert record["decision"] == "Continued Accreditation"


def test_build_program_api_record_falls_back_to_site_data_cohort_start_date_for_starting_month() -> None:
    record = build_program_api_record(
        program_row={
            "id": "program-1",
            "crna_lifecycle_status": "active",
            "status_reason": None,
            "created_at": None,
        },
        school_search_row={
            "school_search_id": "school-search-1",
            "payload_json": {
                "detail": {
                    "degree_options": [
                        {
                            "title": "Doctor of Nurse Anesthesia Practice (Entry Level)",
                            "sections": [
                                {
                                    "title": "Degree Information",
                                    "items": [
                                        {"label": "Degree Awarded (as it appears on diploma)", "value": "Doctor of Nurse Anesthesia Practice"},
                                        {"label": "Degree Type", "value": "Doctoral"},
                                        {"label": "Start Month", "value": ""},
                                    ],
                                }
                            ],
                        }
                    ]
                }
            },
            "fetched_at": None,
        },
        coa_row=None,
        site_data_row={
            "cohort_start_date": date(2026, 1, 5),
            "cohort_start_note": "January cohort start; orientation begins 2026-01-05.",
        },
    )

    assert record["starting_month"] == "January"


def test_build_program_api_record_prefers_curated_total_cost_over_school_search_total() -> None:
    record = build_program_api_record(
        program_row={
            "id": "program-1",
            "crna_lifecycle_status": "active",
            "status_reason": None,
            "created_at": None,
        },
        school_search_row={
            "school_search_id": "school-search-1",
            "payload_json": {
                "detail": {
                    "degree_options": [
                        {
                            "title": "Doctor of Nursing Practice in Nurse Anesthesia",
                            "sections": [
                                {
                                    "title": "Tuition and Fees",
                                    "items": [
                                        {"label": "Tuition - In State (entire program)", "value": "$840.00"},
                                    ],
                                }
                            ],
                        }
                    ]
                }
            },
            "source_url": "https://example.edu/search",
            "detail_url": None,
            "fetched_at": None,
        },
        coa_row=None,
        site_data_row={
            "cost_structure": "total_program",
            "total_cost": 108101,
            "total_cost_note": "Official tuition page publishes total estimated tuition and fees.",
        },
    )

    assert record["total_cost_usd"] == 108101
    assert record["total_cost_raw"] == "Official tuition page publishes total estimated tuition and fees."


def test_build_program_api_record_suppresses_school_search_total_for_rate_only_programs() -> None:
    record = build_program_api_record(
        program_row={
            "id": "program-1",
            "crna_lifecycle_status": "active",
            "status_reason": None,
            "created_at": None,
        },
        school_search_row={
            "school_search_id": "school-search-1",
            "payload_json": {
                "detail": {
                    "degree_options": [
                        {
                            "title": "Doctor of Nursing Practice in Nurse Anesthesia",
                            "sections": [
                                {
                                    "title": "Tuition and Fees",
                                    "items": [
                                        {"label": "Tuition - In State (entire program)", "value": "$30,000.00"},
                                    ],
                                }
                            ],
                        }
                    ]
                }
            },
            "source_url": "https://example.edu/search",
            "detail_url": None,
            "fetched_at": None,
        },
        coa_row=None,
        site_data_row={
            "cost_structure": "rate_only",
            "total_cost_note": "Official school source publishes per-term rates only; whole-program total is not published.",
        },
    )

    assert record["total_cost_usd"] is None
    assert record["total_cost_raw"] == "Official school source publishes per-term rates only; whole-program total is not published."


def test_build_program_api_record_includes_structured_site_data_requirements() -> None:
    record = build_program_api_record(
        program_row={
            "id": "program-1",
            "crna_lifecycle_status": "active",
            "status_reason": None,
            "created_at": None,
        },
        school_search_row=None,
        coa_row=None,
        site_data_row={
            "gre_requirement": "conditional",
            "gre_min_total": 300,
            "gre_min_verbal": 150,
            "gre_min_quantitative": 149,
            "gre_min_writing": 4.0,
            "gre_valid_within_years": 5,
            "gpa_min": 3.2,
            "science_gpa_min": 3.4,
            "icu_years_min": 2,
            "shadowing_requirement": "required",
            "shadowing_hours": 8,
            "recommendation_count": 3,
        },
        certification_details={
            "bls": "required",
            "acls": "required",
            "pals": "preferred",
            "ccrn": "conditional",
        },
    )

    assert record["gre_requirement_type"] == "conditional"
    assert record["gre_min_total"] == 300
    assert record["gre_min_verbal"] == 150
    assert record["gre_min_quantitative"] == 149
    assert record["gre_min_writing"] == 4.0
    assert record["gre_valid_within_years"] == 5
    assert record["science_gpa_min"] == 3.4
    assert record["shadowing_status"] == "required"
    assert record["shadowing_hours"] == 8
    assert record["recommendation_count"] == 3
    assert record["bls_status"] == "required"
    assert record["pals_status"] == "preferred"


def test_build_program_api_record_suppresses_school_search_deadline_for_closing_programs() -> None:
    record = build_program_api_record(
        program_row={
            "id": "program-1",
            "crna_lifecycle_status": "closing_announced",
            "status_reason": None,
            "created_at": None,
        },
        school_search_row={
            "school_search_id": "school-search-1",
            "payload_json": {
                "detail": {
                    "degree_options": [
                        {
                            "title": "Doctor of Nursing Practice in Nurse Anesthesia",
                            "sections": [
                                {
                                    "title": "Admission Requirements",
                                    "items": [
                                        {"label": "Application Deadline to Program", "value": "September"},
                                    ],
                                }
                            ],
                        }
                    ]
                }
            },
            "source_url": "https://example.edu/search",
            "detail_url": None,
            "fetched_at": None,
        },
        coa_row=None,
        site_data_row={
            "application_open_note": "Current official program page states the joint program is no longer accepting applications.",
            "final_deadline_note": "Legacy annual deadline language remains on the page but it is not a current active admissions cycle.",
        },
    )

    assert record["rolling_status"] == "unknown"
    assert record["application_deadline_raw"] is None


def test_build_program_api_record_suppresses_school_search_deadline_when_official_notes_say_no_current_cycle_deadline() -> None:
    record = build_program_api_record(
        program_row={
            "id": "program-1",
            "crna_lifecycle_status": "active",
            "status_reason": None,
            "created_at": None,
        },
        school_search_row={
            "school_search_id": "school-search-1",
            "payload_json": {
                "detail": {
                    "degree_options": [
                        {
                            "title": "Doctor of Nursing Practice in Nurse Anesthesia",
                            "sections": [
                                {
                                    "title": "Admission Requirements",
                                    "items": [
                                        {"label": "Application Deadline to Program", "value": "January"},
                                    ],
                                }
                            ],
                        }
                    ]
                }
            },
            "source_url": "https://example.edu/search",
            "detail_url": None,
            "fetched_at": None,
        },
        coa_row=None,
        site_data_row={
            "application_open_note": "Official bulletin and handbook publish track requirements, but no dedicated current-cycle application-open date was found.",
            "final_deadline_note": "Official bulletin and handbook publish track requirements, but no dedicated current-cycle application deadline was found.",
        },
    )

    assert record["rolling_status"] == "unknown"
    assert record["application_deadline_raw"] is None


def test_rolling_status_from_site_data_marks_fixed_cycle_notes_as_dated() -> None:
    assert (
        rolling_status_from_site_data(
            application_open_note="Fixed-cycle admissions. Application will reopen in Aug. 2026.",
            final_deadline_note="Fixed-cycle admissions. Next-cycle exact deadline not yet published.",
            final_deadline=None,
            fallback=None,
        )
        == "dated"
    )


def test_rolling_status_from_site_data_keeps_true_rolling_notes_as_rolling() -> None:
    assert (
        rolling_status_from_site_data(
            application_open_note="Applications accepted year-round.",
            final_deadline_note="No fixed deadline is published.",
            final_deadline=None,
            fallback=None,
        )
        == "rolling"
    )
