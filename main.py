#!/usr/bin/env python3
"""Big Like - fun. Edit only the files in assets/."""
import sys

sys.dont_write_bytecode = True

from core import cli, lang as L, term, tui
from core.config import SETTINGS as S, VERSION
from core.prank import Prank


def main(argv):
    opts = cli.parse(argv)
    lang = opts["lang"] or L.detect()
    t = L.load_texts(lang)

    if opts["bad"] is not None:
        print(L.fmt(t["invalid_flag"], flag=opts["bad"], allowed=cli.ALLOWED), file=sys.stderr)
        return 2
    if opts["action"] == "help":
        cli.print_help(t)
        return 0
    if opts["action"] == "version":
        print(L.fmt(t["version_text"], version=VERSION))
        return 0
    if opts["action"] == "author":
        for l in t.lines("author_text"):
            print(l)
        return 0
    if opts["action"] == "secret":
        cli.print_secrets(t)
        return 0

    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        print(t["need_tty"], file=sys.stderr)
        return 1
    need_c = S["art_width"] + 2
    need_r = S["art_height"] + max(len(L.load_texts(c).lines("about")) for c in ("fa", "en")) + 5
    cols, rows = term.size()
    if cols < need_c or rows < need_r:
        print(L.fmt(t["terminal_too_small"], cols=need_c, rows=need_r, w=cols, h=rows), file=sys.stderr)
        return 1

    screen = term.Screen()
    try:
        with term.Keys() as keys:
            screen.on()
            try:
                choice, t = tui.intro(keys, t, S, lang)  # language change L key
                if choice == 0:
                    tui.like_flow(keys, t, S)
                    return 0
            finally:
                screen.off()
            Prank(keys, t, S).run()
    except (term.Quit, EOFError, KeyboardInterrupt):
        print()
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
