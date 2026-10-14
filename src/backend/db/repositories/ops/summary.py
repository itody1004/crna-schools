from __future__ import annotations

from typing import Any

from sqlalchemy import text
from sqlalchemy.engine import Connection

from ...sqlalchemy.connection import connect


def fetch_bootstrap_counts(conn: Connection) -> dict[str, int]:
    row = conn.execute(
        text(
            """
            SELECT
              (SELECT COUNT(*) FROM public.school_programs) AS school_programs,
              (SELECT COUNT(*) FROM public.school_search_current) AS school_search_current,
              (SELECT COUNT(*) FROM public.school_search_snapshots) AS school_search_snapshots,
              (SELECT COUNT(*) FROM public.coa_current) AS coa_current,
              (SELECT COUNT(*) FROM public.coa_snapshots) AS coa_snapshots,
              (SELECT COUNT(*) FROM public.program_aliases) AS program_aliases,
              (SELECT COUNT(*) FROM public.site_data_programs) AS site_data_programs,
              (SELECT COUNT(*) FROM public.site_data_pages_current) AS site_data_pages_current,
              (SELECT COUNT(*) FROM public.site_data_page_snapshots) AS site_data_page_snapshots,
              (SELECT COUNT(*) FROM public.site_detail_certifications) AS site_detail_certifications,
              (SELECT COUNT(*) FROM public.site_detail_english_scores) AS site_detail_english_scores,
              (SELECT COUNT(*) FROM public.site_detail_prerequisites) AS site_detail_prerequisites,
              (SELECT COUNT(*) FROM public.site_detail_prerequisites_v2) AS site_detail_prerequisites_v2,
              (SELECT COUNT(*) FROM public.site_detail_cost_items) AS site_detail_cost_items,
              (SELECT COUNT(*) FROM public.match_review_queue) AS match_review_queue
            """
        )
    ).mappings().one()
    return {str(key): int(value) for key, value in dict(row).items()}


def fetch_migration_table_counts(conn: Connection) -> dict[str, int]:
    row = conn.execute(
        text(
            """
            SELECT
              (SELECT COUNT(*) FROM public.school_programs) AS public_school_programs,
              (SELECT COUNT(*) FROM public.school_search_current) AS public_school_search_current,
              (SELECT COUNT(*) FROM public.school_search_snapshots) AS public_school_search_snapshots,
              (SELECT COUNT(*) FROM public.coa_current) AS public_coa_current,
              (SELECT COUNT(*) FROM public.coa_snapshots) AS public_coa_snapshots,
              (SELECT COUNT(*) FROM public.program_aliases) AS public_program_aliases,
              (SELECT COUNT(*) FROM public.site_data_programs) AS public_site_data_programs,
              (SELECT COUNT(*) FROM public.site_data_pages_current) AS public_site_data_pages_current,
              (SELECT COUNT(*) FROM public.site_data_page_snapshots) AS public_site_data_page_snapshots,
              (SELECT COUNT(*) FROM public.site_detail_certifications) AS public_site_detail_certifications,
              (SELECT COUNT(*) FROM public.site_detail_english_scores) AS public_site_detail_english_scores,
              (SELECT COUNT(*) FROM public.site_detail_prerequisites) AS public_site_detail_prerequisites,
              (SELECT COUNT(*) FROM public.site_detail_prerequisites_v2) AS public_site_detail_prerequisites_v2,
              (SELECT COUNT(*) FROM public.site_detail_cost_items) AS public_site_detail_cost_items,
              (SELECT COUNT(*) FROM public.match_review_queue) AS public_match_review_queue
            """
        )
    ).mappings().one()
    return {str(key): int(value) for key, value in dict(row).items()}


