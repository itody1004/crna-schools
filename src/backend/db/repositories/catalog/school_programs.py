from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.engine import Connection

from ....normalization import slugify


def get_program_id_by_school_name(conn: Connection, *, school_name: str) -> str | None:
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


def upsert_school_program(
    conn: Connection,
    *,
    state: str,
    location: str,
    school_name: str,
) -> str:
    return str(
        conn.execute(
            text(
                """
                INSERT INTO public.school_programs
                  (state, location, school_name, slug, crna_lifecycle_status)
                VALUES
                  (:state, :location, :school_name, :slug, 'active')
                ON CONFLICT (state, location, school_name)
                DO UPDATE SET
                  slug = EXCLUDED.slug
                RETURNING id
                """
            ),
            {
                "state": state,
                "location": location,
                "school_name": school_name,
                "slug": slugify(f"{state}-{location}-{school_name}"),
            },
        ).scalar_one()
    )


def update_program_lifecycle(
    conn: Connection,
    *,
    program_id: str,
    lifecycle_status: str,
    status_reason: str | None = None,
) -> None:
    conn.execute(
        text(
            """
            UPDATE public.school_programs
            SET
              crna_lifecycle_status = :lifecycle_status,
              status_reason = :status_reason
            WHERE id = :program_id
            """
        ),
        {
            "program_id": program_id,
            "lifecycle_status": lifecycle_status,
            "status_reason": status_reason,
        },
    )


def update_school_program_identity(
    conn: Connection,
    *,
    program_id: str,
    state: str,
    location: str,
    name: str,
) -> None:
    conn.execute(
        text(
            """
            UPDATE public.school_programs
            SET state = :state,
                location = :location,
                school_name = :school_name,
                slug = :slug
            WHERE id = :program_id
            """
        ),
        {
            "program_id": program_id,
            "state": state,
            "location": location,
            "school_name": name,
            "slug": slugify(f"{state}-{location}-{name}"),
        },
    )
