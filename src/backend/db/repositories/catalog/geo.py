from __future__ import annotations

from typing import Any
from typing import Sequence

from sqlalchemy import text
from sqlalchemy.engine import Connection


def list_school_geocode_inputs(
    conn: Connection,
    *,
    limit: int = 250,
    ids: Sequence[str] | None = None,
    geo_confidence: str | None = None,
) -> list[dict[str, Any]]:
    params: dict[str, Any] = {"limit": limit}
    filters: list[str] = []
    if ids:
        filters.append("sp.id = ANY(CAST(:ids AS uuid[]))")
        params["ids"] = list(ids)
    if geo_confidence:
        filters.append("sp.geo_confidence = :geo_confidence")
        params["geo_confidence"] = geo_confidence

    where_clause = f"WHERE {' AND '.join(filters)}" if filters else ""
    rows = conn.execute(
        text(
            f"""
            SELECT
              sp.id,
              sp.school_name,
              sp.location,
              sp.state,
              sp.latitude,
              sp.longitude,
              sp.geo_query,
              sp.geo_updated_at,
              ss.payload_json #>> '{detail,details,0,value}' AS detail_address_raw
            FROM public.school_programs sp
            LEFT JOIN public.school_search_current ss
              ON ss.program_id = sp.id
            {where_clause}
            ORDER BY
              CASE WHEN sp.latitude IS NULL OR sp.longitude IS NULL THEN 0 ELSE 1 END,
              sp.geo_updated_at NULLS FIRST,
              sp.updated_at DESC
            LIMIT :limit
            """
        ),
        params,
    ).mappings().all()
    return [dict(row) for row in rows]


def update_school_geocode(
    conn: Connection,
    *,
    id: str,
    latitude: float,
    longitude: float,
    geo_source: str,
    geo_confidence: str,
    geo_query: str,
) -> None:
    conn.execute(
        text(
            """
            UPDATE public.school_programs
            SET
              latitude = :latitude,
              longitude = :longitude,
              geo_source = :geo_source,
              geo_confidence = :geo_confidence,
              geo_query = :geo_query,
              geo_last_error = NULL,
              geo_updated_at = NOW()
            WHERE id = :id
            """
        ),
        {
            "id": id,
            "latitude": latitude,
            "longitude": longitude,
            "geo_source": geo_source,
            "geo_confidence": geo_confidence,
            "geo_query": geo_query,
        },
    )


def mark_school_geocode_failed(
    conn: Connection,
    *,
    id: str,
    geo_source: str,
    geo_query: str,
    geo_last_error: str,
) -> None:
    conn.execute(
        text(
            """
            UPDATE public.school_programs
            SET
              geo_source = :geo_source,
              geo_confidence = 'unknown',
              geo_query = :geo_query,
              geo_last_error = :geo_last_error,
              geo_updated_at = NOW()
            WHERE id = :id
            """
        ),
        {
            "id": id,
            "geo_source": geo_source,
            "geo_query": geo_query,
            "geo_last_error": geo_last_error[:1000],
        },
    )
