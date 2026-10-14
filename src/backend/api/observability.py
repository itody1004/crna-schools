from __future__ import annotations

import json
import logging
import time
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from starlette.responses import Response

logger = logging.getLogger("crna.api")
if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(handler)
logger.setLevel(logging.INFO)


def _log(event: str, **fields: Any) -> None:
    payload = {
        "event": event,
        "ts": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
        **fields,
    }
    logger.info(json.dumps(payload, ensure_ascii=True, default=str))


def register_observability(app: FastAPI) -> None:
    @app.middleware("http")
    async def observability_middleware(
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        request_id = request.headers.get("x-request-id", str(uuid4()))
        start = time.perf_counter()
        path = request.url.path

        try:
            response = await call_next(request)
            elapsed = time.perf_counter() - start
            status_code = response.status_code
            response.headers["x-request-id"] = request_id
            _log(
                "http_request",
                request_id=request_id,
                method=request.method,
                path=path,
                status_code=status_code,
                duration_ms=round(elapsed * 1000, 2),
            )
            return response
        except Exception as exc:
            elapsed = time.perf_counter() - start
            _log(
                "http_exception",
                request_id=request_id,
                method=request.method,
                path=path,
                status_code=500,
                duration_ms=round(elapsed * 1000, 2),
                error_type=exc.__class__.__name__,
                error_message=str(exc),
            )
            raise

    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
        request_id = request.headers.get("x-request-id", str(uuid4()))
        _log(
            "http_error",
            request_id=request_id,
            method=request.method,
            path=request.url.path,
            status_code=exc.status_code,
            detail=exc.detail,
        )
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "code": "http_error",
                "message": exc.detail,
                "request_id": request_id,
            },
            headers={"x-request-id": request_id},
        )
