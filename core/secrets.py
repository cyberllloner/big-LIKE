
import json
import os

from .config import ROOT

ALL = ("konami", "ctrlc")
PATH = os.path.join(ROOT, ".big-like-progress.json") 


def load():
    try:
        with open(PATH, encoding="utf-8") as f:
            data = json.load(f)
        return {k for k in ALL if data.get(k)}
    except Exception:
        return set()


def mark(name):
    if name not in ALL:
        return
    found = load()
    if name in found:
        return
    found.add(name)
    try:
        with open(PATH, "w", encoding="utf-8") as f:
            json.dump({k: True for k in found}, f)
    except OSError:
        pass
