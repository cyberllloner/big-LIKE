import glob

from .config import asset
from .term import fit, pad

_cache = {}


def _placeholder(label, w, h):
    inner = w - 2
    rows = ["+" + "-" * inner + "+"] + ["|" + " " * inner + "|" for _ in range(h - 2)] + ["+" + "-" * inner + "+"]
    rows[h // 2] = "|" + label[:inner].center(inner) + "|"
    return rows


def _fix(lines, w, h):
    lines = [pad(fit(l.expandtabs(4), w, False), w) for l in lines[:h]]
    while len(lines) < h:
        lines.append(" " * w)
    return lines


def _read(path):
    with open(path, encoding="utf-8-sig") as f:
        return f.read().splitlines()


def load(name, w, h):
    key = (name, w, h)
    if key not in _cache:
        try:
            lines = _read(asset("art", *name.split("/")))
        except OSError:
            lines = _placeholder("MISSING: art/" + name, w, h)
        _cache[key] = _fix(lines, w, h)
    return _cache[key]


def loop_frames(w, h):
    frames = []
    for p in sorted(glob.glob(asset("art", "loop", "*.txt"))):
        try:
            frames.append(_fix(_read(p), w, h))
        except OSError:
            pass
    return frames or [_fix(_placeholder("MISSING: art/loop/*.txt", w, h), w, h)]
