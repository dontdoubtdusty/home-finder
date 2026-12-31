"""Real monthly cost: rent plus utilities, pet rent and other monthly fees.

Listings never state these, so every place starts from the same estimates. After a
call the real numbers can be typed in for one place, and only those change its rank.

Saved to data/costs.json (git-ignored, never synced to the phone).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Optional

FIELDS = ("utilities", "pet_rent", "fees")
UTILITIES_GUESS = 150
PET_RENT_GUESS = 25    # per kind of pet picked in Search


class CostError(ValueError):
    pass


def _amount(v: Any, name: str) -> Optional[float]:
    """A monthly amount, or None when left blank (not known yet)."""
    if v is None or v == "":
        return None
    try:
        x = float(v)
    except (TypeError, ValueError):
        raise CostError(f"{name} must be a number")
    if not 0 <= x <= 5000:
        raise CostError(f"{name} must be between 0 and 5,000")
    return x


def _clean(raw: Any) -> Dict[str, float]:
    """Only the filled-in amounts of one place or of the estimates."""
    if not isinstance(raw, dict):
        raise CostError("Costs must be an object")
    amounts = {k: _amount(raw.get(k), k.replace("_", " ").capitalize()) for k in FIELDS}
    return {k: v for k, v in amounts.items() if v is not None}


def _path(cfg: Dict[str, Any]) -> Path:
    return Path(cfg["settings_file"]).parent / "costs.json"


def _stored(cfg: Dict[str, Any]) -> Dict[str, Any]:
    """The saved file; missing means empty, damaged is an error so it is never overwritten."""
    path = _path(cfg)
    if not path.exists():
        return {"estimates": {}, "places": {}}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return {"estimates": _clean(data.get("estimates") or {}),
                "places": {str(k): _clean(v) for k, v in (data.get("places") or {}).items()}}
    except (ValueError, AttributeError) as exc:
        raise CostError(f"Could not read {path}: {exc}")


def load(cfg: Dict[str, Any]) -> Dict[str, Any]:
    """Estimates (with the gaps filled) and the real numbers per place."""
    data = _stored(cfg)
    guesses = {"utilities": UTILITIES_GUESS, "fees": 0,
               "pet_rent": PET_RENT_GUESS * len(cfg["filters"].get("pets") or [])}
    estimates = {**guesses, **data["estimates"]}
    return {"estimates": estimates, "places": data["places"]}


def save(cfg: Dict[str, Any], payload: Dict[str, Any]) -> None:
    """Store new estimates and/or one place's real numbers (all blank forgets the place)."""
    if not isinstance(payload, dict):
        raise CostError("Costs must be an object")
    data = _stored(cfg)
    if payload.get("estimates") is not None:
        data["estimates"].update(_clean(payload["estimates"]))
    if payload.get("id") is not None:
        place = _clean(payload.get("place") or {})
        if place:
            data["places"][str(payload["id"])] = place
        else:
            data["places"].pop(str(payload["id"]), None)
    path = _path(cfg)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=1), encoding="utf-8")
    tmp.replace(path)


def apply(l: Dict[str, Any], costs: Dict[str, Any]) -> float:
    """Add the monthly total to a listing; return its score points.

    The points are how much cheaper (or dearer) the place is than the estimates, in
    percent of its rent, so a place nobody called yet gets 0.
    """
    known = costs["places"].get(l["id"], {})
    actual = {k: known.get(k, costs["estimates"][k]) for k in FIELDS}
    l["cost"] = {"total": round(l["price"] + sum(actual.values())), "parts": actual,
                 "known": [k for k in FIELDS if k in known]}
    saved = sum(costs["estimates"].values()) - sum(actual.values())
    return saved / l["price"] * 100 if l["price"] else 0.0
