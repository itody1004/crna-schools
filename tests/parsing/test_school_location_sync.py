from __future__ import annotations

from datetime import UTC, datetime, timedelta

from backend.ingest.geo.sync import _build_geocode_query, _needs_refresh


def test_build_geocode_query_uses_detail_address_only() -> None:
    row = {
        "detail_address_raw": "671 Winyah Drive\nOrlando, FL 32803-1226",
        "location": "Orlando",
        "state": "FL",
    }
    query = _build_geocode_query(row)
    assert query is not None
    query_text, confidence = query
    assert query_text.endswith(", USA")
    assert "Winyah" in query_text
    assert confidence == "high"


def test_build_geocode_query_returns_none_without_detail_address() -> None:
    row = {
        "detail_address_raw": "",
        "location": "Orlando",
        "state": "FL",
    }
    assert _build_geocode_query(row) is None


def test_needs_refresh_logic() -> None:
    row_missing = {
        "latitude": None,
        "longitude": None,
        "geo_query": None,
        "geo_updated_at": None,
    }
    assert _needs_refresh(row_missing, "Orlando, FL, USA") is True

    row_fresh = {
        "latitude": 28.57,
        "longitude": -81.36,
        "geo_query": "Orlando, FL, USA",
        "geo_updated_at": datetime.now(UTC),
    }
    assert _needs_refresh(row_fresh, "Orlando, FL, USA") is False

    row_stale = {
        "latitude": 28.57,
        "longitude": -81.36,
        "geo_query": "Orlando, FL, USA",
        "geo_updated_at": datetime.now(UTC) - timedelta(days=200),
    }
    assert _needs_refresh(row_stale, "Orlando, FL, USA") is True
