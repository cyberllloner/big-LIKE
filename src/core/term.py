"""Low-level ANSI-text width- raw keyboard input."""
import atexit
import os
import shutil
import signal
import sys
import time
import unicodedata

IS_WIN = os.name == "nt"
if IS_WIN:
    import msvcrt
else:
    import select
    import termios

def _enable_ansi_on_windows():
    try:
        import ctypes
        k32 = ctypes.windll.kernel32
        handle = k32.GetStdHandle(-11)
        mode = ctypes.c_uint32()
        if k32.GetConsoleMode(handle, ctypes.byref(mode)):
            old = mode.value
            if k32.SetConsoleMode(handle, old | 0x0004):
                atexit.register(k32.SetConsoleMode, handle, old)
    except Exception:
        pass


if IS_WIN:
    _enable_ansi_on_windows()

COLOR = sys.stdout.isatty() and "NO_COLOR" not in os.environ


class Quit(Exception):
         """Raised in the TUI presses Ctrl+C / Ctrl+D."""


def paint(text, *codes):
    if not COLOR or not codes:
        return text
    return "\033[" + ";".join(codes) + "m" + text + "\033[0m"


def out(s):
    sys.stdout.write(s)
    sys.stdout.flush()


def size():
    c = shutil.get_terminal_size((80, 24))
    return c.columns, c.lines


def dwidth(s):
    """Display width"""
    w = 0
    for ch in s:
        if unicodedata.combining(ch) or unicodedata.category(ch) in ("Mn", "Me", "Cf"):
            continue
        w += 2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1
    return w


def fit(s, width, ellipsis=True):
    if dwidth(s) <= width:
        return s
    limit = width - 1 if ellipsis else width
    res, w = "", 0
    for ch in s:
        cw = dwidth(ch)
        if w + cw > limit:
            break
        res += ch
        w += cw
    return res + ("…" if ellipsis else "")


def pad(s, width):
    return s + " " * max(0, width - dwidth(s))


def cline(text, cols, *codes):
    """Centered styled line."""
    text = fit(text, cols - 2)
    return " " * max(0, (cols - dwidth(text)) // 2) + paint(text, *codes)


class Screen:
    def __init__(self):
        self.active = False

    def on(self):
        out("\033[?1049h\033[?25l\033[2J")
        self.active = True

    def off(self):
        if self.active:
            out("\033[?25h\033[?1049l")
            self.active = False


def render(lines):
    _, rows = size()
    buf = ["\033[H"]
    for i, line in enumerate(lines[:rows]):
        buf.append("\033[%d;1H%s\033[K" % (i + 1, line))
    buf.append("\033[J")
    out("".join(buf))


_CTRL = {3: "CTRL_C", 4: "CTRL_D", 26: "CTRL_Z", 28: "CTRL_BACKSLASH",
         13: "ENTER", 10: "ENTER", 8: "BACKSPACE", 127: "BACKSPACE", 27: "ESC"}


def _map(ch):
    o = ord(ch)
    return _CTRL.get(o) or ("OTHER" if o < 32 else ch)


class Keys:
    """Raw keyboard input. Ctrl+C/Z/D/\\ arrive as normal keys (signals are off)."""

    def __init__(self):
        self._queue = []

    def __enter__(self):
        self._old_term = signal.signal(signal.SIGTERM, lambda *a: sys.exit(1))
        if IS_WIN:
            self._old_int = signal.signal(signal.SIGINT, lambda *a: self._queue.append("CTRL_C"))
        else:
            self.fd = sys.stdin.fileno()
            self._old = termios.tcgetattr(self.fd)
            new = termios.tcgetattr(self.fd)
            new[0] &= ~(termios.IXON | termios.ICRNL)
            new[3] &= ~(termios.ICANON | termios.ECHO | termios.ISIG | termios.IEXTEN)
            new[6][termios.VMIN] = 1
            new[6][termios.VTIME] = 0
            termios.tcsetattr(self.fd, termios.TCSADRAIN, new)
        return self

    def __exit__(self, *exc):
        if IS_WIN:
            signal.signal(signal.SIGINT, self._old_int)
        else:
            termios.tcsetattr(self.fd, termios.TCSAFLUSH, self._old)
        signal.signal(signal.SIGTERM, self._old_term)
        return False

    def read(self, timeout=None):
        """Returns a key name, a single character, or None on timeout."""
        return self._read_win(timeout) if IS_WIN else self._read_posix(timeout)

    def _read_win(self, timeout):
        end = None if timeout is None else time.monotonic() + timeout
        while True:
            if self._queue:
                return self._queue.pop(0)
            if msvcrt.kbhit():
                ch = msvcrt.getwch()
                if ch in ("\x00", "\xe0"):
                    return {"H": "UP", "P": "DOWN", "K": "LEFT", "M": "RIGHT"}.get(msvcrt.getwch(), "OTHER")
                return _map(ch)
            if end is not None and time.monotonic() >= end:
                return None
            time.sleep(0.01)

    def _read_posix(self, timeout):
        if not select.select([self.fd], [], [], timeout)[0]:
            return None
        b = os.read(self.fd, 1)
        if not b:
            raise EOFError
        c = b[0]
        if c == 0x1B:
            if not select.select([self.fd], [], [], 0.03)[0]:
                return "ESC"
            first = os.read(self.fd, 1)
            if first not in (b"[", b"O"):
                return "OTHER"
            seq = first
            while select.select([self.fd], [], [], 0.03)[0]:
                ch = os.read(self.fd, 1)
                seq += ch
                if 0x40 <= ch[0] <= 0x7E:
                    break
            return {b"[A": "UP", b"[B": "DOWN", b"[C": "RIGHT", b"[D": "LEFT",
                    b"OA": "UP", b"OB": "DOWN", b"OC": "RIGHT", b"OD": "LEFT"}.get(seq, "OTHER")
        if c >= 0xC0:
            n = 1 if c < 0xE0 else 2 if c < 0xF0 else 3
            rest = b""
            while len(rest) < n:
                chunk = os.read(self.fd, n - len(rest))
                if not chunk:
                    break
                rest += chunk
            return (bytes([c]) + rest).decode("utf-8", "ignore") or "OTHER"
        if c >= 0x80:
            return "OTHER"
        return _map(chr(c))


def pump(keys, seconds, quit_keys=False):
    end = time.monotonic() + seconds
    got = []
    while True:
        rem = end - time.monotonic()
        if rem <= 0:
            break
        k = keys.read(rem)
        if k is None:
            continue
        if quit_keys and k in ("CTRL_C", "CTRL_D"):
            raise Quit
        got.append(k)
    return got
