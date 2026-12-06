# big-LIKE
BIG LIKE - which files YOU edit (everything in assets/):

 - assets/art/loop/frame01.txt, frame02.txt, ...   looping skit (played in name order; add as many as you like)
 - assets/art/big_like.txt                         shown when the user says "I know this person"
 - assets/art/gotcha.txt                           shown when a strong sudo password was entered
 - assets/art/install_os.txt                       final screen of the fake-delete path
 - assets/art/easter_konami.txt                    Konami-code art (a cool default gamepad is included; replace it if you like)
 - assets/texts/fa.json , en.json                  ALL texts. Anything in [brackets] is a placeholder for you.
 - assets/settings.json                            art size, animation speed, number of likes, delete duration
 - assets/persian_terminals.txt                    names of terminals that render Persian (one per line)
 - assets/fake_paths.txt                           fake paths shown while "deleting"
 - assets/kernel_panic.txt                         fake kernel panic text

ART RULES: every .txt art is exactly 60 columns x 14 lines (larger = cropped, smaller = padded).
Plain text only - no ANSI colour codes. Save files as UTF-8.

DO NOT EDIT: main.py, run.sh, core/

RUN:   python3 main.py        or     ./bigLike.sh
FLAGS: -h/--help  -v/--version  -a/--author -l/--lang fa|en
IN THE APP: L = switch Persian/English, q = quit (first screen)
