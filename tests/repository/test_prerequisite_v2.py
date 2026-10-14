from __future__ import annotations

from backend.db.repositories.catalog.prerequisite_v2 import (
    _derive_subject_context,
    _derive_subject_cell_meta,
    _build_rule_groups,
    _build_summary,
    apply_prerequisite_policy,
)


def test_build_rule_groups_formats_or_branches_human_friendly() -> None:
    rows = [
        {
            "page_current_id": "page-1",
            "rule_no": 1,
            "branch_no": 1,
            "row_no": 1,
            "subject_key": "organic_chemistry",
            "subject_form": "atomic_course",
            "display_label": "Organic Chemistry",
            "tooltip_note": None,
            "requirement_level": "required",
            "requirement_label": "Required",
            "min_credits": None,
            "min_grade": "B",
            "lab_required": None,
            "recency_note": None,
            "equivalency_note": None,
            "note": None,
            "evidence_snippet": None,
            "source_url": "https://example.edu/admissions",
        },
        {
            "page_current_id": "page-1",
            "rule_no": 1,
            "branch_no": 2,
            "row_no": 1,
            "subject_key": "biochemistry",
            "subject_form": "atomic_course",
            "display_label": "Biochemistry",
            "tooltip_note": None,
            "requirement_level": "required",
            "requirement_label": "Required",
            "min_credits": None,
            "min_grade": "B",
            "lab_required": None,
            "recency_note": None,
            "equivalency_note": None,
            "note": None,
            "evidence_snippet": None,
            "source_url": "https://example.edu/admissions",
        },
        {
            "page_current_id": "page-2",
            "rule_no": 2,
            "branch_no": 1,
            "row_no": 1,
            "subject_key": None,
            "subject_form": "combined_course",
            "display_label": "Anatomy and Physiology",
            "tooltip_note": "One combined course accepted",
            "requirement_level": "required",
            "requirement_label": "Required",
            "min_credits": 3.0,
            "min_grade": None,
            "lab_required": None,
            "recency_note": None,
            "equivalency_note": None,
            "note": None,
            "evidence_snippet": None,
            "source_url": "https://example.edu/faq",
        },
    ]

    groups = _build_rule_groups(rows)
    summary = _build_summary(groups)

    assert groups == [
        {
            "rule_no": 1,
            "summary": "Organic Chemistry (grade B) or Biochemistry (grade B)",
            "branches": [
                {
                    "branch_no": 1,
                    "summary": "Organic Chemistry (grade B)",
                    "rows": [rows[0]],
                },
                {
                    "branch_no": 2,
                    "summary": "Biochemistry (grade B)",
                    "rows": [rows[1]],
                },
            ],
        },
        {
            "rule_no": 2,
            "summary": "Anatomy and Physiology (3 credits)",
            "branches": [
                {
                    "branch_no": 1,
                    "summary": "Anatomy and Physiology (3 credits)",
                    "rows": [rows[2]],
                },
            ],
        },
    ]
    assert summary == [
        "Organic Chemistry (grade B) or Biochemistry (grade B)",
        "Anatomy and Physiology (3 credits)",
    ]


def test_apply_prerequisite_policy_marks_policy_only_schools() -> None:
    details = {
        "rows": [
            {
                "display_label": "Statistics",
                "subject_key": "statistics",
                "requirement_level": "required",
            }
        ],
        "subject_keys": ["statistics"],
        "required_subject_keys": ["statistics"],
        "status_by_subject": {"statistics": ["required"]},
        "status_values": ["required"],
        "has_lab_required": False,
        "has_min_grade": False,
        "summary": ["Statistics"],
        "count": 1,
        "rule_groups": [{"rule_no": 1, "summary": "Statistics", "branches": []}],
        "prerequisite_overview": "Statistics",
    }

    resolved = apply_prerequisite_policy(
        details,
        has_prerequisite_coursework=False,
        prerequisite_policy_note="No prerequisite coursework is required before admission.",
    )

    assert resolved["has_prerequisite_coursework"] is False
    assert resolved["prerequisite_policy_note"] == "No prerequisite coursework is required before admission."
    assert resolved["summary"] == ["No prerequisite coursework"]
    assert resolved["prerequisite_overview"] == "No prerequisite coursework"
    assert resolved["count"] == 0
    assert resolved["rows"] == []
    assert resolved["rule_groups"] == []
    assert resolved["subject_keys"] == []
    assert resolved["required_subject_keys"] == []
    assert resolved["status_by_subject"] == {}
    assert resolved["status_values"] == ["no_coursework"]


def test_derive_subject_context_marks_alternative_subjects_for_or_rules() -> None:
    rule_groups = [
        {
            "rule_no": 1,
            "summary": "Organic Chemistry (grade B) or Biochemistry (grade B)",
            "branches": [
                {
                    "branch_no": 1,
                    "summary": "Organic Chemistry (grade B)",
                    "rows": [
                        {
                            "subject_key": "organic_chemistry",
                            "display_label": "Organic Chemistry",
                        }
                    ],
                },
                {
                    "branch_no": 2,
                    "summary": "Biochemistry (grade B)",
                    "rows": [
                        {
                            "subject_key": "biochemistry",
                            "display_label": "Biochemistry",
                        }
                    ],
                },
            ],
        },
        {
            "rule_no": 2,
            "summary": "Statistics",
            "branches": [
                {
                    "branch_no": 1,
                    "summary": "Statistics",
                    "rows": [
                        {
                            "subject_key": "statistics",
                            "display_label": "Statistics",
                        }
                    ],
                }
            ],
        },
    ]

    alternative_subject_keys, subject_tooltips = _derive_subject_context(rule_groups)

    assert alternative_subject_keys == ["biochemistry", "organic_chemistry"]
    assert "Choose one of these options: Organic Chemistry (grade B) or Biochemistry (grade B)." in subject_tooltips["organic_chemistry"]
    assert "Choose one of these options: Organic Chemistry (grade B) or Biochemistry (grade B)." in subject_tooltips["biochemistry"]
    assert "statistics" not in subject_tooltips


def test_derive_subject_cell_meta_surfaces_single_grade_and_or_status() -> None:
    rows = [
        {
            "subject_key": "organic_chemistry",
            "min_grade": "B",
        },
        {
            "subject_key": "biochemistry",
            "min_grade": "B",
        },
        {
            "subject_key": "statistics",
            "min_grade": None,
        },
    ]

    meta = _derive_subject_cell_meta(
        rows,
        {
            "organic_chemistry": ["required"],
            "biochemistry": ["required"],
            "statistics": ["required"],
        },
        ["biochemistry", "organic_chemistry"],
        {
            "organic_chemistry": "Choose one of these options: Organic Chemistry (grade B) or Biochemistry (grade B).",
            "biochemistry": "Choose one of these options: Organic Chemistry (grade B) or Biochemistry (grade B).",
        },
    )

    assert meta["organic_chemistry"] == {
        "display_min_grade": "B",
        "has_mixed_min_grade": False,
        "is_alternative": True,
        "tooltip": "Choose one of these options: Organic Chemistry (grade B) or Biochemistry (grade B).",
        "statuses": ["required"],
    }
    assert meta["statistics"] == {
        "display_min_grade": None,
        "has_mixed_min_grade": False,
        "is_alternative": False,
        "tooltip": None,
        "statuses": ["required"],
    }
