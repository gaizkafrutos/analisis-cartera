"""After a deployment changes the package's files, the app loads the new code.

Runs in a separate Python process: dropping the package from sys.modules inside the test run
would leave other tests holding objects of the old modules.
"""

import ast
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

SCRIPT = """
import sys
import radiografia
from radiografia.reload import refresh_if_changed
from app import theme as interface_before
from radiografia.reporting import presentation as before

assert refresh_if_changed() is False          # first call records the files' stamp
assert refresh_if_changed() is False          # nothing changed
radiografia._source_stamp -= 1                # as if a deployment had touched a file
assert refresh_if_changed() is True
from radiografia.reporting import presentation as after
assert after is not before                    # the package was imported again
from app import theme as interface_after
assert interface_after is not interface_before  # and so was the interface, which uses it
assert sys.modules["radiografia"]._source_stamp > 0
print("ok")
"""


def test_changed_files_are_imported_again():
    result = subprocess.run(
        [sys.executable, "-c", SCRIPT],
        capture_output=True,
        text=True,
        env={
            "PYTHONPATH": os.pathsep.join([str(ROOT / "src"), str(ROOT)]),
            "SYSTEMROOT": os.environ.get("SYSTEMROOT", ""),
        },
        timeout=120,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "ok"


def test_entry_point_imports_nothing_new_before_refreshing():
    """On an update, memory still holds the previous package until `refresh_if_changed()` runs:
    importing any other name above it can fail (ImportError of 7-nov-2026)."""
    tree = ast.parse((ROOT / "app" / "streamlit_app.py").read_text(encoding="utf-8"))
    imported = []
    for node in tree.body:
        if isinstance(node, ast.Expr) and ast.unparse(node) == "refresh_if_changed()":
            break
        if isinstance(node, ast.ImportFrom) and node.module.split(".")[0] in ("radiografia", "app"):
            imported += [(node.module, name.name) for name in node.names]
    else:
        raise AssertionError("streamlit_app.py no longer calls refresh_if_changed()")
    assert imported == [("radiografia.reload", "refresh_if_changed")]
