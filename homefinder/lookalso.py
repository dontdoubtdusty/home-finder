"""When each site on the "Look here too" page was last opened (data/sites.json).

The app only opens these sites for a person to read; it never fetches them.
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict

SITES = ("virginia_housing", "vt_offcampus", "zillow", "apartments", "craigslist", "facebook")


def load(path: Path) -> Dict[str, str]:
    """Site name to the time it was last opened; a damaged file only loses those times."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return {k: v for k, v in data.items() if k in SITES and isinstance(v, str)}
    except (OSError, ValueError, AttributeError):
        return {}


def mark(path: Path, site: Any) -> Dict[str, str]:
    """Remember that a site was opened just now."""
    if site not in SITES:
        raise ValueError("Unknown site")
    opened = dict(load(path), **{site: datetime.now().isoformat(timespec="seconds")})
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(opened, indent=1), encoding="utf-8")
    tmp.replace(path)
    return opened
