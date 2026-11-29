"""Lightweight local HTTP+JSON server for Whisper AI - PI Web UI."""

import json
import os
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from whisper_app.core.config import SUPPORTED_EXTENSIONS, load_history, load_presets, save_presets
from whisper_app.core.engine import QueueEngine, fetch_ollama_models

STATIC_DIR = Path(__file__).resolve().parent / "static"


class _Handler(BaseHTTPRequestHandler):
    engine: QueueEngine = None

    def log_message(self, format, *args):
        return

    def _send_json(self, payload, status=200):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        return json.loads(self.rfile.read(length).decode("utf-8"))

    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            html = (STATIC_DIR / "index.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)
        elif self.path == "/api/state":
            snap = self.engine.get_snapshot()
            snap["presets"] = load_presets()
            self._send_json(snap)
        elif self.path == "/api/history":
            self._send_json({"history": load_history()})
        elif self.path == "/api/ollama/models":
            url = self.engine.config.get("ollama_url", "http://127.0.0.1:11434")
            self._send_json({"models": fetch_ollama_models(url)})
        else:
            self._send_json({"error": "Not found"}, status=404)

    def do_POST(self):
        data = self._read_json()
        if self.path == "/api/add":
            raw_paths = data.get("paths", [])
            expanded = []
            for p in raw_paths:
                p = os.path.expanduser(str(p).strip())
                if os.path.isdir(p):
                    for root, _, files in os.walk(p):
                        for f in sorted(files):
                            if os.path.splitext(f)[1].lower() in SUPPORTED_EXTENSIONS:
                                expanded.append(os.path.join(root, f))
                elif os.path.isfile(p):
                    expanded.append(p)
            added = self.engine.add_files(expanded)
            self._send_json({"added": len(added)})
        elif self.path == "/api/pause":
            self._send_json({"is_paused": self.engine.toggle_pause()})
        elif self.path == "/api/clear":
            self.engine.clear_completed()
            self._send_json({"ok": True})
        elif self.path == "/api/settings":
            cfg = self.engine.update_config(data)
            self._send_json({"config": cfg})
        elif self.path == "/api/presets/apply":
            name = data.get("name", "")
            presets = load_presets()
            if name in presets:
                cfg = self.engine.update_config(presets[name])
                self._send_json({"ok": True, "config": cfg})
            else:
                self._send_json({"ok": False}, status=404)
        elif self.path == "/api/presets/save":
            name = str(data.get("name", "")).strip()
            preset = data.get("preset")
            if name and isinstance(preset, dict):
                presets = load_presets()
                presets[name] = preset
                save_presets(presets)
                self._send_json({"ok": True})
            else:
                self._send_json({"ok": False}, status=400)
        elif self.path == "/api/presets/delete":
            name = str(data.get("name", "")).strip()
            presets = load_presets()
            if name in presets:
                del presets[name]
                save_presets(presets)
                self._send_json({"ok": True})
            else:
                self._send_json({"ok": False}, status=404)
        elif self.path == "/api/task/view":
            tid = data.get("id", "")
            snap = self.engine.get_snapshot()
            task = next((t for t in snap["tasks"] if t["id"] == tid), None)
            content = ""
            if task:
                for k in ("txt", "md", "srt", "vtt"):
                    p = task.get("output_files", {}).get(k)
                    if p and os.path.exists(p):
                        content = Path(p).read_text(encoding="utf-8", errors="ignore")
                        break
                if not content:
                    content = "\n".join(task.get("live_lines", []))
            self._send_json({"content": content})
        elif self.path == "/api/ollama/summarize":
            text = (data.get("text") or "").strip()
            url = (self.engine.config.get("ollama_url") or "http://127.0.0.1:11434").rstrip("/")
            model = self.engine.config.get("ollama_model") or "llama3.2:latest"
            try:
                req = urllib.request.Request(
                    f"{url}/api/generate",
                    data=json.dumps({"model": model, "prompt": f"Produce a structured Markdown summary:\n\n{text[:12000]}", "stream": False}).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                )
                with urllib.request.urlopen(req, timeout=120) as resp:
                    res = json.loads(resp.read().decode("utf-8"))
                    self._send_json({"ok": True, "summary": res.get("response", "").strip()})
            except Exception as e:
                self._send_json({"ok": False, "error": str(e)}, status=500)
        elif self.path == "/api/task/action":
            tid = data.get("id", "")
            action = data.get("action", "")
            ok = False
            if action == "cancel":
                ok = self.engine.cancel_task(tid)
            elif action == "retry":
                ok = self.engine.retry_task(tid)
            elif action == "up":
                ok = self.engine.move_task(tid, -1)
            elif action == "down":
                ok = self.engine.move_task(tid, 1)
            elif action == "delete":
                ok = self.engine.delete_task(tid)
            self._send_json({"ok": ok})
        elif self.path == "/api/task/delete_many":
            ids = data.get("ids", [])
            ok = self.engine.delete_tasks(ids)
            self._send_json({"ok": ok})
        else:
            self._send_json({"error": "Not found"}, status=404)


def run_web_server(host="127.0.0.1", port=8765, open_browser=True, initial_paths=None):
    engine = QueueEngine()
    if initial_paths:
        engine.add_files(initial_paths)

    class BoundHandler(_Handler):
        pass

    BoundHandler.engine = engine
    server = ThreadingHTTPServer((host, port), BoundHandler)
    url = f"http://{host}:{port}"
    print(f"Whisper AI - PI (Web UI) running at {url} (Ctrl+C to stop)")
    if open_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        engine.stop()
