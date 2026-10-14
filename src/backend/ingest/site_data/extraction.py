from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import date, datetime
import re
from typing import Any

from ...normalization import parse_float


SUBJECT_PATTERNS: dict[str, tuple[str, ...]] = {
    "statistics": ("statistics",),
    "chemistry_general": ("general chemistry",),
    "chemistry_organic": ("organic chemistry",),
    "biochemistry": ("biochemistry", "biochem"),
    "chemistry_flexible": (
        "chemistry or biochemistry",
        "advanced chemistry",
        "second chemistry course",
        "general chemistry, organic chemistry, or biochemistry",
        "general chemistry, organic chemistry or biochemistry",
        "organic chemistry, inorganic chemistry, or biochemistry",
        "organic chemistry, inorganic chemistry or biochemistry",
    ),
    "chemistry_physics": ("chemistry/physics", "chemistry and/or physics", "chemistry or physics"),
    "anatomy_physiology": ("anatomy and physiology", "anatomy & physiology", "a&p"),
    "microbiology": ("microbiology",),
    "biology": ("biology course", "advanced course in biology", "biology or microbiology", "biology"),
    "pathophysiology": ("pathophysiology",),
    "pharmacology": ("pharmacology",),
    "physics": ("physics",),
    "health_assessment": ("health assessment",),
    "research": ("research methods", "research course", "research"),
    "writing": ("english composition", "writing course", "professional writing", "english comprehension"),
    "social_science": ("social science", "social sciences"),
    "upper_level_science_math": ("upper-level science or math",),
}


@dataclass(frozen=True)
class ExtractedCandidate:
    candidate_group: str
    candidate_key: str
    candidate_value_raw: str | None = None
    candidate_value_json: dict[str, Any] | None = None
    note: str | None = None
    evidence_snippet: str | None = None
    confidence: float | None = None
    review_status: str = "unreviewed"


@dataclass(frozen=True)
class ExtractedSchemaGap:
    proposed_table: str
    proposed_key: str
    reason: str
    evidence_snippet: str | None = None


