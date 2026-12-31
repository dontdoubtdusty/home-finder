# Bebe's Home Search

Finds rental homes near you and ranks them by how good a deal they are. It searches once a day by itself and pops up a
message only when something changes. It includes a map, a list of homes just over your limit, the real monthly cost of
each home, other sites worth checking, income-based housing, and the best months to move around Virginia's New River
Valley.

![The main screen: a map on the left and ranked homes on the right](docs/screenshot.png)

## Install

There is no download yet; the app runs from this folder on the owner's PC.

1. Copy `config.example.yaml` and name the copy `config.yaml`.
2. Open it in Notepad. Fill in the latitude and longitude of the place to search around (right-click a spot in Google
   Maps to copy them).
3. Get a free key at https://app.rentcast.io/app/api and put it after `api_key:`.
4. Double-click **Bebe's Home Search.exe**. It has to stay in this folder.
5. For the daily search, right-click `scripts\schedule-daily.ps1` and pick **Run with PowerShell**.

Updates: a new version replaces the exe in this folder.

Uninstall: delete this folder and `%LOCALAPPDATA%\BebesHomeSearch`. Your searches, prices and notes are in `data`.

## Usage

Type the most you want to pay in **Max rent** and press Enter. **Search** holds everything else: bedrooms, pets,
must-haves and the area. **Find new listings** looks again right away. Everything you change is saved.

- **Almost** (under your matches): homes just over your max rent. A pop-up tells you if one drops into your budget.
- **Add real numbers** (on a home): type in the utilities, pet rent and fees after a call, and the home is ranked again.
- **Look here too**: six other rental sites to check by hand, with the day you last opened each one.
- **Call first**: the home has been listed for over 90 days, so it may already be gone.

The daily search also keeps a plain diary, `home-search.txt`, on your desktop. A phone version is optional: see
[SETUP.md](SETUP.md).

## Known limits

- Windows only, and it needs the internet.
- Homes come from RentCast, which misses many private landlords and never says whether pets, parking or A/C are included.
- The free RentCast plan allows 50 searches a month; the app stops at 45 on purpose.
- Other rental sites don't allow automatic collecting, so the app only opens them for you.
- The local pages (when to move, income-based housing) cover Christiansburg, Blacksburg and Radford only.
