import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest import mock

from homefinder import __main__ as cli
from homefinder import diary, popup
from homefinder.db import Database
from homefinder.models import Listing
from tests.test_homefinder import cfg


class DiaryTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.path = self.tmp / "home-search.txt"

    def test_newest_day_first_and_no_repeats(self):
        diary.write(self.path, ["One."], datetime(2026, 12, 25, 9, 0))
        diary.write(self.path, ["Two."], datetime(2026, 12, 26, 9, 0))
        diary.write(self.path, ["Two."], datetime(2026, 12, 26, 12, 0))
        diary.write(self.path, ["Three."], datetime(2026, 12, 26, 15, 0))
        self.assertEqual(self.path.read_text(encoding="utf-8-sig"), diary.HEADER + (
            "\nSaturday, December 26, 2026\n  9:00 AM  Two.\n  3:00 PM  Three.\n"
            "\nFriday, December 25, 2026\n  9:00 AM  One.\n"))

    def test_popup_details_without_links(self):
        lines = diary.popup_lines([("Home search: 1 new",
                                    "NEW\n\n1 Elm St\n  $600/month, Studio\n  https://x.test\n")])
        self.assertEqual(lines, ["Showed a pop-up: 1 new.", "  - New: 1 Elm St, $600/month, Studio"])

    def run_daily(self, results):
        """Run the daily search once per result: a list of prices, or None for a failed search."""
        c = cfg()
        c.update(_root=str(self.tmp), database=str(self.tmp / "h.db"),
                 dashboard_data=str(self.tmp / "data.js"))
        db = Database(c["database"])
        self.addCleanup(db.close)

        def fake_collect(*_):
            prices = results.pop(0)
            if prices is None:
                return False
            db.save_snapshot("rentcast", [Listing(source="rentcast", source_id=str(i), price=p)
                                          for i, p in enumerate(prices)])
            return True
        with mock.patch.object(cli, "collect", side_effect=fake_collect), \
                mock.patch.object(popup, "show"):
            while results:
                cli.daily(c, db, None, self.path)
            cli.daily(c, db, None, self.path)  # a later run the same day
        return self.path.read_text(encoding="utf-8-sig")

    def test_failed_then_worked_then_quiet(self):
        text = self.run_daily([None, None, [600.0]])
        self.assertEqual(text.count("didn't work this time"), 1)
        self.assertEqual(text.count("found 1 place."), 1)
        self.assertNotIn("Already searched", text)
        failed = text.split("didn't work this time")[1].split("Searched for")[0]
        self.assertNotIn("No changes", failed)

    def test_unwritable_diary_does_not_stop_the_search(self):
        self.path.mkdir()
        cli._write_diary(self.path, ["One."])


if __name__ == "__main__":
    unittest.main()
