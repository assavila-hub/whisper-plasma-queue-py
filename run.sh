#!/usr/bin/env bash
# ==============================================================================
# Simple Launcher for Whisper AI Queue
# ==============================================================================

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ -f "$APP_DIR/.venv/bin/python" ]; then
    PYTHON_BIN="$APP_DIR/.venv/bin/python"
elif [ -f "$APP_DIR/venv/bin/python" ]; then
    PYTHON_BIN="$APP_DIR/venv/bin/python"
elif [ -f "$HOME/whisper-env/bin/python" ]; then
    PYTHON_BIN="$HOME/whisper-env/bin/python"
else
    PYTHON_BIN="$(which python3)"
fi

exec "$PYTHON_BIN" "$APP_DIR/queue_whisper.py" "$@"
