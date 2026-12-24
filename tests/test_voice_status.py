import tempfile
import unittest
from pathlib import Path
from unittest import mock

from core import voice_status as v


class VoiceTest(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        patcher = mock.patch.object(v, "LOG", Path(d.name, "log.txt"))
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_all_messages(self):
        for stage in v.STAGES:
            for lang in v.MESSAGES:
                for event in ("start", "done", "failed"):
                    self.assertTrue(v.message(stage, event, lang))

    def test_log_redacts(self):
        v.notify("planner", "failed", "bad secret123", env={"LLM_API_KEY": "secret123"})
        text = v.LOG.read_text(encoding="utf-8")
        self.assertIn("***", text)
        self.assertNotIn("secret123", text)

    def test_tts_error_is_harmless(self):
        with mock.patch.object(v, "speak", side_effect=OSError):
            v.notify("analytics", "done", env={})

    def test_failure_logged_and_reraised(self):
        with self.assertRaises(SystemExit):
            with v.status("animator"):
                raise SystemExit("no api")
        self.assertIn("no api", v.LOG.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
