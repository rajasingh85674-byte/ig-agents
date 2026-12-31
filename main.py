from pathlib import Path as _Path
try:
    from core.voice_agents import FiveAgentVoiceOrchestrator
except Exception:
    FiveAgentVoiceOrchestrator = None

"""Android entry point (Kivy). Controller holds the logic; build_app() is the UI."""
import contextlib
import io
import json
import os
import re
import shlex
import threading
import traceback
import uuid
from pathlib import Path

# A failed project import must reach the screen, not close the app.
BOOT_ERROR = ""
try:
    from agents import analytics_agent, animator_agent, instagram_publisher as ig
    from agents import planner_agent, publisher_agent
    from core import review_cli, store, voice_status
except BaseException:
    BOOT_ERROR = traceback.format_exc()


def log_crash(text, folder=None):
    """Append to crash.log in private storage, with keys and tokens masked."""
    for key, value in os.environ.items():
        if len(value) > 3 and key.endswith(("KEY", "TOKEN", "SECRET")):
            text = text.replace(value, "***")
    try:
        folder = folder or os.environ.get("ANDROID_PRIVATE") or os.getcwd()
        with open(os.path.join(folder, "crash.log"), "a", encoding="utf-8") as f:
            f.write(text + "\n")
    except OSError:
        pass
    print(text)
    return text


def parse_env(text):
    """Read 'export KEY=value' lines. Nothing is executed."""
    found = {}
    for line in text.splitlines():
        m = re.match(r"\s*(?:export\s+)?([A-Z][A-Z0-9_]*)=(.*)", line)
        if m:
            try:
                found[m.group(1)] = " ".join(shlex.split(m.group(2), comments=True))
            except ValueError:  # unbalanced quote: skip that line only
                pass
    return found


class Controller:
    def __init__(self, data_dir):
        # app-private storage: survives APK updates
        self.dir = Path(data_dir)
        self.dir.mkdir(parents=True, exist_ok=True)
        self.state = self.dir / "state.json"
        self.reels = self.dir / "reels.json"
        self.exports = self.dir / "exports"
        self.env_file = self.dir / ".ig_env"
        voice_status.LOG = self.dir / "voice_log.txt"
        voice_status.AUDIO = self.dir / "voice_last.audio"
        if not self.state.exists():
            store.write_json(self.state, {"version": 1, "winner_reel": None, "review_queue": []})
        for path in (Path.home() / ".ig_env", self.env_file):
            try:
                if path.is_file():
                    os.environ.update(parse_env(path.read_text(encoding="utf-8")))
            except (OSError, UnicodeError):
                log_crash(f"Could not read {path.name}", str(self.dir))

    def save_env(self, text):
        values = parse_env(text)
        if not values:
            raise ValueError("No KEY=value lines found")
        self.env_file.write_text(text, encoding="utf-8")
        os.chmod(self.env_file, 0o600)
        os.environ.update(values)
        return f"Saved {len(values)} settings"

    def save_reels(self, text):
        reels = json.loads(text)
        if not isinstance(reels, list) or not all(isinstance(r, dict) for r in reels):
            raise ValueError("Reels must be a JSON list of objects")
        store.write_json(self.reels, reels)
        return f"Saved {len(reels)} reels"

    def analyze(self):
        with voice_status.status("analytics"):
            best = analytics_agent.run(self.state, self.reels)
        return "\n".join(f"{r.get('id')}  score={r['score']}" for r in best)

    def ideas(self, prompt, count=3):
        winner = store.read_json(self.state).get("winner_reel") or {}
        if not prompt and not winner:
            raise ValueError("Type a topic, or run Analyze first")
        out = []
        with voice_status.status("planner"):
            for n in range(1, count + 1):
                source = {**winner, "new_topic": prompt, "variation": n}
                out.append(planner_agent.plan(source))
        return out

    def choose(self, brief):
        state = store.read_json(self.state)
        item = {"id": uuid.uuid4().hex[:8], "status": "pending",
                "source_id": (state.get("winner_reel") or {}).get("id"),
                "created_at": review_cli.now(), "brief": brief}
        state.setdefault("review_queue", []).append(item)
        store.write_json(self.state, state)
        return item["id"]

    def items(self):
        return store.read_json(self.state).get("review_queue", [])

    def edit(self, item_id, text):
        return review_cli.edit(self.state, item_id, editor=lambda _: text)

    def decide(self, item_id, status):
        review_cli.decide(self.state, item_id, status)
        return f"{item_id} {status}. Nothing was posted."

    def export(self):
        self.exports.mkdir(exist_ok=True)
        with voice_status.status("publisher"):
            done = publisher_agent.run(self.state, self.exports)
        return f"Exported {len(done)} to {self.exports}"

    def animate(self, item_id):
        with voice_status.status("animator"):
            animator_agent.render(item_id, self.exports)

    def publish(self, item_id, video_url, dry_run=True, confirm=""):
        if dry_run:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                ig.preview(self.state, item_id, os.environ)
            return out.getvalue()
        if not item_id or confirm != item_id:
            raise ValueError("Type the selected id to confirm a real post")
        with voice_status.status("instagram_publisher"):
            media = ig.publish(item_id, video_url, self.state, self.exports)
        return f"Published, media id {media}"


