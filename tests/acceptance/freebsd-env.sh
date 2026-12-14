#!/bin/sh
set -eu
# Run only inside the disposable FreeBSD acceptance VM.
test "$(uname -s)" = FreeBSD
test "$(id -u)" = 0
# Resolve the available Python-flavored package from the actual repository.
available=$(pkg rquery -a '%n' | grep -E '^py3[0-9]+-fonttools$' | sort -u)
printf 'Available fontTools packages:\n%s\n' "$available"
test -n "$available"
candidate=$(printf '%s\n' "$available" | head -n 1)
minor=${candidate#py3}
minor=${minor%-fonttools}
case "$minor" in ''|*[!0-9]*) exit 1;; esac
pkg install -y "$candidate"
python="python3.$minor"
command -v "$python"
"$python" -c 'import sys, fontTools; print(sys.version); print("fontTools", fontTools.__version__)'
"$python" tests/acceptance/freebsd.py
