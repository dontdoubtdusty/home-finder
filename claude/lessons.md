# Lessons

- 2026-12-23: suggested a smaller search radius to get under RentCast's 500-listing page limit without counting listings by distance first; most are close in, so it barely helped and took two rounds. Rule: before suggesting a radius, count stored listings by distance. A search that returns exactly 500 is cut off, and the app then marks nothing as no longer listed.
- 2026-12-27: a headless Edge screenshot of the app left grey bands on the map, and it took four tries: the window starts shorter than the photo, so the map never loads its edges. Rule: on a copy of the app, replace `100vh` / `100dvh` in `dashboard/index.html` with a fixed height and photograph with a taller `--window-size`; a wrapper iframe only catches the opening screen.
