from __future__ import annotations

from fastapi import APIRouter

from .internal import internal_routers
from .public import public_routers

all_routers: tuple[APIRouter, ...] = (*public_routers, *internal_routers)

__all__ = ["all_routers", "internal_routers", "public_routers"]
