"""Rules every lesson's test_task.py follows, checked on the source."""

import ast
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def _fails_inside_except(path: Path) -> list[str]:
    """``path:line`` of every pytest.fail called in the body of an except handler."""
    found = []
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if not isinstance(node, ast.Try):
            continue
        for handler in node.handlers:
            for inner in handler.body:
                for call in ast.walk(inner):
                    if (
                        isinstance(call, ast.Call)
                        and isinstance(call.func, ast.Attribute)
                        and call.func.attr == "fail"
                        and isinstance(call.func.value, ast.Name)
                        and call.func.value.id == "pytest"
                    ):
                        found.append(f"{path.relative_to(REPO)}:{call.lineno}")
    return found


def test_no_pytest_fail_inside_except():
    # Inside an except block pytest shows the caught exception before the hint
    # ("During handling of the above exception, another exception occurred").
    found = [site for path in sorted(REPO.glob("modules/*/*/test_task.py"))
             for site in _fails_inside_except(path)]  # fmt: skip
    assert not found, "pytest.fail inside an except block:\n" + "\n".join(found)
