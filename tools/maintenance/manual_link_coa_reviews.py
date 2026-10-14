from __future__ import annotations

from dataclasses import asdict, dataclass
import json

from backend.db.repositories.catalog.program_aliases import upsert_program_alias
from backend.db.repositories.catalog.school_programs import get_program_id_by_school_name, update_program_lifecycle
from backend.db.repositories.ops.match_review_queue import (
    get_open_review_source_record_id_by_name,
    resolve_review_match,
)
from backend.db.repositories.sources.coa import assign_coa_program_match
from backend.db.repositories.sources.coa import get_coa_current_row_by_name
from backend.db.sqlalchemy.connection import connect
from backend.ingest.coa.table import program_name_norm


MANUAL_COA_LINKS: dict[str, str] = {
    "Augusta University Nurse Anesthesia Program": "Augusta University Nursing Anesthesia Program",
    "Baylor College of Medicine Doctor of Nursing PracticeProgram-Nurse Anesthesia": "Baylor College of Medicine Doctor of Nursing Practice Program-Nurse Anesthesia",
    "Charleston Area Medical CenterSchool of Nurse Anesthesia": "Charleston Area Medical Center/University of Charleston Doctorate of Nurse Anesthesia Practice Program",
    "Edgewood College Nurse Anesthesia Program": "Edgewood University Nurse Anesthesia Program",
    "Endeavor Health School of Nurse Anesthesia, DePaul University (formerly Northshore University HealthSystem School of Nurse Anesthesia DePaul University)": "Endeavor Health School of Nurse Anesthesia, DePaul University",
    "Excela Health School of Anesthesia": "Independence Health System School of Anesthesia at St Vincent College",
    "Hunter- Bellevue School of Nursing Anesthesia Program": "Hunter-Bellevue School of Nursing Nurse Anesthesia Program",
    "Marian University Nurse Anesthesia Program Leighton School of Nursing Anesthesia Program": "Marian University Nurse Anesthesia Program Leighton School of Nursing Nurse Anesthesia Program",
    "Mayo Clinic College of Medicine, Mayo School of Health Sciences, Nurse Anesthesia Graduate Programs": "Mayo Clinic School of Health Sciences Doctor of Nurse Anesthesia Practice Program",
    "Old Dominion University School of Nursing Nurse Anesthesia Program": "Old Dominion University Ellmer School of Nursing Nurse Anesthesia Program",
    "Roseman University of Health Sciences Nurse Anesthesia Program": "Roseman University of Health Sciences Nurse Anesthesiology Program",
    "Samuel Merritt University Program of Nurse Anesthesia": "Samuel Merritt University Doctor of Nurse Anesthesia Practice Program",
    "The University of Arizona College of Nursing Nurse Anesthesia Program": "The University of Arizona College of Nursing Nurse Anesthesiology Program",
    "The University of California Davis Nurse Anesthesia Program, Sacramento, CA": "University of California Davis Nurse Anesthesia Program",
    "The University of Texas Health Science Center at San Antonio Nurse Anesthesia Program": "The University of Texas at San Antonio Nurse Anesthesia Program",
    "University of Miami School of Nursing & Health Studies Nurse Anesthesia Program": "University of Miami School of Nursing and Health Studies Nurse Anesthesia Program",
    "University of South Carolina Prisma Helth Graduate Program in Nurse Anesthesia": "University of South Carolina Graduate Program in Nurse Anesthesia",
    "University of Wisconsin-Oshkosh College of Nursing Certified Nurse Anesthetist Emphasis": "University of Wisconsin-Oshkosh College of Nursing Nurse Anesthesia Emphasis",
    "Westminster University School of Nursing and Health Sciences Doctor of Nursing- Nurse Anesthesia": "Westminster University School of Nursing and Health Sciences Doctor of Nursing- Nurse Anesthesia",
}


@dataclass
class ManualCOALinkStats:
    target_rows: int = 0
    linked_rows: int = 0
    resolved_reviews: int = 0
    warning_count: int = 0


def run_manual_coa_review_links() -> ManualCOALinkStats:
    stats = ManualCOALinkStats(target_rows=len(MANUAL_COA_LINKS))
    with connect() as conn:
        for coa_name, school_name in MANUAL_COA_LINKS.items():
            review_source_record_id = get_open_review_source_record_id_by_name(
                conn,
                source_system="coa",
                source_name_raw=coa_name,
            )
            coa_row = get_coa_current_row_by_name(conn, coa_program_name_raw=coa_name)
            program_id = get_program_id_by_school_name(conn, school_name=school_name)

            if review_source_record_id is None or coa_row is None or program_id is None:
                stats.warning_count += 1
                continue

            coa_payload = dict(coa_row["payload_json"] or {})
            closure_effective_raw = str(coa_payload.get("closure_effective_raw") or "").strip()
            lifecycle_status = "closing_announced" if closure_effective_raw else "active"
            status_reason = closure_effective_raw or None

            matched = assign_coa_program_match(
                conn,
                program_id=program_id,
                coa_current_id=str(coa_row["id"]),
                match_method="manual",
                confidence=1.0,
                manual_locked=True,
                note=f"Manual COA review resolution for '{coa_name}'",
            )
            if not matched:
                stats.warning_count += 1
                continue
            update_program_lifecycle(
                conn,
                program_id=program_id,
                lifecycle_status=lifecycle_status,
                status_reason=status_reason,
            )
            upsert_program_alias(
                conn,
                program_id=program_id,
                source_system="manual",
                alias_raw=coa_name,
                alias_norm=program_name_norm(coa_name),
                alias_type="manual",
            )
            stats.linked_rows += 1
            stats.resolved_reviews += resolve_review_match(
                conn,
                source_system="coa",
                source_record_id=review_source_record_id,
                program_id=program_id,
            )
    return stats


if __name__ == "__main__":
    print(json.dumps(asdict(run_manual_coa_review_links()), ensure_ascii=True, indent=2))
