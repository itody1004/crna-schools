from __future__ import annotations

import importlib

from fastapi.testclient import TestClient


def _create_app_with_env(monkeypatch) -> object:
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://postgres:postgres@localhost:5432/postgres")
    module = importlib.import_module("backend.app")
    module = importlib.reload(module)
    system_module = importlib.import_module("backend.api.routes.public.system")
    system_module.get_health_payload = lambda: {"status": "ok", "db": "ok", "last_batch": None}
    return module.create_app()


def test_options_preflight_is_allowed_for_local_web_origin(monkeypatch) -> None:
    app = _create_app_with_env(monkeypatch)

    with TestClient(app) as client:
        response = client.options(
            "/schools",
            headers={
                "Origin": "http://127.0.0.1:3002",
                "Access-Control-Request-Method": "GET",
                "Access-Control-Request-Headers": "content-type",
            },
        )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://127.0.0.1:3002"


def test_get_response_includes_cors_header_for_local_web_origin(monkeypatch) -> None:
    app = _create_app_with_env(monkeypatch)

    with TestClient(app) as client:
        response = client.get(
            "/health",
            headers={
                "Origin": "http://localhost:3002",
            },
        )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:3002"
