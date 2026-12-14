import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from test_sdk import fixture
from fontslab_sdk import axis_manifest,convert

class AxisManifestTests(unittest.TestCase):
    def test_hash_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);src=root/"fixture.ttf";wrapped=root/"fixture.woff2";out=root/"axes.json"
            fixture(src);convert(src,wrapped);axis_manifest(wrapped,out)
            data=json.loads(out.read_text())
            self.assertEqual(data["sha256"],hashlib.sha256(wrapped.read_bytes()).hexdigest())
            self.assertEqual(data["axes"],[])
            with self.assertRaises(FileExistsError):axis_manifest(wrapped,out)
