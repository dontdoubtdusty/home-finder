# Developer notes

How Bebe's Home Search works and is run. The README is for users only (`GitHub/claude/readme-format.md`).

## Parts
- `homefinder/`: Python collector, scoring, alerts, desktop server (`desktop.py`). SQLite in `data/`.
- `dashboard/index.html`: the whole screen. `dashboard/art/` clay pictures, `dashboard/fonts/` Grandstander (headings) and
  Nunito. The desktop server wants the launch token on every request, pictures and fonts included.
- `app/`, `firebase/`, `SETUP.md`: the optional phone app (sync is off).
- `data/` (git-ignored, private): `settings.json` (Search screen and Max rent, wins over `config.yaml`), `costs.json`
  (real monthly costs), `sites.json` (Look here too), `alert_state.json`, `daily.log`, `changes/`.

## Commands
```
py -m unittest discover -s tests -t .                          tests
powershell -ExecutionPolicy Bypass -File desktop\build.ps1     builds the exe into the repo root
py -m homefinder run | report | top -n 20 | usage | daily      search / re-rank only / list / requests used / daily job
py -m homefinder sync | allow EMAIL | disallow EMAIL | allowed     phone app
powershell -ExecutionPolicy Bypass -File scripts\schedule-daily.ps1 [-At 18:00] [-Remove]
```
The scheduled daily search runs from this source, not from the exe. `HOMEFINDER_ROOT` (another data folder) and
`HOMEFINDER_HEADLESS=1` (no window) let the real app be tested on a copy of the data.

## Scoring
Percent below similar homes nearby + percent dropped + up to 6 points for 21 to 90 days listed (nothing after 90, flag
`old`) + savings across sites + preferred amenities + how much cheaper a home's real monthly costs are than the guesses,
in percent of its rent. Homes nobody called yet use the guesses, so their order does not change.
"Almost" = fits everything, but at most `almost_over` dollars above the max rent.

## Adding homes by hand
Drop a CSV into `imports/` (columns in `templates/import_template.csv`; only `price` and `address` or `url` are needed).
Lists in a cell are split with `;`, blank means unknown, `none` means none. A newer row with a later `observed_date`
records a price change. Not for Craigslist: its terms forbid copying listings even by hand. New automatic sources go in
`homefinder/sources/`, only where a site allows it.

## Clay art
Painted with the image kit. `claude/clay-style.json` holds the style and one line per tile, `claude/art/clay-anchor.png`
is the picture every new one is matched to, candidates go in `claude/candidates/` (git-ignored).
```
node ../claude/kit/imagegen/imagegen.js set claude/clay-style.json <item> --out claude/candidates --cap 2
py claude/art/build-tiles.py --sheet preview.png
```
A new tile goes at the end of the style file and of `TILES` in `dashboard/index.html`: the order is the position on the sheet.
