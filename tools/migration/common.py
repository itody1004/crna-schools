from __future__ import annotations

from datetime import datetime, UTC
from pathlib import Path
import re
from urllib.parse import SplitResult
from urllib.parse import urlsplit, urlunsplit


APP_TABLES: tuple[str, ...] = (
    "public.school_programs",
    "public.school_search_current",
    "public.school_search_snapshots",
    "public.coa_current",
    "public.coa_snapshots",
    "public.program_aliases",
    "public.site_data_programs",
    "public.site_data_pages_current",
    "public.site_data_page_snapshots",
    "public.site_detail_certifications",
    "public.site_detail_english_scores",
    "public.site_detail_prerequisites",
    "public.site_detail_cost_items",
    "public.match_review_queue",
)

SAMPLE_SCHOOLS: tuple[str, ...] = (
    "AdventHealth University Nurse Anesthesia Program",
    "Clarkson College Nurse Anesthesia Program",
)


def sqlalchemy_url_to_libpq_dsn(database_url: str) -> str:
    return re.sub(r"^postgresql\+[a-z0-9_]+://", "postgresql://", database_url, count=1, flags=re.IGNORECASE)


def redact_dsn(database_url: str) -> str:
    parsed = urlsplit(database_url)
    if parsed.username is None or parsed.password is None:
        return database_url

    host = parsed.hostname or ""
    if ":" in host and not host.startswith("["):
        host = f"[{host}]"

    userinfo = f"{parsed.username}:***@"
    netloc = userinfo + host
    if parsed.port is not None:
        netloc += f":{parsed.port}"

    return urlunsplit(SplitResult(parsed.scheme, netloc, parsed.path, parsed.query, parsed.fragment))


def build_truncate_sql() -> str:
    tables = ", ".join(APP_TABLES)
    return f"TRUNCATE TABLE {tables} RESTART IDENTITY CASCADE;"


def default_artifact_dir(root_dir: Path) -> Path:
    stamp = datetime.now(tz=UTC).strftime("%Y%m%dT%H%M%SZ")
    return root_dir / "data" / "migration" / stamp
