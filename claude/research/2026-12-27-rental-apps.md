# Rental apps research: what to improve in Bebe's Home Search (2026-12-27)

Three topics, picked by Claude after reading what the app does now:
1. What the big rental apps do well, and what renters complain about.
2. Getting more listings without breaking site rules.
3. Telling real deals from dead, fake or fee-padded listings.

This repo is public, so budget, addresses and other private search details are left out here on purpose. They are in
`data/settings.json` and `data/homefinder.db` (git-ignored).

## The answer first
- **The app is short on listings, not on features.** One source (RentCast), 51 active places, 2 that fit. Very few of the
  51 are inside the budget at all, before any other filter. A nicer screen will not change that. More sources, a wider
  area or a slightly higher budget will.
- **The app rewards old listings, and some look dead or permanent.** "Long on market" adds points.
- **A place found elsewhere has no easy way in.** Phone sync is off (`firebase.enabled: false`) and the desktop app
  cannot add, save, hide or note a place. That leaves a hand-written CSV.
- **What the big apps have that we lack and can copy:** total monthly cost, and saved places. From Fredy (a free
  self-hosted finder for Europe): travel time and scam warnings.

## What our own data says (read 2026-12-27)
- 51 active listings: 44 one-bedrooms, 7 studios (only the chosen sizes are asked for). 39 apartments, 9 houses,
  2 townhouses, 1 condo.
- 20 of 51 have been listed over 90 days, 10 over a year. Half are over 54 days. For scale, Hemlane (a landlord service)
  gives 25 days for September 2026, nationwide.
- All 10 over a year old were seen online by RentCast the same day, and 9 of the 10 show no agent. Two explanations fit:
  a building that always advertises, or a page nobody takes down. The data cannot tell which, so the fix is "call first",
  not "hide".
- One of the 2 current matches is among those 10.
- `scoring.py` gives 2 to 6 points for age. In the 10 highest scores, 8 are over 30 days old and one is 723 days.
- 11 of 51 have too few similar homes within a mile for a market comparison.
- RentCast gives no pets, amenities, photos or link. So pets, parking and air conditioning are unknown on every
  listing, and both matches carry "pets?" and "amenities?".
- An agent or office contact exists on 5 of 51. The app stores it but does not show it.

## Topic 1: the big apps
- **Total price.** Zillow: "the rental cost shown includes the base monthly rent plus any required monthly fees", but only
  "when a housing provider supplies complete fee data and turns on the feature" [1].
- **Zillow Rentals** lists alerts for new matches, search boundaries drawn on a map, search by closeness to work,
  filters for laundry, parking and pets, deposits and fees, and comparison with similar rentals [2]. We have the last
  one, alerts, and a radius.
- **Zumper** sells itself on vetted listings, real-time alerts and tour requests [3].
- **Portable applications.** Zillow lets renters apply once across several listings, and says this saves "$30-$75 per
  application" [1]. We cannot copy that, but we can count application fees.
- **How renters really search:** the typical recent renter submitted two applications; the median application fee was $50,
  and 73% paid one in 2025 [4]. So tracking who was called, toured and applied to is worth more than more filters.
- **Complaints:** ConsumerAffairs lists "Inaccurate listings and pricing" as a con of Apartments.com, and reviewers there
  describe scams [5]. These are self-selected reviews: they show what goes wrong, not how often.

## Topic 2: more listings, within the rules
| Source | What we found | Fit |
|---|---|---|
| Zillow | Terms ban "automated queries (including screen and database scraping...)" and allow copying only "without the aid of any automated processes" for personal use [6]. | Link to it; add by hand. |
| Craigslist | Terms ban collecting content by "robots, spiders, scripts, scrapers, crawlers, or any automated or manual equivalent (e.g., by hand)" [7]. | Link only. Our README suggests Craigslist for CSV import: reword it. |
| Apartments.com | Terms page refused our reader (403). NOT READ. | Link to it until read. |
| Facebook Marketplace | Not researched. | Link only. |
| offcampus.vt.edu | The site refused our reader (403). Search results show several hundred listings, by the room as well as whole places, some snapshots old. | Strong lead for local places; open it by hand. |
| VirginiaHousingSearch.com | Free, sponsored by Virginia Housing; phone help Mon-Fri 9-8 at 877-428-8844 [8]. | Best new link for low rents. |
| MHVillage | Lists local mobile home parks; the search summary showed 0 for rent. Not opened. | Weak; calling parks is better. |
| RentCast, wider area | Asking only for studios and one-bedrooms brought a search from 500 (cut off) to about 50, so 20 miles probably fits now. | Free and quick. One search tells. |
| RentCast, paid | $74 a month for 1,000 requests, or $0.20 per extra request [9]. More requests do not mean more listings. | No. |

