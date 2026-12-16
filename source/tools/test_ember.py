"""Presentation contract tests. No staged payload or QNX tools required."""
import json
from pathlib import Path
import re
import sys
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from PIL import Image

SOURCE = Path(__file__).resolve().parents[1]
NATIVE = SOURCE / "native"
sys.path.insert(0, str(NATIVE / "tools"))
import ember
import fs_header
import make_mboost_art as boost
import preview
import set_list_order


class EmberPresentation(unittest.TestCase):
    def test_labels(self):
        js = (SOURCE / "web/app.js").read_text(encoding="utf-8")
        labels = re.search(r"const emberNames = new Map\(Object.entries\((\{.*?\})\)\);", js, re.S)
        self.assertEqual(json.loads(labels.group(1)), ember.NAMES)
        self.assertEqual(len(ember.NAMES), 10)
        catalog = {a["name"]: a for a in json.loads((SOURCE / "apps.json").read_text(encoding="utf-8"))}
        for app, title in ember.NAMES.items():
            manifest = ET.parse(NATIVE / "plugin" / (app+".manifest"))
            self.assertEqual(manifest.findtext("name"), app)
            self.assertEqual(manifest.findtext(".//pluginAppConnector/id"), catalog[app]["slot"])
            for path in set_list_order.files(app):
                entry = ET.parse(path).find("pluginApp")
                self.assertEqual(entry.get("text"), title)
                self.assertIsNotNone(entry.find("entryButton").get("previewModel"))
        with ZipFile(NATIVE / "plugin/MTools_ALL_Texts.zip") as archive:
            for name in archive.namelist():
                self.assertEqual(archive.read(name).splitlines()[0], b"1=Baitermin Studio")

    def test_images(self):
        for app in ember.NAMES:
            with self.subTest(app=app):
                header = fs_header.header_for(app, None)
                self.assertEqual(header.size, (1280, 44))
                if app in ("MShift", "MBoost", "MTemps", "MTools"):
                    self.assertEqual(fs_header.header(app[1:]).tobytes(), header.tobytes())
                self.assertLess(header.getbbox()[3], 44)
                self.assertEqual(preview.picture(app, None).size, (549, 484))
                with Image.open(SOURCE.parent / "docs/ember/previews" / (app+".png")) as im:
                    self.assertEqual(im.size, (1280, 480))
                    im.verify()

    def test_gauge_geometry(self):
        for draw, size in [(boost.hbar, (194, 20)), (boost.vbar, (36, 316)), (boost.hero_arc, (62, 290))]:
            frames = [draw([boost.rgb(ember.BRONZE)]*16, n) for n in range(17)]
            self.assertEqual({frame.size for frame in frames}, {size})
            self.assertEqual(len({frame.tobytes() for frame in frames}), 17)
