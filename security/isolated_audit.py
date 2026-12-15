"""Opt-in Linux Docker isolation; requires a locally built trusted image."""
import argparse
import json
from pathlib import Path
import os
import selectors
import subprocess
import tempfile
import time
import uuid

MAX_OUTPUT=128*1024

def read_bounded(args,timeout,limit=MAX_OUTPUT):
    """Bound the attached client's stdout and wall clock; Linux pipe selector."""
    deadline=time.monotonic()+timeout
    p=subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
    try:
        output=bytearray()
        with selectors.DefaultSelector() as sel:
            sel.register(p.stdout,selectors.EVENT_READ)
            while True:
                remaining=deadline-time.monotonic()
                if remaining<=0 or not sel.select(remaining):
                    raise subprocess.TimeoutExpired(args,timeout)
                chunk=os.read(p.stdout.fileno(),min(65536,limit+1-len(output)))
                if not chunk:break
                output.extend(chunk)
                if len(output)>limit:raise ValueError("Parser output exceeds limit")
        code=p.wait(timeout=max(0,deadline-time.monotonic()))
        if code:raise subprocess.CalledProcessError(code,args)
        return bytes(output)
    finally:
        if p.poll() is None:
            p.kill()
            p.wait(timeout=5)
        p.stdout.close()

def container_args(name,path):
    path=Path(path).resolve()
    return ["docker","run","--pull=never","--name",name,"--network=none",
            "--read-only","--cap-drop=ALL","--security-opt=no-new-privileges",
            "--memory=256m","--memory-swap=256m","--cpus=1","--pids-limit=64",
            "--user=65534:65534","--ipc=none","--log-driver=none",
            "--ulimit","nofile=64:64","--ulimit","core=0:0",
            "--mount",f"type=bind,src={path},dst=/input{path.suffix},readonly"]

def cleanup_container(name):
    # Explicit ownership of cleanup avoids competing with docker run --rm.
    # A nonzero removal is acceptable only if a successful daemon query
    # independently confirms the exact container name is absent.
    last_error=""
    for _ in range(2):
        r=subprocess.run(["docker","rm","-f",name],capture_output=True,text=True,timeout=5)
        if r.returncode==0:return
        last_error=r.stderr[-512:]
        q=subprocess.run(["docker","ps","-aq","--filter","name=^/"+name+"$"],capture_output=True,text=True,timeout=5)
        if q.returncode==0 and not q.stdout.strip():return
        time.sleep(0.1)
    raise RuntimeError("Container cleanup failed: "+last_error)

def run_container(name,args,timeout):
    try:
        return read_bounded(args,timeout)
    finally:
        cleanup_container(name)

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
        result=json.loads(run_container(name,container_args(name,path)+[image,"/input"+path.suffix],timeout))
        if not isinstance(result,dict):raise ValueError("Invalid parser response")
        return result

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("font",type=Path);p.add_argument("--image",default="cryofont-parser:local")
    a=p.parse_args()
    try: print(json.dumps(audit(a.font,a.image),indent=2))
    except (OSError,ValueError,RuntimeError,subprocess.SubprocessError) as e:p.exit(1,str(e)+"\n")
