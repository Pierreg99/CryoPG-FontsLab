"""Bounded subprocess inspection and licensed Unicode subsetting."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from io import BytesIO
from fontTools import subset
from fontslab_sdk import load
from fontslab import write_new, MAX_BYTES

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

def main():
    p=argparse.ArgumentParser(description=__doc__)
    s=p.add_subparsers(dest="command",required=True)
    a=s.add_parser("audit");a.add_argument("font",type=Path);a.add_argument("--timeout",type=int,default=15)
    b=s.add_parser("subset");b.add_argument("source",type=Path);b.add_argument("destination",type=Path);b.add_argument("--text",required=True);b.add_argument("--confirm-license",action="store_true",required=True)
    args=p.parse_args()
    try:
        if args.command=="audit":
            print(json.dumps(inspect_worker(args.font,args.timeout),indent=2))
        else:
            subset_font(args.source,args.destination,args.text)
    except (OSError,ValueError,subprocess.SubprocessError) as e:
        p.exit(1,str(e)+"\n")
if __name__=="__main__": main()
