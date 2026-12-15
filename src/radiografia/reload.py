"""Import the package's current code after a deployment updates its files in place.

Streamlit re-runs the app script on every interaction but keeps already imported modules in
memory. Streamlit Community Cloud pulls each new commit into the running app without
restarting it, so after an update the new script met the old package and failed (ImportError
of a new function, 7-nov-2026). The app calls `refresh_if_changed()` before importing anything
else from the package: if any of its source files changed since it was imported, the package
is dropped from `sys.modules` and the imports that follow load the new code. The interface
(`app/`) is dropped with it: its modules hold references to the package's classes.

The app script must import only `refresh_if_changed` before calling it, and the function keeps
working without arguments: at that moment memory still holds the previous version of this file.

Changes to `.streamlit/config.toml` still need a restart ("Reboot app"), see docs/DESPLIEGUE.md.
"""

from __future__ import annotations

import sys
from pathlib import Path

PACKAGE = "radiografia"
APP_PACKAGE = "app"
_STAMP = "_source_stamp"


def source_stamp() -> float:
    """Latest modification time of the Python files of the package and of the interface."""
    package = Path(__file__).resolve().parent
    roots = (package, package.parents[1] / APP_PACKAGE)  # the second one only in the repository
    return max(path.stat().st_mtime for root in roots for path in root.rglob("*.py"))


def loaded_stamp() -> float | None:
    """Stamp of the package code now in memory. Part of the key of every cached result, so an
    object built by the code of a previous deployment is never reused."""
    return getattr(sys.modules[PACKAGE], _STAMP, None)


def refresh_if_changed() -> bool:
    """Drop package and interface from memory if a file changed since import. True if it did."""
    package = sys.modules[PACKAGE]
    stamp = source_stamp()
    previous = getattr(package, _STAMP, None)
    if previous is None:
        setattr(package, _STAMP, stamp)
        return False
    if previous == stamp:
        return False
    for name in [n for n in sys.modules if n.split(".")[0] in (PACKAGE, APP_PACKAGE)]:
        del sys.modules[name]
    fresh = __import__(PACKAGE)
    setattr(fresh, _STAMP, stamp)
    return True