**Alert emails.** Zillow and others email new matches. The app could read those emails, which needs no visit to the site.
Weak points:
- No real alert email was looked at, so what is inside (full address? price? link?) is unknown.
- Zillow's "without the aid of any automated processes" could be read to cover this. A grey area, not a clear yes.
- It breaks whenever a site changes its email layout.
- Google says app passwords "aren't recommended" [10], and one would open a whole mailbox. Use a separate mail account.
Test before building: sign up for alerts by hand, collect about 5 real emails per site, then decide.

## Topic 3: real deals
- **Scams.** AARP: below-market rent is "the biggest red flag", then ads that disagree with each other, and payment
  demanded before a viewing [11]. Our "Below market" tag praises the same thing, so once listings come in from other
  sites it needs a caution beside it.
- **Do not warn on price alone.** Fredy: "A cheap flat is not a scam... the price alone can never flag a listing, it needs
  something in the text to agree with it." It adds weights for signs such as money transfer services (3), a landlord
  abroad (2), no viewing (2) and 40% or more under the local median (2), and warns at 3. The person's verdict always wins
  [12]. A good pattern to follow. RentCast has no ad text, so it only works on places added from other sites.
- **Virginia law on costs** (Residential Landlord and Tenant Act; read on the state's own site):
  - Application fee: at most $50, or $32 for public or HUD-regulated housing, plus the real cost of background and credit
    checks [13]. This version runs until July 1, 2027; the next one was not read.
  - Security deposit: at most two months' rent [14].
  - The lease must list all charges from its first page: deposit, rent, one-time charges [15].
  - The Act has exemptions that were not checked, so word these in the app as "ask about it".

## Feature ideas for the QnA, in Claude's order
Small means part of a session, medium about one, large more than one.
1. **Fix the ranking of old listings** [small]: no points for age past about 90 days; show "listed 640 days: call first".
2. **"Almost" places** [small]: a separate short list just over budget, and a pop-up when one drops into it.
3. **Wider area** [tiny]: 10 back to 20 miles. This is the open reminder; there is room now.
4. **"Look here too" page** [small]: one button per site above, plus when each was last checked.
5. **Add and track places on the PC** [medium]: add a place by hand, then save, hide, note, and mark called, toured,
   applied or turned down. Pets, parking and air conditioning get filled in after a call and replace the "?".
6. **Call sheet** [small, goes with 5]: what to ask, with the unknowns for that place first.
7. **Real monthly cost** [medium]: rent + utilities + pet rent + fees, ranked on that. Step 1 already holds a utilities
   estimate.
8. **Scam and fee check** [medium, after 5]: Fredy's weights on pasted ad text, and the Virginia limits.
9. **Drive time instead of straight-line miles** [medium]: needs an outside route service, which would see the search
   point. No service was picked or checked.
10. **Alert emails** [large, uncertain]: only after the 5-email test.
Not worth it: scraping (terms), a paid RentCast plan, 3D tours, one-time applications.

**Suggested first batch: 1, 2, 3 and 4, then 5 with 6.** The first four are cheap and deal with the shortage of listings.
Number 5 is what makes the other sites usable, and 8 depends on it.

## Sources
Read directly:
1. https://www.zillowgroup.com/news/zillow-innovation-2025
2. https://apps.apple.com/us/app/zillow-rentals/id538946076 (older store page)
3. https://apps.apple.com/us/app/zumper-apartment-finder/id678683201
4. https://www.zillow.com/research/renters-housing-trends-report-2025-35647
5. https://www.consumeraffairs.com/homeowners/apartments.html
6. https://www.zillow.com/z/corp/terms/
7. https://www.craigslist.org/about/terms.of.use
8. https://p-www.virginiahousing.com/individuals-families/housing-essentials/rental-search-assistance
9. https://www.rentcast.io/api
10. https://support.google.com/mail/answer/185833
11. https://www.aarp.org/money/scams-fraud/apartment-rental-ads/ (2024)
12. https://github.com/orangecoding/fredy/blob/master/doc/scam-detection.md
13. https://law.lis.virginia.gov/vacode/title55.1/chapter12/section55.1-1203/
14. https://law.lis.virginia.gov/vacode/title55.1/chapter12/section55.1-1226/
15. https://law.lis.virginia.gov/vacode/title55.1/chapter12/section55.1-1204.1/
- Also: Hemlane September 2026 report (https://www.hemlane.com/resources/september-2026-rental-market-report/), Fredy's
  README and `doc/travel-time.md`, RentCast API docs. Fredy covers European sites and its license has extra conditions:
  borrow the ideas, not the code.

## Not checked
- The FTC's scam report (December 2025) would not open. Search summary only: about $65 million lost since 2020, and about
  half of recent reports began with a fake Facebook ad. An unread lead.
- HUD Fair Market Rents, a possible second yardstick for "is this cheap", came back empty.
- Apartments.com terms, Facebook, offcampus.vt.edu and MHVillage pages; no local property managers were found.
- None of the apps was used hands-on. Their features come from their own pages.
