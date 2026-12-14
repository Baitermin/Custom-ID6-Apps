#!/usr/bin/env python3
"""build_release.py --apk: the phone app goes into the release folder and SHA256SUMS.json."""
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_release  # noqa: E402


class AddApkTest(unittest.TestCase):
    def test_apk_is_copied_under_the_release_name_with_its_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            apk = Path(tmp) / "app-release.apk"
            apk.write_bytes(b"PK fake apk")
            dest = Path(tmp) / "dist"
            dest.mkdir()
            hashes = {}
            build_release.add_apk(dest, apk, hashes)
            out = dest / "ID6-App-Installer-Android.apk"
            self.assertEqual(out.read_bytes(), b"PK fake apk")
            self.assertEqual(hashes, {out.name: hashlib.sha256(b"PK fake apk").hexdigest()})


class AndroidReleaseTagTest(unittest.TestCase):
    def test_a_beta_tag_is_refused_because_the_phone_app_could_never_get_apps(self):
        import build_android_release
        self.assertTrue(build_android_release.tag_ok("v1.9.0"))
        for tag in ("v1.9.0-beta.1", "1.9.0", "v1.9", ""):
            self.assertFalse(build_android_release.tag_ok(tag), tag)


if __name__ == "__main__":
    unittest.main()
