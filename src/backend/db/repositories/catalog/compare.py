from __future__ import annotations

from ...contracts.catalog import SchoolCompareQuery
from ...sqlalchemy.connection import connect
from .projections import build_list_item, build_program_api_record
from .prerequisite_v2 import apply_prerequisite_policy, load_prerequisites_v2_by_program
from .source_rows import (
    build_program_api_inputs_from_source_row,
    build_school_row_from_source_row,
    load_catalog_program_rows,
    load_certifications_by_program,
)


def compare_schools(query: SchoolCompareQuery) -> list[dict[str, object]]:
    with connect() as conn:
        rows = load_catalog_program_rows(conn, program_ids=query.ids)
        certifications_by_program = load_certifications_by_program(conn, program_ids=query.ids)
        prerequisites_by_program = load_prerequisites_v2_by_program(conn, program_ids=query.ids)

    results: list[dict[str, object]] = []
    for row in rows:
        program_id = str(row["id"])
        school_row = build_school_row_from_source_row(row)
        program_api = build_program_api_record(
            **build_program_api_inputs_from_source_row(row),
            certification_details=certifications_by_program.get(program_id),
            prerequisite_details=apply_prerequisite_policy(
                prerequisites_by_program.get(program_id),
                has_prerequisite_coursework=row.get("site_data_has_prerequisite_coursework"),
                prerequisite_policy_note=row.get("site_data_prerequisite_policy_note"),
            ),
        )
        item = build_list_item(school_row=school_row, program_api=program_api)
        item["id"] = program_id
        item["school_name"] = row["school_name"]
        results.append(item)
    return results
