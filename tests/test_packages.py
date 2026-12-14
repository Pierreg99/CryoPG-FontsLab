import importlib.util
from pathlib import Path
import plistlib
import shutil
import subprocess
import tempfile
import unittest
from test_sdk import fixture

ROOT = Path(__file__).resolve().parents[1]

class PackageTests(unittest.TestCase):
    def test_profile(self):
        with tempfile.TemporaryDirectory() as tmp:
            font = Path(tmp)/"sample.ttf"
            out = Path(tmp)/"font.mobileconfig"
            fixture(font)
            subprocess.run([__import__("sys").executable,str(ROOT/"installers/apple_profile.py"),str(font),str(out),"--confirm-license"],check=True)
            profile = plistlib.loads(out.read_bytes())
            self.assertEqual(profile["PayloadContent"][0]["Font"],font.read_bytes())

    @unittest.skipUnless(shutil.which("dpkg-deb"),"dpkg-deb unavailable")
    def test_deb(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            font = root/"sample.ttf"
            fixture(font)
            license_file = root/"license.txt"
            license_file.write_text("Test fixture generated at runtime.")
            out = root/"font.deb"
            subprocess.run([__import__("sys").executable,str(ROOT/"installers/build_native.py"),"deb",str(font),str(license_file),str(out),"--confirm-redistribution"],check=True)
            result = subprocess.run(["dpkg-deb","--contents",str(out)],check=True,capture_output=True,text=True)
            self.assertIn("usr/share/fonts/",result.stdout)