def build_app():
    from kivy.app import App
    from kivy.clock import Clock
    from kivy.core.window import Window
    from kivy.metrics import dp
    from kivy.uix.boxlayout import BoxLayout
    from kivy.uix.button import Button
    from kivy.uix.gridlayout import GridLayout
    from kivy.uix.scrollview import ScrollView
    from kivy.uix.textinput import TextInput
    from kivy.uix.togglebutton import ToggleButton

    dark = dict(background_normal="", background_color=(.16, .18, .22, 1))

    def field(hint, height=44, **kw):
        return TextInput(hint_text=hint, size_hint_y=None, height=dp(height),
                         background_color=(.11, .12, .15, 1),
                         foreground_color=(.95, .95, .95, 1),
                         cursor_color=(1, 1, 1, 1), **kw)

    def grid(cols):
        g = GridLayout(cols=cols, size_hint_y=None, spacing=dp(4))
        g.bind(minimum_height=g.setter("height"))
        return g

    def button(text, action):
        b = Button(text=text, size_hint_y=None, height=dp(44), **dark)
        b.bind(on_release=lambda _: action())
        return b

    class IGApp(App):
        def build(self):
            try:
                if BOOT_ERROR:
                    return self.error_screen(BOOT_ERROR)
                return self.build_main()
            except BaseException:
                return self.error_screen(traceback.format_exc())

        def on_start(self):
            try:
                if not BOOT_ERROR and hasattr(self, "c"):
                    self.c.items()  # reads state.json; never overwrites it
            except BaseException:
                self.log.text = log_crash(traceback.format_exc(), self.user_data_dir)

        def error_screen(self, text):
            text = log_crash(text, self.user_data_dir)
            box = BoxLayout(orientation="vertical", padding=dp(8))
            view = TextInput(text=text, readonly=True)

            def copy():
                from kivy.core.clipboard import Clipboard
                Clipboard.copy(text)

            box.add_widget(view)
            box.add_widget(button("Copy error", copy))
            return box

        def build_main(self):
            Window.clearcolor = (.06, .07, .09, 1)
            Window.softinput_mode = "below_target"
            self.c = Controller(self.user_data_dir)
            self.selected, self.busy = "", False

            self.command = field("Topic / video idea prompt", multiline=False)
            self.editor = field("Brief JSON, reels JSON, or export lines from .ig_env", 180)
            self.url = field("Public https video URL", multiline=False)
            self.confirm = field("Real post only: type selected id", multiline=False)
            self.dry = ToggleButton(text="DRY RUN: ON", state="down",
                                    size_hint_y=None, height=dp(44), **dark)
            self.dry.bind(state=lambda b, s: setattr(
                b, "text", "DRY RUN: ON" if s == "down" else "LIVE POST MODE"))
            self.log = field("Status", 160, readonly=True)
            self.list = grid(1)

            actions = grid(2)
            for text, fn in (
                    ("Get 3 ideas", self.get_ideas),
                    ("Analyze reels", lambda: self.run_task(self.c.analyze)),
                    ("Save reels JSON", lambda: self.run_task(self.c.save_reels, self.editor.text)),
                    ("Save env", self.save_env),
                    ("Show queue", self.show_queue),
                    ("Save edit", lambda: self.run_task(self.c.edit, self.selected, self.editor.text)),
                    ("Approve", lambda: self.run_task(self.c.decide, self.selected, "approved")),
                    ("Reject", lambda: self.run_task(self.c.decide, self.selected, "rejected")),
                    ("Export", lambda: self.run_task(self.c.export)),
                    ("Animate", lambda: self.run_task(self.c.animate, self.selected)),
                    ("Publish / preview", self.publish),
            ("Voice 5-Agents", lambda: self.run_task(self._run_voice_agents)),
            ("Preview Video", lambda: self.run_task(self._run_preview_video))):
                actions.add_widget(button(text, fn))

            from kivy.uix.image import Image as _KivyImage
            self.preview_img = _KivyImage(source='assets/anime/scene1.png' if _Path('assets/anime/scene1.png').exists() else '', size_hint_y=None, height=dp(180))
            self.voice_orch = None
            def _voice_log(msg):
                from kivy.clock import Clock
                def _upd(_dt):
                    cur = getattr(self.log, 'text', '') or ''
                    self.log.text = (cur + '\n' + str(msg))[-4000:]
                    for cand in ('assets/anime/scene2.png', 'assets/anime/scene1.png'):
                        if _Path(cand).exists() and hasattr(self, 'preview_img'):
                            self.preview_img.source = cand
                            self.preview_img.reload()
                            break
                Clock.schedule_once(_upd, 0)
            if FiveAgentVoiceOrchestrator is not None:
                try:
                    self.voice_orch = FiveAgentVoiceOrchestrator(self.c, _voice_log, dry_run=bool(getattr(self.dry, 'active', True)))
                except Exception as _e:
                    _voice_log(f'[VoiceInit] {_e}')
            page = grid(1)
            page.padding = dp(8)
            for w in (self.command, actions, self.list, self.editor, self.url,
                      self.confirm, self.dry, self.preview_img, self.log):
                page.add_widget(w)
            root = BoxLayout()
            scroll = ScrollView()
            scroll.add_widget(page)
            root.add_widget(scroll)
            return root

        def run_task(self, fn, *args, then=None):
            if self.busy:
                self.log.text = "Please wait, still working."
                return
            self.busy, self.log.text = True, "Working..."

            def work():
                try:
                    result, ok = fn(*args), True
                except BaseException as e:  # agents raise SystemExit
                    result, ok = voice_status.redact(str(e) or type(e).__name__, os.environ), False

                def finish(_):
                    self.busy = False
                    if ok and then:
                        self.log.text = "Done. Pick one above."
                        then(result)
                    else:
                        self.log.text = str(result or "Done")
                Clock.schedule_once(finish)
            threading.Thread(target=work, daemon=True).start()

        def fill(self, rows):
            self.list.clear_widgets()
            for label, action in rows:
                self.list.add_widget(button(label[:60], action))

        def show(self, data):
            self.editor.text = json.dumps(data, ensure_ascii=False, indent=2)

        def get_ideas(self):
            self.run_task(self.c.ideas, self.command.text.strip(), then=lambda ideas: self.fill(
                (f"Choose: {b['hook']}", lambda b=b: self.pick(b)) for b in ideas))

        def pick(self, brief):
            if self.busy:
                return
            self.selected = self.c.choose(brief)
            self.show(brief)
            self.log.text = f"Added {self.selected} as pending"
            self.list.clear_widgets()

        def show_queue(self):
            def select(item):
                self.selected = item["id"]
                self.confirm.text = ""
                self.show(item["brief"])
                self.log.text = f"Selected {item['id']} ({item['status']})"
            self.fill((f"{i['id']} [{i['status']}] {i['brief']['hook']}",
                       lambda i=i: select(i)) for i in self.c.items())

        def save_env(self):
            self.run_task(self.c.save_env, self.editor.text)
            self.editor.text = ""  # don't leave keys on screen

        def publish(self):
            dry = self.dry.state == "down"
            self.run_task(self.c.publish, self.selected, self.url.text.strip(), dry,
                     self.confirm.text.strip())
            self.dry.state, self.confirm.text = "down", ""

    return IGApp()


