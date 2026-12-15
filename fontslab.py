"""Local font inspection, user installation and explicit resource export."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import struct
import subprocess
import sys

MAX_BYTES = 64 * 1024 * 1024
TARGETS = {
    "web": "", "android": "res/font", "ios": "Fonts",
    "ipados": "Fonts", "watchos": "Fonts", "tvos": "Fonts",
    "visionos": "Fonts", "harmonyos": "resources/rawfile/fonts",
    "unity": "Assets/Fonts", "unreal": "Content/Fonts",
    "godot": "fonts", "embedded": "source-fonts",
    "docker": "fonts", "chromeos": "fonts",
}

def inspect_font(path):
    path = Path(path)
    if path.suffix.lower() not in (".ttf", ".otf"):
        raise ValueError("Only TTF and OTF supported in this foundation")
    with path.open("rb") as stream:
        data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES or len(data) < 12:
        raise ValueError("Invalid font size")
    signature, count = struct.unpack_from(">4sH", data)
    if signature not in (b"\x00\x01\x00\x00", b"OTTO"):
        raise ValueError("Unsupported SFNT signature")
    if (path.suffix.lower() == ".otf") != (signature == b"OTTO"):
        raise ValueError("File extension does not match SFNT flavor")
    end = 12 + count * 16
    if not count or end > len(data):
        raise ValueError("Invalid SFNT directory")
    tags = set()
    for i in range(count):
        tag, _, offset, size = struct.unpack_from(">4sIII", data, 12 + 16*i)
        if tag in tags or offset < end or offset + size > len(data):
            raise ValueError("Invalid SFNT table")
        tags.add(tag)
    if not {b"head", b"name", b"cmap", b"maxp"}.issubset(tags):
        raise ValueError("Missing essential SFNT tables")
    return data, {"sha256": hashlib.sha256(data).hexdigest(),
                  "format": path.suffix.lower()[1:], "bytes": len(data),
                  "tables": count}

def name_for(info):
    return "cryofont_" + info["sha256"] + "." + info["format"]

def font_directory(system=None):
    system = system or platform.system()
    if system == "Darwin":
        return Path.home() / "Library" / "Fonts"
    if system in ("Linux", "FreeBSD", "OpenBSD", "NetBSD", "DragonFly"):
        return Path(os.environ.get("XDG_DATA_HOME") or Path.home()/".local/share") / "fonts" / "cryofontslab"
    raise ValueError("No automatic font directory for this OS")

def write_new(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(data)

def refresh():
    if platform.system() != "Darwin" and shutil.which("fc-cache"):
        result = subprocess.run(["fc-cache", "-f"], check=False)
        if result.returncode:
            print("Font cache refresh failed; refresh manually", file=sys.stderr)

WINDOWS_FONT_KEY = r"Software\Microsoft\Windows NT\CurrentVersion\Fonts"

def _windows_font_identity(path):
    if platform.system()!="Windows":
        raise ValueError("Windows user font registration requires Windows")
    from io import BytesIO
    from fontTools.ttLib import TTFont
    data,info=inspect_font(path)
    if info["format"]!="ttf":
        raise ValueError("The initial Windows registry installer supports TTF only")
    with TTFont(BytesIO(data),lazy=False) as font:
        if "glyf" not in font:raise ValueError("TrueType outlines required")
        full=font["name"].getDebugName(4)
    if not full or len(full)>180 or any(ord(c)<32 or ord(c)==127 for c in full):
        raise ValueError("Invalid full font name")
    local=Path(os.environ["LOCALAPPDATA"])
    if not local.is_absolute():raise ValueError("Absolute LocalAppData required")
    root=local/"Microsoft"/"Windows"/"Fonts"
    for folder in (local,local/"Microsoft",local/"Microsoft"/"Windows",root):
        if folder.is_symlink() or getattr(folder,"is_junction",lambda:False)():
            raise ValueError("Linked font directory refused")
    return data,info,root/name_for(info),full+" (TrueType)"

def _windows_resource(path,add):
    import ctypes
    from ctypes import wintypes
    gdi=ctypes.WinDLL("gdi32",use_last_error=True)
    fn=gdi.AddFontResourceExW if add else gdi.RemoveFontResourceExW
    fn.argtypes=[wintypes.LPCWSTR,wintypes.DWORD,ctypes.c_void_p]
    fn.restype=ctypes.c_int
    return bool(fn(str(path),0,None))

def _windows_notify():
    import ctypes
    from ctypes import wintypes
    fn=ctypes.WinDLL("user32",use_last_error=True).SendMessageTimeoutW
    fn.argtypes=[wintypes.HWND,wintypes.UINT,wintypes.WPARAM,wintypes.LPARAM,wintypes.UINT,wintypes.UINT,ctypes.POINTER(ctypes.c_size_t)]
    fn.restype=ctypes.c_ssize_t
    result=ctypes.c_size_t()
    # Broadcast is best effort; applications may require restart.
    fn(0xffff,0x001d,0,0,2,200,ctypes.byref(result))

def _windows_value(key,name):
    import winreg
    try:return winreg.QueryValueEx(key,name)
    except FileNotFoundError:return None

def windows_install_user(path):
    data,info,target,name=_windows_font_identity(path)
    import winreg
    with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER,WINDOWS_FONT_KEY,0,winreg.KEY_QUERY_VALUE|winreg.KEY_SET_VALUE) as key:
        if _windows_value(key,name) is not None or target.exists() or target.is_symlink():
            raise FileExistsError("Font registration or file already exists")
        written=registered=loaded=False
        try:
            target.parent.mkdir(parents=True,exist_ok=True)
            with target.open("xb") as stream:
                written=True
                stream.write(data)
            winreg.SetValueEx(key,name,0,winreg.REG_SZ,str(target))
            registered=True
            if not _windows_resource(target,True):
                raise OSError("GDI rejected font registration")
            loaded=True
        except BaseException:
            if loaded:_windows_resource(target,False)
            if registered and _windows_value(key,name)==(str(target),winreg.REG_SZ):
                winreg.DeleteValue(key,name)
            if written and not target.is_symlink():target.unlink()
            raise
    _windows_notify()
    return target,name

def windows_remove_user(path):
    data,info,target,name=_windows_font_identity(path)
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,WINDOWS_FONT_KEY,0,winreg.KEY_QUERY_VALUE|winreg.KEY_SET_VALUE) as key:
        if _windows_value(key,name)!=(str(target),winreg.REG_SZ):
            raise ValueError("Matching user registration required")
        if target.is_symlink() or hashlib.sha256(target.read_bytes()).hexdigest()!=info["sha256"]:
            raise ValueError("Refusing to remove changed or linked font")
        unloaded=_windows_resource(target,False)
        if not unloaded:
            raise OSError("Font resource could not be unloaded; close applications and retry")
        removed=False
        try:
            winreg.DeleteValue(key,name)
            removed=True
            target.unlink()
        except BaseException:
            if removed:winreg.SetValueEx(key,name,0,winreg.REG_SZ,str(target))
            if not _windows_resource(target,True):
                raise RuntimeError("Rollback could not restore GDI resource")
            raise
    _windows_notify()

def install(path):
    data, info = inspect_font(path)
    if platform.system() == "Windows":
        os.startfile(str(Path(path).resolve()))
        print("Font viewer opened; select Install. No installation verified.")
        return
    target = font_directory() / name_for(info)
    write_new(target, data)
    refresh()
    print("Copied to " + str(target) + "; restart applications and verify.")

def remove(path):
    _, info = inspect_font(path)
    if platform.system() == "Windows":
        raise ValueError("Use Windows Settings > Personalization > Fonts to remove")
    target = font_directory() / name_for(info)
    if target.is_symlink() or hashlib.sha256(target.read_bytes()).hexdigest() != info["sha256"]:
        raise ValueError("Refusing to remove a changed or linked file")
    target.unlink()
    refresh()
    print("Removed " + str(target))

def export(target, path, output, license_path):
    data, info = inspect_font(path)
    license_data = Path(license_path).read_bytes()
    if not license_data.strip():
        raise ValueError("License text required")
    root = Path(output)
    root.mkdir(parents=True, exist_ok=False)
    relative = Path(TARGETS[target]) / name_for(info)
    write_new(root / relative, data)
    write_new(root / "FONT-LICENSE.txt", license_data)
    meta = dict(info, target=target, resource=relative.as_posix(),
                note="Resource staging only; verify license and target integration")
    write_new(root / "manifest.json", json.dumps(meta, indent=2).encode())
    if target == "web":
        css = "@font-face { font-family: CryoFont; src: url('" + relative.as_posix() + "'); font-display: swap; }\n"
        write_new(root / "fonts.css", css.encode())
    print(root)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for command in ("inspect", "install", "remove"):
        sub.add_parser(command).add_argument("font", type=Path)
    for command in ("install-user","remove-user"):
        user=sub.add_parser(command)
        user.add_argument("font",type=Path)
        user.add_argument("--confirm",action="store_true",required=True)
    exp = sub.add_parser("export")
    exp.add_argument("target", choices=TARGETS)
    exp.add_argument("font", type=Path)
    exp.add_argument("output", type=Path)
    exp.add_argument("--license", required=True, type=Path)
    args = parser.parse_args()
    try:
        if args.command == "inspect":
            print(json.dumps(inspect_font(args.font)[1], indent=2))
        elif args.command == "install":
            install(args.font)
        elif args.command == "remove":
            remove(args.font)
        elif args.command == "install-user":
            target,name=windows_install_user(args.font)
            print("User font registered: "+str(target))
        elif args.command == "remove-user":
            windows_remove_user(args.font)
            print("User font removed")
        else:
            export(args.target, args.font, args.output, args.license)
    except (OSError, ValueError) as error:
        parser.exit(1, str(error) + "\n")

if __name__ == "__main__":
    main()
