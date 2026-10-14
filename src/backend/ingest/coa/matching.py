from __future__ import annotations

from dataclasses import dataclass
from difflib import SequenceMatcher

from .table import name_norm_variants
from .table import program_name_norm


@dataclass(frozen=True)
class ProgramMatchIndex:
    norm_to_program_ids: dict[str, set[str]]
    program_state_by_id: dict[str, str]
    program_name_by_id: dict[str, str]


def build_program_match_index(existing_rows: list[dict[str, str]]) -> ProgramMatchIndex:
    norm_to_program_ids: dict[str, set[str]] = {}
    program_state_by_id: dict[str, str] = {}
    program_name_by_id: dict[str, str] = {}

    for existing in existing_rows:
        pid = str(existing["id"])
        state = str(existing["state"] or "NA")
        school_name = str(existing["school_name"] or "")
        alias_norm = str(existing["alias_norm"] or "")
        program_state_by_id[pid] = state
        if pid not in program_name_by_id:
            program_name_by_id[pid] = school_name
        for norm in name_norm_variants(school_name):
            norm_to_program_ids.setdefault(norm, set()).add(pid)
        if alias_norm:
            norm_to_program_ids.setdefault(alias_norm, set()).add(pid)

    return ProgramMatchIndex(
        norm_to_program_ids=norm_to_program_ids,
        program_state_by_id=program_state_by_id,
        program_name_by_id=program_name_by_id,
    )


def find_direct_candidates(
    *,
    coa_program_name: str,
    state: str,
    index: ProgramMatchIndex,
) -> list[str]:
    return sorted(
        {
            pid
            for norm in name_norm_variants(coa_program_name)
            for pid in index.norm_to_program_ids.get(norm, set())
            if state == "NA" or index.program_state_by_id.get(pid) == state
        }
    )


def suggest_program_candidates(
    *,
    coa_program_name_norm: str,
    state_code: str,
    index: ProgramMatchIndex,
    min_score: float = 0.60,
    top_k: int = 3,
) -> list[tuple[str, float]]:
    ranked: list[tuple[str, float]] = []
    for program_id, candidate_name in index.program_name_by_id.items():
        if state_code and state_code != "NA" and index.program_state_by_id.get(program_id) != state_code:
            continue
        candidate_norm = program_name_norm(candidate_name)
        score = SequenceMatcher(None, coa_program_name_norm, candidate_norm).ratio()
        if score >= min_score:
            ranked.append((program_id, score))
    ranked.sort(key=lambda x: x[1], reverse=True)
    return ranked[:top_k]


def score_candidate_program_ids(
    *,
    coa_program_name_norm: str,
    candidate_program_ids: list[str],
    index: ProgramMatchIndex,
) -> dict[str, float]:
    return {
        pid: round(
            SequenceMatcher(
                None,
                coa_program_name_norm,
                program_name_norm(index.program_name_by_id.get(pid, "")),
            ).ratio(),
            4,
        )
        for pid in candidate_program_ids
    }
