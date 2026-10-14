from __future__ import annotations

from fastapi import APIRouter

from .schools import router as schools_router
from .system import router as system_router

public_routers: tuple[APIRouter, ...] = (
    system_router,
    schools_router,
)

__all__ = ["public_routers"]
