"""Language detection and text loading."""
import json
import os
import subprocess

from .config import asset


class Texts(dict):
    def __missing__(self, key):
        return "[%s]" % key

    def lines(self, key):
        v = self[key]
        if isinstance(v, str):
            return [v]
        return [str(x) for x in v] or ["[%s]" % key]


def fmt(s, **kw):
    for k, v in kw.items():
        s = s.replace("{%s}" % k, str(v))
    return s


def _ancestors(depth=10):
    """Names of parent processes."""
    names, pid = [], os.getppid()
    for _ in range(depth):
        if pid <= 1:
            break
        try:
            if os.path.isdir("/proc/%d" % pid):
                with open("/proc/%d/stat" % pid) as f:
                    ppid = int(f.read().rsplit(")", 1)[1].split()[1])
                with open("/proc/%d/comm" % pid) as f:
                    names.append(f.read().strip())
                with open("/proc/%d/cmdline" % pid, "rb") as f:
                    names.append(f.read().split(b"\0")[0].decode("utf-8", "ignore"))
            else:
                r = subprocess.run(["ps", "-o", "ppid=,command=", "-p", str(pid)],
                                   capture_output=True, text=True, timeout=1)
                parts = r.stdout.strip().split(None, 1)
                ppid = int(parts[0])
                names.append(parts[1] if len(parts) > 1 else "")
        except Exception:
            break
        pid = ppid
    return names


def _known_terminals():
    try:
        with open(asset("persian_terminals.txt"), encoding="utf-8-sig") as f:
            return [l.strip().lower() for l in f if l.strip() and not l.lstrip().startswith("#")]
    except OSError:
        return ["ekonsole"]


def detect():
    """'fa' if a Persian-capable terminal is detected, otherwise 'en'."""
    hay = [os.environ.get(k, "") for k in ("TERM", "TERM_PROGRAM", "TERMINAL_EMULATOR", "COLORTERM")]
    hay += _ancestors()
    hay = " ".join(hay).lower()
    return "fa" if any(n in hay for n in _known_terminals()) else "en"


def load_texts(lang):
    for code in (lang, "en"):
        try:
            with open(asset("texts", code + ".json"), encoding="utf-8-sig") as f:
                return Texts(json.load(f))
        except (OSError, ValueError):
            continue
    return Texts()
