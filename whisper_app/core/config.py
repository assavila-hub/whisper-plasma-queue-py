"""Configuration, constants, presets, and history persistence."""

import json
from pathlib import Path

SOCKET_NAME = "whisper_plasma_queue_socket"
CONFIG_DIR = Path.home() / ".config" / "whisper_queue"
CONFIG_FILE = CONFIG_DIR / "config.json"
HISTORY_FILE = CONFIG_DIR / "history.json"
PRESETS_FILE = CONFIG_DIR / "presets.json"

SUPPORTED_EXTENSIONS = {
    # Video
    ".mp4", ".mkv", ".avi", ".mov", ".webm", ".flv", ".wmv", ".ts", ".m4v", ".3gp", ".ogv",
    # Audio
    ".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg", ".opus", ".wma", ".aiff", ".alac", ".m4b"
}

DEFAULT_PRESETS = {
    "Meeting PT-BR + AI": {
        "model": "large-v3-turbo",
        "language": "pt",
        "task": "transcribe",
        "precision_mode": "accurate",
        "diarize": True,
        "export_srt": False,
        "export_txt": True,
        "export_md": True,
        "export_vtt": False,
        "export_csv": False,
        "export_json": False,
    },
    "YouTube Subtitles (42 chars)": {
        "model": "large-v3-turbo",
        "language": "auto",
        "task": "transcribe",
        "precision_mode": "accurate",
        "diarize": False,
        "wrap_subtitles": True,
        "max_chars_per_line": 42,
        "export_srt": True,
        "export_vtt": True,
        "export_txt": False,
        "export_md": False,
    },
    "Fast Podcast": {
        "model": "small",
        "language": "auto",
        "task": "transcribe",
        "precision_mode": "fast",
        "diarize": True,
        "export_srt": False,
        "export_txt": True,
        "export_md": True,
    },
}


def ensure_config_dir():
    """Creates the configuration directory if it does not exist."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)


def load_app_config():
    """Loads application settings from disk with defaults."""
    ensure_config_dir()
    default_config = {
        "app_language": "en_US",        # "en_US", "pt_BR", "es_ES"
        "model": "large-v3-turbo",
        "language": "pt",
        "task": "transcribe",
        "precision_mode": "accurate",   # "fast" (beam=1) or "accurate" (beam=5)
        "device_mode": "auto",          # "auto", "cuda", "cpu"
        "word_timestamps": False,
        "wrap_subtitles": True,
        "max_chars_per_line": 42,
        "diarize": False,
        "export_srt": True,
        "export_txt": True,
        "export_vtt": False,
        "export_md": True,
        "export_csv": False,
        "export_json": False,
        "use_custom_output": False,
        "custom_output_dir": str(Path.home() / "Documents" / "Transcriptions"),
        "subfolder_by_date": False,
        "post_action": "sound",         # "none", "sound", "suspend", "shutdown"
        "ollama_url": "http://127.0.0.1:11434",
        "ollama_model": "llama3.2:latest",
        "initial_prompt": ""
    }
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                saved = json.load(f)
                default_config.update(saved)
        except Exception:
            pass
    return default_config


def save_app_config(cfg):
    """Saves application settings to disk."""
    ensure_config_dir()
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def load_history():
    """Loads saved transcription history from disk."""
    ensure_config_dir()
    if HISTORY_FILE.exists():
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data if isinstance(data, list) else []
        except Exception:
            return []
    return []


def append_history(item_data):
    """Prepends a completed transcription record to history.json (capped at 200 items)."""
    ensure_config_dir()
    history = load_history()
    history.insert(0, item_data)
    history = history[:200]
    try:
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(history, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def clear_history():
    """Clears all records in history.json."""
    ensure_config_dir()
    try:
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump([], f)
    except Exception:
        pass


def load_presets():
    """Loads configuration presets (merged with built-in defaults)."""
    ensure_config_dir()
    presets = {k: v.copy() for k, v in DEFAULT_PRESETS.items()}
    if PRESETS_FILE.exists():
        try:
            with open(PRESETS_FILE, "r", encoding="utf-8") as f:
                saved = json.load(f)
                if isinstance(saved, dict):
                    presets.update(saved)
        except Exception:
            pass
    return presets


def save_presets(presets):
    """Saves configuration presets to disk."""
    ensure_config_dir()
    try:
        with open(PRESETS_FILE, "w", encoding="utf-8") as f:
            json.dump(presets, f, ensure_ascii=False, indent=2)
    except Exception:
        pass
