"""Bounded synthetic fixture timings; not a performance threshold or fuzz suite."""
import hashlib
import json
from pathlib import Path
import platform
import statistics
import tempfile
import time
from fontslab_generator import generate
from fontslab_sdk import metadata,convert

def measure(fn):
    values=[]
    for i in range(5):
        start=time.perf_counter_ns();fn(i);values.append((time.perf_counter_ns()-start)/1e6)
    return {"iterations":len(values),"median_ms":round(statistics.median(values),4),"max_ms":round(max(values),4)}

with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp);src=root/"fixture.ttf"
    generate({"family":"Cryo Benchmark","glyphs":[{"codepoint":cp,"advance":600,"commands":[["M",0,0],["L",300,700],["L",600,0],["Z"]]} for cp in range(32,96)]},src)
    result={"schema":"cryofont.benchmark.v1","platform":platform.platform(),"python":platform.python_version(),"fixture_bytes":src.stat().st_size,"fixture_sha256":hashlib.sha256(src.read_bytes()).hexdigest(),"glyphs":64}
    result["metadata"]=measure(lambda i:metadata(src))
    result["woff2_convert"]=measure(lambda i:convert(src,root/f"out{i}.woff2"))
    print(json.dumps(result,sort_keys=True))
