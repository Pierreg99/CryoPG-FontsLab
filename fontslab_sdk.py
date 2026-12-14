"""Local-only font metadata, lossless wrapper conversion and library inventory."""
import argparse
import io
import hashlib
import json
from pathlib import Path
from fontTools.ttLib import TTFont, TTLibError
from fontslab import MAX_BYTES, write_new

EXTENSIONS = {".ttf", ".otf", ".woff", ".woff2", ".ttc", ".otc"}

def read_font_bytes(path):
    path = Path(path)
    if path.suffix.lower() not in EXTENSIONS:
        raise ValueError("Unsupported font extension")
    with path.open("rb") as f:
        data = f.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("Input exceeds size limit")
    if data[:4] in (b"wOFF", b"wOF2"):
        if len(data) < 20 or int.from_bytes(data[16:20], "big") > MAX_BYTES:
            raise ValueError("Expanded font exceeds size limit")
    return data

def load(path, index=-1):
    return TTFont(io.BytesIO(read_font_bytes(path)), fontNumber=index, recalcTimestamp=False, lazy=False)

def axis_manifest(path, destination):
    data=read_font_bytes(path)
    with TTFont(io.BytesIO(data),recalcTimestamp=False,lazy=False) as font:
        axes=[{"tag":a.axisTag,"min":a.minValue,"def":a.defaultValue,"max":a.maxValue} for a in font["fvar"].axes] if "fvar" in font else []
    result={"schema":"cryofont.axes.v1","sha256":hashlib.sha256(data).hexdigest(),"axes":axes}
    write_new(Path(destination),json.dumps(result,indent=2).encode("utf-8"))

def metadata(path, index=-1):
    with load(path, index) as font:
        names = font["name"]
        cmap = font.getBestCmap() or {}
        axes = [{"tag": a.axisTag, "min": a.minValue, "default": a.defaultValue,
                 "max": a.maxValue} for a in font["fvar"].axes] if "fvar" in font else []
        return {"family": names.getDebugName(1), "style": names.getDebugName(2),
                "postscript": names.getDebugName(6), "glyphs": len(font.getGlyphOrder()),
                "unicode_count": len(cmap), "axes": axes,
                "embedding_flags": font["OS/2"].fsType if "OS/2" in font else None}

def convert(source, dest, index=-1):
    dest = Path(dest)
    flavors = {".ttf": None, ".otf": None, ".woff": "woff", ".woff2": "woff2"}
    suffix = dest.suffix.lower()
    if suffix not in flavors:
        raise ValueError("Output must be TTF, OTF, WOFF or WOFF2")
    with load(source, index) as font:
        if suffix in (".ttf", ".otf") and (suffix == ".otf") != (font.sfntVersion == "OTTO"):
            raise ValueError("Outline conversion is not supported; choose matching SFNT format")
        font.flavor = flavors[suffix]
        output = io.BytesIO()
        font.save(output)
    if output.tell() > MAX_BYTES:
        raise ValueError("Output exceeds size limit")
    write_new(dest, output.getvalue())

def inventory(directory):
    directory = Path(directory)
    if not directory.is_dir():
        raise ValueError("Directory required")
    result = []
    for path in sorted(directory.iterdir()):
        if path.is_file() and not path.is_symlink() and path.suffix.lower() in EXTENSIONS:
            try:
                result.append({"file": path.name, **metadata(path)})
            except (OSError, ValueError, TTLibError, KeyError) as error:
                result.append({"file": path.name, "error": str(error)})
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    m = sub.add_parser("metadata")
    m.add_argument("font", type=Path)
    m.add_argument("--index", type=int, default=-1)
    c = sub.add_parser("convert")
    c.add_argument("source", type=Path)
    c.add_argument("destination", type=Path)
    c.add_argument("--index", type=int, default=-1)
    c.add_argument("--confirm-license", action="store_true", required=True,
                   help="Confirm that the license allows conversion")
    a = sub.add_parser("axes-manifest",help="Export SHA-256-bound axes for local Studio")
    a.add_argument("font",type=Path)
    a.add_argument("destination",type=Path)
    l = sub.add_parser("inventory")
    l.add_argument("directory", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "metadata":
            print(json.dumps(metadata(args.font, args.index), ensure_ascii=False, indent=2))
        elif args.command == "axes-manifest":
            axis_manifest(args.font,args.destination)
        elif args.command == "convert":
            convert(args.source, args.destination, args.index)
        else:
            print(json.dumps(inventory(args.directory), ensure_ascii=False, indent=2))
    except (OSError, ValueError, TTLibError, KeyError) as error:
        parser.exit(1, str(error) + "\n")

if __name__ == "__main__":
    main()
