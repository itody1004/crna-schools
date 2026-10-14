from __future__ import annotations

import argparse
import json

from backend.db.repositories.sources.site_data import backfill_site_data_source_files
from backend.db.sqlalchemy.connection import connect


def main() -> None:
    parser = argparse.ArgumentParser(description="Backfill local source-file links for stored site-data PDFs.")
    parser.add_argument("--program-id", default=None)
    args = parser.parse_args()

    with connect() as conn:
        summary = backfill_site_data_source_files(
            conn,
            program_id=args.program_id,
        )

    print(json.dumps(summary, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
