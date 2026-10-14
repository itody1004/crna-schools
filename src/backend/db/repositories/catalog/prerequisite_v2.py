from __future__ import annotations

from collections import defaultdict
from collections.abc import Sequence
from typing import Any

from sqlalchemy import text


SUBJECT_LABELS: dict[str, str] = {
    "statistics": "Statistics",
    "general_chemistry": "General chemistry",
    "inorganic_chemistry": "Inorganic chemistry",
    "organic_chemistry": "Organic chemistry",
    "biochemistry": "Biochemistry",
    "biology": "Biology",
    "anatomy": "Anatomy",
    "physiology": "Physiology",
    "microbiology": "Microbiology",
    "pathophysiology": "Pathophysiology",
    "pharmacology": "Pharmacology",
    "physics": "Physics",
    "health_assessment": "Health assessment",
    "research": "Research",
    "writing": "Writing",
    "social_science": "Social science",
}

REQUIREMENT_LABELS: dict[str, str] = {
    "required": "Required",
    "recommended": "Recommended",
    "preferred": "Preferred",
    "optional": "Optional",
    "conditional": "Conditional",
    "not_required": "Not required",
    "no_coursework": "No prerequisite coursework",
}


def load_prerequisites_v2_by_program(conn, *, program_ids: Sequence[str] | None = None) -> dict[str, dict[str, Any]]:
    where_clause = ""
    params: dict[str, Any] = {}
    if program_ids is not None:
        where_clause = "WHERE program_id = ANY(CAST(:program_ids AS uuid[]))"
        params["program_ids"] = list(program_ids)

    rows = conn.execute(
        text(
            f"""
            SELECT
              program_id,
              page_current_id,
              rule_no,
              branch_no,
              row_no,
              subject_key,
              subject_form,
              display_label,
              tooltip_note,
              requirement_level,
              min_credits,
              min_grade,
              lab_required,
              recency_note,
              equivalency_note,
              note,
              evidence_snippet,
              source_url
            FROM public.site_detail_prerequisites_v2
            {where_clause}
            ORDER BY program_id, rule_no, branch_no, row_no, display_label, source_url
            """
        ),
        params,
    ).mappings().all()

    details_by_program: dict[str, dict[str, Any]] = {}
    for row in rows:
        program_id = str(row["program_id"])
        details = details_by_program.setdefault(
            program_id,
            {
                "rows": [],
                "subject_keys": [],
                "required_subject_keys": [],
                "alternative_subject_keys": [],
                "subject_cell_meta": {},
                "subject_tooltips": {},
                "status_by_subject": defaultdict(set),
                "status_values": set(),
                "has_lab_required": False,
                "has_min_grade": False,
                "summary": [],
                "count": 0,
                "rule_groups": [],
                "has_prerequisite_coursework": None,
                "prerequisite_policy_note": None,
                "prerequisite_overview": None,
            },
        )
        normalized_row = _normalize_row(row)
        details["rows"].append(normalized_row)
        details["count"] += 1

        subject_key = normalized_row["subject_key"]
        requirement_level = normalized_row["requirement_level"]
        if subject_key:
            if subject_key not in details["subject_keys"]:
                details["subject_keys"].append(subject_key)
            if requirement_level == "required" and subject_key not in details["required_subject_keys"]:
                details["required_subject_keys"].append(subject_key)
            if requirement_level:
                details["status_by_subject"][subject_key].add(requirement_level)
                details["status_values"].add(requirement_level)
        if normalized_row["lab_required"] is True:
            details["has_lab_required"] = True
        if normalized_row["min_grade"]:
            details["has_min_grade"] = True

    for details in details_by_program.values():
        details["status_by_subject"] = {
            key: sorted(value)
            for key, value in details["status_by_subject"].items()
        }
        details["status_values"] = sorted(details["status_values"])
        details["rule_groups"] = _build_rule_groups(details["rows"])
        details["summary"] = _build_summary(details["rule_groups"])
        alternative_subject_keys, subject_tooltips = _derive_subject_context(details["rule_groups"])
        details["alternative_subject_keys"] = alternative_subject_keys
        details["subject_tooltips"] = subject_tooltips
        details["subject_cell_meta"] = _derive_subject_cell_meta(
            details["rows"],
            details["status_by_subject"],
            alternative_subject_keys,
            subject_tooltips,
        )
        details["prerequisite_overview"] = " | ".join(details["summary"]) if details["summary"] else None

    return details_by_program


