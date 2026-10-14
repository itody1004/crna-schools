from __future__ import annotations

from backend.db.repositories.catalog.list import (
    _matches_english_exam_filter,
    _matches_english_score_filter,
    _matches_gre_filter,
    _matches_prerequisite_filter,
    _matches_requirement_filter,
    _matches_rolling_filter,
    _matches_search_query,
    _suggestion_score,
)


def test_matches_gre_filter_groups_required_and_conditional() -> None:
    assert _matches_gre_filter("required", "required_or_conditional") is True
    assert _matches_gre_filter("conditional", "required_or_conditional") is True
    assert _matches_gre_filter("preferred", "required_or_conditional") is False


def test_matches_rolling_filter_supports_legacy_values() -> None:
    assert _matches_rolling_filter("rolling", "true") is True
    assert _matches_rolling_filter("dated", "false") is True
    assert _matches_rolling_filter("unknown", "unknown") is True


def test_matches_requirement_filter_groups_required_and_conditional() -> None:
    assert _matches_requirement_filter("required", "required_or_conditional") is True
    assert _matches_requirement_filter("conditional", "required_or_conditional") is True
    assert _matches_requirement_filter("not_required", "required_or_conditional") is False


def test_matches_english_exam_filter_uses_exam_key_list() -> None:
    item = {"_english_exam_keys": ["toefl_ibt", "ielts"]}
    assert _matches_english_exam_filter(item, "ielts") is True
    assert _matches_english_exam_filter(item, "duolingo") is False


def test_matches_english_score_filter_uses_selected_exam_then_best_score() -> None:
    item = {
        "_english_overall_scores": {"toefl_ibt": 80, "ielts": 6.5},
        "_english_best_overall_score": 6.5,
    }
    assert _matches_english_score_filter(item, "toefl_ibt", 80) is True
    assert _matches_english_score_filter(item, "toefl_ibt", 79) is False
    assert _matches_english_score_filter(item, None, 7) is True


def test_matches_prerequisite_filter_uses_subject_keys() -> None:
    item = {"_prerequisite_subject_keys": ["statistics", "general_chemistry"]}
    assert _matches_prerequisite_filter(item, "statistics") is True
    assert _matches_prerequisite_filter(item, "physics") is False


def test_matches_search_query_uses_alias_tokens() -> None:
    item = {
        "_search_text": "wake forest university wake forest university school of medicine winston-salem nc wfu",
    }
    assert _matches_search_query(item, "wfu nc") is True
    assert _matches_search_query(item, "albany") is False


def test_suggestion_score_prefers_prefix_matches() -> None:
    item = {
        "school_name": "UPMC Hamot School of Anesthesia/Gannon University",
        "program_name": "UPMC Hamot School of Anesthesia/Gannon University",
        "location": "Erie",
        "state": "PA",
        "aliases": ["UPMC Hamot", "Hamot"],
    }

    score = _suggestion_score(item, "upmc")

    assert score is not None
    assert score[0] == 1
