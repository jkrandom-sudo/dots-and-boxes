"""Persistent settings (~/.dotsandboxes_settings.json)."""
import json
from pathlib import Path
from typing import Any, Dict

DEFAULT_PATH = Path.home() / ".dotsandboxes_settings.json"

MIN_SIZE, MAX_SIZE = 2, 6

DEFAULTS: Dict[str, Any] = {
    "lang": "zh",
    "sound": True,
    "volume": 1,
    "size": 3,
}


def load(path: Path = None) -> Dict[str, Any]:
    if path is None:
        path = DEFAULT_PATH
    s = dict(DEFAULTS)
    if path.exists():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                for k in DEFAULTS:
                    if k in data:
                        s[k] = data[k]
        except (OSError, json.JSONDecodeError):
            pass
    if not (MIN_SIZE <= s["size"] <= MAX_SIZE):
        s["size"] = DEFAULTS["size"]
    return s


def save(settings: Dict[str, Any], path: Path = None) -> None:
    if path is None:
        path = DEFAULT_PATH
    try:
        path.write_text(json.dumps(settings, ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError:
        pass


def cycle_lang(lang: str) -> str:
    return "en" if lang == "zh" else "zh"


def cycle_volume(v: int) -> int:
    return (v + 1) % 4


def cycle_size(s: int) -> int:
    nxt = s + 1
    if nxt > MAX_SIZE:
        nxt = MIN_SIZE
    return nxt
