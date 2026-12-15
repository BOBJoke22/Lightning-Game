"""Persistent user preferences stored in %LOCALAPPDATA%\\FrameRateFoundry\preferences.json."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

def _prefs_path() -> Path:
    root = Path(os.environ.get("LOCALAPPDATA", Path.home()))
    folder = root / "FrameRateFoundry"
    folder.mkdir(parents=True, exist_ok=True)
    return folder / "preferences.json"

def load_prefs() -> dict[str, Any]:
    path = _prefs_path()
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}

def save_pref(key: str, value: Any) -> None:
    data = load_prefs()
    data[key] = value
    try:
        _prefs_path().write_text(json.dumps(data, indent=2), encoding="utf-8")
    except OSError:
        pass
