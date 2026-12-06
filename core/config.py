import json
import os

VERSION = "1.1.1"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")

DEFAULTS = {
    "art_width": 60,
    "art_height": 14,
    "frame_delay": 0.12,
    "likes_before_offer": 25,
    "delete_duration": 14,
}


def asset(*parts):
    return os.path.join(ASSETS, *parts)


def _load():
    s = dict(DEFAULTS)
    try:
        with open(asset("settings.json"), encoding="utf-8-sig") as f:
            s.update(json.load(f))
    except (OSError, ValueError):
        pass
    return s


SETTINGS = _load()
