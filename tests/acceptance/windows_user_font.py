"""Native GDI rendering and user registry acceptance in a disposable Windows runner."""
import ctypes as C
from ctypes import wintypes as W
import hashlib
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
from unittest.mock import patch
if os.environ.get("GITHUB_ACTIONS")!="true" or platform.system()!="Windows":
    raise SystemExit("Disposable Windows CI only")
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import fontslab as lab
import winreg
from fontslab_generator import generate
import uuid

def signature(lib,name,args,result):
    fn=getattr(lib,name);fn.argtypes=args;fn.restype=result;return fn

def render(family):
    g=C.WinDLL("gdi32",use_last_error=True)
    dc=signature(g,"CreateCompatibleDC",[W.HDC],W.HDC)(None)
    assert dc
    delete_dc=signature(g,"DeleteDC",[W.HDC],W.BOOL)
    delete=signature(g,"DeleteObject",[W.HGDIOBJ],W.BOOL)
    select=signature(g,"SelectObject",[W.HDC,W.HGDIOBJ],W.HGDIOBJ)
    font=signature(g,"CreateFontW",[C.c_int]*5+[W.DWORD]*8+[W.LPCWSTR],W.HFONT)(
        -64,0,0,0,400,0,0,0,1,0,0,0,0,family)
    assert font
    old=select(dc,font)
    try:
        actual=C.create_unicode_buffer(256)
        assert signature(g,"GetTextFaceW",[W.HDC,C.c_int,W.LPWSTR],C.c_int)(dc,256,actual)>0
        assert actual.value==family,(actual.value,family)
        glyph=(W.WORD*1)()
        assert signature(g,"GetGlyphIndicesW",[W.HDC,W.LPCWSTR,C.c_int,C.POINTER(W.WORD),W.DWORD],W.DWORD)(dc,"A",1,glyph,1)!=0xffffffff
        assert glyph[0] not in (0,0xffff)
        # GDI rasterizes the generated outline to an 8-bit grayscale glyph bitmap.
        class FIXED(C.Structure):_fields_=[("fract",W.WORD),("value",C.c_short)]
        class MAT2(C.Structure):_fields_=[(x,FIXED) for x in ("eM11","eM12","eM21","eM22")]
        class GM(C.Structure):_fields_=[("width",W.UINT),("height",W.UINT),("origin",W.POINT),("dx",C.c_short),("dy",C.c_short)]
        mat=MAT2(FIXED(0,1),FIXED(0,0),FIXED(0,0),FIXED(0,1));gm=GM()
        outline=signature(g,"GetGlyphOutlineW",[W.HDC,W.UINT,W.UINT,C.POINTER(GM),W.DWORD,C.c_void_p,C.POINTER(MAT2)],W.DWORD)
        size=outline(dc,glyph[0],6|0x80,C.byref(gm),0,None,C.byref(mat))
        assert 0<size<1024*1024 and gm.width>0 and gm.height>0
        buf=(C.c_ubyte*size)()
        assert outline(dc,glyph[0],6|0x80,C.byref(gm),size,buf,C.byref(mat))==size
        assert any(buf),"Empty rendered glyph"
        print("GDI rendered exact family",family,"glyph",glyph[0],"pixels",gm.width,gm.height,"bitmap SHA256",hashlib.sha256(bytes(buf)).hexdigest())
    finally:
        select(dc,old);delete(font);delete_dc(dc)

def value(name):
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,lab.WINDOWS_FONT_KEY) as k:return lab._windows_value(k,name)
    except FileNotFoundError:return None

if len(sys.argv)>1 and sys.argv[1]=="render":
    render(sys.argv[2]);raise SystemExit(0)

with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp)/"test.ttf";family="Cryo QA "+uuid.uuid4().hex[:12]
    generate({"family":family,"glyphs":[{"codepoint":65,"advance":600,"commands":[["M",0,0],["L",300,700],["L",600,0],["Z"]]}]},path)
    data,info,target,name=lab._windows_font_identity(path)
    assert not target.exists() and value(name) is None
    # Exercise rollback after a real file and registry write, with GDI failure injected.
    with patch.object(lab,"_windows_resource",return_value=False):
        try:lab.windows_install_user(path)
        except OSError:pass
        else:raise AssertionError("Injected failure not propagated")
    assert not target.exists() and value(name) is None
    print("Injected registration failure rollback passed")
    try:
        lab.windows_install_user(path)
        assert target.read_bytes()==data and value(name)==(str(target),winreg.REG_SZ)
        try:lab.windows_install_user(path)
        except FileExistsError:pass
        else:raise AssertionError("Duplicate registration accepted")
        # Fresh process avoids a font-enumeration cache false positive.
        subprocess.run([sys.executable,__file__,"render",family],check=True,timeout=30)
        # Inject file deletion failure; real registry and GDI state must be restored.
        original_unlink=Path.unlink
        def fail_target(self,*args,**kwargs):
            if self==target:raise PermissionError("Injected deletion failure")
            return original_unlink(self,*args,**kwargs)
        with patch.object(Path,"unlink",fail_target):
            try:lab.windows_remove_user(path)
            except PermissionError:pass
            else:raise AssertionError("Injected remove failure not propagated")
        assert target.read_bytes()==data and value(name)==(str(target),winreg.REG_SZ)
        subprocess.run([sys.executable,__file__,"render",family],check=True,timeout=30)
        print("Injected removal failure rollback passed")
    finally:
        if value(name)==(str(target),winreg.REG_SZ):lab.windows_remove_user(path)
    assert not target.exists() and value(name) is None
    print("Windows HKCU font install, GDI rendering, rollback and removal passed")
