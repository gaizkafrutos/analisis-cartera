"""v1 works without the thesis (TFG) code: only the thesis' own pages may import it (CLAUDE.md)."""

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TFG_PACKAGE = "radiografia.factsheets"
# the thesis' own code. A new page or section of the thesis is added here, on purpose.
TFG_CODE = ("src/radiografia/factsheets/",)


def _imports(path):
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            yield from (alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            yield from (f"{node.module}.{alias.name}" for alias in node.names)


def test_v1_does_not_depend_on_the_thesis_code():
    files = [p for folder in ("src", "app", "scripts") for p in (ROOT / folder).rglob("*.py")]
    v1 = [p for p in files if not p.relative_to(ROOT).as_posix().startswith(TFG_CODE)]
    assert len(v1) > 40  # the folders were really read
    offenders = [
        p.relative_to(ROOT).as_posix()
        for p in v1
        if any(name == TFG_PACKAGE or name.startswith(TFG_PACKAGE + ".") for name in _imports(p))
    ]
    assert offenders == []
