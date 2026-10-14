from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SchoolListQuery:
    q: str | None
    state: str | None
    degree: str | None
    gre: str | None
    english: str | None
    english_exam: str | None
    prerequisite: str | None
    rolling: str | None
    english_max_overall: float | None
    lifecycle: str | None
    cost_min: int | None
    cost_max: int | None
    page: int
    page_size: int
    sort: str


@dataclass(frozen=True)
class SchoolCompareQuery:
    ids: list[str]
