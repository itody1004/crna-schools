from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.engine import Connection, Engine

from ...config import get_settings


def build_engine(database_url: str | None = None) -> Engine:
    settings = get_settings()
    return create_engine(
        database_url or settings.database_url,
        future=True,
        pool_pre_ping=True,
    )


@contextmanager
def connect(database_url: str | None = None) -> Iterator[Connection]:
    engine = build_engine(database_url)
    with engine.begin() as conn:
        yield conn
