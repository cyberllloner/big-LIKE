# Big LIKE 🗑️👍

A terminal-based **prank/simulation script** inspired by that one legendary IT figure we all know.

You know the type:

- His catchphrase is **“Big Like!”** — said with total confidence, usually right after explaining something that makes no sense.
- He is an “IT man” with **dozens of courses** that are… *not exactly high quality*.
- And yes — he is also their **“certified trainer.”** (The companies may not know this.)

This script is a loving, terminal-shaped tribute to that energy.

## What it actually does

It’s a fake “system nuke” / interactive skit that runs in your terminal. It plays ASCII art, asks for a sudo password, pretends to delete things, and has a few easter eggs — all in the spirit of a “Big Like”–grade IT lesson.

You can run it, laugh at it, and then customize everything so the joke is yours.

## Features

- **Bilingual UI** — Persian and English (`fa` / `en`)
- **Fake “deletion” sequence** with progress and fake paths
- **Sudo password prank** — if you type a “strong” password, it shows a `gotcha` screen
- **Konami code easter egg** with a gamepad art
- **Fake kernel panic** screen
- **Fully customizable art and text** — no coding required for most changes
- **“I know this person”** reaction — a special art screen for when the joke lands

## Run it

```bash
python3 main.py
```

Or:

```bash
./bigLike.sh
```

**Flags:**

- `-h` / `--help` — Show help
- `-v` / `--version` — Show version
- `-a` / `--author` — Show author info
- `-l` / `--lang fa|en` — Force language

**In the app:**

- `L` — switch between Persian and English
- `q` — quit (on the first screen)

## Make it yours (the “Big Like” way: overpromise, then customize)

Almost everything the user sees is in `assets/`. You do **not** need to touch the code.

### Art files

Every `.txt` art file must be **exactly 60 columns × 14 lines**.
Plain text only. No ANSI colors. Save as UTF-8.

- `assets/art/loop/frame01.txt`, `frame02.txt`, … — Looping skit (played in name order; add as many as you want)
- `assets/art/big_like.txt` — Shown when the user says “I know this person”
- `assets/art/gotcha.txt` — Shown when a strong sudo password is entered
- `assets/art/install_os.txt` — Final screen of the fake-delete path
- `assets/art/easter_konami.txt` — Konami-code art (a default gamepad is included; replace it if you like)

### Text and settings

- `assets/texts/fa.json`, `assets/texts/en.json` — **All** UI text. Anything in `[brackets]` is a placeholder you should replace.
- `assets/settings.json` — Art size, animation speed, number of likes, delete duration
- `assets/persian_terminals.txt` — Names of terminals that render Persian (one per line)
- `assets/fake_paths.txt` — Fake paths shown while “deleting”
- `assets/kernel_panic.txt` — Fake kernel panic text

> ⚠️ **Do not edit** `main.py`, `run.sh`, or anything in `core/` unless you know exactly what you’re doing. The whole customization layer is designed to keep you out of there.

## Why “Big Like”?

Because every great IT lesson needs a catchphrase, a certificate wall, and at least one course that should never have been published.

This repo is a joke. Please treat it like one.

## License

This project is licensed under the **GNU General Public License v3.0 (GPL-3.0)**.
