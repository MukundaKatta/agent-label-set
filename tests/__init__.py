"""Test package for ``agent_label_set``.

Adds the ``src`` directory to ``sys.path`` when the package is not already
importable, so the suite can be run on a fresh, uninstalled checkout with::

    python3 -m unittest discover -s tests
"""

from __future__ import annotations

import os
import sys

try:
    import agent_label_set  # noqa: F401
except ModuleNotFoundError:  # pragma: no cover - only on uninstalled checkouts
    _SRC = os.path.join(os.path.dirname(os.path.dirname(__file__)), "src")
    if _SRC not in sys.path:
        sys.path.insert(0, _SRC)
