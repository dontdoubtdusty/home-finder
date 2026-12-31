"""Small choices made in the window: sound on or off, and the household size (data/prefs.json).

The window opens on a new address every start, so the browser forgets anything it keeps itself.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict


def _clean(raw: Any) -> Dict[str, Any]:
    """Only the known choices, and only sensible values for them."""
    out: Dict[str, Any] = {}
    if isinstance(raw, dict):
        if isinstance(raw.get("muted"), bool):
            out["muted"] = raw["muted"]
        size = raw.get("household")
        if type(size) is int and 1 <= size <= 8:
            out["household"] = size
    return out


def load(path: Path) -> Dict[str, Any]:
    """The saved choices; a missing or damaged file only loses those choices."""
    try:
        return _clean(json.loads(path.read_text(encoding="utf-8")))
    except (OSError, ValueError):
        return {}


def save(path: Path, changes: Any) -> Dict[str, Any]:
    """Change one or more choices and keep the rest."""
    good = _clean(changes)
    if not good:
        raise ValueError("Nothing to save")
    merged = dict(load(path), **good)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(merged, indent=1), encoding="utf-8")
    tmp.replace(path)
    return merged
