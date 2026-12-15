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
WINDOWS_OWNER_KEY = r"Software\CryoPG\FontsLab\FontOwnership"

def _windows_link(path):
    try:
        info=path.lstat()
    except FileNotFoundError:
        return False
    return path.is_symlink() or bool(getattr(info,"st_file_attributes",0)&0x400)

def _windows_owned_file(target,info):
    if _windows_link(target):return False
    try:
        st=target.stat()
        if not target.is_file() or st.st_nlink!=1 or st.st_size!=info["bytes"]:return False
        with target.open("rb") as stream:
            data=stream.read(MAX_BYTES+1)
        return len(data)==info["bytes"] and hashlib.sha256(data).hexdigest()==info["sha256"]
    except FileNotFoundError:return False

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
        if _windows_link(folder):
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

def _windows_read(root,key_path,name):
    import winreg
    try:
        with winreg.OpenKey(root,key_path,0,winreg.KEY_QUERY_VALUE) as key:
            return _windows_value(key,name)
    except FileNotFoundError:return None

def _windows_receipt(info,target,name,state):
    return {"schema":"cryofont.windows-owner.v1","sha256":info["sha256"],
            "path":str(target),"name":name,"state":state}

def _windows_owner(info,target,name):
    import winreg
    value=_windows_read(winreg.HKEY_CURRENT_USER,WINDOWS_OWNER_KEY,info["sha256"])
    if value is None:return None
    if value[1]!=winreg.REG_SZ or not isinstance(value[0],str) or len(value[0])>8192:
        raise ValueError("Invalid ownership receipt")
    try:record=json.loads(value[0])
    except ValueError as exc:raise ValueError("Invalid ownership receipt") from exc
    if not isinstance(record,dict) or record.get("state") not in ("installing","installed","removing") or record!=_windows_receipt(info,target,name,record["state"]):
        raise ValueError("Ownership receipt does not match font")
    return record["state"]

def _windows_set_owner(info,target,name,state):
    import winreg
    with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER,WINDOWS_OWNER_KEY,0,winreg.KEY_SET_VALUE) as key:
        winreg.SetValueEx(key,info["sha256"],0,winreg.REG_SZ,json.dumps(_windows_receipt(info,target,name,state),sort_keys=True))
        winreg.FlushKey(key)

def _windows_clear_owner(info):
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,WINDOWS_OWNER_KEY,0,winreg.KEY_SET_VALUE) as key:
        winreg.DeleteValue(key,info["sha256"])
        winreg.FlushKey(key)

def _windows_check_aliases(target,name,allow_own=False):
    """Refuse machine-wide name collisions and other references to the target."""
    import winreg
    import ntpath
    def norm(s):return ntpath.normcase(ntpath.normpath(os.path.expandvars(s)))
    for root in (winreg.HKEY_CURRENT_USER,winreg.HKEY_LOCAL_MACHINE):
        try:key=winreg.OpenKey(root,WINDOWS_FONT_KEY,0,winreg.KEY_QUERY_VALUE)
        except FileNotFoundError:continue
        with key:
            for index in range(winreg.QueryInfoKey(key)[1]):
                label,value,kind=winreg.EnumValue(key,index)
                if root==winreg.HKEY_CURRENT_USER and allow_own and label.casefold()==name.casefold() and (value,kind)==(str(target),winreg.REG_SZ):
                    continue
                if label.casefold()==name.casefold() or (isinstance(value,str) and (norm(value)==norm(str(target)) or norm(ntpath.basename(value))==norm(target.name))):
                    raise ValueError("Conflicting font registration; refusing modification")

def windows_status_user(path):
    data,info,target,name=_windows_font_identity(path)
    import winreg
    state=_windows_owner(info,target,name)
    value=_windows_read(winreg.HKEY_CURRENT_USER,WINDOWS_FONT_KEY,name)
    present=target.exists() or _windows_link(target)
    matched=_windows_owned_file(target,info)
    registry_ok=value==(str(target),winreg.REG_SZ)
    if state=="installed" and matched and registry_ok:
        status="owned"
    elif state in ("installing","removing"):
        status="interrupted"
    elif state is None and not present and value is None:
        status="absent"
    else:
        status="conflict"
    return {"status":status,"receipt":state,"file_present":present,"file_matches":matched,
            "registry_matches":registry_ok,"sha256":info["sha256"]}

