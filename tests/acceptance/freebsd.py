"""Disposable FreeBSD VM only. Build/install/purge a generated font package."""
import os
import platform
from pathlib import Path
import subprocess
import sys
import tempfile
if platform.system()!="FreeBSD" or os.geteuid()!=0:raise SystemExit("Requires isolated root FreeBSD test VM")
sys.path.insert(0,str(Path.cwd()))
from fontslab_generator import generate
from fontslab import inspect_font,name_for
def run(*args):return subprocess.run(args,check=True,text=True,capture_output=True).stdout
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp);src=root/"font.ttf";license=root/"LICENSE";out=root/"font.pkg"
    generate({"family":"Cryo QA FreeBSD","glyphs":[{"codepoint":65,"advance":600,"commands":[["M",0,0],["L",300,700],["L",600,0],["Z"]]}]},src)
    license.write_text("Generated test fixture only")
    _,info=inspect_font(src);name="cryofont-"+info["sha256"][:24]
    dest=Path("/usr/local/share/fonts")/name/name_for(info)
    if dest.exists() or subprocess.run(["pkg","info","-e",name]).returncode==0:raise RuntimeError("Existing package")
    run(sys.executable,"installers/freebsd/build_pkg.py",str(src),str(license),str(out),"--confirm-redistribution")
    try:
        run("pkg","add",str(out));assert dest.read_bytes()==src.read_bytes()
    finally:
        if subprocess.run(["pkg","info","-e",name]).returncode==0:run("pkg","delete","-y",name)
    assert not dest.exists()
print("FreeBSD pkg build/install/purge passed")
