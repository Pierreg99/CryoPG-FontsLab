import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
spec=importlib.util.spec_from_file_location("isolated_audit",Path(__file__).resolve().parents[1]/"security/isolated_audit.py")
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
class IsolationTests(unittest.TestCase):
    def test_flags(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"sample.ttf";path.write_bytes(b"fixture")
            with patch.object(module.subprocess,"run") as run:
                run.return_value.stdout=json.dumps({"family":"test"})
                self.assertEqual(module.audit(path)["family"],"test")
                args=run.call_args.args[0]
                for flag in ["--pull=never","--network=none","--read-only","--cap-drop=ALL","--memory=256m","--user=65534:65534"]:
                    self.assertIn(flag,args)
                self.assertTrue(run.call_args.kwargs["check"])
