from __future__ import annotations

from backend.ingest.geo.sync import _build_geocode_queries


def test_build_geocode_queries_prefers_precise_street_over_city_fallback() -> None:
    queries = _build_geocode_queries(
        {
            "school_name": "Albany Medical College Nurse Anesthesiology Program",
            "location": "Albany",
            "state": "NY",
            "detail_address_raw": "Center for Nurse Anesthesiology\n16 New Scotland Avenue\nAlbany, NY 12208-3479",
        }
    )

    assert queries[0] == ("16 New Scotland Avenue Albany, NY 12208-3479, USA", "high")
    assert ("Albany, NY, USA", "medium") in queries


def test_build_geocode_queries_strips_box_prefix_when_street_exists() -> None:
    queries = _build_geocode_queries(
        {
            "school_name": "Georgetown University",
            "location": "Washington",
            "state": "DC",
            "detail_address_raw": "Box 571107 3700 Reservoir Road, NW\nWashington, DC 20057-1107",
        }
    )

    assert queries[0] == ("3700 Reservoir Road Washington, DC 20057-1107, USA", "high")
