from __future__ import annotations

import asyncio
import contextlib
import logging
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

from fastapi import FastAPI

from ..application.workflows import run_daily_source_sync

logger = logging.getLogger("backend.scheduler")

SCHED_TZ = ZoneInfo("Asia/Seoul")
RUN_AT = time(hour=5, minute=0)


def _seconds_until_next_run(now: datetime) -> float:
    target = now.replace(hour=RUN_AT.hour, minute=RUN_AT.minute, second=0, microsecond=0)
    if target <= now:
        target = target + timedelta(days=1)
    return max((target - now).total_seconds(), 0.0)


async def _scheduler_loop() -> None:
    while True:
        now = datetime.now(SCHED_TZ)
        wait_sec = _seconds_until_next_run(now)
        await asyncio.sleep(wait_sec)
        try:
            result = await asyncio.to_thread(run_daily_source_sync)
            logger.info("daily_sync_done %s", result)
        except Exception:
            logger.exception("daily_sync_failed")


@asynccontextmanager
async def daily_sync_lifespan(app: FastAPI) -> AsyncIterator[None]:
    enabled = os.getenv("ENABLE_INTERNAL_DAILY_SYNC", "true").strip().lower() in {"1", "true", "yes", "on"}
    if not enabled:
        yield
        return

    app.state.daily_sync_task = asyncio.create_task(_scheduler_loop())
    try:
        yield
    finally:
        task: asyncio.Task[object] | None = getattr(app.state, "daily_sync_task", None)
        if task is None:
            return
        task.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await task
