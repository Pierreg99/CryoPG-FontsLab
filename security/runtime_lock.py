"""Build and validate a platform-scoped lock from real wheel archives."""
import argparse
from email.parser import BytesParser
import hashlib
import json
from pathlib import Path
import re
import zipfile

def canonical(name):
    return re.sub(r"[-_.]+","-",name).lower()

def pins(path):
    result={}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line=line.strip()
        if not line or line.startswith("#"):continue
        m=re.fullmatch(r"([a-zA-Z0-9_-]+)(\[woff\])?==([0-9][a-zA-Z0-9.]+)",line)
        if not m:raise ValueError("Invalid exact runtime pin")
        name=canonical(m[1])
        if name in result:raise ValueError("Duplicate pin")
        result[name]=(line,m[3])
    if not result:raise ValueError("Empty pins")
    return result

def wheel_record(path):
    with zipfile.ZipFile(path) as archive:
        members=[n for n in archive.namelist() if n.count("/")==1 and n.endswith(".dist-info/METADATA")]
        if len(members)!=1:raise ValueError("Expected exactly one wheel METADATA")
        meta=BytesParser().parsebytes(archive.read(members[0]))
    name=canonical(meta["Name"])
    return {"name":name,"version":meta["Version"],"filename":path.name,
            "sha256":hashlib.sha256(path.read_bytes()).hexdigest()}

def build_lock(pinfile,wheelhouse,lockfile,receipt):
    expected=pins(pinfile)
    records={}
    for path in sorted(Path(wheelhouse).glob("*.whl")):
        row=wheel_record(path);name=row["name"]
        if name not in expected or name in records or row["version"]!=expected[name][1]:
            raise ValueError("Unexpected wheel: "+path.name)
        records[name]=row
    if set(expected)!=set(records):raise ValueError("Missing wheels")
    lock="".join(expected[n][0]+" --hash=sha256:"+records[n]["sha256"]+"\n" for n in sorted(records))
    target=Path(lockfile)
    if target.exists():
        if target.read_text(encoding="utf-8")!=lock:raise ValueError("Downloaded wheels differ from committed lock")
    else:
        target.write_text(lock,encoding="utf-8")
    Path(receipt).write_text(json.dumps(list(records.values()),indent=2)+"\n",encoding="utf-8")

def enrich_sbom(sbom,receipt,project_wheel):
    doc=json.loads(Path(sbom).read_text(encoding="utf-8"))
    rows=json.loads(Path(receipt).read_text(encoding="utf-8"))
    if project_wheel:rows.append(wheel_record(Path(project_wheel)))
    expected={(r["name"],r["version"]):r["sha256"] for r in rows}
    seen=set()
    if doc.get("bomFormat")!="CycloneDX":raise ValueError("Unexpected SBOM format")
    for comp in doc.get("components",[]):
        key=(canonical(comp["name"]),comp.get("version"))
        if key in expected:
            comp["hashes"]=[{"alg":"SHA-256","content":expected[key]}];seen.add(key)
    if seen!=set(expected):raise ValueError("SBOM missing locked or built package")
    Path(sbom).write_text(json.dumps(doc,indent=2)+"\n",encoding="utf-8")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="cmd",required=True)
    b=sub.add_parser("lock")
    for arg in ("pins","wheelhouse","lockfile","receipt"):b.add_argument(arg)
    s=sub.add_parser("sbom")
    for arg in ("sbom","receipt"):s.add_argument(arg)
    s.add_argument("project_wheel",nargs="?")
    a=p.parse_args()
    if a.cmd=="lock":build_lock(a.pins,a.wheelhouse,a.lockfile,a.receipt)
    else:enrich_sbom(a.sbom,a.receipt,a.project_wheel)
