"""Create an unsigned Apple font configuration profile for explicit user review."""
import argparse
from pathlib import Path
import plistlib
import sys
import uuid
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fontslab import inspect_font, write_new

def build(font, output):
    data, info = inspect_font(font)
    identifier = "it.cryopg.fonts." + info["sha256"][:24]
    payload = {"PayloadType":"com.apple.font","PayloadVersion":1,
               "PayloadIdentifier":identifier+".font","PayloadUUID":str(uuid.uuid4()),
               "PayloadDisplayName":"Local font","Font":data}
    profile = {"PayloadType":"Configuration","PayloadVersion":1,
               "PayloadIdentifier":identifier,"PayloadUUID":str(uuid.uuid4()),
               "PayloadDisplayName":"CryoPG local font","PayloadContent":[payload]}
    if Path(output).suffix != ".mobileconfig":
        raise ValueError("Output must end in .mobileconfig")
    write_new(Path(output), plistlib.dumps(profile))

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("font", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--confirm-license", action="store_true", required=True)
    a = p.parse_args()
    try:
        build(a.font, a.output)
    except (ValueError, OSError) as e:
        p.exit(1,str(e)+"\n")