def apply_prerequisite_policy(
    details: dict[str, Any] | None,
    *,
    has_prerequisite_coursework: bool | None,
    prerequisite_policy_note: str | None,
) -> dict[str, Any]:
    resolved = details or {
        "rows": [],
        "subject_keys": [],
        "required_subject_keys": [],
        "alternative_subject_keys": [],
        "subject_cell_meta": {},
        "subject_tooltips": {},
        "status_by_subject": {},
        "status_values": [],
        "has_lab_required": False,
        "has_min_grade": False,
        "summary": [],
        "count": 0,
        "rule_groups": [],
        "prerequisite_overview": None,
    }
    resolved["has_prerequisite_coursework"] = has_prerequisite_coursework
    resolved["prerequisite_policy_note"] = prerequisite_policy_note

    if has_prerequisite_coursework is False:
        resolved["status_values"] = ["no_coursework"]
        resolved["summary"] = ["No prerequisite coursework"]
        resolved["prerequisite_overview"] = "No prerequisite coursework"
        resolved["count"] = 0
        resolved["subject_keys"] = []
        resolved["required_subject_keys"] = []
        resolved["alternative_subject_keys"] = []
        resolved["subject_cell_meta"] = {}
        resolved["subject_tooltips"] = {}
        resolved["status_by_subject"] = {}
        resolved["rule_groups"] = []
        resolved["rows"] = []

    return resolved


def subject_label(subject_key: str | None, display_label: str | None = None) -> str:
    if display_label:
        return display_label
    if not subject_key:
        return "Prerequisite"
    return SUBJECT_LABELS.get(subject_key, subject_key.replace("_", " "))


def requirement_label(value: str | None) -> str | None:
    normalized = str(value or "").strip().lower()
    if not normalized:
        return None
    return REQUIREMENT_LABELS.get(normalized, normalized.replace("_", " "))


def _normalize_row(row: dict[str, Any]) -> dict[str, Any]:
    subject_key = str(row["subject_key"] or "").strip() or None
    display_label = str(row["display_label"] or "").strip() or None
    return {
        "page_current_id": str(row["page_current_id"]) if row["page_current_id"] else None,
        "rule_no": int(row["rule_no"]),
        "branch_no": int(row["branch_no"]),
        "row_no": int(row["row_no"]),
        "subject_key": subject_key,
        "subject_form": str(row["subject_form"] or "").strip() or None,
        "display_label": display_label or subject_label(subject_key),
        "tooltip_note": str(row["tooltip_note"] or "").strip() or None,
        "requirement_level": str(row["requirement_level"] or "").strip() or None,
        "requirement_label": requirement_label(row["requirement_level"]),
        "min_credits": float(row["min_credits"]) if row["min_credits"] is not None else None,
        "min_grade": str(row["min_grade"] or "").strip() or None,
        "lab_required": bool(row["lab_required"]) if row["lab_required"] is not None else None,
        "recency_note": str(row["recency_note"] or "").strip() or None,
        "equivalency_note": str(row["equivalency_note"] or "").strip() or None,
        "note": str(row["note"] or "").strip() or None,
        "evidence_snippet": str(row["evidence_snippet"] or "").strip() or None,
        "source_url": str(row["source_url"] or "").strip() or None,
    }


