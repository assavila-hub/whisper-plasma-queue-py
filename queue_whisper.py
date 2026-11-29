#!/usr/bin/env python3
"""
Whisper AI - PI | Transcription Center & Smart Queue
Launches the Python QueueEngine HTTP backend paired with the shared Fyne GUI (whisper-fyne).
"""

import os
import shutil
import subprocess
import sys
import threading
from http.server import ThreadingHTTPServer

from whisper_app.core.engine import QueueEngine
from whisper_app.web.server import _Handler

try:
    os.nice(10)
except Exception:
    pass


def _find_fyne_bin():
    for candidate in (
        shutil.which("whisper-fyne"),
        os.path.expanduser("~/.local/bin/whisper-fyne"),
        "/home/assav/Developer/whisper-plasma-queue-go/bin/whisper-fyne",
    ):
        if candidate and os.path.isfile(candidate) and os.access(candidate, os.X_OK):
            return candidate
    return None


def main():
    fyne_bin = _find_fyne_bin()
    if not fyne_bin:
        print("whisper-fyne binary not found. Falling back to Web UI...", file=sys.stderr)
        from whisper_app.web.server import run_web_server
        run_web_server(initial_paths=sys.argv[1:])
        return

    engine = QueueEngine()
    if len(sys.argv) > 1:
        engine.add_files(sys.argv[1:])

    class BoundHandler(_Handler):
        pass

    BoundHandler.engine = engine
    server = ThreadingHTTPServer(("127.0.0.1", 0), BoundHandler)
    port = server.server_address[1]
    srv_thread = threading.Thread(target=server.serve_forever, daemon=True)
    srv_thread.start()

    backend_url = f"http://127.0.0.1:{port}"
    title = "Whisper AI - PI | Central de Transcrição & Fila Inteligente"
    try:
        proc = subprocess.run([fyne_bin, "--backend", backend_url, "--title", title])
        sys.exit(proc.returncode)
    except KeyboardInterrupt:
        pass
    finally:
        server.shutdown()
        server.server_close()
        engine.stop()


if __name__ == "__main__":
    main()
