from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .api.observability import register_observability
from .api.routes import all_routers
from .config import get_settings
from .runtime.scheduler import daily_sync_lifespan


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title="CRNA Platform API", version="0.1.0", lifespan=daily_sync_lifespan)
    asset_root = Path(settings.site_data_asset_root)
    asset_root.mkdir(parents=True, exist_ok=True)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(settings.cors_allow_origins),
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.mount(
        settings.site_data_asset_url_prefix,
        StaticFiles(directory=str(asset_root), check_dir=False),
        name="site-data-source-files",
    )
    register_observability(app)
    for router in all_routers:
        app.include_router(router)
    return app


app = create_app()