def _build_rule_groups(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rules: dict[int, dict[int, list[dict[str, Any]]]] = defaultdict(lambda: defaultdict(list))
    for row in rows:
        rules[int(row["rule_no"])][int(row["branch_no"])].append(row)

    groups: list[dict[str, Any]] = []
    for rule_no in sorted(rules):
        branches: list[dict[str, Any]] = []
        for branch_no in sorted(rules[rule_no]):
            branch_rows = sorted(rules[rule_no][branch_no], key=lambda item: int(item["row_no"]))
            branch_summary = _branch_summary(branch_rows)
            branches.append(
                {
                    "branch_no": branch_no,
                    "summary": branch_summary,
                    "rows": branch_rows,
                }
            )
        groups.append(
            {
                "rule_no": rule_no,
                "summary": " or ".join(branch["summary"] for branch in branches),
                "branches": branches,
            }
        )
    return groups


def _build_summary(rule_groups: list[dict[str, Any]]) -> list[str]:
    summary: list[str] = []
    for group in rule_groups:
        text = str(group["summary"] or "").strip()
        if text:
            summary.append(text)
    return summary


def _derive_subject_context(rule_groups: list[dict[str, Any]]) -> tuple[list[str], dict[str, str]]:
    alternative_subject_keys: set[str] = set()
    subject_tooltips: dict[str, list[str]] = defaultdict(list)

    for group in rule_groups:
        branches = list(group.get("branches") or [])
        if len(branches) <= 1:
            continue
        group_summary = str(group.get("summary") or "").strip()
        for branch in branches:
            branch_summary = str(branch.get("summary") or "").strip()
            for row in branch.get("rows") or []:
                subject_key = str(row.get("subject_key") or "").strip()
                if not subject_key:
                    continue
                alternative_subject_keys.add(subject_key)
                tooltip_parts = ["Alternative prerequisite option."]
                if group_summary:
                    tooltip_parts.append(f"Choose one of these options: {group_summary}.")
                if branch_summary and branch_summary != group_summary:
                    tooltip_parts.append(f"This option is satisfied by: {branch_summary}.")
                tooltip = " ".join(tooltip_parts)
                if tooltip not in subject_tooltips[subject_key]:
                    subject_tooltips[subject_key].append(tooltip)

    return sorted(alternative_subject_keys), {
        key: "\n\n".join(values)
        for key, values in subject_tooltips.items()
    }


def _derive_subject_cell_meta(
    rows: list[dict[str, Any]],
    status_by_subject: dict[str, list[str]],
    alternative_subject_keys: list[str],
    subject_tooltips: dict[str, str],
) -> dict[str, dict[str, Any]]:
    rows_by_subject: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        subject_key = str(row.get("subject_key") or "").strip()
        if subject_key:
            rows_by_subject[subject_key].append(row)

    alternative_set = set(alternative_subject_keys)
    cell_meta: dict[str, dict[str, Any]] = {}
    for subject_key, subject_rows in rows_by_subject.items():
        grades = sorted({str(row.get("min_grade") or "").strip() for row in subject_rows if str(row.get("min_grade") or "").strip()})
        cell_meta[subject_key] = {
            "display_min_grade": grades[0] if len(grades) == 1 else None,
            "has_mixed_min_grade": len(grades) > 1,
            "is_alternative": subject_key in alternative_set,
            "tooltip": subject_tooltips.get(subject_key),
            "statuses": list(status_by_subject.get(subject_key) or []),
        }

    return cell_meta


def _branch_summary(rows: list[dict[str, Any]]) -> str:
    labels = [_row_summary_label(row) for row in rows]
    return " + ".join(filter(None, labels))


def _row_summary_label(row: dict[str, Any]) -> str:
    label = str(row["display_label"] or subject_label(row["subject_key"])).strip()
    extras: list[str] = []
    if row["min_grade"]:
        extras.append(f"grade {row['min_grade']}")
    if row["lab_required"] is True:
        extras.append("lab")
    if row["min_credits"] is not None:
        credits = row["min_credits"]
        credits_text = f"{credits:g} credits"
        extras.append(credits_text)
    if extras:
        return f"{label} ({', '.join(extras)})"
    return label
