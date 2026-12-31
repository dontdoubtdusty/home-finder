"""Turns the painted pictures into the app's art: dashboard/art/*.webp.

    py claude/art/build-tiles.py [--sheet preview.png]

Takes the newest picture of each item in claude/candidates (git-ignored), in the order of clay-style.json,
and packs them into one tile sheet, six across. The order is also the order of TILES in dashboard/index.html.
"""
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
CAND, OUT = ROOT / "claude" / "candidates", ROOT / "dashboard" / "art"
CELL, ACROSS = 128, 6


def newest(name):
    files = sorted((CAND / name).glob("*.png"), key=lambda p: p.stat().st_mtime)
    return files[-1] if files else None


def cut(path, size):
    """Trim the empty edges and fit the picture into a square with a small margin."""
    im = Image.open(path).convert("RGBA")
    alpha = im.getchannel("A").point(lambda v: 0 if v < 16 else v)  # clear pixels can hold junk color
    im.putalpha(alpha)
    im = im.crop(alpha.getbbox())
    im.thumbnail((size - 6, size - 6), Image.LANCZOS)
    cell = Image.new("RGBA", (size, size))
    cell.alpha_composite(im, ((size - im.width) // 2, (size - im.height) // 2))
    return cell


names = list(json.loads((ROOT / "claude" / "clay-style.json").read_text(encoding="utf-8"))["items"])
sheet = Image.new("RGBA", (CELL * ACROSS, CELL * -(-len(names) // ACROSS)))
missing = []
for i, name in enumerate(names):
    src = newest(name)
    if src is None:
        missing.append(name)
        continue
    sheet.alpha_composite(cut(src, CELL), (i % ACROSS * CELL, i // ACROSS * CELL))
OUT.mkdir(exist_ok=True)
sheet.save(OUT / "tiles.webp", quality=90)
cut(newest("clay-house"), 360).save(OUT / "home.webp", quality=88)
if newest("mailbox"):
    cut(newest("mailbox"), 320).save(OUT / "mailbox.webp", quality=88)
scene = Image.open(newest("clay-scene")).convert("RGB")
scene.thumbnail((2000, 900), Image.LANCZOS)
scene.save(OUT / "scene.webp", quality=82)

if "--sheet" in sys.argv:  # every tile at the sizes the app uses, on both backgrounds
    view = Image.new("RGB", (len(names) // 2 * 100, 720), "#ffffff")
    for i, name in enumerate(names):
        tile = sheet.crop((i % ACROSS * CELL, i // ACROSS * CELL, i % ACROSS * CELL + CELL, i // ACROSS * CELL + CELL))
        x, y0 = i % (len(names) // 2) * 100, i // (len(names) // 2) * 360
        for bg, dy in (("#ffffff", 0), ("#2a1d23", 180)):
            view.paste(Image.new("RGB", (100, 180), bg), (x, y0 + dy))
            for size, dx, top in ((92, 4, 6), (36, 6, 112), (24, 56, 118)):
                small = tile.resize((size, size), Image.LANCZOS)
                view.paste(small, (x + dx, y0 + dy + top), small)
    view.save(sys.argv[sys.argv.index("--sheet") + 1])
print("Missing:", ", ".join(missing) or "none")
