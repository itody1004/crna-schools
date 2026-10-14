from __future__ import annotations

from typing import Any

from .table import COARow


def build_coa_payload(row: COARow) -> dict[str, Any]:
    return {
        "program_name": row.coa_program_name,
        "dlr_raw": row.dlr_raw,
        "nrd_raw": row.nrd_raw,
        "decision": row.decision,
        "decision_pdf_url": row.decision_pdf_url,
        "closure_effective_raw": row.closure_effective_raw,
    }