def windows_recover_user(path):
    """Only clear an interrupted receipt with independently absent resources."""
    data,info,target,name=_windows_font_identity(path)
    import winreg
    if _windows_owner(info,target,name) not in ("installing","removing"):
        raise ValueError("No interrupted ownership receipt")
    _windows_check_aliases(target,name)
    if target.exists() or _windows_link(target) or _windows_read(winreg.HKEY_CURRENT_USER,WINDOWS_FONT_KEY,name) is not None:
        raise ValueError("Interrupted installation has resources; manual review required")
    _windows_clear_owner(info)

def windows_install_user(path):
    data,info,target,name=_windows_font_identity(path)
    import winreg
    with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER,WINDOWS_FONT_KEY,0,winreg.KEY_QUERY_VALUE|winreg.KEY_SET_VALUE) as key:
        if _windows_owner(info,target,name) is not None or _windows_value(key,name) is not None or target.exists() or _windows_link(target):
            raise FileExistsError("Font registration, ownership receipt or file already exists")
        _windows_check_aliases(target,name)
        _windows_set_owner(info,target,name,"installing")
        written=registered=loaded=False
        try:
            target.parent.mkdir(parents=True,exist_ok=True)
            with target.open("xb") as stream:
                written=True
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
            if _windows_value(key,name) is not None:raise FileExistsError("Font registration appeared")
            winreg.SetValueEx(key,name,0,winreg.REG_SZ,str(target))
            registered=True
            winreg.FlushKey(key)
            if not _windows_resource(target,True):
                raise OSError("GDI rejected font registration")
            loaded=True
            _windows_set_owner(info,target,name,"installed")
        except BaseException:
            if loaded and not _windows_resource(target,False):
                raise RuntimeError("Rollback could not unload GDI resource")
            if registered:
                if _windows_value(key,name)!=(str(target),winreg.REG_SZ):
                    raise RuntimeError("Registry changed during rollback")
                winreg.DeleteValue(key,name)
                winreg.FlushKey(key)
            if written:
                if not _windows_owned_file(target,info):
                    raise RuntimeError("Font file requires manual rollback review")
                target.unlink()
            if not target.exists() and not _windows_link(target) and _windows_value(key,name) is None:
                _windows_clear_owner(info)
            raise
    _windows_notify()
    return target,name

def windows_remove_user(path):
    data,info,target,name=_windows_font_identity(path)
    import winreg
    if _windows_owner(info,target,name)!="installed":
        raise ValueError("Matching installed ownership receipt required; legacy fonts require manual removal")
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,WINDOWS_FONT_KEY,0,winreg.KEY_QUERY_VALUE|winreg.KEY_SET_VALUE) as key:
        if _windows_value(key,name)!=(str(target),winreg.REG_SZ):
            raise ValueError("Matching user registration required")
        if not _windows_owned_file(target,info):
            raise ValueError("Refusing to remove changed, linked or unowned font")
        _windows_check_aliases(target,name,allow_own=True)
        _windows_set_owner(info,target,name,"removing")
        if not _windows_resource(target,False):
            _windows_set_owner(info,target,name,"installed")
            raise OSError("Font resource could not be unloaded; close applications and retry")
        removed=False
        try:
            if _windows_value(key,name)!=(str(target),winreg.REG_SZ) or not _windows_owned_file(target,info):
                raise ValueError("Font registration changed before removal")
            winreg.DeleteValue(key,name)
            removed=True
            winreg.FlushKey(key)
            target.unlink()
        except BaseException:
            if removed:winreg.SetValueEx(key,name,0,winreg.REG_SZ,str(target));winreg.FlushKey(key)
            if not _windows_resource(target,True):
                raise RuntimeError("Rollback could not restore GDI resource")
            _windows_set_owner(info,target,name,"installed")
            raise
        _windows_clear_owner(info)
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
    for command in ("install-user","remove-user","recover-user"):
        user=sub.add_parser(command)
        user.add_argument("font",type=Path)
        user.add_argument("--confirm",action="store_true",required=True)
    sub.add_parser("status-user").add_argument("font",type=Path)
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
        elif args.command == "status-user":
            print(json.dumps(windows_status_user(args.font),indent=2))
        elif args.command == "recover-user":
            windows_recover_user(args.font)
            print("Empty interrupted receipt cleared")
        else:
            export(args.target, args.font, args.output, args.license)
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(1, str(error) + "\n")

if __name__ == "__main__":
    main()
