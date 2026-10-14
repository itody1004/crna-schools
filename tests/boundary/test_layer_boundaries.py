from __future__ import annotations

import ast
from dataclasses import dataclass
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_ROOT = PROJECT_ROOT / "src" / "backend"


@dataclass(frozen=True)
class BoundarySpec:
    name: str
    root: Path
    excluded_names: frozenset[str]
    forbid_sql_literals: bool = True


SPECS = (
    BoundarySpec(
        name="api",
        root=BACKEND_ROOT / "api",
        excluded_names=frozenset({"__init__.py"}),
    ),
    BoundarySpec(
        name="application",
        root=BACKEND_ROOT / "application",
        excluded_names=frozenset({"__init__.py"}),
    ),
    BoundarySpec(
        name="low-level ingest",
        root=BACKEND_ROOT / "ingest",
        excluded_names=frozenset({"__init__.py", "loader.py", "sync.py", "registry.py"}),
    ),
    BoundarySpec(
        name="runtime",
        root=BACKEND_ROOT / "runtime",
        excluded_names=frozenset({"__init__.py"}),
    ),
    BoundarySpec(
        name="tools",
        root=PROJECT_ROOT / "tools",
        excluded_names=frozenset({"__init__.py"}),
    ),
)


def _scan_boundary(spec: BoundarySpec) -> list[str]:
    violations: list[str] = []

    for path in sorted(spec.root.rglob("*.py")):
        if path.name in spec.excluded_names:
            continue

        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name.startswith("sqlalchemy"):
                        violations.append(f"{path}: sqlalchemy import is forbidden in {spec.name} modules")
            if isinstance(node, ast.ImportFrom):
                module = node.module or ""
                if module.startswith("sqlalchemy"):
                    violations.append(f"{path}: sqlalchemy import is forbidden in {spec.name} modules")
            if spec.forbid_sql_literals and isinstance(node, ast.Constant) and isinstance(node.value, str):
                text = node.value.upper()
                if any(token in text for token in ("INSERT INTO", "UPDATE ", "DELETE FROM", "SELECT ")):
                    if any(schema in text for schema in (" PUBLIC.", " OPS.", " CORE.", " RAW_SCHOOL_SEARCH.", " RAW_COA.")):
                        violations.append(f"{path}: SQL text literal is forbidden in {spec.name} modules")

        source_text = path.read_text(encoding="utf-8")
        if "conn.execute(" in source_text:
            violations.append(f"{path}: direct conn.execute(...) is forbidden in {spec.name} modules")

    return violations


def test_layer_boundaries() -> None:
    violations: list[str] = []
    for spec in SPECS:
        violations.extend(_scan_boundary(spec))

    assert not violations, "\n".join(violations)
