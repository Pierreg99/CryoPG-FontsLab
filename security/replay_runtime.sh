#!/usr/bin/env bash
set -euo pipefail
test "$(uname -s)" = Linux
test "$(uname -m)" = x86_64
python -c 'import sys; assert sys.version_info[:2]==(3,12)'
mkdir -p .wheelhouse .project-wheel
pins=requirements/runtime-linux-py312.in
lock=requirements/runtime-linux-py312.lock
if [[ -f "$lock" ]]; then
  python -m pip --isolated download --only-binary=:all: --no-deps --require-hashes -r "$lock" -d .wheelhouse
else
  python -m pip --isolated download --only-binary=:all: --no-deps -r "$pins" -d .wheelhouse
fi
python security/runtime_lock.py lock "$pins" .wheelhouse "$lock" runtime-wheel-hashes.json
python -m venv .runtime
.runtime/bin/python -m pip --isolated install --no-index --find-links .wheelhouse --require-hashes -r "$lock"
# Build tooling is not covered by the runtime lock. Keep the distinction explicit.
python -m pip wheel --no-deps . -w .project-wheel
.runtime/bin/python -m pip --isolated install --no-index --no-deps .project-wheel/*.whl
.runtime/bin/python -m pip check
.runtime/bin/python -m pip freeze --all > resolved-dependencies.txt
.runtime/bin/python -m unittest discover -s tests -v
# Demonstrate fail-closed hash replay with a deliberately incorrect digest.
sed -E 's/sha256:[a-f0-9]{64}/sha256:0000000000000000000000000000000000000000000000000000000000000000/g' "$lock" > bad.lock
if python -m pip --isolated download --no-index --find-links .wheelhouse --require-hashes --no-deps -r bad.lock -d .bad-wheels > bad-lock.log 2>&1; then
  echo 'Tampered lock unexpectedly accepted' >&2; exit 1
fi
grep -i 'do not match the hashes' bad-lock.log
echo 'Runtime wheel SHA-256 replay and tampered-lock rejection passed'
