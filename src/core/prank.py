"""fake `rm -rf /`"""
import random
import string
import time

from . import art, secrets
from .config import asset
from .term import cline, fit, out, paint, pump, size

DIRS = ["/boot", "/home", "/opt", "/srv", "/var", "/etc", "/usr", "/lib", "/sbin", "/bin", "/root"]
PSEUDO = ["/proc/1/mem", "/proc/kcore", "/sys/kernel/security", "/dev/sda", "/dev/mem", "/sys/firmware/efi"]
ERRS = ["Operation not permitted", "Device or resource busy", "Read-only file system"]
BASES = ["/usr/lib", "/usr/share", "/var/lib", "/etc", "/opt", "/usr/bin", "/lib/modules/6.1.0",
         "/home/user/Documents", "/var/log", "/usr/include", "/usr/share/doc"]
RAINBOW = ["31", "33", "32", "36", "34", "35"]
EXTS = ["", ".so", ".conf", ".log", ".py", ".dat", ".so.1", ".h", ".gz"]


def _lines(name):
    try:
        with open(asset(name), encoding="utf-8-sig") as f:
            return [l.rstrip("\n") for l in f if l.strip() and not l.startswith("#")]
    except OSError:
        return []


def _synth():
    name = "".join(random.choices(string.ascii_lowercase, k=random.randint(4, 9)))
    return "%s/%s%s" % (random.choice(BASES), name, random.choice(EXTS))


class Prank:
    def __init__(self, keys, t, S):
        self.keys, self.t, self.S = keys, t, S
        self.c = 0          # Ctrl+C counter
        self.pct = 0
        self.bar = False

    # ---- output helpers -------------------------------------------------
    def _bar_text(self):
        n = int(30 * self.pct / 100)
        return "[%s%s] %3d%%  ETA: ∞" % ("#" * n, "-" * (30 - n), self.pct)

    def say(self, text, *codes):
        out("\r\033[K" + paint(text, *codes) + "\n" + (self._bar_text() if self.bar else ""))

    def nap(self, sec):
        for k in pump(self.keys, sec):
            self.handle(k)

    # ---- fake answers to control keys ----------------------------------
    def handle(self, k):
        t = self.t
        if k == "CTRL_C":
            self.c += 1
            msgs = t.lines("ctrl_c_msgs")
            if self.c < 10:
                self.say(msgs[min(self.c - 1, len(msgs) - 1)], "33")
            elif self.c == 10:  # Easter egg: Ctrl+C resigns
                self.say(t["ctrl_c_resigned"], "1;31")
                for l in t.lines("ctrl_c_certificate"):
                    self.say(l, "36")
            elif self.c == 17:  # Easter egg #2: seventeen presses
                secrets.mark("ctrlc")
                for i, l in enumerate(t.lines("ctrl_c_epic")):
                    self.say(l, "1", RAINBOW[i % 6])
            else:
                self.say(t["ctrl_c_after_resign"], "2")
        elif k == "CTRL_Z":
            self.say(random.choice(t.lines("ctrl_z_msgs")), "33")
        elif k == "CTRL_D":
            self.say(random.choice(t.lines("ctrl_d_msgs")), "33")
        elif k == "CTRL_BACKSLASH":
            self.say(random.choice(t.lines("ctrl_backslash_msgs")), "33")

    # ---- the show -------------------------------------------------------
    def run(self):
        t, S = self.t, self.S
        out("\n" + paint("root@localhost:~# ", "1;32") + "rm -rf --no-preserve-root /\n")
        self.nap(1.0)

        paths = _lines("fake_paths.txt")
        random.shuffle(paths)
        file_time = max(3.0, float(S["delete_duration"]) - 6.0)
        self.bar = True
        out(self._bar_text())
        start, i = time.monotonic(), 0
        while True:
            el = time.monotonic() - start
            if el >= file_time:
                break
            self.pct = min(97, int(el / file_time * 97))
            if random.random() < 0.04:
                self.say("rm: cannot remove '%s': %s" % (random.choice(PSEUDO), random.choice(ERRS)), "31")
            else:
                if paths and random.random() < 0.5:
                    p = paths[i % len(paths)]
                    i += 1
                else:
                    p = _synth()
                self.say("removed '%s'" % p, "2")
            r = random.random()
            self.nap(random.uniform(0.2, 0.5) if r < 0.03 else
                     random.uniform(0.005, 0.03) if r < 0.6 else random.uniform(0.03, 0.12))

        for d in DIRS:
            self.pct = min(99, self.pct + 1)
            self.say("removed directory '%s'" % d, "1;31")
            self.nap(random.uniform(0.2, 0.4))
        self.bar = False
        out("\r\033[K" + paint(t["rm_done"], "1;32") + "\n")
        self.nap(1.2)

        out("\a") 
        for l in _lines("kernel_panic.txt"):
            out(paint(l, "1;31") + "\n")
            self.nap(random.uniform(0.03, 0.15))
        out("\a")
        self.nap(2.0)
        self._install_screen()

    def _install_screen(self):
        t, S = self.t, self.S
        cols, _ = size()
        aw, ah = S["art_width"], S["art_height"]
        out("\033[2J\033[H")
        left = " " * max(0, (cols - aw) // 2)
        lines = [""] + [left + l for l in art.load("install_os.txt", aw, ah)] + [""]
        lines += [cline(l, cols, "1") for l in t.lines("now_install")]
        lines += ["", cline(t["ok_button"], cols, "7"), cline(t["ok_hint"], cols, "2")]
        out("\n".join(lines) + "\n")
        while True:
            k = self.keys.read()
            if k == "ENTER":
                break
            self.handle(k)
        out("\n")
