import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from fontslab_generator import generate
from fontslab_sdk import metadata, convert
from fontslab_security import sanitize_font

class SanitizerTests(unittest.TestCase):
    def test_missing_tool(self):
        with patch("fontslab_security.shutil.which",return_value=None):
            with self.assertRaisesRegex(ValueError,"ots-sanitize"):
                sanitize_font("fixture.ttf","unused.ttf")

    def test_native_ots(self):
        if not shutil.which("ots-sanitize"):
            if os.environ.get("CRYOFONT_REQUIRE_OTS")=="1":self.fail("Required native OTS unavailable")
            self.skipTest("Native OTS unavailable")
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);src=root/"original.ttf";wrapped=root/"original.woff2"
            generate({"family":"Cryo OTS QA","glyphs":[{"codepoint":65,"advance":600,"commands":[["M",0,0],["L",300,700],["L",600,0],["Z"]]}]},src)
            convert(src,wrapped)
            for n,inp in enumerate((src,wrapped)):
                out=root/f"sanitized{n}.ttf"
                sanitize_font(inp,out)
                self.assertEqual(metadata(out)["unicode_count"],1)
                with self.assertRaises(FileExistsError):sanitize_font(inp,out)
            for n,length in enumerate((4,12,24)):
                bad=root/f"bad{n}.ttf";bad.write_bytes(src.read_bytes()[:length])
                out=root/f"rejected{n}.ttf"
                with self.assertRaises((subprocess.CalledProcessError,ValueError)):
                    sanitize_font(bad,out)
                self.assertFalse(out.exists())
