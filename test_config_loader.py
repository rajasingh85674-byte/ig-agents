import unittest
import config_loader as c

ENV = {"LLM_BASE_URL": "http://a", "LLM_API_KEY": "k", "MODEL_PRIMARY": "p",
       "MODEL_FAST": "f", "LLM_FALLBACK_BASE_URL": "http://b",
       "LLM_FALLBACK_API_KEY": "k2", "MODEL_FALLBACK": "z"}


class LoaderTest(unittest.TestCase):
    def test_routing(self):
        self.assertEqual([e["model"] for e in c.chain_for("captions", env=ENV)], ["f", "z"])

    def test_omniroute_override(self):
        env = {**ENV, "OMNIROUTE_BASE_URL": "http://o", "OMNIROUTE_API_KEY": "ok"}
        self.assertEqual(c.chain_for("coding", env=env)[0]["base_url"], "http://o")

    def test_fallback_on_timeout(self):
        def send(ep, timeout):
            if ep["role"] == "primary":
                raise TimeoutError
            return ep["model"]
        self.assertEqual(c.call_with_fallback("planning", send, env=ENV), "z")

    def test_nothing_configured(self):
        with self.assertRaises(c.ConfigError):
            c.chain_for("coding", env={})


if __name__ == "__main__":
    unittest.main()
