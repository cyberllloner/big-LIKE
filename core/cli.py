from . import secrets

ALLOWED = "-h/--help, -v/--version, -a/--author, -s/--secret, -l/--lang <fa|en>"
ACTIONS = {"-h": "help", "--help": "help", "-v": "version", "--version": "version",
           "-a": "author", "--author": "author", "-s": "secret", "--secret": "secret"}


def parse(args):
    res = {"action": "run", "lang": None, "bad": None}
    i = 0
    while i < len(args):
        a = args[i]
        if a in ACTIONS:
            if res["action"] == "run":
                res["action"] = ACTIONS[a]
        elif a in ("-l", "--lang") or a.startswith("--lang="):
            if "=" in a:
                val = a.split("=", 1)[1]
            else:
                i += 1
                val = args[i] if i < len(args) else ""
            if val in ("fa", "en"):
                res["lang"] = val
            else:
                res["bad"] = a if "=" in a else ("%s %s" % (a, val)).strip()
                return res
        else:
            res["bad"] = a
            return res
        i += 1
    return res


def print_help(t):
    for l in t.lines("help_text"):
        print(l)
    print()
    print(t["usage"])
    flags = t["flags"]
    if isinstance(flags, dict):
        for flag, desc in flags.items():
            print("  %-22s %s" % (flag, desc))


def _d(t, key):
    v = t[key]
    return v if isinstance(v, dict) else {}


def print_secrets(t):
    found = secrets.load()
    names, hints = _d(t, "secret_names"), _d(t, "secret_hints")
    print(t["secret_title"])
    print(t["secret_progress"].replace("{found}", str(len(found))).replace("{total}", str(len(secrets.ALL))))
    print()
    for i, key in enumerate(secrets.ALL, 1):
        if key in found:
            print("  %d. [x] %s" % (i, names.get(key, key)))
        else:
            print("  %d. [ ] ???" % i)
            print("      %s %s" % (t["secret_hint_label"], hints.get(key, "")))
    if len(found) == len(secrets.ALL):
        print()
        print(t["secret_all"])
