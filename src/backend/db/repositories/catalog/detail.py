from __future__ import annotations

from typing import Any

from sqlalchemy import text
from sqlalchemy.engine import Connection

from ...sqlalchemy.connection import connect
from .projections import build_program_api_record
from .prerequisite_v2 import apply_prerequisite_policy, load_prerequisites_v2_by_program
from .source_rows import (
    build_program_api_inputs_from_source_row,
    build_school_row_from_source_row,
    load_catalog_program_rows,
    load_certifications_by_program,
)


def get_program_id_by_name(conn: Connection, *, school_name: str) -> str | None:
    row = conn.execute(
        text(
            """
            SELECT id
            FROM public.school_programs
            WHERE school_name = :school_name
            ORDER BY created_at DESC
            LIMIT 1
            """
        ),
        {"school_name": school_name},
    ).scalar_one_or_none()
    return None if row is None else str(row)


def get_school_detail(program_id: str, *, database_url: str | None = None) -> dict[str, Any] | None:
    with connect(database_url=database_url) as conn:
        programs = load_catalog_program_rows(conn, program_ids=[program_id])
        if not programs:
            return None
        certifications_by_program = load_certifications_by_program(conn, program_ids=[program_id])
        prerequisites_by_program = load_prerequisites_v2_by_program(conn, program_ids=[program_id])

    program_items: list[dict[str, Any]] = []
    for program in programs:
        program_id_value = str(program["id"])
        prerequisite_details = apply_prerequisite_policy(
            prerequisites_by_program.get(program_id_value),
            has_prerequisite_coursework=program.get("site_data_has_prerequisite_coursework"),
            prerequisite_policy_note=program.get("site_data_prerequisite_policy_note"),
        )
        program_items.append(
            build_program_api_record(
                **build_program_api_inputs_from_source_row(program),
                certification_details=certifications_by_program.get(program_id_value),
                prerequisite_details=prerequisite_details,
            )
        )

    return {"school": build_school_row_from_source_row(programs[0]), "programs": program_items}
