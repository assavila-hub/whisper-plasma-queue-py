"""Shared UI design loader (~/.config/whisper_queue/ui_design.json) synced with Whisper AI - GO."""

import json
import shutil
from pathlib import Path

from whisper_app.core.config import CONFIG_DIR, ensure_config_dir

SHARED_DESIGN_FILE = CONFIG_DIR / "ui_design.json"
REPO_DESIGN_FILE = Path(__file__).resolve().parents[2] / "ui_design.json"

DEFAULT_DESIGN = {
    "theme_name": "Catppuccin Mocha",
    "window_width": 1280,
    "window_height": 820,
    "font_size": 13,
    "border_radius": 8,
    "colors": {
        "base": "#1e1e2e",
        "mantle": "#181825",
        "crust": "#11111b",
        "surface0": "#313244",
        "surface1": "#45475a",
        "surface2": "#585b70",
        "text": "#cdd6f4",
        "subtext": "#a6adc8",
        "muted": "#6c7086",
        "blue": "#89b4fa",
        "lavender": "#b4befe",
        "green": "#a6e3a1",
        "teal": "#94e2d5",
        "red": "#f38ba8",
        "peach": "#fab387",
        "yellow": "#f9e2af",
    },
}


def load_ui_design():
    """Loads the shared ui_design.json used by both Whisper AI - PI and Whisper AI - GO."""
    ensure_config_dir()
    if not SHARED_DESIGN_FILE.exists() and REPO_DESIGN_FILE.exists():
        try:
            shutil.copy2(REPO_DESIGN_FILE, SHARED_DESIGN_FILE)
        except Exception:
            pass

    design = {**DEFAULT_DESIGN, "colors": DEFAULT_DESIGN["colors"].copy()}
    for candidate in (SHARED_DESIGN_FILE, REPO_DESIGN_FILE):
        if candidate.exists():
            try:
                data = json.loads(candidate.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    colors = data.get("colors", {})
                    design.update({k: v for k, v in data.items() if k != "colors"})
                    if isinstance(colors, dict):
                        design["colors"].update(colors)
                    break
            except Exception:
                pass
    return design
