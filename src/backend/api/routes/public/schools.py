from __future__ import annotations

from typing import Any, Literal

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field, field_validator

from ....application.queries import (
    build_school_list_query,
    compare_school_rows,
    get_school_detail_payload,
    get_school_explorer_dataset_payload,
    get_school_list_payload,
    get_school_map_payload,
)

router = APIRouter()


def _query_payload(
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
) -> dict[str, Any]:
    return get_school_list_payload(
        build_school_list_query(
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
    )


@router.get("/schools")
def get_schools(
    q: str | None = Query(default=None),
    state: str | None = Query(default=None),
    degree: str | None = Query(default=None),
    gre: str | None = Query(default=None),
    english: str | None = Query(default=None),
    english_exam: str | None = Query(default=None),
    prerequisite: str | None = Query(default=None),
    rolling: str | None = Query(default=None),
    english_max_overall: float | None = Query(default=None, ge=0),
    lifecycle: Literal["active", "closing_announced", "inactive", "all"] = Query(default="active"),
    cost_min: int | None = Query(default=None, ge=0),
    cost_max: int | None = Query(default=None, ge=0),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=250),
    sort: str = Query(default="name"),
) -> dict[str, Any]:
    return _query_payload(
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


@router.get("/schools/map")
def get_school_map(
    q: str | None = Query(default=None),
    state: str | None = Query(default=None),
    degree: str | None = Query(default=None),
    gre: str | None = Query(default=None),
    english: str | None = Query(default=None),
    english_exam: str | None = Query(default=None),
    prerequisite: str | None = Query(default=None),
    rolling: str | None = Query(default=None),
    english_max_overall: float | None = Query(default=None, ge=0),
    lifecycle: Literal["active", "closing_announced", "inactive", "all"] = Query(default="active"),
    cost_min: int | None = Query(default=None, ge=0),
    cost_max: int | None = Query(default=None, ge=0),
    sort: str = Query(default="name"),
) -> dict[str, Any]:
    return get_school_map_payload(
        build_school_list_query(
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
            page=1,
            page_size=500,
            sort=sort,
        )
    )

@router.get("/schools/explorer/dataset")
def get_school_explorer_dataset() -> dict[str, Any]:
    return get_school_explorer_dataset_payload()


@router.get("/schools/{id}")
def get_school_detail(id: str) -> dict[str, Any]:
    payload = get_school_detail_payload(id)
    if payload is None:
        raise HTTPException(status_code=404, detail="School not found")
    return payload


class CompareRequest(BaseModel):
    ids: list[str] = Field(min_length=2, max_length=8)
    fields: list[str] | None = None

    @field_validator("ids")
    @classmethod
    def _validate_ids(cls, value: list[str]) -> list[str]:
        unique = list(dict.fromkeys(value))
        if len(unique) != len(value):
            raise ValueError("ids must be unique")
        return value


@router.post("/schools/compare")
def compare_school_rows_route(req: CompareRequest) -> dict[str, Any]:
    try:
        return compare_school_rows(ids=req.ids, fields=req.fields)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
