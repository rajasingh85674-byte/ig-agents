import tempfile
import unittest
from pathlib import Path

from agents import instagram_publisher as ig
from core import store

ENV = {"IG_ACCESS_TOKEN": "t", "IG_USER_ID": "1"}


class Step5Test(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.state, self.out = Path(d.name, "state.json"), Path(d.name, "exports")
        brief = {"hook": "Hi"}
        store.write_json(self.state, {"review_queue": [
            {"id": "a", "status": "approved", "brief": brief},
            {"id": "b", "status": "pending", "brief": brief}]})
        (self.out / "a").mkdir(parents=True)
        (self.out / "a" / "caption.txt").write_text("Cap #x")
        self.calls = []

    def call(self, method, path, params, env):
        self.calls.append(path)
        return {"id": "99", "status_code": "FINISHED"}

    def post(self, item_id="a", env=ENV):
        return ig.publish(item_id, "https://x/v.mp4", self.state, self.out, env, self.call)

    def test_publishes_once(self):
        self.assertEqual(self.post(), "99")
        self.assertEqual(self.calls, ["1/media", "99", "1/media_publish"])
        with self.assertRaises(SystemExit):
            self.post()
        self.assertEqual(len(self.calls), 3)

    def test_guards(self):
        for item_id, env in (("b", ENV), ("a", {}), ("a", {**ENV, "GITHUB_ACTIONS": "true"})):
            with self.assertRaises(SystemExit):
                self.post(item_id, env)
        for argv in (["a", "--publish"], ["a", "--publish", "--confirm", "b"]):
            with self.assertRaises(SystemExit):
                ig.main(argv)
        self.assertEqual(self.calls, [])


if __name__ == "__main__":
    unittest.main()
