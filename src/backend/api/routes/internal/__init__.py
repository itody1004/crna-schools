from __future__ import annotations

from fastapi import APIRouter

from .ops import router as ops_router

internal_routers: tuple[APIRouter, ...] = (ops_router,)

__all__ = ["internal_routers"]
