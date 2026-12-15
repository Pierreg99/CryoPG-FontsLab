"""Run two bounded coverage-guided campaigns using the existing Docker policy."""
import json
from pathlib import Path
import tempfile
import uuid
from fontTools.ttLib import TTFont
from fontslab_generator import generate
from isolated_audit import container_args,run_container

with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp);source=root/"source.ttf";seed=root/"seed.ttf"
    generate({"family":"Cryo Coverage QA","glyphs":[{"codepoint":65,"advance":600,"commands":[["M",0,0],["L",300,700],["L",600,0],["Z"]]}]},source)
    with TTFont(source,recalcTimestamp=False) as font:
        font["head"].created=font["head"].modified=3786912000
        font.save(seed)
    seed.chmod(0o644)
    results=[]
    for _ in range(2):
        name="cryofont-coverage-"+uuid.uuid4().hex
        args=container_args(name,seed)+["--tmpfs","/tmp:rw,noexec,nosuid,nodev,size=16m,mode=1777","--env","PYTHONHASHSEED=0","--entrypoint","python","cryofont-parser:local","/app/coverage_fuzz.py","/input.ttf"]
        results.append(json.loads(run_container(name,args,45)))
    assert results[0]==results[1],"Coverage-guided reports differ"
    result=results[0];result["identical_replay"]=True
    print(json.dumps(result,sort_keys=True))
