from __future__ import annotations

import argparse
import json
import urllib.parse
import urllib.request
from dataclasses import asdict
from dataclasses import dataclass

from backend.ingest.geo.sync import _extract_precise_address_query
from backend.db.repositories.catalog.geo import list_school_geocode_inputs, update_school_geocode
from backend.db.sqlalchemy.connection import connect


USER_AGENT = "crna-schools-manual-review/0.1 (+https://www.coacrna.org/)"


@dataclass
class ManualGeoReviewStats:
    scanned_rows: int = 0
    updated_rows: int = 0
    unresolved_rows: int = 0


@dataclass(frozen=True)
class ManualQueryOverride:
    query: str | None = None
    latitude: float | None = None
    longitude: float | None = None


MANUAL_QUERY_OVERRIDES: dict[str, ManualQueryOverride] = {
    "Arkansas State University College of Nursing and Health Professions School of Nursing": ManualQueryOverride(
        query="2105 Aggie Road, Jonesboro, AR 72401"
    ),
    "East Carolina University College of Nursing Nurse Anesthesia Program": ManualQueryOverride(
        query="2100 West 5th Street, Greenville, NC 27834"
    ),
    "Edgewood University Nurse Anesthesia Program": ManualQueryOverride(
        query="1000 Edgewood College Drive, Madison, WI 53711"
    ),
    "Florida State University Nurse Anesthesia Program": ManualQueryOverride(
        query="4750 Collegiate Drive, Panama City, FL 32405"
    ),
    "Independence Health System School of Anesthesia at St Vincent College": ManualQueryOverride(
        query="One Mellon Way, Latrobe, PA 15650"
    ),
    "Kaiser Permanente School of Anesthesia California State University Fullerton": ManualQueryOverride(
        query="100 S Los Robles Ave, Pasadena, CA 91101"
    ),
    "La Salle University Nurse Anesthesia Program": ManualQueryOverride(
        query="1900 W Olney Ave, Philadelphia, PA 19141"
    ),
    "Marquette University College of Nursing Nurse Anesthesia Educational Program": ManualQueryOverride(
        query="Marquette University, 1250 W Wisconsin Ave, Milwaukee, WI 53233"
    ),
    "Mayo Clinic School of Health Sciences Doctor of Nurse Anesthesia Practice Program": ManualQueryOverride(
        query="200 1st Street SW, Rochester, MN 55905"
    ),
    "Michigan State University Nurse Anesthesiology Program": ManualQueryOverride(
        query="1355 Bogue St, East Lansing, MI 48824"
    ),
    "Murray State University DNP Program, Nurse Anesthesia": ManualQueryOverride(
        query="Mason Hall, Murray State University, Murray, KY 42071"
    ),
    "New Mexico State University Nurse Anesthesiology DNP Program": ManualQueryOverride(
        query="New Mexico State University, 1780 E University Ave, Las Cruces, NM 88003"
    ),
    "Newman University Nurse Anesthesia Program": ManualQueryOverride(
        query="3100 W McCormick Ave, Wichita, KS 67213"
    ),
    "Northeastern University Bouve College of Health Sciences School of Nursing Nurse Anesthesia Program": ManualQueryOverride(
        query="360 Huntington Ave, Boston, MA 02115"
    ),
    "Professional University Dr. Carlos J. Borrero Ríos": ManualQueryOverride(
        query="656 Avenida Ponce de Leon, San Juan, PR 00918"
    ),
    "Providence Sacred Heart Medical Center Gonzaga University Nurse Anesthesia Program": ManualQueryOverride(
        query="101 W 8th Ave, Spokane, WA 99204"
    ),
    "Rocky Vista University Doctor of Nurse Anesthesia Practice Program": ManualQueryOverride(
        query="8401 S Chambers Rd, Parker, CO 80134"
    ),
    "Southern Illinois University Edwardsville Nurse Anesthesia Specialization": ManualQueryOverride(
        query="Southern Illinois University Edwardsville, 1 Hairpin Dr, Edwardsville, IL 62026"
    ),
    "The University of Tulsa Nurse Anesthesia Program": ManualQueryOverride(
        latitude=36.1490969,
        longitude=-95.9467857,
        query="800 S Tucker Drive, Tulsa, OK 74104",
    ),
    "Uniformed Services University of the Health Sciences Daniel K. Inouye Graduate School of Nursing Nurse Anesthesia Program": ManualQueryOverride(
        query="Uniformed Services University of the Health Sciences, 4301 Jones Bridge Rd, Bethesda, MD 20814"
    ),
    "Union University College of Nursing Nurse Anesthesia Track": ManualQueryOverride(
        query="1050 Union University Dr, Jackson, TN 38305"
    ),
    "University at Buffalo State University of New York Nurse Anesthetist Program": ManualQueryOverride(
        query="3435 Main St, Buffalo, NY 14214"
    ),
    "University of Maryland School of Nursing Graduate Programs Nurse Anesthesia": ManualQueryOverride(
        query="655 W Lombard St, Baltimore, MD 21201"
    ),
    "University of Miami School of Nursing and Health Studies Nurse Anesthesia Program": ManualQueryOverride(
        query="5030 Brunson Drive, Coral Gables, FL 33146"
    ),
    "University of Minnesota School of Nursing Nurse Anesthesia Area of Study": ManualQueryOverride(
        query="308 Harvard St SE, Minneapolis, MN 55455"
    ),
    "University of Puerto Rico School of Nursing Nurse Anesthesia Program": ManualQueryOverride(
        latitude=18.396473377758,
        longitude=-66.07672008462151,
        query="Medical Center Area, Rio Piedras, PR 00936",
    ),
    "Virginia Commonwealth University Department of Nurse Anesthesia": ManualQueryOverride(
        query="1100 E Leigh St, Richmond, VA 23298"
    ),
}


