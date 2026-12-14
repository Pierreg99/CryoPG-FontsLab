"""Real per-user font registration/removal on a disposable Linux or macOS runner."""
from pathlib import Path
import os
import platform
import subprocess
import sys
import tempfile
from fontslab import font_directory, inspect_font, name_for

def run(*args,**kwargs):return subprocess.run(args,check=True,text=True,capture_output=True,**kwargs)
system=platform.system()
if system not in ("Linux","Darwin"):raise SystemExit("Linux/macOS only")
if os.environ.get("GITHUB_ACTIONS")!="true":raise SystemExit("Only run on disposable CI runner")
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp);src=root/"fixture.ttf"
    family=run(sys.executable,"tests/acceptance/fixture.py",str(src)).stdout.strip()
    dest=font_directory()/name_for(inspect_font(src)[1])
    if dest.exists():raise RuntimeError("Pre-existing font")
    try:
        run(sys.executable,"-m","fontslab","install",str(src))
        assert dest.read_bytes()==src.read_bytes()
        if system=="Linux":
            assert family in run("fc-list","-f","%{family}\\n").stdout
        else:
            assert family in run("swift","-e",'import CoreText; print(CTFontManagerCopyAvailableFontFamilyNames())').stdout
    finally:
        if dest.exists():run(sys.executable,"-m","fontslab","remove",str(src))
    assert not dest.exists()
    if system=="Linux":assert family not in run("fc-list","-f","%{family}\\n").stdout
    print(system,"user font install/discovery/remove passed")
