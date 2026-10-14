from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    database_url: str
    cors_allow_origins: tuple[str, ...]
    site_data_asset_root: str
    site_data_asset_url_prefix: str


DEFAULT_CORS_ALLOW_ORIGINS = (
    "http://127.0.0.1:3002",
    "http://localhost:3002",
)


def _read_cors_allow_origins() -> tuple[str, ...]:
    raw = os.getenv("CORS_ALLOW_ORIGINS", "").strip()
    if not raw:
        return DEFAULT_CORS_ALLOW_ORIGINS
    values = tuple(origin.strip() for origin in raw.split(",") if origin.strip())
    return values or DEFAULT_CORS_ALLOW_ORIGINS


def _read_database_url() -> str:
    database_url = os.getenv("DATABASE_URL", "").strip() or os.getenv("SUPABASE_SESSION_DATABASE_URL", "").strip()
    if not database_url:
        raise RuntimeError("DATABASE_URL or SUPABASE_SESSION_DATABASE_URL must be set")
    return database_url


def _read_site_data_asset_root() -> str:
    return os.getenv("SITE_DATA_ASSET_ROOT", "data/site_source_files").strip() or "data/site_source_files"


def _read_site_data_asset_url_prefix() -> str:
    raw = os.getenv("SITE_DATA_ASSET_URL_PREFIX", "/assets/site-source-files").strip() or "/assets/site-source-files"
    return raw if raw.startswith("/") else f"/{raw}"


def get_settings() -> Settings:
    return Settings(
        database_url=_read_database_url(),
        cors_allow_origins=_read_cors_allow_origins(),
        site_data_asset_root=_read_site_data_asset_root(),
        site_data_asset_url_prefix=_read_site_data_asset_url_prefix(),
    )
