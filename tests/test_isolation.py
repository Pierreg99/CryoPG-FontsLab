import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
spec=importlib.util.spec_from_file_location("isolated_audit",Path(__file__).resolve().parents[1]/"security/isolated_audit.py")
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
class IsolationTests(unittest.TestCase):
    def test_flags(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"sample.ttf";path.write_bytes(b"fixture")
            with patch.object(module,"run_container",return_value=b'{"family":"test"}') as run:
                self.assertEqual(module.audit(path)["family"],"test")
                args=run.call_args.args[1]
                for flag in ["--pull=never","--network=none","--read-only","--cap-drop=ALL","--memory=256m","--memory-swap=256m","--cpus=1","--pids-limit=64","--user=65534:65534","--log-driver=none","--ipc=none"]:
                    self.assertIn(flag,args)
                self.assertIn("nofile=64:64",args)
                self.assertNotIn("--rm",args)

    @unittest.skipUnless(sys.platform.startswith("linux"),"Linux pipe selector")
    def test_bounded_output_and_timeout(self):
        self.assertEqual(module.read_bounded([sys.executable,"-c","print('ok')"],5),b"ok\n")
        with self.assertRaisesRegex(ValueError,"output exceeds"):
            module.read_bounded([sys.executable,"-c","print('x'*20000)"],5,1024)
        with self.assertRaises(subprocess.TimeoutExpired):
            module.read_bounded([sys.executable,"-c","import time; time.sleep(10)"],0.2)

    def test_failed_container_cleanup(self):
        with patch.object(module,"read_bounded",side_effect=subprocess.TimeoutExpired("docker",1)),patch.object(module.subprocess,"run") as cleanup:
            cleanup.return_value.returncode=0
            with self.assertRaises(subprocess.TimeoutExpired):
                module.run_container("test-container",["docker"],1)
            self.assertEqual(cleanup.call_args.args[0],["docker","rm","-f","test-container"])

    def test_cleanup_absence_and_failure(self):
        def result(code,out="",err=""):
            return subprocess.CompletedProcess([],code,out,err)
        with patch.object(module.subprocess,"run",side_effect=[result(1,err="already removing"),result(0)]):
            module.cleanup_container("test-container")
        with patch.object(module.subprocess,"run",side_effect=[result(1,err="denied"),result(0,"container-id"),result(1,err="denied"),result(0,"container-id")]):
            with self.assertRaisesRegex(RuntimeError,"cleanup failed"):
                module.cleanup_container("test-container")
        with patch.object(module,"read_bounded",return_value=b"ok"),patch.object(module,"cleanup_container") as cleanup:
            self.assertEqual(module.run_container("test-container",["docker"],1),b"ok")
            cleanup.assert_called_once_with("test-container")
