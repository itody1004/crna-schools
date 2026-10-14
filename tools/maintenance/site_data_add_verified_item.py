from __future__ import annotations

import argparse
from datetime import date
import json
from typing import Any

from backend.db.repositories.sources.site_data import (
    insert_site_detail_prerequisite,
    upsert_site_detail_certification,
    upsert_site_detail_cost_item,
    upsert_site_detail_english_score,
    upsert_site_data_program_application_item,
    upsert_site_data_program_outcome_item,
    upsert_site_data_program_requirement_item,
)
from backend.db.sqlalchemy.connection import connect


def _parse_optional_bool(value: str | None) -> bool | None:
    if value is None:
        return None
    lowered = value.strip().lower()
    if lowered in {"true", "t", "1", "yes", "y"}:
        return True
    if lowered in {"false", "f", "0", "no", "n"}:
        return False
    raise argparse.ArgumentTypeError(f"Invalid boolean value: {value}")


def _parse_optional_date(value: str | None) -> date | None:
    if value is None or value == "":
        return None
    return date.fromisoformat(value)


def _parse_optional_json(value: str | None) -> dict[str, Any] | None:
    if value is None or value == "":
        return None
    parsed = json.loads(value)
    if not isinstance(parsed, dict):
        raise argparse.ArgumentTypeError("JSON value must decode to an object.")
    return parsed


