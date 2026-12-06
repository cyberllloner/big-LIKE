#!/bin/sh
cd "$(dirname "$0")" || exit 1
for p in python3 python; do
  command -v "$p" >/dev/null 2>&1 && exec "$p" main.py "$@"
done
echo "Python 3 is required." >&2
exit 1
