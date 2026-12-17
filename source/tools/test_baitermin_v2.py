"""Artwork checks that run without BMW fixtures or QNX."""
from pathlib import Path
import re
import sys
import unittest

from PIL import Image, ImageChops

sys.path.insert(0, str(Path(__file__).resolve().parent))
import baitermin_brand as brand
sys.path.insert(0, str(brand.ROOT / "source/native/tools"))
import ember


class V2Branding(unittest.TestCase):
    def test_owner_mask(self):
        expected = brand.compile_mask()
        with Image.open(brand.MASTER) as actual:
            self.assertEqual(actual.size, (2172, 724))
            self.assertEqual(actual.tobytes(), expected.tobytes())
        for size in (16, 32, 48, 64, 256):
            with Image.open(brand.ROOT / f"source/winres/icon{size}.png") as icon:
                self.assertEqual(icon.size, (size, size))
                self.assertGreater(icon.getchannel("R").getextrema()[1], 64)

    def test_all_wordmarks(self):
        master = ember.wordmark(36)
        self.assertEqual(master.size, (108, 36))
        master = Image.alpha_composite(Image.new("RGBA", master.size), master)
        for app in ember.NAMES:
            with self.subTest(app=app):
                header = ember.header(app, 1280, 44, 3)
                # The last visible pixel comes from the same proportional alpha mask.
                end = header.crop((0, 0, 600, 44)).getbbox()[2]
                left = end - master.getbbox()[2]
                actual = header.crop((left, 4, left+108, 40))
                self.assertIsNone(ImageChops.difference(master, actual).getbbox(alpha_only=False))

    def test_palette(self):
        script = (brand.MASTER.parent / "theme.js").read_text()
        self.assertEqual(re.findall(r'#[A-F0-9]{6}\b', script.split("});", 1)[0]), list(ember.ACCENTS.values()))

    def test_gallery(self):
        for name in "Studio Boost Shift Thermal Performance Diagnostics Service Recorder Tuning Lights Grip".split():
            with Image.open(brand.ROOT / f"docs/v2/{name}.png") as screen:
                self.assertEqual(screen.size, (1280, 480))
                screen.verify()