def extract_site_data_candidates(
    *,
    page_type: str,
    page_url: str,
    title: str,
    normalized_text: str,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    candidates: list[ExtractedCandidate] = []
    schema_gaps: list[ExtractedSchemaGap] = []
    blocks = [block.strip() for block in normalized_text.split("\n") if block.strip()]
    lowered_text = normalized_text.lower()

    candidates.extend(_extract_deadline_candidates(blocks))
    candidates.extend(_extract_cost_candidates(blocks, lowered_text))
    candidates.extend(_extract_requirement_candidates(blocks, lowered_text))
    candidates.extend(_extract_outcome_candidates(blocks))
    candidates.extend(_extract_program_candidates(blocks))
    candidates.extend(_extract_prerequisite_candidates(blocks))
    schema_gaps.extend(_detect_schema_gaps(blocks, title=title, normalized_text=normalized_text))

    return _dedupe_candidates(candidates), [asdict(item) for item in schema_gaps]


def _extract_deadline_candidates(blocks: list[str]) -> list[ExtractedCandidate]:
    candidates: list[ExtractedCandidate] = []
    patterns = (
        ("application_open", re.compile(r"applications?\s+(?:open|opens|opening)(?:\s+on)?\s*[:\-]?\s*(.+)$", re.IGNORECASE)),
        ("final_deadline", re.compile(r"(?:final|application) deadline\s*[:\-]?\s*(.+)$", re.IGNORECASE)),
        ("interview_period", re.compile(r"interview(?:s)?(?:\s+(?:occur|held|take place))?\s*[:\-]?\s*(.+)$", re.IGNORECASE)),
    )
    for block in blocks:
        for candidate_key, pattern in patterns:
            match = pattern.search(block)
            if not match:
                continue
            token = match.group(1).strip(" .;")
            candidates.append(
                ExtractedCandidate(
                    candidate_group="application",
                    candidate_key=candidate_key,
                    candidate_value_raw=token,
                    candidate_value_json={
                        "value_text": token,
                        "value_date": _serialize_date(_parse_site_date(token)),
                    },
                    evidence_snippet=block,
                    confidence=0.78,
                )
            )
    return candidates


def _extract_cost_candidates(blocks: list[str], lowered_text: str) -> list[ExtractedCandidate]:
    candidates: list[ExtractedCandidate] = []
    if "tuition" in lowered_text:
        tuition_block = _first_block_matching(blocks, ("tuition",))
        if tuition_block:
            candidates.append(
                ExtractedCandidate(
                    candidate_group="cost",
                    candidate_key="tuition_total",
                    candidate_value_raw=tuition_block,
                    candidate_value_json={
                        "value_text": tuition_block,
                        "value_number": _extract_money_value(tuition_block),
                    },
                    evidence_snippet=tuition_block,
                    confidence=0.62,
                )
            )
    fee_block = _first_block_matching(blocks, ("fee", "fees"))
    if fee_block:
        candidates.append(
            ExtractedCandidate(
                candidate_group="cost",
                candidate_key="mandatory_fees",
                candidate_value_raw=fee_block,
                candidate_value_json={
                    "value_text": fee_block,
                    "value_number": _extract_money_value(fee_block),
                },
                evidence_snippet=fee_block,
                confidence=0.58,
            )
        )
    return candidates


def _extract_requirement_candidates(blocks: list[str], lowered_text: str) -> list[ExtractedCandidate]:
    candidates: list[ExtractedCandidate] = []
    gre_block = _first_block_matching(blocks, ("gre",))
    if gre_block:
        candidates.append(
            ExtractedCandidate(
                candidate_group="requirement",
                candidate_key="gre",
                candidate_value_raw=gre_block,
                candidate_value_json={
                    "requirement_level": "not_required" if "not required" in gre_block.lower() else "required",
                    "value_bool": "not required" not in gre_block.lower(),
                },
                note=gre_block,
                evidence_snippet=gre_block,
                confidence=0.7,
            )
        )
    english_block = _first_block_matching(blocks, ("toefl", "ielts", "duolingo", "english proficiency"))
    if english_block:
        candidates.append(
            ExtractedCandidate(
                candidate_group="requirement",
                candidate_key="english_requirement",
                candidate_value_raw=english_block,
                candidate_value_json={
                    "requirement_level": "conditional",
                    "value_text": english_block,
                },
                note=english_block,
                evidence_snippet=english_block,
                confidence=0.72,
            )
        )
    gpa_block = _first_block_matching(blocks, ("gpa",))
    if gpa_block:
        candidates.append(
            ExtractedCandidate(
                candidate_group="requirement",
                candidate_key="gpa_min",
                candidate_value_raw=gpa_block,
                candidate_value_json={
                    "value_text": gpa_block,
                    "value_number": _extract_first_number(gpa_block),
                },
                evidence_snippet=gpa_block,
                confidence=0.64,
            )
        )
    icu_block = _first_block_matching(blocks, ("critical care", "icu"))
    if icu_block:
        candidates.append(
            ExtractedCandidate(
                candidate_group="requirement",
                candidate_key="icu_requirement",
                candidate_value_raw=icu_block,
                candidate_value_json={
                    "value_text": icu_block,
                    "value_number": _extract_years_value(icu_block),
                },
                evidence_snippet=icu_block,
                confidence=0.68,
                review_status="needs_schema",
            )
        )
    shadow_block = _first_block_matching(blocks, ("shadow",))
    if shadow_block:
        candidates.append(
            ExtractedCandidate(
                candidate_group="requirement",
                candidate_key="shadowing",
                candidate_value_raw=shadow_block,
                candidate_value_json={"value_text": shadow_block},
                evidence_snippet=shadow_block,
                confidence=0.65,
            )
        )
    rec_block = _first_block_matching(blocks, ("recommendation", "references"))
    if rec_block:
        candidates.append(
            ExtractedCandidate(
                candidate_group="requirement",
                candidate_key="recommendation",
                candidate_value_raw=rec_block,
                candidate_value_json={
                    "value_text": rec_block,
                    "value_number": _extract_first_number(rec_block),
                },
                evidence_snippet=rec_block,
                confidence=0.6,
            )
        )
    return candidates


def _extract_outcome_candidates(blocks: list[str]) -> list[ExtractedCandidate]:
    candidates: list[ExtractedCandidate] = []
    key_map = (
        ("nce_first_time_pass_rate", ("first time pass", "1st time pass")),
        ("attrition_rate", ("attrition",)),
        ("employment_rate", ("employment",)),
    )
    for candidate_key, needles in key_map:
        block = _first_block_matching(blocks, needles)
        if not block:
            continue
        candidates.append(
            ExtractedCandidate(
                candidate_group="outcome",
                candidate_key=candidate_key,
                candidate_value_raw=block,
                candidate_value_json={
                    "value_text": block,
                    "value_number": _extract_percent_value(block),
                },
                evidence_snippet=block,
                confidence=0.7,
            )
        )
    return candidates


def _extract_program_candidates(blocks: list[str]) -> list[ExtractedCandidate]:
    candidates: list[ExtractedCandidate] = []
    duration_block = _first_block_matching(blocks, ("month", "months"))
    if duration_block:
        candidates.append(
            ExtractedCandidate(
                candidate_group="outcome",
                candidate_key="duration_months",
                candidate_value_raw=duration_block,
                candidate_value_json={
                    "value_text": duration_block,
                    "value_number": _extract_month_value(duration_block),
                },
                evidence_snippet=duration_block,
                confidence=0.58,
            )
        )
    credits_block = _first_block_matching(blocks, ("credit hours", "credits"))
    if credits_block:
        candidates.append(
            ExtractedCandidate(
                candidate_group="outcome",
                candidate_key="credits",
                candidate_value_raw=credits_block,
                candidate_value_json={
                    "value_text": credits_block,
                    "value_number": _extract_first_number(credits_block),
                },
                evidence_snippet=credits_block,
                confidence=0.56,
            )
        )
    class_size_block = _first_block_matching(blocks, ("class size", "cohort"))
    if class_size_block:
        candidates.append(
            ExtractedCandidate(
                candidate_group="outcome",
                candidate_key="class_size",
                candidate_value_raw=class_size_block,
                candidate_value_json={
                    "value_text": class_size_block,
                    "value_number": _extract_first_number(class_size_block),
                },
                evidence_snippet=class_size_block,
                confidence=0.55,
            )
        )
    return candidates


def _extract_prerequisite_candidates(blocks: list[str]) -> list[ExtractedCandidate]:
    candidates: list[ExtractedCandidate] = []
    for subject_key, needles in SUBJECT_PATTERNS.items():
        block = _first_block_matching(blocks, needles)
        if not block:
            continue
        requirement_level = _infer_requirement_level(block)
        candidates.append(
            ExtractedCandidate(
                candidate_group="prerequisite",
                candidate_key=subject_key,
                candidate_value_raw=block,
                candidate_value_json={
                    "subject_key": subject_key,
                    "requirement_level": requirement_level,
                    "min_credits": _extract_credit_value(block),
                    "min_grade": _extract_grade(block),
                    "lab_required": "lab" in block.lower(),
                    "note": block,
                },
                evidence_snippet=block,
                confidence=0.69,
            )
        )
    return candidates


def _detect_schema_gaps(
    blocks: list[str],
    *,
    title: str,
    normalized_text: str,
) -> list[ExtractedSchemaGap]:
    gaps: list[ExtractedSchemaGap] = []
    lowered = normalized_text.lower()
    if "toefl" in lowered and "ielts" in lowered:
        gaps.append(
            ExtractedSchemaGap(
                proposed_table="public.site_detail_english_scores",
                proposed_key="english_exam_multi_score",
                reason="Multiple English exam score formats appear together and require multi-row manual storage.",
                evidence_snippet=_first_block_matching(blocks, ("toefl", "ielts", "duolingo")),
            )
        )
    if "if admitted" in lowered and any(token in lowered for token in ("bls", "acls", "pals", "ccrn")):
        gaps.append(
            ExtractedSchemaGap(
                proposed_table="public.site_data_programs",
                proposed_key="requirement_stage_precision",
                reason="Certification timing is conditional and should be stored with stage/admission timing, not as a plain boolean.",
                evidence_snippet=_first_block_matching(blocks, ("if admitted", "matriculation", "before enrollment")),
            )
        )
    if ("adult icu" in lowered or "pediatric" in lowered or "nicu" in lowered) and "critical care" in lowered:
        gaps.append(
            ExtractedSchemaGap(
                proposed_table="public.site_data_programs",
                proposed_key="icu_scope_detail",
                reason="ICU requirement includes unit-type restrictions that need structured manual review.",
                evidence_snippet=_first_block_matching(blocks, ("critical care", "adult icu", "nicu", "pediatric")),
            )
        )
    return gaps


def _dedupe_candidates(candidates: list[ExtractedCandidate]) -> list[dict[str, Any]]:
    seen: set[tuple[str, str, str, str]] = set()
    deduped: list[dict[str, Any]] = []
    for candidate in candidates:
        key = (
            candidate.candidate_group,
            candidate.candidate_key,
            candidate.candidate_value_raw or "",
            candidate.evidence_snippet or "",
        )
        if key in seen:
            continue
        seen.add(key)
        deduped.append(asdict(candidate))
    return deduped


def _first_block_matching(blocks: list[str], needles: tuple[str, ...]) -> str | None:
    for block in blocks:
        lowered = block.lower()
        if any(needle in lowered for needle in needles):
            return block
    return None


def _parse_site_date(value: str) -> date | None:
    cleaned = value.strip().replace(",", "")
    formats = ("%B %d %Y", "%b %d %Y", "%B %Y", "%b %Y")
    for fmt in formats:
        try:
            return datetime.strptime(cleaned, fmt).date()
        except Exception:
            continue
    match = re.search(r"(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2})", cleaned, re.IGNORECASE)
    if match:
        return None
    return None


def _serialize_date(value: date | None) -> str | None:
    if value is None:
        return None
    return value.isoformat()


def _extract_first_number(value: str | None) -> float | None:
    if not value:
        return None
    match = re.search(r"(\d+(?:\.\d+)?)", value)
    if not match:
        return None
    return parse_float(match.group(1))


def _extract_money_value(value: str | None) -> float | None:
    if not value:
        return None
    match = re.search(r"\$([\d,]+(?:\.\d{1,2})?)", value)
    if not match:
        return None
    return parse_float(match.group(1).replace(",", ""))


def _extract_percent_value(value: str | None) -> float | None:
    if not value:
        return None
    match = re.search(r"(\d+(?:\.\d+)?)\s*%", value)
    if not match:
        return None
    return parse_float(match.group(1))


def _extract_years_value(value: str | None) -> float | None:
    if not value:
        return None
    match = re.search(r"(\d+(?:\.\d+)?)\s+(?:year|years)", value, re.IGNORECASE)
    if not match:
        return None
    return parse_float(match.group(1))


def _extract_month_value(value: str | None) -> float | None:
    if not value:
        return None
    match = re.search(r"(\d+(?:\.\d+)?)\s+(?:month|months)", value, re.IGNORECASE)
    if not match:
        return None
    return parse_float(match.group(1))


def _extract_credit_value(value: str | None) -> float | None:
    if not value:
        return None
    match = re.search(r"(\d+(?:\.\d+)?)\s+(?:credit|credits)", value, re.IGNORECASE)
    if not match:
        return None
    return parse_float(match.group(1))


def _extract_grade(value: str | None) -> str | None:
    if not value:
        return None
    match = re.search(r"minimum grade\s+([A-F][+-]?)", value, re.IGNORECASE)
    if match:
        return match.group(1).upper()
    return None


def _infer_requirement_level(value: str) -> str:
    lowered = value.lower()
    if "recommended" in lowered or "preferred" in lowered:
        return "recommended"
    if "optional" in lowered:
        return "optional"
    if "not required" in lowered:
        return "not_required"
    if "required" in lowered:
        return "required"
    return "unknown"
