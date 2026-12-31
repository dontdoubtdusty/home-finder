# Session log

## Open reminders
- None.

## Sessions
| # | Date | Version | Done | Next |
|---|---|---|---|---|
| 1 | 2026-12-17 | 0.1.0 | Session log started (owner: every project and folder keeps its own, temporary ones too). Earlier sessions are in the root `claude/session-log.md` and its archive. | - |
| 2 | 2026-12-23 | 0.2.0 | Checked the daily search: no changes in the two matches. Searches were hitting the 500-listing limit, so listings that disappear went unnoticed; owner set the saved radius from 20 to 10 miles (485 of today's listings are inside it, so it is tight). No code changed. | Look at the next 9:00 search in data/daily.log: under 500 is fine; 'hit max_pages=1' means the radius must be smaller. |
| 3 | 2026-12-24 | 0.2.1 | The 9:00 search was cut off at 500 again at 10 miles. Now only the chosen bedroom counts are asked for (`bedrooms=0\|1`): 49 listings, not cut off, same two matches. Owner: mobile homes may be included; they are not excluded, but RentCast has none within 20 miles (any size, one test request), so they need other sites. 10 of 45 requests used. | Owner decides whether the radius goes back to 20 miles (there is room now). |
| 4 | 2026-12-26 | 0.3.0 | Owner: a reader-friendly daily log on the desktop. New `homefinder/diary.py`; the daily search writes `home-search.txt` (repeat checks with nothing to say are left out). History since 2026-11-21 filled in once from app.log and daily.log. 57 tests OK. | Check that the 9:00 entry on 2026-12-27 appeared. |
| 5 | 2026-12-27 | 0.3.0 | Research on other rental apps, more sources and trustworthy deals (claude/research/2026-12-27-rental-apps.md): the app is short on listings, not features, and rewards very old ones. Task board added. No code changed. | New session: QnA with the owner on the ten ideas, then build the picks (claude/next-session.md). |
| 6 | 2026-12-27 | 0.5.0 | 0.4.0 and 0.5.0 after the QnA: Almost list, real monthly cost, Look here too, call first past 90 days, 20-mile search (nothing new there), one max rent box instead of the budget form, clay art and tiles (Gemini, $1.06), Grandstander font, README for users, developer notes. 65 tests OK, exe built and clicked through on a copy of the data. | Owner does the checks on the board; two older faults are under Up next. |
| 7 | 2026-12-27 | 0.5.0 | Made a one-off picture of the app to show Bebe, from a copy of the data; deleted afterwards at the owner's word. No code changed. Lesson added on map screenshots. | Owner does the checks on the board. |
| 8 | 2026-12-31 | 0.5.0 | First checkup (`claude/checkup.md`), on a copy of the data: 65 tests OK, no errors, starts in 0.4 s. | Owner does the checks on the board. |
| 9 | 2026-12-31 | 0.5.0 | 0.4.0 and 0.5.0 looked through for private details before committing: the screenshot is made-up data, no key or search point in any file. 65 tests OK. tests/test_costs.py waits for the owner. | Owner: decide on test_costs.py, then the checks on the board. |
| 10 | 2026-12-31 | 0.5.0 | tests/test_costs.py added: monthly cost, Almost list, old listings and the other rental sites. 65 tests OK. | Owner does the checks on the board. |
| 11 | 2026-12-31 | 0.5.1 | Sound choice and household size kept in `data/prefs.json` (the browser forgot them: new address every start); the map circle is redrawn when the area changes. 67 tests OK; checked in a hidden Edge on made-up data, with a restart. Exe rebuilt, not opened. | Owner does the checks on the board. |
