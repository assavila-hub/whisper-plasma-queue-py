#!/usr/bin/env python3
"""Whisper AI Queue - Local Web UI entrypoint."""

import argparse
from whisper_app.web.server import run_web_server

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Whisper AI Queue Web UI")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("files", nargs="*")
    args = parser.parse_args()
    run_web_server(
        host=args.host,
        port=args.port,
        open_browser=not args.no_browser,
        initial_paths=args.files,
    )