def _add_common_manual_fields(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--program-id", required=True)
    parser.add_argument("--page-current-id", default=None)
    parser.add_argument("--source-url", required=True)
    parser.add_argument("--evidence-snippet", default=None)
    parser.add_argument("--note", default=None)


def main() -> None:
    parser = argparse.ArgumentParser(description="Insert verified site-data rows.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    application_parser = subparsers.add_parser("application", help="Insert a verified application item.")
    _add_common_manual_fields(application_parser)
    application_parser.add_argument("--item-key", required=True)
    application_parser.add_argument("--value-text", default=None)
    application_parser.add_argument("--value-number", type=float, default=None)
    application_parser.add_argument("--value-date", default=None)
    application_parser.add_argument("--value-json", default=None)

    requirement_parser = subparsers.add_parser("requirement", help="Insert a verified requirement item.")
    _add_common_manual_fields(requirement_parser)
    requirement_parser.add_argument("--item-key", required=True)
    requirement_parser.add_argument("--requirement-level", required=True)
    requirement_parser.add_argument("--stage", required=True)
    requirement_parser.add_argument("--value-text", default=None)
    requirement_parser.add_argument("--value-number", type=float, default=None)
    requirement_parser.add_argument("--value-bool", default=None)
    requirement_parser.add_argument("--value-json", default=None)
    requirement_parser.add_argument("--unit", default=None)
    requirement_parser.add_argument("--applies-to", default=None)

    certification_parser = subparsers.add_parser("certification", help="Insert a verified certification row.")
    _add_common_manual_fields(certification_parser)
    certification_parser.add_argument("--cert-key", required=True)
    certification_parser.add_argument("--requirement-level", required=True)
    certification_parser.add_argument("--stage", default=None)

    english_parser = subparsers.add_parser("english", help="Insert a verified English requirement row.")
    _add_common_manual_fields(english_parser)
    english_parser.add_argument("--exam-key", required=True)
    english_parser.add_argument("--stage", default="application")
    english_parser.add_argument("--applies-to", default=None)
    english_parser.add_argument("--overall-min-score", type=float, default=None)
    english_parser.add_argument("--speaking-min-score", type=float, default=None)
    english_parser.add_argument("--writing-min-score", type=float, default=None)
    english_parser.add_argument("--reading-min-score", type=float, default=None)
    english_parser.add_argument("--listening-min-score", type=float, default=None)
    english_parser.add_argument("--waiver-note", default=None)

    prerequisite_parser = subparsers.add_parser("prerequisite", help="Insert a verified prerequisite row.")
    _add_common_manual_fields(prerequisite_parser)
    prerequisite_parser.add_argument("--subject-key", required=True)
    prerequisite_parser.add_argument("--requirement-level", required=True)
    prerequisite_parser.add_argument("--min-credits", type=float, default=None)
    prerequisite_parser.add_argument("--min-grade", default=None)
    prerequisite_parser.add_argument("--lab-required", default=None)
    prerequisite_parser.add_argument("--recency-note", default=None)
    prerequisite_parser.add_argument("--equivalency-note", default=None)

    cost_parser = subparsers.add_parser("cost", help="Insert a verified cost row.")
    _add_common_manual_fields(cost_parser)
    cost_parser.add_argument("--item-key", required=True)
    cost_parser.add_argument("--amount-text", default=None)
    cost_parser.add_argument("--amount-number", type=float, default=None)
    cost_parser.add_argument("--currency", default="USD")
    cost_parser.add_argument("--cadence", default=None)
    cost_parser.add_argument("--residency-scope", default=None)
    cost_parser.add_argument("--delivery-scope", default=None)
    cost_parser.add_argument("--location-scope", default=None)
    cost_parser.add_argument("--track-scope", default=None)
    cost_parser.add_argument("--applies-to", default=None)
    cost_parser.add_argument("--effective-period-text", default=None)

    outcome_parser = subparsers.add_parser("outcome", help="Insert a verified outcome row.")
    _add_common_manual_fields(outcome_parser)
    outcome_parser.add_argument("--item-key", required=True)
    outcome_parser.add_argument("--value-number", type=float, default=None)
    outcome_parser.add_argument("--value-bool", default=None)
    outcome_parser.add_argument("--value-text", default=None)
    outcome_parser.add_argument("--unit", default=None)

    args = parser.parse_args()

    with connect() as conn:
        if args.command == "application":
            upsert_site_data_program_application_item(
                conn,
                program_id=args.program_id,
                item_key=args.item_key,
                value_text=args.value_text,
                value_number=args.value_number,
                value_date=_parse_optional_date(args.value_date),
                value_json=_parse_optional_json(args.value_json),
                note=args.note,
                evidence_snippet=args.evidence_snippet,
                source_url=args.source_url,
            )
            payload = {"command": args.command, "program_id": args.program_id, "item_key": args.item_key}
        elif args.command == "requirement":
            upsert_site_data_program_requirement_item(
                conn,
                program_id=args.program_id,
                item_key=args.item_key,
                requirement_level=args.requirement_level,
                stage=args.stage,
                value_text=args.value_text,
                value_number=args.value_number,
                value_bool=_parse_optional_bool(args.value_bool),
                value_json=_parse_optional_json(args.value_json),
                unit=args.unit,
                applies_to=args.applies_to,
                note=args.note,
                evidence_snippet=args.evidence_snippet,
                source_url=args.source_url,
            )
            payload = {"command": args.command, "program_id": args.program_id, "item_key": args.item_key}
        elif args.command == "certification":
            upsert_site_detail_certification(
                conn,
                program_id=args.program_id,
                page_current_id=args.page_current_id,
                cert_key=args.cert_key,
                requirement_level=args.requirement_level,
                stage_raw=args.stage,
                note=args.note,
                evidence_snippet=args.evidence_snippet,
                source_url=args.source_url,
            )
            payload = {"command": args.command, "program_id": args.program_id, "cert_key": args.cert_key}
        elif args.command == "english":
            upsert_site_detail_english_score(
                conn,
                program_id=args.program_id,
                page_current_id=args.page_current_id,
                exam_key=args.exam_key,
                stage=args.stage,
                applies_to=args.applies_to,
                overall_score_text=str(args.overall_min_score) if args.overall_min_score is not None else None,
                overall_score_numeric=args.overall_min_score,
                speaking_score_text=str(args.speaking_min_score) if args.speaking_min_score is not None else None,
                speaking_score_numeric=args.speaking_min_score,
                writing_score_text=str(args.writing_min_score) if args.writing_min_score is not None else None,
                writing_score_numeric=args.writing_min_score,
                reading_score_text=str(args.reading_min_score) if args.reading_min_score is not None else None,
                reading_score_numeric=args.reading_min_score,
                listening_score_text=str(args.listening_min_score) if args.listening_min_score is not None else None,
                listening_score_numeric=args.listening_min_score,
                note=args.note,
                waiver_note=args.waiver_note,
                evidence_snippet=args.evidence_snippet,
                source_url=args.source_url,
            )
            payload = {"command": args.command, "program_id": args.program_id, "exam_key": args.exam_key}
        elif args.command == "prerequisite":
            insert_site_detail_prerequisite(
                conn,
                program_id=args.program_id,
                page_current_id=args.page_current_id,
                subject_key=args.subject_key,
                requirement_level=args.requirement_level,
                min_credits=args.min_credits,
                min_grade=args.min_grade,
                lab_required=_parse_optional_bool(args.lab_required),
                recency_note=args.recency_note,
                equivalency_note=args.equivalency_note,
                note=args.note,
                evidence_snippet=args.evidence_snippet,
                source_url=args.source_url,
            )
            payload = {"command": args.command, "program_id": args.program_id, "subject_key": args.subject_key}
        elif args.command == "cost":
            upsert_site_detail_cost_item(
                conn,
                program_id=args.program_id,
                page_current_id=args.page_current_id,
                item_key=args.item_key,
                amount_text=args.amount_text,
                amount_number=args.amount_number,
                currency=args.currency,
                cadence=args.cadence,
                residency_scope=args.residency_scope,
                delivery_scope=args.delivery_scope,
                location_scope=args.location_scope,
                track_scope=args.track_scope,
                applies_to=args.applies_to,
                effective_period_text=args.effective_period_text,
                note=args.note,
                evidence_snippet=args.evidence_snippet,
                source_url=args.source_url,
            )
            payload = {"command": args.command, "program_id": args.program_id, "item_key": args.item_key}
        else:
            upsert_site_data_program_outcome_item(
                conn,
                program_id=args.program_id,
                item_key=args.item_key,
                value_number=args.value_number,
                value_bool=_parse_optional_bool(args.value_bool),
                value_text=args.value_text,
                unit=args.unit,
                note=args.note,
                evidence_snippet=args.evidence_snippet,
                source_url=args.source_url,
            )
            payload = {"command": args.command, "program_id": args.program_id, "item_key": args.item_key}

    print(json.dumps(payload, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
