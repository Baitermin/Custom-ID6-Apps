"""Regression checks against the reviewed public Git baseline, without private fixtures."""
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import baitermin_resources as resources
from baitermin_inputs import PLUGIN, ROOT, upstream, digest
import ember


class ResourceTests(unittest.TestCase):
    def test_receipt_scope(self):
        receipt = json.loads((ROOT / "baitermin_artwork.json").read_bytes())
        self.assertEqual(len(receipt), 35)
        self.assertEqual({name.split("/")[1] for name in receipt}, set(ember.NAMES) | {"mstrobe-cars"})
        for key, hashes in receipt.items():
            folder, name = key.rsplit("/", 1)
            if folder.startswith("payload/mstrobe-cars/"):
                path = PLUGIN / "mstrobe_cars" / folder.split("/")[-1] / name
            else:
                path = PLUGIN / name
            if name.endswith(".zip") and not path.exists():
                continue  # built from the signed inputs by the integration check
            self.assertEqual(digest(path.read_bytes()), hashes["custom"], key)

    def test_control_map(self):
        path = PLUGIN / "accent-apps.map"
        self.assertEqual(path.read_bytes().split(b"\npic ", 1)[1], upstream(path).split(b"\npic ", 1)[1])

    def test_hosts(self):
        for app in ember.NAMES:
            with resources.Image.open(ROOT.parent / "docs/ember/host" / (app + ".png")) as im:
                self.assertEqual(im.size, (1280, 516))
                im.verify()

    def test_corrupt_index(self):
        damaged = bytearray((PLUGIN / "SaveDiag_screen.pak").read_bytes())
        damaged[-24] ^= 1
        with self.assertRaisesRegex(ValueError, "Invalid pack index"):
            resources.index(bytes(damaged))

    def test_unchanged_layers(self):
        permitted = {
            "MShift": {55918, 55919}, "MTemps": {58150, 58151},
            "MBoost": {55000, 55300, 56100, 56300} | {
                base + palette * 16 + step for base in (55000, 55300, 56100)
                for palette in (0, 1, 3) for step in range(1, 17)},
        }
        for path in PLUGIN.rglob("*.pak"):
            original, current = upstream(path), path.read_bytes()
            app = path.name.removesuffix("_screen.pak")
            if app not in ember.NAMES:
                self.assertTrue(original == current, str(path))
                continue
            before, after = resources.index(original), resources.index(current)
            self.assertEqual(list(before), list(after))
            first = next(iter(before.values()))[0]
            self.assertTrue(original[:4*first] == current[:4*first], app)
            allowed = {55997, *permitted.get(app, ()), *resources.art.FOCUS.get(app, ()),
                       *resources.art.TILES.get(app, ())}
            for iid in before:
                start, size = before[iid]
                new, length = after[iid]
                changed = original[start*4:(start+size)*4] != current[new*4:(new+length)*4]
                if changed:
                    self.assertIn(iid, allowed, app)
                if iid == 55997:
                    self.assertTrue(changed, app)
            old, new = memoryview(original).cast("I"), memoryview(current).cast("I")
            self.assertTrue(old[old[-4]:old[-3]] == new[new[-4]:new[-3]], app)
