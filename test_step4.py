import tempfile
import unittest
from pathlib import Path

from agents import animator_agent, publisher_agent
from core import store

BRIEF = {"hook": "Hi", "voiceover": "Words", "scenes": [{"visual": "clock"}],
         "caption": "Cap", "hashtags": ["reels", "#reels", "new idea"]}


class Step4Test(unittest.TestCase):
    def test_exports_only_approved(self):
        with tempfile.TemporaryDirectory() as d:
            state, out = Path(d, "state.json"), Path(d, "exports")
            item = {"brief": BRIEF, "reviewed_at": "2026-12-24T10:00:00+00:00"}
            store.write_json(state, {"review_queue": [
                {**item, "id": "a", "status": "approved"},
                {**item, "id": "b", "status": "pending"},
                {**item, "id": "c", "status": "rejected"}]})
            self.assertEqual([p.name for p in publisher_agent.run(state, out)], ["a"])
            self.assertEqual((out / "a" / "caption.txt").read_text(), "Cap\n\n#reels #newidea\n")
            self.assertEqual(publisher_agent.run(state, out), [])
            got = animator_agent.render("a", out, send=lambda p: p)
            self.assertEqual(got["aspect_ratio"], "9:16")
            with self.assertRaises(NotImplementedError):
                animator_agent.render("a", out)


if __name__ == "__main__":
    unittest.main()
