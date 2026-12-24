import json
import tempfile
import unittest
from pathlib import Path

from core import review_cli, store

BRIEF = {"hook": "New hook", "voiceover": "Words", "scenes": [{"visual": "clock"}]}


class ReviewTest(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.path = Path(d.name, "state.json")
        item = {"status": "pending", "brief": BRIEF}
        store.write_json(self.path, {"review_queue": [{**item, "id": "a"}, {**item, "id": "b"}]})

    def item(self, i):
        return review_cli.find(store.read_json(self.path), i)

    def test_approve_and_reject(self):
        review_cli.main(["approve", "a"], self.path)
        review_cli.main(["reject", "b", "--reason", "weak"], self.path)
        self.assertEqual(self.item("a")["status"], "approved")
        self.assertEqual(self.item("b")["reason"], "weak")
        self.assertIn("reviewed_at", self.item("b"))
        with self.assertRaises(SystemExit):
            review_cli.main(["reject", "a"], self.path)

    def test_edit(self):
        new = {**BRIEF, "hook": "Better hook"}
        review_cli.edit(self.path, "a", lambda _: json.dumps(new))
        self.assertEqual(self.item("a")["brief"], new)
        self.assertEqual(self.item("a")["status"], "pending")
        self.assertIn("edited_at", self.item("a"))

    def test_bad_edit_keeps_old(self):
        with self.assertRaises(SystemExit):
            review_cli.edit(self.path, "a", lambda _: "{oops")
        self.assertEqual(self.item("a")["brief"], BRIEF)


if __name__ == "__main__":
    unittest.main()
