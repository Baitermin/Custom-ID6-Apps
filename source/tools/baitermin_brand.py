"""Compile the owner-supplied raster to an alpha-only WebView and native texture."""
from pathlib import Path
import hashlib
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "branding/baitermin-logo-original.png"
MASTER = ROOT / "source/web/branding/wordmark.png"


def compile_mask():
    if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != "1bbf3901268a64bfe1ab67997992285ef2f6e5815ccd965629277748c2ccc0e3":
        raise ValueError("Expected the supplied BAITERMIN original")
    with Image.open(SOURCE) as src:
        # White coverage over black. Keep antialiased edge samples and transparent counters.
        alpha = ImageChops.multiply(src.getchannel("A"), src.convert("L"))
        alpha = alpha.point(lambda n: max(0, min(255, round((n-36)*255/192))))
        result = Image.new("RGBA", src.size, "white")
        result.putalpha(alpha)
        return result


def windows_icons():
    """Letterbox the same mark inside Windows' square icon canvases."""
    master = compile_mask().getchannel("A")
    dest = ROOT / "source/winres"
    for side in (256, 64, 48, 32, 16):
        tile = Image.new("RGBA", (side, side), "#090b0e")
        h = round(side * master.height / master.width)
        tile.paste("#E5A365", (0, (side-h)//2, side, (side-h)//2+h),
                   master.resize((side, h), Image.Resampling.LANCZOS))
        tile.save(dest / f"icon{side}.png", optimize=True)


if __name__ == "__main__":
    compile_mask().save(MASTER, optimize=True)
    windows_icons()
