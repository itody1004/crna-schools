from __future__ import annotations

from typing import Any

from fastapi import APIRouter

from ....application.queries import get_health_payload, get_readiness_payload

router = APIRouter()


@router.get("/health")
def health() -> dict[str, Any]:
    return get_health_payload()


@router.get("/ready")
def readiness() -> dict[str, Any]:
    return get_readiness_payload()
