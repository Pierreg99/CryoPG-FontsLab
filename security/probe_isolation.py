"""Live Linux Docker policy probe. No external network or host access tests."""
import json
from pathlib import Path
import subprocess
import tempfile
import uuid
from isolated_audit import container_args,run_container

PROBE=r"""
import json,os,resource,socket
from pathlib import Path
status=dict(line.split(':',1) for line in Path('/proc/self/status').read_text().splitlines() if ':' in line)
cg=Path('/sys/fs/cgroup')
checks={
 'uid':os.geteuid()==65534 and os.getegid()==65534,
 'capabilities':int(status['CapEff'].strip(),16)==0,
 'no_new_privs':status['NoNewPrivs'].strip()=='1',
 'network_loopback_only':{name for _,name in socket.if_nameindex()}=={'lo'},
 'root_readonly':bool(os.statvfs('/').f_flag & os.ST_RDONLY),
 'font_readonly':bool(os.statvfs('/input.ttf').f_flag & os.ST_RDONLY),
 'memory':(cg/'memory.max').read_text().strip()=='268435456',
 'swap':(cg/'memory.swap.max').read_text().strip()=='0',
 'pids':(cg/'pids.max').read_text().strip()=='64',
 'cpu':(lambda parts:parts[0]==parts[1] and parts[0]!='max')((cg/'cpu.max').read_text().split()),
 'file_descriptors':resource.getrlimit(resource.RLIMIT_NOFILE)==(64,64),
 'core_dumps':resource.getrlimit(resource.RLIMIT_CORE)==(0,0),
}
assert all(checks.values()),checks
print(json.dumps(checks,sort_keys=True))
"""
def absent(name):
    result=subprocess.run(["docker","ps","-aq","--filter","name=^/"+name+"$"],capture_output=True,text=True,check=True,timeout=10)
    if result.stdout.strip():raise RuntimeError("Container remains after cleanup")
with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp)/"probe.ttf";path.write_bytes(b"probe");path.chmod(0o644)
    name="cryofont-probe-"+uuid.uuid4().hex
    args=container_args(name,path)
    checks=json.loads(run_container(name,args+["--entrypoint","python","cryofont-parser:local","-c",PROBE],20))
    absent(name)
    name="cryofont-timeout-"+uuid.uuid4().hex
    try:
        run_container(name,container_args(name,path)+["--entrypoint","python","cryofont-parser:local","-c","import time; time.sleep(30)"],3)
    except subprocess.TimeoutExpired:
        absent(name);checks["timeout_cleanup"]=True
    else:raise RuntimeError("Timeout probe unexpectedly completed")
    name="cryofont-output-"+uuid.uuid4().hex
    try:
        run_container(name,container_args(name,path)+["--entrypoint","python","cryofont-parser:local","-c","print('x'*200000)"],20)
    except ValueError as e:
        if "output exceeds limit" not in str(e):raise
        absent(name);checks["output_limit_cleanup"]=True
    else:raise RuntimeError("Oversized output unexpectedly accepted")
    print(json.dumps({"schema":"cryofont.isolation.v1","checks":checks},sort_keys=True))