def report(text):
    """Save text as a new file in the phone's Downloads folder (Android 10+)."""
    try:
        import time
        from jnius import autoclass
        activity = autoclass("org.kivy.android.PythonActivity").mActivity
        values = autoclass("android.content.ContentValues")()
        values.put("_display_name", f"igagents_{int(time.time() * 1000)}.txt")
        values.put("mime_type", "text/plain")
        downloads = autoclass("android.provider.MediaStore$Downloads")
        resolver = activity.getContentResolver()
        uri = resolver.insert(downloads.EXTERNAL_CONTENT_URI, values)
        if uri is None:
            return
        out = resolver.openOutputStream(uri)
        if out is None:
            return
        try:
            out.write(text.encode("utf-8"))
        finally:
            out.close()
    except Exception as e:  # reporting must never cause a second crash
        print("report failed:", e)
        try:
            Path(__file__).resolve().parent.joinpath("crash_last.txt").open("a", encoding="utf-8").write(text + "\n")
        except Exception:
            pass


if __name__ == "__main__":
    report("1: python started")
    try:
        try:  # Android has no system CA file for urllib
            import certifi
            os.environ.setdefault("SSL_CERT_FILE", certifi.where())
        except ImportError:
            pass
        build_app().run()
        report("2: app closed without an exception")
    except BaseException:
        report(log_crash(traceback.format_exc()))

    def _run_voice_agents(self):
        cmd = (getattr(self.command, 'text', '') or '').strip() or f'comedy reel {self.selected}'
        if not self.voice_orch:
            return 'Voice orchestrator not loaded'
        self.voice_orch.ctx.selected_id = self.selected
        self.voice_orch.ctx.dry_run = bool(getattr(self.dry, 'active', True))
        confirmed = bool(getattr(self.confirm, 'active', False))
        return self.voice_orch.hear_and_route(cmd, confirmed=confirmed)

    def _run_preview_video(self):
        if not self.voice_orch:
            return 'Voice orchestrator not loaded'
        for cand in ('output/reel_01.mp4', 'assets/anime/scene1.png'):
            if _Path(cand).exists():
                return self.voice_orch.preview_video(cand)
        return self.voice_orch.preview_video('output/reel_01.mp4')
