#!/usr/bin/env bash
set -euo pipefail
test "$(uname -s)" = Linux
test "$(uname -m)" = x86_64
python -c 'import sys; assert sys.version_info[:2]==(3,12)'
lock=requirements/build-linux-py312.lock
test -s "$lock"
mkdir -p .build-wheelhouse .project-wheel
python -m pip --isolated download --only-binary=:all: --no-deps --require-hashes -r "$lock" -d .build-wheelhouse
python security/runtime_lock.py lock requirements/build-linux-py312.in .build-wheelhouse "$lock" build-wheel-hashes.json
root=$PWD
export SOURCE_DATE_EPOCH=$(git show -s --format=%ct HEAD)
export PYTHONHASHSEED=0 TZ=UTC LC_ALL=C.UTF-8
export PIP_NO_INDEX=1 PIP_DISABLE_PIP_VERSION_CHECK=1
for tag in a b; do
  python -m venv ".build-env-$tag"
  ".build-env-$tag/bin/python" -m pip --isolated install --no-index --find-links "$root/.build-wheelhouse" --require-hashes -r "$lock"
  ".build-env-$tag/bin/python" -m pip check
  mkdir ".build-src-$tag" ".build-out-$tag"
  git archive HEAD | tar -x -C ".build-src-$tag"
  (cd ".build-src-$tag"; "$root/.build-env-$tag/bin/python" -m pip --isolated wheel --no-index --no-deps --no-build-isolation . -w "$root/.build-out-$tag")
done
python - <<'PY'
import hashlib,json,os,sys
from pathlib import Path
import shutil
import zipfile
left=list(Path(".build-out-a").glob("*.whl"));right=list(Path(".build-out-b").glob("*.whl"))
assert len(left)==len(right)==1 and left[0].name==right[0].name
for p in (left[0],right[0]):
    with zipfile.ZipFile(p) as z:assert z.testzip() is None
a=left[0].read_bytes();b=right[0].read_bytes()
result={"schema":"cryofont.build-replay.v1","filename":left[0].name,"source_date_epoch":os.environ["SOURCE_DATE_EPOCH"],"python":sys.version.split()[0],"sha256_a":hashlib.sha256(a).hexdigest(),"sha256_b":hashlib.sha256(b).hexdigest(),"byte_identical":a==b,"bytes":len(a)}
Path("build-replay.json").write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps(result,sort_keys=True))
assert a==b,"Independent clean wheel builds differ"
shutil.copyfile(left[0],Path(".project-wheel")/left[0].name)
PY
echo 'Hash-locked build backend and two clean wheel builds passed'
