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
