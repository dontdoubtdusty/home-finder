import tempfile
import unittest
from pathlib import Path
from unittest import mock
from xml.etree import ElementTree

from homefinder import __main__ as cli
from homefinder import popup
from homefinder.alerts import load_state, run_alerts
from homefinder.db import Database
from homefinder.models import Listing
from tests.test_homefinder import cfg


def item(id_, price, passes=True):
    return {"id": id_, "price": price, "passes_filters": passes, "address": f"{id_} Elm St",
            "unit": None, "city": "Town", "state": "VA", "beds": 0, "baths": 1,
            "distance_miles": 1.0, "unknown": ["pets"], "url": None}


class AlertTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "state.json"
        self.sent = []

    def run_day(self, items, active=None, last="2026-12-21", today="2026-12-21", send=None):
        ids = {l["id"] for l in items} if active is None else active
        return run_alerts(self.path, items, ids, last,
                          send or (lambda s, b: self.sent.append((s, b))), today)

    def test_first_then_quiet(self):
        self.assertIn("is on", self.run_day([item("1", 600)]))
        self.assertIsNone(self.run_day([item("1", 600)]))
        self.assertEqual(len(self.sent), 1)

    def test_new_price_and_gone(self):
        self.run_day([item("1", 600), item("2", 500)])
        subject = self.run_day([item("1", 550), item("3", 640), item("4", 900, passes=False)])
        self.assertEqual(subject, "Home search: 1 new, 1 price change, 1 gone")
        body = self.sent[-1][1]
        self.assertIn("$550/month (down from $600)", body)
        self.assertIn("2 Elm St, Town (was $500)", body)
        self.assertNotIn("4 Elm St", body)

    def test_drop_into_budget(self):
        over = dict(item("1", 750, passes=False), over_budget=True)
        self.run_day([over, item("2", 600)])
        self.assertIsNone(self.run_day([over, item("2", 600)]))
        subject = self.run_day([dict(item("1", 690), flags=["old"], days_on_market=200), item("2", 600)])
        self.assertEqual(subject, "Home search: 1 dropped into your budget")
        self.assertIn("NOW IN YOUR BUDGET", self.sent[-1][1])
        self.assertIn("$690/month (down from $750)", self.sent[-1][1])
        self.assertIn("Listed 200 days: call first", self.sent[-1][1])

    def test_higher_limit_is_not_a_drop(self):
        self.run_day([dict(item("1", 750, passes=False), over_budget=True)])
        self.assertIn("1 new", self.run_day([item("1", 750)]))

    def test_price_rises_out_of_search(self):
        self.run_day([item("1", 600)])
        self.run_day([item("1", 800, passes=False)])
        self.assertIn("No longer matches your search", self.sent[-1][1])

    def test_settings_change_is_not_gone(self):
        self.run_day([item("1", 600)])
        self.assertIsNone(self.run_day([item("1", 600, passes=False)]))
        self.assertIsNone(self.run_day([], active={"1"}))

    def test_failed_send_is_retried(self):
        self.run_day([item("1", 600)])

        def broken(s, b):
            raise popup.PopupError("off")
        with self.assertRaises(popup.PopupError):
            self.run_day([item("1", 600), item("2", 500)], send=broken)
        self.assertNotIn("2", load_state(self.path)["listings"])
        self.assertIn("1 new", self.run_day([item("1", 600), item("2", 500)]))

    def test_warns_once_when_searches_fail(self):
        self.run_day([])
        self.assertIsNone(self.run_day([], last="2026-12-19"))
        self.assertIn("not working", self.run_day([], last="2026-12-18"))
        self.assertIsNone(self.run_day([], last="2026-12-18", today="2026-12-22"))


class DailyTest(unittest.TestCase):
    def test_searches_only_once_a_day(self):
        with tempfile.TemporaryDirectory() as tmp:
            c = cfg()
            c.update(_root=tmp, database=str(Path(tmp) / "h.db"), dashboard_data=str(Path(tmp) / "data.js"))
            db = Database(c["database"])

            def fake_collect(*_):
                db.save_snapshot("rentcast", [Listing(source="rentcast", source_id="1", price=600.0)])
                return True
            with mock.patch.object(cli, "collect", side_effect=fake_collect) as col, \
                    mock.patch.object(popup, "show", side_effect=[popup.PopupError("off"), None]) as show:
                self.assertEqual(cli.daily(c, db, None), 1)  # pop-up failed: nothing marked
                self.assertFalse((Path(tmp) / "alert_state.json").exists())
                self.assertEqual(cli.daily(c, db, None), 0)
                self.assertEqual(cli.daily(c, db, None), 0)
            db.close()
            self.assertEqual(col.call_count, 1)
            self.assertEqual(show.call_count, 2)  # one failure, one success, then quiet


class PopupTest(unittest.TestCase):
    BODY = "NEW\n\n1 <Elm> & Oak\n  $1,200/month, 1 bed\n  https://x.test/?a=1&b=2\n"

    def test_xml_is_valid_and_escaped(self):
        root = ElementTree.fromstring(popup.toast_xml("Home search: 1 new", self.BODY, "file:///C:/a%20b.html"))
        self.assertEqual([t.text for t in root.iter("text")],
                         ["Home search: 1 new", "1 <Elm> & Oak: $1,200/month"])

    def test_page_escapes_and_links(self):
        html = popup.page_html("Home search: 1 new", self.BODY)
        self.assertIn("1 &lt;Elm&gt; &amp; Oak", html)
        self.assertIn('<a href="https://x.test/?a=1&amp;b=2">', html)


if __name__ == "__main__":
    unittest.main()
