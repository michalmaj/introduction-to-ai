"""Static checks on a student's source file."""

from __future__ import annotations

import ast
from pathlib import Path


def _is_reference(dotted: str) -> bool:
    parts = dotted.split(".")
    return len(parts) >= 3 and parts[0] == "introai" and parts[2] == "reference"


def find_reference_imports(path: Path) -> list[str]:
    """Dotted names imported from any ``introai.<area>.reference`` module.

    Lessons ask you to write an algorithm yourself, so ``task.py`` must not
    import the course's reference version of it.
    """
    # Parse bytes, not text: Python then honours a UTF-8 BOM (Notepad, Visual Studio).
    tree = ast.parse(Path(path).read_bytes())
    found: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found += [alias.name for alias in node.names if _is_reference(alias.name)]
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            if _is_reference(node.module):
                found += [f"{node.module}.{alias.name}" for alias in node.names]
            else:
                found += [
                    f"{node.module}.{alias.name}"
                    for alias in node.names
                    if _is_reference(f"{node.module}.{alias.name}")
                ]
    return found


def find_imports(path: Path, modules: list[str]) -> list[str]:
    """Dotted names imported from any of ``modules`` (each a full dotted module name).

    For lessons whose course version lives outside a ``reference`` module, such as
    ``introai.reinforcement.planning`` in lesson 8.3.
    """

    def matches(dotted: str) -> bool:
        return any(dotted == m or dotted.startswith(m + ".") for m in modules)

    tree = ast.parse(Path(path).read_bytes())
    found: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found += [alias.name for alias in node.names if matches(alias.name)]
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            if matches(node.module):
                found += [f"{node.module}.{alias.name}" for alias in node.names]
            else:
                found += [
                    f"{node.module}.{alias.name}"
                    for alias in node.names
                    if matches(f"{node.module}.{alias.name}")
                ]
    return found