def run_manual_geo_review(limit: int = 250) -> ManualGeoReviewStats:
    stats = ManualGeoReviewStats()
    with connect() as conn:
        rows = list_school_geocode_inputs(conn, limit=limit, geo_confidence="medium")

        for row in rows:
            stats.scanned_rows += 1
            school_name = str(row["school_name"])
            override = MANUAL_QUERY_OVERRIDES.get(school_name)
            if override and override.latitude is not None and override.longitude is not None:
                update_school_geocode(
                    conn,
                    id=str(row["id"]),
                    latitude=float(override.latitude),
                    longitude=float(override.longitude),
                    geo_source="manual_review",
                    geo_confidence="high",
                    geo_query=str(override.query or ""),
                )
                stats.updated_rows += 1
                continue

            query = override.query if override and override.query else _default_query(str(row["detail_address_raw"] or ""))
            point = _resolve_point(query)
            if point is None:
                stats.unresolved_rows += 1
                continue

            update_school_geocode(
                conn,
                id=str(row["id"]),
                latitude=point[0],
                longitude=point[1],
                geo_source="manual_review",
                geo_confidence="high",
                geo_query=query,
            )
            stats.updated_rows += 1
    return stats


def _default_query(detail_address_raw: str) -> str:
    precise = _extract_precise_address_query({"detail_address_raw": detail_address_raw})
    if precise:
        return precise[:-5] if precise.endswith(", USA") else precise
    return detail_address_raw.replace("\n", " ").strip()


def _resolve_point(query: str | None) -> tuple[float, float] | None:
    if not query:
        return None

    census = _lookup_census(query)
    if census is not None:
        return census

    nomi = _lookup_nominatim(query)
    if nomi is not None:
        return nomi

    photon = _lookup_photon(query)
    if photon is not None:
        return photon

    return None


def _lookup_census(query: str) -> tuple[float, float] | None:
    params = urllib.parse.urlencode({"address": query, "benchmark": "Public_AR_Current", "format": "json"})
    with urllib.request.urlopen(
        f"https://geocoding.geo.census.gov/geocoder/locations/onelineaddress?{params}",
        timeout=30,
    ) as resp:
        payload = json.loads(resp.read().decode("utf-8", errors="ignore"))
    matches = payload.get("result", {}).get("addressMatches", [])
    if not matches:
        return None
    coords = matches[0].get("coordinates") or {}
    if coords.get("y") is None or coords.get("x") is None:
        return None
    return (float(coords["y"]), float(coords["x"]))


def _lookup_nominatim(query: str) -> tuple[float, float] | None:
    params = urllib.parse.urlencode({"q": query, "format": "jsonv2", "addressdetails": "1", "limit": "1"})
    req = urllib.request.Request(
        f"https://nominatim.openstreetmap.org/search?{params}",
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.loads(resp.read().decode("utf-8", errors="ignore"))
    if not payload:
        return None
    first = payload[0]
    return (float(first["lat"]), float(first["lon"]))


def _lookup_photon(query: str) -> tuple[float, float] | None:
    params = urllib.parse.urlencode({"q": query, "limit": "1"})
    with urllib.request.urlopen(f"https://photon.komoot.io/api/?{params}", timeout=30) as resp:
        payload = json.loads(resp.read().decode("utf-8", errors="ignore"))
    features = payload.get("features") or []
    if not features:
        return None
    coords = features[0].get("geometry", {}).get("coordinates") or []
    if len(coords) < 2:
        return None
    return (float(coords[1]), float(coords[0]))


def main() -> None:
    parser = argparse.ArgumentParser(description="Promote medium geocodes using manually reviewed school queries.")
    parser.add_argument("--limit", type=int, default=250)
    args = parser.parse_args()
    stats = run_manual_geo_review(limit=args.limit)
    print(json.dumps(asdict(stats), ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
