#!/usr/bin/env python3
"""Whisper AI Queue - Terminal User Interface (TUI) entrypoint."""

import sys
from whisper_app.tui.app import main

if __name__ == "__main__":
    main(sys.argv[1:])
