"""Bounded subprocess inspection and licensed Unicode subsetting."""
import argparse
import json
from pathlib import Path
import subprocess
import shutil
import tempfile
import sys
from io import BytesIO
from fontTools import subset
from fontslab_sdk import load, read_font_bytes
from fontslab import write_new, MAX_BYTES, inspect_font

def inspect_worker(path, timeout=15):
    if not 1 <= timeout <= 60:
        raise ValueError("Timeout must be 1..60 seconds")
    result = subprocess.run([sys.executable,"-m","fontslab_sdk","metadata",str(Path(path).resolve())],
                            capture_output=True,text=True,timeout=timeout,check=True)
    return json.loads(result.stdout)

def subset_font(source,dest,text):
    if not text or len(text)>10000:
        raise ValueError("Supply 1..10000 characters")
    dest=Path(dest)
    with load(source) as font:
        expected=".otf" if font.sfntVersion=="OTTO" else ".ttf"
        if dest.suffix.lower()!=expected:
            raise ValueError("Choose matching unwrapped SFNT suffix")
        if "OS/2" in font and font["OS/2"].fsType & 0x0100:
            raise ValueError("Font flags prohibit subsetting")
        sub=subset.Subsetter(options=subset.Options())
        sub.populate(text=text)
        sub.subset(font)
        font.flavor=None
        output=BytesIO()
        font.save(output)
    if output.tell()>MAX_BYTES:
        raise ValueError("Output exceeds limit")
    write_new(dest,output.getvalue())

def sanitize_font(source,dest,timeout=15):
    """Explicit local OTS transcode, not an OS sandbox or a safety guarantee."""
    if not 1 <= timeout <= 60:
        raise ValueError("Timeout must be 1..60 seconds")
    source,dest=Path(source),Path(dest)
    if source.suffix.lower() not in (".ttf",".otf",".woff",".woff2") or dest.suffix.lower() not in (".ttf",".otf"):
        raise ValueError("Use a single font and matching unwrapped SFNT output")
    if dest.exists() or dest.is_symlink():
        raise FileExistsError(str(dest))
    tool=shutil.which("ots-sanitize")
    if not tool:
        raise ValueError("Install the trusted native ots-sanitize executable first")
    data=read_font_bytes(source)
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp);src=root/("input"+source.suffix.lower());out=root/("output"+dest.suffix.lower())
        src.write_bytes(data)
        subprocess.run([tool,str(src),str(out)],check=True,timeout=timeout,
                       stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        result,_=inspect_font(out)
        write_new(dest,result)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    s=p.add_subparsers(dest="command",required=True)
    a=s.add_parser("audit");a.add_argument("font",type=Path);a.add_argument("--timeout",type=int,default=15)
    b=s.add_parser("subset");b.add_argument("source",type=Path);b.add_argument("destination",type=Path);b.add_argument("--text",required=True);b.add_argument("--confirm-license",action="store_true",required=True)
    c=s.add_parser("sanitize");c.add_argument("source",type=Path);c.add_argument("destination",type=Path);c.add_argument("--timeout",type=int,default=15);c.add_argument("--confirm-license",action="store_true",required=True)
    args=p.parse_args()
    try:
        if args.command=="audit":
            print(json.dumps(inspect_worker(args.font,args.timeout),indent=2))
        elif args.command=="sanitize":
            sanitize_font(args.source,args.destination,args.timeout)
        else:
            subset_font(args.source,args.destination,args.text)
    except (OSError,ValueError,subprocess.SubprocessError) as e:
        p.exit(1,str(e)+"\n")
if __name__=="__main__": main()
