"""Multi-language UI translation loader (JSON-backed)."""

import json
from pathlib import Path

_LOCALES_DIR = Path(__file__).resolve().parent / "locales"


def _load_translations():
    translations = {}
    for lang_file in sorted(_LOCALES_DIR.glob("*.json")):
        with open(lang_file, "r", encoding="utf-8") as f:
            translations[lang_file.stem] = json.load(f)
    return translations


TRANSLATIONS = _load_translations()
