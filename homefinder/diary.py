"""Plain-language diary of the daily search: home-search.txt on the desktop."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .alerts import title
from .popup import HEADINGS

FILE_NAME = "home-search.txt"
HEADER = "BEBE'S HOME SEARCH\nWhat the daily search did, newest day first.\n"


def desktop_file() -> Path:
    """The diary's place on the desktop, asking Windows where the desktop is."""
    import ctypes
    buf = ctypes.create_unicode_buffer(260)
    if ctypes.windll.shell32.SHGetFolderPathW(None, 0x10, None, 0, buf) == 0 and buf.value:
        return Path(buf.value) / FILE_NAME
    return Path.home() / "Desktop" / FILE_NAME


def _places(n: int) -> str:
    return "1 place" if n == 1 else f"{n} places"


def search_lines(found: int, new: int, gone: int) -> List[str]:
    """What a search that worked came back with."""
    text = f"Searched for rentals and found {_places(found)}."
    if new or gone:
        text += f" Since the last search, {new or 'none'} showed up and {gone or 'none'} went away."
    else:
        text += " Nothing was added or taken down since the last search."
    return [text]


def match_lines(scored: List[Dict[str, Any]]) -> List[str]:
    """The places that fit the search settings right now."""
    fits = [l for l in scored if l["passes_filters"]]
    if not fits:
        return ["Nothing fits what you're looking for right now."]
    verb = "fits" if len(fits) == 1 else "fit"
    return [f"{_places(len(fits))} {verb} what you're looking for:"] + \
        [f"  - {title(l)}, ${l['price']:,.0f} a month" for l in fits]


def popup_lines(messages: List[Tuple[str, str]]) -> List[str]:
    """The pop-ups that were shown, with their details but without the links."""
    out: List[str] = []
    for subject, body in messages:
        out.append(f"Showed a pop-up: {subject.split(': ', 1)[-1]}.")
        label = ""
        for block in body.strip().split("\n\n"):
            if block in HEADINGS:
                label = block.capitalize() + ": "
            elif label:
                rows = [r.strip() for r in block.split("\n") if not r.strip().startswith("http")]
                out.append(f"  - {label}{', '.join(rows)}")
    return out


def has_day(path: Path, now: Optional[datetime] = None) -> bool:
    """Whether the diary already says something about today."""
    return path.exists() and _day(now or datetime.now()) in \
        path.read_text(encoding="utf-8-sig").split("\n")


def _day(now: datetime) -> str:
    return f"{now:%A, %B} {now.day}, {now.year}"


def write(path: Path, lines: List[str], now: Optional[datetime] = None) -> None:
    """Add lines under today's date, leaving everything already in the file alone."""
    now = now or datetime.now()
    text = path.read_text(encoding="utf-8-sig") if path.exists() else HEADER
    rows = text.rstrip("\n").split("\n")
    entry = [f"  {now.hour % 12 or 12}:{now:%M %p}  {lines[0]}"] + [f"           {l}" for l in lines[1:]]
    day = _day(now)
    if day in rows:
        start = end = rows.index(day) + 1
        while end < len(rows) and rows[end].strip():
            end += 1
        # The same problem every 3 hours is only worth mentioning once
        if any(r.endswith("  " + lines[0]) for r in rows[start:end]):
            return
        rows[end:end] = entry
    else:
        # Above the newest day, or at the end if the file has no days yet
        at = next((i + 1 for i, r in enumerate(rows) if not r.strip()), len(rows))
        if at == len(rows):
            rows += ["", day] + entry
        else:
            rows[at:at] = [day] + entry + [""]
    path.write_text("\n".join(rows) + "\n", encoding="utf-8-sig")
