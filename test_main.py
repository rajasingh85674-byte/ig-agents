import os
import tempfile
import unittest
from unittest import mock

import main

BRIEF = {"hook": "Hi", "voiceover": "Words", "scenes": [{"visual": "clock"}], "caption": "Cap"}


class MainTest(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        for patcher in (mock.patch.dict(os.environ, {}, clear=True),
                        mock.patch.object(main.voice_status, "LOG"),
                        mock.patch.object(main.voice_status, "AUDIO"),
                        mock.patch.object(main.Path, "home", return_value=main.Path(d.name))):
            patcher.start()
            self.addCleanup(patcher.stop)
        self.c = main.Controller(d.name)

    def test_env_parsing_does_not_execute(self):
        got = main.parse_env('export A=\'\'\nexport B="x y"  # note\nrm -rf /\n')
        self.assertEqual(got, {"A": "", "B": "x y"})

    def test_choose_approve_export_dry_run(self):
        item = self.c.choose(BRIEF)
        self.c.decide(item, "approved")
        self.c.export()
        self.assertTrue((self.c.exports / item / "caption.txt").exists())
        with mock.patch.object(main.ig, "publish") as publish:
            self.assertIn("DRY RUN", self.c.publish(item, ""))
            with self.assertRaises(ValueError):
                self.c.publish(item, "https://x/v.mp4", dry_run=False, confirm="no")
        publish.assert_not_called()


if __name__ == "__main__":
    unittest.main()