def fetch_ops_summary(*, database_url: str | None = None) -> dict[str, Any]:
    with connect(database_url=database_url) as conn:
        lifecycle_rows = conn.execute(
            text(
                """
                SELECT crna_lifecycle_status, COUNT(*) AS count
                FROM public.school_programs
                GROUP BY crna_lifecycle_status
                ORDER BY crna_lifecycle_status
                """
            )
        ).mappings().all()

        geo_row = conn.execute(
            text(
                """
                SELECT
                  COUNT(*) AS total_schools,
                  COUNT(*) FILTER (WHERE latitude IS NOT NULL AND longitude IS NOT NULL) AS geocoded_schools,
                  COUNT(*) FILTER (WHERE latitude IS NULL OR longitude IS NULL) AS missing_geocode_schools
                FROM public.school_programs
                """
            )
        ).mappings().one()

        profile_row = conn.execute(
            text(
                """
                SELECT
                  COUNT(*) FILTER (WHERE ss.id IS NOT NULL) AS profiled_programs,
                  COUNT(*) FILTER (
                    WHERE ss.id IS NULL
                       OR COALESCE(ss.payload_json #>> '{detail,details,0,value}', '') = ''
                  ) AS programs_missing_detail_address
                FROM public.school_programs sp
                LEFT JOIN public.school_search_current ss
                  ON ss.program_id = sp.id
                """
            )
        ).mappings().one()

        storage_row = conn.execute(
            text(
                """
                SELECT
                  (SELECT COUNT(*) FROM public.school_programs) AS school_programs,
                  (SELECT COUNT(*) FROM public.school_search_current) AS school_search_current,
                  (SELECT COUNT(*) FROM public.school_search_snapshots) AS school_search_snapshots,
                  (SELECT COUNT(*) FROM public.coa_current) AS coa_current,
                  (SELECT COUNT(*) FROM public.coa_snapshots) AS coa_snapshots,
                  (SELECT COUNT(*) FROM public.program_aliases) AS program_aliases,
                  (SELECT COUNT(*) FROM public.site_data_programs) AS site_data_programs,
                  (SELECT COUNT(*) FROM public.site_data_pages_current) AS site_data_pages_current,
                  (SELECT COUNT(*) FROM public.site_data_page_snapshots) AS site_data_page_snapshots,
                  (SELECT COUNT(*) FROM public.site_detail_certifications) AS site_detail_certifications,
                  (SELECT COUNT(*) FROM public.site_detail_english_scores) AS site_detail_english_scores,
                  (SELECT COUNT(*) FROM public.site_detail_prerequisites) AS site_detail_prerequisites,
                  (SELECT COUNT(*) FROM public.site_detail_prerequisites_v2) AS site_detail_prerequisites_v2,
                  (SELECT COUNT(*) FROM public.site_detail_cost_items) AS site_detail_cost_items,
                  (SELECT COUNT(*) FROM public.match_review_queue) AS match_review_queue
                """
            )
        ).mappings().one()

        prerequisite_v2_row = conn.execute(
            text(
                """
                WITH v2 AS (
                  SELECT program_id
                  FROM public.site_detail_prerequisites_v2
                  GROUP BY program_id
                )
                SELECT
                  (SELECT COUNT(DISTINCT program_id) FROM public.site_detail_prerequisites_v2) AS programs,
                  (SELECT COUNT(*) FROM public.site_data_programs WHERE has_prerequisite_coursework = FALSE) AS policy_false_programs,
                  (
                    SELECT COUNT(*)
                    FROM public.school_programs sp
                    JOIN public.site_data_programs sdp
                      ON sdp.program_id = sp.id
                    LEFT JOIN v2
                      ON v2.program_id = sp.id
                    WHERE v2.program_id IS NULL
                      AND sdp.has_prerequisite_coursework IS DISTINCT FROM FALSE
                  ) AS legacy_only_programs,
                  (
                    SELECT COUNT(*)
                    FROM public.site_detail_prerequisites_v2 pr
                    WHERE pr.page_current_id IS NULL
                       OR NOT EXISTS (
                         SELECT 1
                         FROM public.site_data_pages_current pc
                         WHERE pc.id = pr.page_current_id
                       )
                  ) AS dangling_ref_rows,
                  (
                    SELECT COUNT(*)
                    FROM public.site_detail_prerequisites_v2 pr
                    WHERE pr.subject_form IN ('combined_course', 'combined_sequence', 'broad_requirement')
                      AND pr.subject_key IS NOT NULL
                  ) AS invalid_combined_subject_rows
                """
            )
        ).mappings().one()

        source_row = conn.execute(
            text(
                """
                SELECT
                  (SELECT MAX(fetched_at) FROM public.school_search_current) AS school_search_latest_fetched_at,
                  (SELECT MAX(fetched_at) FROM public.coa_current) AS coa_latest_fetched_at,
                  (SELECT MAX(fetched_at) FROM public.site_data_pages_current WHERE fetch_status = 'fetched') AS site_data_latest_fetched_at,
                  (SELECT COUNT(*) FROM public.school_search_current) AS school_search_rows,
                  (SELECT COUNT(*) FROM public.coa_current) AS coa_rows,
                  (SELECT COUNT(*) FROM public.site_data_pages_current) AS site_data_page_rows,
                  (SELECT COUNT(*) FROM public.site_data_programs) AS site_data_verified_rows,
                  (
                    SELECT COUNT(DISTINCT program_id)
                    FROM public.site_data_pages_current
                    WHERE http_status = 403
                  ) AS site_data_needs_browser_profiles
                """
            )
        ).mappings().one()

        open_reviews = conn.execute(
            text(
                """
                SELECT COUNT(*)
                FROM public.match_review_queue
                WHERE status = 'open'
                """
            )
        ).scalar_one()

        resolved_reviews = conn.execute(
            text(
                """
                SELECT COUNT(*)
                FROM public.match_review_queue
                WHERE status = 'resolved'
                """
            )
        ).scalar_one()

        recent_reviews = conn.execute(
            text(
                """
                SELECT source_name_raw AS coa_program_name, state_code, note, updated_at
                FROM public.match_review_queue
                WHERE status = 'open'
                ORDER BY updated_at DESC
                LIMIT 8
                """
            )
        ).mappings().all()

    return {
        "lifecycle_counts": {str(row["crna_lifecycle_status"]): int(row["count"]) for row in lifecycle_rows},
        "geo": dict(geo_row),
        "profiles": dict(profile_row),
        "storage": dict(storage_row),
        "prerequisite_v2": {
            "programs": int(prerequisite_v2_row["programs"]),
            "policy_false_programs": int(prerequisite_v2_row["policy_false_programs"]),
            "legacy_only_programs": int(prerequisite_v2_row["legacy_only_programs"]),
            "dangling_ref_rows": int(prerequisite_v2_row["dangling_ref_rows"]),
            "invalid_combined_subject_rows": int(prerequisite_v2_row["invalid_combined_subject_rows"]),
        },
        "sources": {
            "school_search_latest_fetched_at": source_row["school_search_latest_fetched_at"],
            "coa_latest_fetched_at": source_row["coa_latest_fetched_at"],
            "site_data_latest_fetched_at": source_row["site_data_latest_fetched_at"],
            "school_search_rows": int(source_row["school_search_rows"]),
            "coa_rows": int(source_row["coa_rows"]),
            "site_data_page_rows": int(source_row["site_data_page_rows"]),
            "site_data_verified_rows": int(source_row["site_data_verified_rows"]),
            "site_data_needs_browser_profiles": int(source_row["site_data_needs_browser_profiles"]),
        },
        "reviews": {
            "open_total": int(open_reviews),
            "resolved_total": int(resolved_reviews),
            "recent": [dict(row) for row in recent_reviews],
        },
    }
