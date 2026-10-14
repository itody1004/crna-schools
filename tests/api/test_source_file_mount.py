from __future__ import annotations

import importlib
from pathlib import Path

from fastapi.testclient import TestClient


def test_source_file_static_mount_serves_files(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://postgres:postgres@localhost:5432/postgres")
    monkeypatch.setenv("SITE_DATA_ASSET_ROOT", str(tmp_path))
    monkeypatch.setenv("SITE_DATA_ASSET_URL_PREFIX", "/assets/site-source-files")

    file_path = tmp_path / "program-123" / "aa" / "example.pdf"
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_bytes(b"sample-pdf")

    module = importlib.import_module("backend.app")
    module = importlib.reload(module)
    app = module.create_app()

    with TestClient(app) as client:
        response = client.get("/assets/site-source-files/program-123/aa/example.pdf")

    assert response.status_code == 200
    assert response.content == b"sample-pdf"
