from tools.migration.common import APP_TABLES
from tools.migration.common import build_truncate_sql
from tools.migration.common import redact_dsn
from tools.migration.common import sqlalchemy_url_to_libpq_dsn


def test_sqlalchemy_url_to_libpq_dsn_rewrites_driver_prefix() -> None:
    assert (
        sqlalchemy_url_to_libpq_dsn("postgresql+psycopg:///crna_platform_dev")
        == "postgresql:///crna_platform_dev"
    )
    assert (
        sqlalchemy_url_to_libpq_dsn("postgresql+asyncpg://user:pass@example.com:5432/postgres?sslmode=require")
        == "postgresql://user:pass@example.com:5432/postgres?sslmode=require"
    )


def test_redact_dsn_masks_password() -> None:
    redacted = redact_dsn("postgresql://user:super-secret@example.com:5432/postgres?sslmode=require")
    assert redacted == "postgresql://user:***@example.com:5432/postgres?sslmode=require"


def test_build_truncate_sql_contains_all_app_tables() -> None:
    sql = build_truncate_sql()
    assert sql.startswith("TRUNCATE TABLE ")
    for table in APP_TABLES:
        assert table in sql
    assert sql.endswith("RESTART IDENTITY CASCADE;")
