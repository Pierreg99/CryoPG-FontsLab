"""Local FreeBSD font package candidate. Requires native pkg."""
import argparse
import json
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from fontslab import inspect_font, name_for, write_new

def build(font, license_path, output):
    if platform.system() != "FreeBSD":
        raise ValueError("Requires FreeBSD pkg")
    data, info = inspect_font(font)
    license_data = Path(license_path).read_bytes()
    if not license_data.strip():
        raise ValueError("License required")
    output = Path(output).resolve()
    if output.suffix != ".pkg" or output.exists():
        raise ValueError("Choose a new .pkg file")
    name = "cryofont-"+info["sha256"][:24]
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        stage = work/"stage"
        font_rel = "usr/local/share/fonts/"+name+"/"+name_for(info)
        lic_rel = "usr/local/share/licenses/"+name+"/FONT-LICENSE.txt"
        write_new(stage/font_rel,data)
        write_new(stage/lic_rel,license_data)
        manifest = {"name":name,"version":"1.0","origin":"local/"+name,
                    "comment":"Local licensed font","desc":"Locally built font package",
                    "maintainer":"local@example.invalid","www":"https://github.com/Pierreg99/CryoPG-FontsLab",
                    "prefix":"/usr/local","licenselogic":"single","licenses":["UNKNOWN"],
                    "files":{"/"+font_rel:"","/"+lic_rel:""}}
        (work/"+MANIFEST").write_text(json.dumps(manifest),encoding="utf-8")
        subprocess.run(["pkg","create","-r",str(stage),"-m",str(work),"-o",str(work)],check=True)
        artifacts = list(work.glob("*.pkg"))
        if len(artifacts)!=1:
            raise ValueError("Unexpected pkg output")
        write_new(output,artifacts[0].read_bytes())
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("font",type=Path)
    p.add_argument("license",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--confirm-redistribution",action="store_true",required=True)
    a=p.parse_args()
    build(a.font,a.license,a.output)
