"""Daily pop-up: what is new or changed among the listings that match your search.

The comparison is against the last pop-up that was actually shown (kept in
data/alert_state.json), so a failed pop-up or a day with the PC off loses nothing.
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple
from urllib.parse import quote_plus

FAILING_DAYS = 3  # send a warning after this many days without a successful search


def load_state(path: Path) -> Optional[Dict[str, Any]]:
    """The last reported state, or None before the first pop-up."""
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def save_state(path: Path, state: Dict[str, Any]) -> None:
    """Write through a temporary file so a crash can't leave half a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=1), encoding="utf-8")
    tmp.replace(path)


def title(l: Dict[str, Any]) -> str:
    """Address with unit and city, for one line of the message."""
    return ", ".join(str(x) for x in (l.get("address"), l.get("unit"), l.get("city")) if x) \
        or "Address not given"


def snapshot(scored: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """The matching listings, reduced to what the next comparison needs."""
    return {l["id"]: {"price": l["price"], "title": title(l)}
            for l in scored if l["passes_filters"]}


def over_prices(scored: List[Dict[str, Any]]) -> Dict[str, float]:
    """Prices of the places over budget, so a later drop into it can be told apart from "new"."""
    return {l["id"]: l["price"] for l in scored if l.get("over_budget")}


def compare(old: Dict[str, Dict[str, Any]], scored: List[Dict[str, Any]],
            active_ids: Set[str], old_over: Optional[Dict[str, float]] = None) -> Dict[str, List[Tuple[Dict[str, Any], Any]]]:
    """Sort the differences into dropped into budget, new, price changed and gone.

    A listing that left the matches only because the search settings changed is
    not reported.
    """
    out: Dict[str, List[Tuple[Dict[str, Any], Any]]] = {"dropped": [], "new": [], "price": [], "gone": []}
    by_id = {l["id"]: l for l in scored}
    for l in scored:
        if l["passes_filters"] and l["id"] not in old:
            was_price = (old_over or {}).get(l["id"])
            if was_price is not None and l["price"] < was_price:
                out["dropped"].append((l, was_price))
            else:
                out["new"].append((l, None))
    for id_, was in old.items():
        now = by_id.get(id_)
        if id_ not in active_ids:
            out["gone"].append((was, None))
        elif now is not None and now["price"] != was["price"]:
            out["price"].append((now, was["price"]))
    return out


def _num(value: Any) -> str:
    return "?" if value is None else f"{value:g}"


def describe(l: Dict[str, Any], old_price: Optional[float] = None) -> str:
    """One listing as a few lines of plain text."""
    price = f"${l['price']:,.0f}/month"
    if old_price is not None:
        word = "down" if l["price"] < old_price else "up"
        price += f" ({word} from ${old_price:,.0f})"
    beds = "Studio" if l.get("beds") == 0 else f"{_num(l.get('beds'))} bed"
    facts = [price, beds, f"{_num(l.get('baths'))} bath"]
    if l.get("distance_miles") is not None:
        facts.append(f"{l['distance_miles']:.1f} miles away")
    lines = [title(l), "  " + ", ".join(facts)]
    if not l["passes_filters"]:
        lines.append("  No longer matches your search")
    if "old" in l.get("flags", []):
        lines.append(f"  Listed {l['days_on_market']} days: call first, it may be gone")
    if l.get("unknown"):
        lines.append("  Not stated, ask about: " + ", ".join(l["unknown"]))
    link = l.get("url") or "https://www.google.com/search?q=" + quote_plus(f"{title(l)} {l.get('state') or ''} rent")
    lines.append("  " + link)
    return "\n".join(lines)


def compose(changes: Dict[str, List[Tuple[Dict[str, Any], Any]]],
            first: bool) -> Optional[Tuple[str, str]]:
    """(subject, body), or None when there is nothing to say."""
    new, price, gone, dropped = (changes[k] for k in ("new", "price", "gone", "dropped"))
    if first:
        body = ["Daily home search is on. You'll get a pop-up only when something changes.",
                f"Matching your search right now: {len(new)}"]
        body += [describe(l) for l, _ in new]
        return "Home search: daily search is on", "\n\n".join(body) + "\n"
    if not (new or price or gone or dropped):
        return None
    parts, body = [], []
    if dropped:
        parts.append(f"{len(dropped)} dropped into your budget")
        body += ["NOW IN YOUR BUDGET"] + [describe(l, was) for l, was in dropped]
    if new:
        parts.append(f"{len(new)} new")
        body += ["NEW"] + [describe(l) for l, _ in new]
    if price:
        parts.append(f"{len(price)} price change" + ("s" if len(price) > 1 else ""))
        body += ["PRICE CHANGED"] + [describe(l, was) for l, was in price]
    if gone:
        parts.append(f"{len(gone)} gone")
        body += ["NO LONGER LISTED"] + [f"{g['title']} (was ${g['price']:,.0f})" for g, _ in gone]
    return "Home search: " + ", ".join(parts), "\n\n".join(body) + "\n"


def run_alerts(state_path: Path, scored: List[Dict[str, Any]], active_ids: Set[str],
               last_search: Optional[str], send, today: Optional[str] = None) -> Optional[str]:
    """Send whatever is due and remember it. Returns the subject sent, if any.

    ``send(subject, body)`` must raise if the message was not shown.
    """
    today = today or date.today().isoformat()
    state = load_state(state_path)
    changes = compare((state or {}).get("listings", {}), scored, active_ids, (state or {}).get("over"))
    mail = compose(changes, state is None)
    now = {"listings": snapshot(scored), "over": over_prices(scored)}
    if mail:
        send(*mail)
    warned = (state or {}).get("warned_for")
    save_state(state_path, dict(now, warned_for=warned))

    # Silence should mean "no changes", so say so when searches have been failing.
    if last_search and warned != last_search:
        days = (date.fromisoformat(today) - date.fromisoformat(last_search[:10])).days
        if days >= FAILING_DAYS:
            subject = "Home search: searches are not working"
            send(subject, f"The last successful RentCast search was {last_search}, {days} days ago.\n"
                          "Details are in data/daily.log in the home-finder folder.\n")
            save_state(state_path, dict(now, warned_for=last_search))
            return mail[0] if mail else subject
    return mail[0] if mail else None
