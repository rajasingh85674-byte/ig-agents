import json
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from agents import analytics_agent, planner_agent
from core import store
from core.llm_client import chat

BRIEF = {"hook": "A totally new opening", "voiceover": "Fresh words only.",
         "scenes": [{"visual": "cartoon clock", "on_screen_text": "Go", "seconds": 3}]}


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        self.rfile.read(int(self.headers["Content-Length"]))
        if self.path.startswith("/bad"):
            self.send_response(500)
            self.end_headers()
            return
        body = json.dumps({"choices": [{"message": {"content": json.dumps(BRIEF)}}]}).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


class Step2Test(unittest.TestCase):
    def test_fallback_over_http(self):
        server = HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{server.server_port}"
        env = {"OMNIROUTE_BASE_URL": url + "/bad", "OMNIROUTE_API_KEY": "k",
               "MODEL_PRIMARY": "p", "LLM_FALLBACK_BASE_URL": url + "/v1",
               "LLM_FALLBACK_API_KEY": "k", "MODEL_FALLBACK": "z"}
        try:
            self.assertEqual(json.loads(chat("planning", [], env=env)), BRIEF)
        finally:
            server.shutdown()
            server.server_close()

    def test_rank_then_plan(self):
        with tempfile.TemporaryDirectory() as d:
            state, reels = Path(d, "state.json"), Path(d, "reels.json")
            store.write_json(state, {"winner_reel": None, "review_queue": []})
            reels.write_text(Path("data/reels.example.json").read_text())
            self.assertEqual(analytics_agent.run(state, reels)[0]["id"], "reel1")
            planner_agent.run(state, ask=lambda *a: json.dumps(BRIEF))
            self.assertEqual(store.read_json(state)["review_queue"][0]["status"], "pending")

    def test_rejects_copy(self):
        source = {"transcript": "ये पाँच आदतें आपकी सुबह पूरी तरह बदल देंगी"}
        bad = {**BRIEF, "voiceover": source["transcript"]}
        self.assertTrue(planner_agent.copied(bad, source))
        with self.assertRaises(RuntimeError):
            planner_agent.plan(source, ask=lambda *a: json.dumps(bad))


if __name__ == "__main__":
    unittest.main()
