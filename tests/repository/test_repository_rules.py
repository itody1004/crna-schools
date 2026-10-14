import json

from backend.db.repositories.catalog.school_programs import upsert_school_program
from backend.db.repositories.ops.advisory_lock import try_advisory_xact_lock
from backend.db.repositories.ops.match_review_queue import upsert_open_review
from backend.ingest.registry import SourceDefinition
from backend.ingest.registry import iter_bootstrap_sources, iter_daily_sources, list_sources
from tools.bootstrap.initial_load import run_bootstrap_initial_load


class _DummyResult:
    def __init__(self, *, rowcount: int = 0, scalar: object | None = None) -> None:
        self.rowcount = rowcount
        self._scalar = scalar

    def scalar_one(self) -> object:
        return self._scalar


class _DummyConn:
    def __init__(self, results: list[_DummyResult]) -> None:
        self._results = results
        self.calls: list[tuple[str, dict[str, object] | None]] = []

    def execute(self, statement, params=None):  # type: ignore[no-untyped-def]
        self.calls.append((str(statement), params))
        return self._results.pop(0)

def test_upsert_open_review_serializes_candidates() -> None:
    conn = _DummyConn([_DummyResult()])
    upsert_open_review(
        conn,
        source_system="coa",
        source_record_id="11111111-1111-1111-1111-111111111111",
        source_name_raw="Alpha Program",
        source_name_norm="alphaprogram",
        state_code="MI",
        candidate_program_ids=["p1", "p2"],
        candidate_scores={"p1": 0.91, "p2": 0.82},
        note="need review",
    )
    sql, params = conn.calls[0]
    assert "public.match_review_queue" in sql
    assert params is not None
    assert params["candidate_program_ids"] == json.dumps(["p1", "p2"], ensure_ascii=True)
    assert params["candidate_scores"] == json.dumps({"p1": 0.91, "p2": 0.82}, ensure_ascii=True)


def test_upsert_school_program_defaults_new_rows_to_active() -> None:
    conn = _DummyConn([_DummyResult(scalar="program-id")])
    program_id = upsert_school_program(
        conn,
        state="TN",
        location="Harrogate",
        school_name="Alpha School",
    )
    assert program_id == "program-id"
    sql, params = conn.calls[0]
    assert "INSERT INTO public.school_programs" in sql
    assert "'active'" in sql
    assert params is not None
    assert params["state"] == "TN"
    assert params["location"] == "Harrogate"
    assert params["school_name"] == "Alpha School"


def test_advisory_lock_returns_bool_value() -> None:
    conn_true = _DummyConn([_DummyResult(scalar=True)])
    assert try_advisory_xact_lock(conn_true, lock_key=772004211) is True

    conn_false = _DummyConn([_DummyResult(scalar=False)])
    assert try_advisory_xact_lock(conn_false, lock_key=772004211) is False


def test_source_registry_exposes_bootstrap_and_daily_sources() -> None:
    all_sources = {source.key for source in list_sources()}
    bootstrap_sources = {source.key for source in iter_bootstrap_sources()}
    daily_sources = {source.key for source in iter_daily_sources()}

    assert all_sources == {"school_search", "coa", "geo", "site_data"}
    assert bootstrap_sources == {"school_search", "coa"}
    assert daily_sources == {"school_search", "coa", "geo"}


def test_bootstrap_initial_load_returns_source_keyed_dict(monkeypatch) -> None:  # type: ignore[no-untyped-def]
    monkeypatch.setattr(
        "tools.bootstrap.initial_load.iter_bootstrap_sources",
        lambda: (
            SourceDefinition(
                key="school_search",
                include_in_bootstrap=True,
                include_in_daily=True,
            ),
        ),
    )
    monkeypatch.setattr(
        "tools.bootstrap.initial_load.run_source_load",
        lambda source_key, mode: {"loaded_rows": 3},
    )

    assert run_bootstrap_initial_load() == {"school_search": {"loaded_rows": 3}}
