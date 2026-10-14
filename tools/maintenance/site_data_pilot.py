from __future__ import annotations

import argparse
import json
from dataclasses import asdict

from backend.ingest.site_data.loader import run_site_data_pilot


def main() -> None:
    parser = argparse.ArgumentParser(description="Pilot crawl site-data pages in DB order.")
    parser.add_argument("--program-id", type=str, default=None)
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--offset", type=int, default=0)
    parser.add_argument("--max-depth", type=int, default=10)
    parser.add_argument("--max-pages-per-program", type=int, default=20)
    args = parser.parse_args()

    stats = run_site_data_pilot(
        program_id=args.program_id,
        limit=args.limit,
        offset=args.offset,
        max_depth=args.max_depth,
        max_pages_per_program=args.max_pages_per_program,
    )
    print(json.dumps(asdict(stats), ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
