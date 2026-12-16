"""Static presentation layers for the reviewed v2 screen and RHMI resources."""
from pathlib import Path
from functools import lru_cache
from io import BytesIO

from PIL import Image, ImageDraw, ImageOps

import ember
import make_mapps
import make_mboost_art as boost
import png_small

ART = Path(__file__).resolve().parents[1] / "art/ember"
# Focus pictures only. MTools' mapped rings must keep their original blue.
FOCUS = {"MService": range(56980, 56991), "MGFlasher": range(57210, 57220), "SaveDiag": [57210]}
# Ordinary menu tiles. Exclude warning screens, STOP, error text and status overlays.
TILES = {
    "MTools": range(55940, 55948), "MCodes": range(56910, 56913),
    "MService": range(56910, 56915), "MLaunch": range(58760, 58776),
    "MStrobe": [56050, 56051, 56052],
}
HOVER = {"MShift": 55950, "MCodes": 57020}


@lru_cache(None)
def header(app):
    with Image.open(ART / "headers" / (app + ".png")) as im:
        if im.size != (1280, 44):
            raise ValueError(f"{app}: wrong header geometry")
        return im.convert("RGBA")


def menu(app, iid, original):
    """Edit only opaque neutral pixels of the gradient. Keep labels and accents."""
    if iid in FOCUS.get(app, ()):
        out = Image.new("RGBA", original.size, ember.BRONZE)
        out.putalpha(original.getchannel("A"))
        return out
    # Match the exact background formula in fs_tiles.tile, including integer rounding.
    out = original.copy()
    px = out.load()
    for y in range(out.height):
        t = y / max(1, out.height - 1)
        old = tuple(int(a+(b-a)*t) for a, b in zip((36, 40, 48), (22, 24, 30))) + (255,)
        new = tuple(int(a+(b-a)*t) for a, b in zip((32, 33, 37), (12, 13, 16))) + (255,)
        for x in range(out.width):
            if px[x, y] == old:
                px[x, y] = new
    return out


@lru_cache(None)
def boost_layers():
    # Keep red and multi-colour range art and the complete alert layer byte-for-byte.
    return {i: png_small.small_png(im) for i, im in boost.gauge_images().items()
            if not (55113 <= i <= 55128 or 55413 <= i <= 55444 or 56213 <= i <= 56244)}


def decorative(app, iid, im):
    if app == "MShift" and iid in (55918, 55919):
        # Only the two centre trim pictures. Never the RPM, SHIFT or light layers.
        out = ImageOps.colorize(im.convert("L"), "#301D12", "#FFD3A0", whitepoint=176)
        out.putalpha(im.getchannel("A"))
        return out
    if app == "MTemps" and iid in (58150, 58151):
        # Leave arcs, target marks and all temperature-dependent art intact.
        out = im.copy()
        draw = ImageDraw.Draw(out)
        draw.line((0, 392, 1279, 392), fill="#38332F", width=1)
        for x in (240, 640, 1040):
            draw.line((x-24, 392, x+24, 392), fill=ember.BRONZE, width=2)
        return out
    return None


def archive_edits(app, archive):
    """Return only changed PNGs. Preserve each original mode and canvas."""
    def read(iid):
        with Image.open(BytesIO(archive.read(f"{iid}.png"))) as im:
            return im.copy()

    if app not in ember.NAMES:
        return {}
    im = read(55998)
    im.paste(im.getpixel((0, 0)), (0, 0, 1280, 44))
    mark = header(app)
    if im.mode == "RGBA":
        im.alpha_composite(mark)
    else:
        im.paste(mark, (0, 0), mark)
    edits = {55998: make_mapps.png(im)}
    hover = HOVER.get(app, 59000)
    with Image.open(ART / (app+".png")) as icon:
        edits[hover] = make_mapps.png(icon.convert(read(hover).mode))
    if app == "MBoost":
        edits.update(boost_layers())
    for iid in {"MShift": (55918, 55919), "MTemps": (58150, 58151)}.get(app, ()):
        edits[iid] = make_mapps.png(decorative(app, iid, read(iid)))
    return edits
