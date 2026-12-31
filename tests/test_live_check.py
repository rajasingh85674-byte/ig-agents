import contextlib
import io
import unittest
from unittest import mock

from agents import instagram_publisher as ig
from core import live_check as lc

ENV = {"OMNIROUTE_BASE_URL": "http://127.0.0.1:1/v1", "OMNIROUTE_API_KEY": "secretkey",
       "MODEL_PRIMARY": "p", "MODEL_FAST": "f", "LLM_FALLBACK_BASE_URL": "https://b/v1",
       "LLM_FALLBACK_API_KEY": "otherkey", "MODEL_FALLBACK": "z",
       "IG_ACCESS_TOKEN": "tokenvalue", "IG_USER_ID": "1"}


def run(fn, *args, **kwargs):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        result = fn(*args, **kwargs)
    return result, out.getvalue()


class LiveCheckTest(unittest.TestCase):
    def test_failure_is_reported_without_key(self):
        def send(ep, timeout, messages):
            raise ConnectionError("refused secretkey")
        good, out = run(lc.check_models, ENV, True, send)
        self.assertFalse(good)
        self.assertNotIn("secretkey", out)

    def test_instagram_read_only(self):
        calls = []
        def call(method, path, params, env):
            calls.append(method)
            return {"username": "me"}
        for host in ig.HOSTS:
            self.assertTrue(run(lc.check_instagram, {**ENV, "IG_API_HOST": host}, True, call)[0])
        self.assertEqual(calls, ["GET", "GET"])

    def test_bad_host_refused(self):
        env = {**ENV, "IG_API_HOST": "example.com"}
        self.assertFalse(run(lc.check_instagram, env, True)[0])
        with self.assertRaises(SystemExit):
            ig.api("GET", "1", {}, env)

    def test_publisher_defaults_to_dry_run(self):
        with mock.patch.object(ig, "publish") as publish:
            for argv in ([], ["a"], ["a", "--confirm", "a", "--video-url", "https://x/v.mp4"]):
                run(ig.main, argv)
        publish.assert_not_called()


if __name__ == "__main__":
    unittest.main()
