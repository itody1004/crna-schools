from __future__ import annotations

from dataclasses import dataclass

from .text import clean_text


def normalize_gre(value: str | None) -> str:
    text = clean_text(value).lower()
    if not text:
        return "unknown"
    if "not required" in text:
        return "not_required"
    if "conditionally required" in text or "conditional" in text:
        return "conditional"
    if "preferred" in text or "recommended" in text:
        return "preferred"
    if "required" in text:
        return "required"
    return "unknown"


@dataclass(frozen=True)
class RequirementLevel:
    level: str
    variant_note: str | None = None


def normalize_requirement_flag(value: str | None) -> RequirementLevel:
    text = clean_text(value).upper()
    if not text:
        return RequirementLevel("unknown")

    base = text
    variant = None
    if "-" in text:
        left, right = text.split("-", 1)
        base = left.strip()
        variant = right.strip() or None

    if base == "O":
        return RequirementLevel("required", variant)
    if base == "R":
        return RequirementLevel("recommended", variant)
    if base == "X":
        return RequirementLevel("not_required", variant)
    return RequirementLevel("unknown", text)
