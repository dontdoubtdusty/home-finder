# Decisions

- 2026-12-24 A search asks RentCast only for the bedroom counts chosen in Settings (owner: "Yes"), instead of a smaller radius (loses Radford and Blacksburg edges) or a second page (about 60 requests a month, over the free 50).
- 2026-12-24 Mobile homes and trailers are welcome (owner: "You can also include mobile homes/trailers"). They are not filtered out, but RentCast lists none within 20 miles, so they would come from other sites through `imports/`.
- 2026-12-27 First batch from the rental app research: more places to look at, and the real monthly cost (owner picked "1 + 4"). Search area back to 20 miles. RentCast had nothing new there: only one studio or one-bedroom between 10 and 20 miles since November (Floyd), so a wider radius is not the way to more places.
- 2026-12-27 "Almost" list: homes up to $100 over the max rent, and a pop-up when one drops into it. Homes over 90 days old stay, get no points for age and say "call first" (hiding them past a year was turned down).
- 2026-12-27 The max rent means rent alone. Real monthly cost is shown beside it as a guess, and changes the ranking only once real numbers are typed in for a home.
- 2026-12-27 "Look here too" links: Virginia Housing Search, Virginia Tech off-campus, Zillow, Apartments.com, Craigslist, Facebook. The app only opens them; it never reads them.
- 2026-12-27 The budget form (income, bills, savings, move-in cost) is removed. Owner: "The whole income input thing isn't working either just give us one number to use as a search item." It ran without errors; it asked for too much and reopened at every start. Do not bring back a form that asks for income to set the max rent.
- 2026-12-27 Look: clay pictures and one clay tile set instead of emojis (Clay picked over Sticker and Storybook), headings in Grandstander (over Baloo, Fredoka and Quicksand), small text in Nunito. Tiny signs (sound, check, cross) are plain line icons.
