#!/bin/sh
set -eu
[ "$#" -eq 1 ] || { echo "Usage: sh installers/install.sh FONT.ttf" >&2; exit 2; }
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
exec python3 "$ROOT/fontslab.py" install "$1"
