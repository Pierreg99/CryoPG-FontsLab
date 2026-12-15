"""Deterministic bounded font mutation smoke suite, not coverage-guided fuzzing."""
import hashlib
import json
from pathlib import Path
import random
import subprocess
import tempfile
from fontTools.ttLib import TTFont
from fontslab import inspect_font
from fontslab_generator import generate
from isolated_audit import audit

SEED=73119
def digest(b):return hashlib.sha256(b).hexdigest()

with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp);src=root/"seed.ttf";normalized=root/"normalized.ttf"
    generate({"family":"Cryo Fuzz QA","glyphs":[{"codepoint":65,"advance":600,"commands":[["M",0,0],["L",300,700],["L",600,0],["Z"]]}]},src)
    with TTFont(src,recalcTimestamp=False) as font:
        font["head"].created=font["head"].modified=3786912000
        font.save(normalized)
    data=normalized.read_bytes()
    rng=random.Random(SEED)
    cases=[("empty",b"",True),("truncated",data[:4],True),("signature",b"BAD!"+data[4:],True),("directory",data[:12],True)]
    for i in range(32):
        mutated=bytearray(data)
        for _ in range(1+i%4):
            offset=rng.randrange(len(mutated));mutated[offset]^=1<<rng.randrange(8)
        cases.append((f"mutation-{i:02}",bytes(mutated),False))
    rows=[]
    for i,(name,raw,invalid) in enumerate(cases):
        path=root/(name+".ttf");path.write_bytes(raw)
        try:
            inspect_font(path);structural="accepted"
        except ValueError:structural="rejected"
        if invalid and structural!="rejected":raise AssertionError(name)
        row={"id":name,"sha256":digest(raw),"structural":structural}
        if i<8:
            try:
                audit(path,timeout=10);row["isolated"]="accepted"
            except subprocess.CalledProcessError as e:
                if e.returncode!=2:raise
                row["isolated"]="rejected"
            if invalid and row["isolated"]!="rejected":raise AssertionError(name)
        rows.append(row)
    result={"schema":"cryofont.fuzz-smoke.v1","seed":SEED,"seed_sha256":digest(data),"structural_cases":len(rows),"isolated_cases":8,"cases":rows}
    print(json.dumps(result,sort_keys=True))
