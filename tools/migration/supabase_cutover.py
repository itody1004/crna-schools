from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
from typing import Any

from tools.migration.common import APP_TABLES
from tools.migration.common import build_truncate_sql
from tools.migration.common import default_artifact_dir
from tools.migration.common import redact_dsn
from tools.migration.common import sqlalchemy_url_to_libpq_dsn
from tools.migration.verify_supabase_cutover import run_verify_supabase_cutover


ROOT_DIR = Path(__file__).resolve().parents[2]


def _required_binary(name: str) -> str:
    binary = shutil.which(name)
    if binary is None:
        raise RuntimeError(f"Required binary is missing: {name}")
    return binary


def _run_command(command: list[str], *, description: str) -> None:
    subprocess.run(command, check=True)


def _load_database_urls() -> tuple[str, str]:
    source_url = (os.getenv("SOURCE_DATABASE_URL") or "").strip()
    target_url = os.getenv("TARGET_DATABASE_URL") or os.getenv("SUPABASE_SESSION_DATABASE_URL", "").strip()
    if not source_url:
        raise RuntimeError("SOURCE_DATABASE_URL is required")
    if not target_url:
        raise RuntimeError("TARGET_DATABASE_URL or SUPABASE_SESSION_DATABASE_URL is required")
    return source_url, target_url


def run_supabase_cutover(*, apply_schema: bool = True, verify: bool = True) -> dict[str, Any]:
    _required_binary("psql")
    _required_binary("pg_dump")
    _required_binary("pg_restore")

    source_url, target_url = _load_database_urls()
    source_dsn = sqlalchemy_url_to_libpq_dsn(source_url)
    target_dsn = sqlalchemy_url_to_libpq_dsn(target_url)

    artifact_dir = default_artifact_dir(ROOT_DIR)
    artifact_dir.mkdir(parents=True, exist_ok=True)
    dump_file = artifact_dir / "app_schema_data.dump"
    ddl_file = ROOT_DIR / "docs" / "07_DB_DDL_v1.sql"

    manifest: dict[str, Any] = {
        "source_database_url": redact_dsn(source_dsn),
        "target_database_url": redact_dsn(target_dsn),
        "artifact_dir": str(artifact_dir),
        "dump_file": str(dump_file),
        "tables": list(APP_TABLES),
        "apply_schema": apply_schema,
        "verify": verify,
    }

    if apply_schema:
        _run_command(
            ["psql", target_dsn, "-v", "ON_ERROR_STOP=1", "-f", str(ddl_file)],
            description="apply schema",
        )

    _run_command(
        ["psql", target_dsn, "-v", "ON_ERROR_STOP=1", "-c", build_truncate_sql()],
        description="truncate target app tables",
    )

    dump_command = [
        "pg_dump",
        f"--dbname={source_dsn}",
        "--format=custom",
        "--data-only",
        "--no-owner",
        "--no-privileges",
        f"--file={dump_file}",
    ]
    for table in APP_TABLES:
        dump_command.append(f"--table={table}")
    _run_command(dump_command, description="dump source app tables")

    _run_command(
        [
            "pg_restore",
            f"--dbname={target_dsn}",
            "--data-only",
            "--no-owner",
            "--no-privileges",
            str(dump_file),
        ],
        description="restore target app tables",
    )

    verification_result = None
    if verify:
        verification_result = run_verify_supabase_cutover()
        manifest["verification"] = verification_result

    manifest_path = artifact_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=True, indent=2, default=str), encoding="utf-8")
    return manifest


if __name__ == "__main__":
    print(json.dumps(run_supabase_cutover(), ensure_ascii=True, indent=2, default=str))
