from __future__ import annotations

from dataclasses import asdict, is_dataclass
import json
from typing import Any

from backend.application.workflows import run_source_load, serialize_workflow_result
from backend.ingest.registry import iter_bootstrap_sources


def run_bootstrap_initial_load() -> dict[str, Any]:
    payload: dict[str, Any] = {}
    for source in iter_bootstrap_sources():
        result = run_source_load(source.key, mode="bootstrap")
        payload[source.key] = serialize_workflow_result(result)
    return payload


def _default(value: Any) -> Any:
    if is_dataclass(value):
        return asdict(value)
    return str(value)


if __name__ == "__main__":
    result = run_bootstrap_initial_load()
    print(json.dumps(result, ensure_ascii=True, indent=2, default=_default))
