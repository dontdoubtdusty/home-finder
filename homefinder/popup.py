"""Show a Windows pop-up (toast notification) that opens a page with the details."""
from __future__ import annotations

import os
import re
import subprocess
from datetime import datetime
from html import escape
from pathlib import Path
from typing import List

HEADINGS = ("NOW IN YOUR BUDGET", "NEW", "PRICE CHANGED", "NO LONGER LISTED")
ICON = Path(__file__).resolve().parent.parent / "desktop" / "icon.png"


class PopupError(Exception):
    pass


def page_html(subject: str, body: str) -> str:
    """The full list of changes as a small standalone page."""
    out: List[str] = []
    for block in body.strip().split("\n\n"):
        if block in HEADINGS:
            out.append(f"<h2>{escape(block.capitalize())}</h2>")
            continue
        text = re.sub(r"(https?://\S+)", r'<a href="\1">Look it up</a>', escape(block))
        out.append("<p>" + text.replace("\n", "<br>") + "</p>")
    return (
        '<!DOCTYPE html><html lang="en"><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width">'
        f"<title>{escape(subject)}</title><style>"
        "body{font:16px/1.5 'Segoe UI',sans-serif;max-width:640px;margin:32px auto;padding:0 16px;"
        "background:#fff5f8;color:#4a2030}h1{font-size:24px}h2{font-size:18px;margin-top:28px}"
        "p{background:#fff;border:1px solid #f3c6d5;border-radius:10px;padding:12px 16px}"
        "a{color:#b3123f}</style>"
        f"<h1>{escape(subject)}</h1>{''.join(out)}"
        f"<small>{datetime.now():%B %d, %Y}</small></html>"
    )


def toast_xml(subject: str, body: str, link: str) -> str:
    """Notification with the first two listings; it stays up until dismissed."""
    lines = []
    for block in body.strip().split("\n\n"):
        if block in HEADINGS:
            continue
        rows = block.split("\n")
        lines.append(rows[0] + (": " + rows[1].strip().split(", ")[0] if len(rows) > 1 else ""))
    texts = "".join(f"<text>{escape(t)}</text>" for t in [subject] + lines[:2])
    href = escape(link)
    return (
        f'<toast scenario="reminder" activationType="protocol" launch="{href}">'
        f'<visual><binding template="ToastGeneric">{texts}</binding></visual><actions>'
        f'<action content="See details" activationType="protocol" arguments="{href}"/>'
        '<action content="Dismiss" activationType="system" arguments="dismiss"/>'
        "</actions></toast>"
    )


def show(folder: Path, subject: str, body: str) -> None:
    """Write the details page into ``folder`` and pop up a notification linking to it."""
    folder.mkdir(parents=True, exist_ok=True)
    page = folder / f"{datetime.now():%Y-%m-%d-%H%M%S-%f}.html"
    page.write_text(page_html(subject, body), encoding="utf-8")
    env = dict(os.environ, HF_TOAST_XML=toast_xml(subject, body, page.resolve().as_uri()),
               HF_TOAST_ICON=str(ICON))
    try:
        done = subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
             "-File", str(Path(__file__).with_name("toast.ps1"))],
            env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace",
            timeout=60, creationflags=subprocess.CREATE_NO_WINDOW)
        error = done.stderr.strip() if done.returncode else ""
        failed = done.returncode != 0
    except (OSError, subprocess.TimeoutExpired) as exc:
        failed, error = True, str(exc)
    if failed:
        page.unlink()
        raise PopupError(f"Pop-up could not be shown: {error}")
