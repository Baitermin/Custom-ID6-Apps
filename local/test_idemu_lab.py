"""Safety regressions; no emulator or vehicle is contacted."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import idemu_lab as lab

class LocalGuardTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
        self.ide = self.root / "ide"
        (self.ide / "environments").mkdir(parents=True)
        self.data = self.root / "lab"; self.data.mkdir()
        (self.data / "baseline").mkdir()
        (self.data / "baseline/test.img").write_bytes(b"baseline")
        (self.data / lab.EID).mkdir()
        (self.ide / "environments" / lab.EID).symlink_to(self.data / lab.EID)
        self.record = dict(schema=1,id=lab.EID,lab=str(self.data),idemu=str(self.ide),
                           baseline_hashes={"test.img":lab.digest(self.data/"baseline/test.img")})
        self.write()
    def write(self):
        (self.data/"lab.json").write_text(json.dumps(self.record))
    def tearDown(self):
        self.tmp.cleanup()
    def test_valid_local_identity(self):
        self.assertEqual(lab.verify_lab(self.data)[2],self.data/lab.EID)
    def test_wrong_identity_refused(self):
        self.record["id"]="physical-car";self.write()
        with self.assertRaises(ValueError):lab.verify_lab(self.data)
    def test_wrong_root_refused(self):
        self.record["lab"]=str(self.root/"unrelated");self.write()
        with self.assertRaises(ValueError):lab.verify_lab(self.data)
    def test_tampered_backup_refused(self):
        (self.data/"baseline/test.img").write_bytes(b"changed")
        with self.assertRaises(ValueError):lab.verify_lab(self.data)
    def test_environment_link_change_refused(self):
        p=self.ide/"environments"/lab.EID;p.unlink();p.symlink_to(self.root)
        with self.assertRaises(ValueError):lab.verify_lab(self.data)
    def test_active_guest_refuses_mutation(self):
        with patch.object(lab,"server_process",return_value={"pid":1}),patch.object(lab,"api",return_value={"state":"running"}):
            with self.assertRaises(ValueError):lab.stopped(self.data)
    def test_unknown_status_refuses_mutation(self):
        with patch.object(lab,"server_process",return_value={"pid":1}),patch.object(lab,"api",return_value={}):
            with self.assertRaises(ValueError):lab.stopped(self.data)

if __name__=="__main__":unittest.main()
