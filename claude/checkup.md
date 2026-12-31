# Checkup results

Procedure: root `claude/checkup.md`. Newest log row last. Run on a copy of the data (`HOMEFINDER_ROOT`, `HOMEFINDER_HEADLESS=1`).

## Baseline (2026-12-31, 0.5.0, first checkup)
| Number | Value | How |
|---|---|---|
| Code | 5,988 lines with tests; biggest `dashboard/index.html` 1,625, `app/app.js` 557, `desktop.py` 420, `__main__.py` 257 | `wc -l` |
| The app | `Bebe's Home Search.exe` 20 MB, built with 0.5.0 | file size |
| Folders | `claude/candidates` 75 MB and `build` 47 MB (both ignored by git), `data` 2.8 MB, `docs` 0.7 MB, `dashboard` 0.6 MB, `.git` 0.7 MB | `du` |
| Tests | 65 of 65 pass, 6.4 s | `py -m unittest` in a scratch copy |
| Functions nothing calls | 0 | script |
| Copied blocks of 8 lines or more | 0 | script |
| Keys in tracked files | none found (`config.yaml` is ignored) | search |
| Start-up | the server answers after about 0.4 s | from source, no window |
| Screen load | 167 and 598 ms, 529 KB; the very first load took over 1.8 s | headless Edge |
| Errors in the browser | 0; no sideways scroll at 390 px | headless Edge |
| Idle frames | avg 17.6 ms, p99 16.8, worst 183.8 (one, just after loading) | 180 frames |
| Scoring all homes again | 0.45 to 0.62 s for 54 homes in the area | `report`, 3 runs |
| Memory | 2.1 MB JS heap | headless Edge |

Not checked: the exe itself, a live RentCast search (it uses up the monthly requests), the phone app, sync.

## Open list (ranked)
1. The map code (Leaflet) comes from cdnjs.cloudflare.com on every start, so without internet there is no map. Keep a copy in
   `dashboard/`, as the fonts already are.
2. `home-search.txt` (`diary.py`) is written straight over the old file; a crash at that moment loses the diary. The other files are
   written beside it and then swapped in: do the same.
3. The two older faults on the board (sound choice forgotten, old search circle on the map).
4. `claude/candidates` (75 MB of unpicked art) and `build` (47 MB) can be deleted when the owner says so.

## Log
| Date | Version | Parts | Fixed | Worst finding |
|---|---|---|---|---|
| 2026-12-31 | 0.5.0 | bloat, health, speed | nothing needed | No map without internet |
