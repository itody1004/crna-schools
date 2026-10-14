from __future__ import annotations

import argparse
import json
from dataclasses import asdict

from backend.ingest.geo.sync import run_school_location_sync


def main() -> None:
    parser = argparse.ArgumentParser(description="Backfill school geocodes from School Search detail addresses.")
    parser.add_argument("--limit", type=int, default=250, help="Maximum number of schools to scan")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Re-geocode even if latitude/longitude already exist",
    )
    parser.add_argument(
        "--id",
        dest="ids",
        action="append",
        default=[],
        help="Specific catalog row id to geocode. May be supplied multiple times.",
    )
    args = parser.parse_args()

    stats = run_school_location_sync(
        limit=args.limit,
        ids=args.ids or None,
        force_refresh=bool(args.force),
    )
    print(json.dumps(asdict(stats), ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
