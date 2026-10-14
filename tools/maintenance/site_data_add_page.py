from __future__ import annotations

import argparse
import json
from urllib.parse import urlsplit

from backend.db.repositories.sources.site_data import enqueue_site_data_page
from backend.db.sqlalchemy.connection import connect
from backend.ingest.site_data.rules import infer_page_type, normalize_seed_url


def main() -> None:
    parser = argparse.ArgumentParser(description="Queue a manually discovered site-data page.")
    parser.add_argument("--program-id", required=True)
    parser.add_argument("--url", required=True)
    parser.add_argument("--page-type", default=None)
    parser.add_argument("--discovery-method", default="search_manual")
    parser.add_argument("--seed", action="store_true")
    parser.add_argument("--note", default=None)
    args = parser.parse_args()

    normalized_url = normalize_seed_url(args.url)
    if not normalized_url:
        raise SystemExit("Valid http/https URL is required.")

    page_type = args.page_type or infer_page_type(page_url=normalized_url)
    page_meta = {
        "manual_note": args.note,
        "manual_host": urlsplit(normalized_url).hostname,
    }

    with connect() as conn:
        page_id, changed = enqueue_site_data_page(
            conn,
            program_id=args.program_id,
            page_url=normalized_url,
            page_type=page_type,
            discovery_method=args.discovery_method,
            is_seed=args.seed,
            crawl_note=args.note,
            page_meta_json=page_meta,
        )

    print(
        json.dumps(
            {
                "program_id": args.program_id,
                "page_id": page_id,
                "page_url": normalized_url,
                "page_type": page_type,
                "discovery_method": args.discovery_method,
                "changed": changed,
            },
            ensure_ascii=True,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
