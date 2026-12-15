"""Bounded deterministic Python line-transition guided mutation of original QA fonts.
Run inside the existing isolated metadata container; no external corpus or network.
"""
import hashlib
import json
from pathlib import Path
import random
import struct
import sys
import tempfile
from fontTools.ttLib import TTLibError
from fontslab import inspect_font
from fontslab_sdk import metadata

SEED=19317
RUNS=96
MAX_INPUT=8192
MAX_CORPUS=32

def digest(data):return hashlib.sha256(data).hexdigest()

def fuzz(seed):
    if not seed or len(seed)>MAX_INPUT:raise ValueError("Invalid seed size")
    rng=random.Random(SEED)
    corpus=[seed]
    seen=set()
    rows=[]
    def execute(raw,path):
        path.write_bytes(raw)
        edges=set()
        prev={}
        def trace(frame,event,arg):
            filename=frame.f_code.co_filename.replace("\\","/")
            if event=="call":
                if not (filename.endswith(("/fontslab.py","/fontslab_sdk.py")) or "/fontTools/ttLib/" in filename):return None
                return trace
            if event=="line":
                code=frame.f_code
                name=filename.split("/fontTools/")[-1] if "/fontTools/" in filename else filename.rsplit("/",1)[-1]
                site=(name,code.co_name,code.co_firstlineno)
                edges.add((site,prev.get(id(frame),-1),frame.f_lineno))
                prev[id(frame)]=frame.f_lineno
            elif event=="return":prev.pop(id(frame),None)
            return trace
        sys.settrace(trace)
        try:
            inspect_font(path)
            metadata(path)
            status="accepted"
        except (ValueError,TTLibError,KeyError,IndexError,struct.error,UnicodeError):
            status="rejected"
        finally:
            sys.settrace(None)
        return edges,status
    with tempfile.TemporaryDirectory() as temp:
        path=Path(temp)/"case.ttf"
        for i in range(RUNS):
            data=bytearray(corpus[rng.randrange(len(corpus))])
            if i:
                mode=rng.randrange(3)
                if mode==0 and data:
                    for _ in range(1+rng.randrange(4)):
                        offset=rng.randrange(len(data));data[offset]^=1<<rng.randrange(8)
                elif mode==1 and data:
                    del data[rng.randrange(len(data)):]
                elif len(data)<MAX_INPUT:
                    offset=rng.randrange(len(data)+1);data[offset:offset]=bytes([rng.randrange(256)])
            raw=bytes(data)
            edges,status=execute(raw,path)
            new=edges-seen
            if new and raw not in corpus and len(corpus)<MAX_CORPUS:corpus.append(raw)
            seen.update(edges)
            rows.append({"i":i,"sha256":digest(raw),"result":status,"new_transitions":len(new)})
    assert len(rows)==RUNS and len(corpus)>1 and seen
    return {"schema":"cryofont.coverage-fuzz.v1","seed":SEED,"seed_sha256":digest(seed),"runs":len(rows),"corpus_size":len(corpus),"observed_line_transitions":len(seen),"accepted":sum(r["result"]=="accepted" for r in rows),"rejected":sum(r["result"]=="rejected" for r in rows),"cases":rows}
if __name__=="__main__":
    with open(sys.argv[1],"rb") as src:seed=src.read(MAX_INPUT+1)
    print(json.dumps(fuzz(seed),sort_keys=True))
