from __future__ import annotations

from typing import Any

from .client import DetailRecord, ResultCard


def build_school_search_payload(card: ResultCard, detail: DetailRecord) -> dict[str, Any]:
    degree_options: list[dict[str, Any]] = []
    for option in detail.degree_options:
        sections: list[dict[str, Any]] = []
        for section_title, section_items in option.sections.items():
            sections.append(
                {
                    "title": section_title,
                    "items": [{"label": label, "value": value} for label, value in section_items.items()],
                }
            )
        degree_options.append({"title": option.title, "sections": sections})

    return {
        "result_card": {
            "school_search_id": card.school_search_id,
            "program_name": card.program_name,
            "detail_action_rel": card.detail_action_rel,
            "address_raw": card.address_raw,
            "city": card.city,
            "state": card.state,
            "postal_code": card.postal_code,
            "accreditation_status": card.accreditation_status,
            "dlr_raw": card.dlr_raw,
            "nrd_raw": card.nrd_raw,
        },
        "detail": {
            "program_name": detail.program_name,
            "details": [{"label": "Address", "value": detail.address_raw}]
            + [{"label": item.label, "value": item.value} for item in detail.detail_items],
            "contacts": [{"label": item.label, "value": item.value} for item in detail.contact_items],
            "program_highlights": detail.program_highlights_raw,
            "degree_options": degree_options,
        },
    }
