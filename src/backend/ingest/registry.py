from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class SourceDefinition:
    key: str
    include_in_bootstrap: bool
    include_in_daily: bool


_SOURCE_REGISTRY: tuple[SourceDefinition, ...] = (
    SourceDefinition(
        key="school_search",
        include_in_bootstrap=True,
        include_in_daily=True,
    ),
    SourceDefinition(
        key="coa",
        include_in_bootstrap=True,
        include_in_daily=True,
    ),
    SourceDefinition(
        key="geo",
        include_in_bootstrap=False,
        include_in_daily=True,
    ),
    SourceDefinition(
        key="site_data",
        include_in_bootstrap=False,
        include_in_daily=False,
    ),
)


def list_sources() -> tuple[SourceDefinition, ...]:
    return _SOURCE_REGISTRY


def get_source(key: str) -> SourceDefinition:
    for source in _SOURCE_REGISTRY:
        if source.key == key:
            return source
    raise KeyError(f"Unknown source: {key}")


def iter_bootstrap_sources() -> Iterable[SourceDefinition]:
    return (source for source in _SOURCE_REGISTRY if source.include_in_bootstrap)


def iter_daily_sources() -> Iterable[SourceDefinition]:
    return (source for source in _SOURCE_REGISTRY if source.include_in_daily)
