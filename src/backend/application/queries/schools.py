from __future__ import annotations

from typing import Any

from ...db.contracts.catalog import SchoolCompareQuery, SchoolListQuery
from ...db.repositories.catalog.compare import compare_schools
from ...db.repositories.catalog.detail import get_school_detail
from ...db.repositories.catalog.list import list_school_explorer_dataset, list_school_map, list_schools


ALLOWED_LIFECYCLE_VALUES = {"active", "closing_announced", "inactive", "all"}
DEFAULT_COMPARE_FIELDS = [
    "state",
    "location",
    "degree_type",
    "total_cost_usd",
    "credit_hours",
    "starting_month",
    "gre_requirement_type",
    "prerequisite_overview",
    "rolling_status",
    "application_deadline_raw",
    "web_url",
    "last_verified_at",
]
ALLOWED_COMPARE_FIELDS = set(DEFAULT_COMPARE_FIELDS)


def build_school_list_query(
    *,
    q: str | None,
    state: str | None,
    degree: str | None,
    gre: str | None,
    english: str | None,
    english_exam: str | None,
    prerequisite: str | None,
    rolling: str | None,
    english_max_overall: float | None,
    lifecycle: str,
    cost_min: int | None,
    cost_max: int | None,
    page: int,
    page_size: int,
    sort: str,
) -> SchoolListQuery:
    if lifecycle not in ALLOWED_LIFECYCLE_VALUES:
        raise ValueError(f"Invalid lifecycle value: {lifecycle}")
    return SchoolListQuery(
        q=q,
        state=state,
        degree=degree,
        gre=gre,
        english=english,
        english_exam=english_exam,
        prerequisite=prerequisite,
        rolling=rolling,
        english_max_overall=english_max_overall,
        lifecycle=lifecycle,
        cost_min=cost_min,
        cost_max=cost_max,
        page=page,
        page_size=page_size,
        sort=sort,
    )


def get_school_list_payload(query: SchoolListQuery) -> dict[str, Any]:
    result = list_schools(query)
    total = int(result["total"])
    return {
        "items": result["items"],
        "pagination": {
            "page": query.page,
            "page_size": query.page_size,
            "total": total,
            "total_pages": (total + query.page_size - 1) // query.page_size if query.page_size else 0,
        },
    }


def get_school_map_payload(query: SchoolListQuery) -> dict[str, Any]:
    return list_school_map(query)


def get_school_explorer_dataset_payload() -> dict[str, Any]:
    return list_school_explorer_dataset()


def get_school_detail_payload(id: str) -> dict[str, Any] | None:
    return get_school_detail(id)


def compare_school_rows(*, ids: list[str], fields: list[str] | None = None) -> dict[str, Any]:
    selected_fields = fields or DEFAULT_COMPARE_FIELDS
    if any(field not in ALLOWED_COMPARE_FIELDS for field in selected_fields):
        raise ValueError("Invalid compare field")

    rows = compare_schools(SchoolCompareQuery(ids=ids))
    if len(rows) != len(ids):
        found = {str(row["id"]) for row in rows}
        missing = [id for id in ids if id not in found]
        raise LookupError(f"Schools not found: {missing}")

    by_id = {str(row["id"]): row for row in rows}
    output_rows: list[dict[str, Any]] = []
    for id in ids:
        row = by_id[id]
        item = {"id": id, "school_name": row["school_name"]}
        for field in selected_fields:
            item[field] = row.get(field)
        output_rows.append(item)

    return {"columns": ["id", "school_name", *selected_fields], "rows": output_rows}
