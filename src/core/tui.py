"""TUI intro loop - question- Big like- offer- fake sudo."""
import random

from . import art, lang as L, secrets
from .passcheck import is_weak
from .term import Quit, cline, dwidth, fit, out, paint, pump, render, size

KONAMI = ["UP", "UP", "DOWN", "DOWN", "LEFT", "RIGHT", "LEFT", "RIGHT", "b", "a"]


def art_block(lines, cols, w):
    left = max(0, (cols - w) // 2)
    return [" " * left + l for l in lines]


def option_line(cols, opts, sel):
    plain, styled = [], []
    for i, o in enumerate(opts):
        txt = ("> " if i == sel else "  ") + "%d) %s" % (i + 1, o)
        plain.append(txt)
        styled.append(paint(txt, "7") if i == sel else txt)
    total = sum(dwidth(p) for p in plain) + 4 * (len(opts) - 1)
    return " " * max(0, (cols - total) // 2) + "    ".join(styled)


RAINBOW = ["31", "33", "32", "36", "34", "35"]
FA_KEYS = {"ض": "q", "م": "l", "ش": "a", "ذ": "b"}  # same Persian layout


def _sparkle(cols):
    row = [" "] * cols
    for _ in range(max(6, cols // 8)):
        row[random.randrange(cols)] = random.choice("*+.")
    return "".join(row)


def _egg(keys, t, S):
    secrets.mark("konami")
    aw, ah = S["art_width"], S["art_height"]
    pic = art.load("easter_konami.txt", aw, ah)
    text = t.lines("konami_text")
    for tick in range(50):
        cols, _ = size()
        left = " " * max(0, (cols - aw) // 2)
        lines = [paint(left + row, "1", RAINBOW[(i + tick) % 6]) for i, row in enumerate(pic)]
        lines.append(paint(_sparkle(cols), RAINBOW[tick % 6]))
        lines += [cline(l, cols, "1", RAINBOW[(tick + i) % 6]) for i, l in enumerate(text)]
        render(lines)
        if {"ENTER", "ESC"} & set(pump(keys, 0.1)) and tick > 8:
            break


def intro(keys, t, S, lang):
    aw, ah = S["art_width"], S["art_height"]
    frames = art.loop_frames(aw, ah)

    def prep(tt):
        return tt.lines("about"), [tt["opt_know"], tt["opt_dont_know"]]

    about, opts = prep(t)
    total = sum(len(l) for l in about)
    typed = fi = sel = 0
    hist = []
    while True:
        cols, _ = size()
        lines = art_block(frames[fi % len(frames)], cols, aw) + [""]
        fi += 1
        left = typed
        for l in about:
            l = fit(l, cols - 2)
            lines.append(" " * max(0, (cols - dwidth(l)) // 2) + l[:left])
            left = max(0, left - len(l))
        done = typed >= total
        lines.append("")
        if done:
            lines += [cline(t["question"], cols, "1"), option_line(cols, opts, sel),
                      cline(t["hint"], cols, "2")]
        render(lines)
        typed += 3
        for k in pump(keys, S["frame_delay"], True):
            low = k.lower() if len(k) == 1 else k
            low = FA_KEYS.get(low, low)
            if low == "q":
                raise Quit
            hist = (hist + [low])[-10:]
            if hist == KONAMI:
                hist = []
                _egg(keys, t, S)
                continue
            if low == "l":  # switch language (fa <-> en) on the fly
                was_done = typed >= total
                lang = "en" if lang == "fa" else "fa"
                t = L.load_texts(lang)
                about, opts = prep(t)
                total = sum(len(l) for l in about)
                typed = total if was_done else typed
                continue
            if not done:
                if k in ("ENTER", "1", "2"):
                    typed = total
                continue
            if k in ("LEFT", "UP"):
                sel = (sel - 1) % 2
            elif k in ("RIGHT", "DOWN"):
                sel = (sel + 1) % 2
            elif k in ("1", "2"):
                return int(k) - 1, t
            elif k == "ENTER":
                return sel, t


def _hearts(keys, t, S):
    aw, ah = S["art_width"], S["art_height"]
    pic = art.load("big_like.txt", aw, ah)
    target, likes, drops = int(S["likes_before_offer"]), 0, []
    while True:
        cols, rows = size()
        rain = max(0, min(8, rows - ah - 3))
        drops = [[x, y + 1] for x, y in drops if y + 1 < rain]
        if rain:
            drops += [[random.randrange(cols), 0] for _ in range(3)]
        grid = [[" "] * cols for _ in range(rain)]
        for x, y in drops:
            grid[y][x] = paint("♥", "31")
        lines = art_block(pic, cols, aw)
        lines += [cline("♥  %s  ♥" % t["like_title"], cols, "1;31"),
                  cline(t["like_counter"].replace("{n}", str(likes)), cols, "1")]
        lines += ["".join(r) for r in grid]
        render(lines)
        if likes >= target:
            pump(keys, 1.2, True)
            return
        likes += 1
        pump(keys, 0.15, True)


def _offer(keys, t):
    opts = t.lines("offer_options")
    body = t.lines("offer_text")
    sel = 0
    while True:
        cols, _ = size()
        lines = [""] + [cline(l, cols, "1") for l in body] + [
            "", option_line(cols, opts, sel), "", cline(t["hint"], cols, "2")]
        render(lines)
        k = keys.read()
        if k in ("CTRL_C", "CTRL_D"):
            raise Quit
        if k in ("LEFT", "UP"):
            sel = (sel - 1) % len(opts)
        elif k in ("RIGHT", "DOWN"):
            sel = (sel + 1) % len(opts)
        elif k == "ENTER":
            return
        elif k.isdigit() and 1 <= int(k) <= len(opts):
            return


def _ask_password(keys, t):
    prompt = t["sudo_prompt"] + " "
    pw = ""
    render(["", "  " + prompt])
    out("\033[?25h\033[2;%dH" % (dwidth(prompt) + 3))
    while True:
        k = keys.read()
        if k == "ENTER":
            break
        if k in ("CTRL_C", "CTRL_D"):
            raise Quit
        if k == "BACKSPACE":
            pw = pw[:-1]
        elif len(k) == 1 and k.isprintable():
            pw += k
    out("\033[?25l")
    return pw


def _message(keys, t, S, body, footer, art_name=None, color="1"):
    cols, _ = size()
    aw, ah = S["art_width"], S["art_height"]
    lines = (art_block(art.load(art_name, aw, ah), cols, aw) if art_name else []) + [""]
    lines += [cline(l, cols, color) for l in body] + ["", cline(footer, cols, "7")]
    render(lines)
    while True:
        k = keys.read()
        if k == "ENTER":
            return
        if k in ("CTRL_C", "CTRL_D"):
            raise Quit


def like_flow(keys, t, S):
    _hearts(keys, t, S)
    _offer(keys, t)
    while True:
        pw = _ask_password(keys, t)
        weak = is_weak(pw)
        del pw  # never stored printed or sent anywhere
        if weak:
            _message(keys, t, S, t.lines("weak_password"), t["retry_footer"], None, "33")
        else:
            _message(keys, t, S, t.lines("gotcha_text"), t["exit_footer"], "gotcha.txt", "1;32")
            return
