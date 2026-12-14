"""Opt-in Linux Docker isolation; requires a locally built trusted image."""
import argparse
import json
from pathlib import Path
import os
import subprocess
import tempfile
import uuid

def audit(font,image="cryofont-parser:local",timeout=30):
    font=Path(font)
    if font.suffix.lower() not in {".ttf",".otf",".woff",".woff2",".ttc",".otc"}:
        raise ValueError("Unsupported extension")
    if not 1<=timeout<=60:raise ValueError("Timeout must be 1..60 seconds")
    if not image or image.startswith("-"):raise ValueError("Invalid image")
    with font.open("rb") as f:data=f.read(64*1024*1024+1)
    if len(data)>64*1024*1024:raise ValueError("Font exceeds limit")
    name="cryofont-audit-"+uuid.uuid4().hex
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/("input"+font.suffix.lower())
        path.write_bytes(data);path.chmod(0o644)
        args=["docker","run","--rm","--pull=never","--name",name,"--network=none",
              "--read-only","--cap-drop=ALL","--security-opt=no-new-privileges",
              "--memory=256m","--memory-swap=256m","--cpus=1","--pids-limit=64",
              "--user=65534:65534","--mount",f"type=bind,src={path},dst=/input{path.suffix},readonly",
              image,"/input"+path.suffix]
        try:
            r=subprocess.run(args,capture_output=True,text=True,check=True,timeout=timeout)
            return json.loads(r.stdout)
        except subprocess.TimeoutExpired:
            subprocess.run(["docker","rm","-f",name],capture_output=True,timeout=10,check=False)
            raise
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("font",type=Path);p.add_argument("--image",default="cryofont-parser:local")
    a=p.parse_args()
    try: print(json.dumps(audit(a.font,a.image),indent=2))
    except (OSError,ValueError,subprocess.SubprocessError) as e:p.exit(1,str(e)+"\n")
