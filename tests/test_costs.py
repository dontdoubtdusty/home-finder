import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from homefinder import __main__ as cli
from homefinder import costs, lookalso
from homefinder.cloud import push
from homefinder.db import Database
from homefinder.models import Listing
from homefinder.scoring import score_listings
from tests.test_homefinder import cfg, row


class CostsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.cfg = cfg(filters={"pets": ["bird", "rabbit"], "rent_max": 1000})
        self.cfg["settings_file"] = str(self.dir / "settings.json")

    def score(self, *rows):
        out = score_listings(list(rows), self.cfg, today="2026-11-02", costs=costs.load(self.cfg))
        return {l["id"]: l for l in out}

    def test_guesses_change_totals_but_not_scores(self):
        a, b = row("a", 900), row("b", 950)
        plain = {l["id"]: l["score"] for l in score_listings([a, b], self.cfg, today="2026-11-02")}
        got = self.score(a, b)
        self.assertEqual(got["rentcast:a"]["cost"]["total"], 900 + 150 + 50)
        self.assertEqual({k: l["score"] for k, l in got.items()}, plain)

    def test_real_numbers_rerank(self):
        costs.save(self.cfg, {"id": "rentcast:b", "place": {"utilities": 0, "pet_rent": ""}})
        got = self.score(row("a", 950), row("b", 950))
        self.assertEqual(got["rentcast:b"]["cost"], {
            "total": 1000, "parts": {"utilities": 0, "pet_rent": 50, "fees": 0}, "known": ["utilities"]})
        self.assertGreater(got["rentcast:b"]["score"], got["rentcast:a"]["score"])

    def test_blank_forgets_a_place(self):
        costs.save(self.cfg, {"id": "x", "place": {"fees": 20}})
        costs.save(self.cfg, {"id": "x", "place": {"fees": ""}})
        self.assertEqual(costs.load(self.cfg)["places"], {})

    def test_bad_amounts_are_refused(self):
        for bad in (-1, "abc", 99999, "nan"):
            with self.subTest(bad=bad), self.assertRaises(costs.CostError):
                costs.save(self.cfg, {"id": "x", "place": {"fees": bad}})

    def test_damaged_file_is_kept_and_does_not_stop_the_report(self):
        f = self.dir / "costs.json"
        f.write_text("{oops", encoding="utf-8")
        with self.assertRaises(costs.CostError):
            costs.save(self.cfg, {"id": "x", "place": {"fees": 1}})
        self.assertEqual(f.read_text(encoding="utf-8"), "{oops")
        self.cfg.update(database=str(self.dir / "h.db"), dashboard_data=str(self.dir / "data.js"))
        db = Database(self.cfg["database"])
        db.save_snapshot("rentcast", [Listing(source="rentcast", source_id="1", price=900.0)])
        with mock.patch.object(cli.log, "error") as error:
            scored = cli.report(self.cfg, db)
        db.close()
        self.assertEqual(len(scored), 1)
        error.assert_called_once()

    def test_never_goes_to_the_phone(self):
        store = mock.Mock()
        store.listing_status.return_value = {}
        store.favorites.return_value = set()
        push(store, list(self.score(row("a", 900)).values()), {})
        self.assertNotIn("cost", json.dumps(store.write_listings.call_args.args[0]))


class AlmostTest(unittest.TestCase):
    def almost(self, price, **filters):
        c = cfg(filters=dict({"rent_max": 1000}, **filters))
        return score_listings([row("a", price)], c, today="2026-11-02")[0]["almost"]

    def test_only_just_over(self):
        self.assertEqual([self.almost(p) for p in (1000, 1001, 1100, 1101)], [False, True, True, False])

    def test_other_must_haves_still_count(self):
        self.assertFalse(self.almost(1050, beds=[1, 3]))  # the row has 2 beds

    def test_off_and_no_max(self):
        self.assertFalse(self.almost(1050, almost_over=0))
        self.assertFalse(self.almost(1050, rent_max=None))


class OldListingTest(unittest.TestCase):
    def one(self, listed):
        return score_listings([row("a", 900, listed_date=listed, first_seen="2026-12-01")], cfg(),
                              today="2026-12-27")[0]

    def test_no_points_past_90_days(self):
        at_90, past, ancient = self.one("2026-09-28"), self.one("2026-09-27"), self.one("2025-03-27")
        self.assertEqual((at_90["days_on_market"], at_90["flags"]), (90, ["stale"]))
        self.assertGreater(at_90["score"], 0)
        for l in (past, ancient):
            self.assertEqual((l["flags"], l["score"]), (["old"], 0))
            self.assertTrue(l["passes_filters"])  # kept, not hidden


class LookAlsoTest(unittest.TestCase):
    def test_remembers_and_refuses(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "sites.json"
            self.assertEqual(lookalso.load(f), {})
            lookalso.mark(f, "zillow")
            self.assertEqual(list(lookalso.load(f)), ["zillow"])
            for bad in ("other", None, ["zillow"]):
                with self.assertRaises(ValueError):
                    lookalso.mark(f, bad)


if __name__ == "__main__":
    unittest.main()
