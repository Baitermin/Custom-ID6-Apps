"""Generate static iDrive list artwork. Never embeds simulated readings."""
from pathlib import Path
from PIL import Image, ImageDraw

import ember
import sys
import make_mapps
import plain_page
import preview

# Single-stroke pictograms on a 32-unit grid.
ICONS = {
    "MTools": ["2,8 30,8", "2,16 30,16", "2,24 30,24", "10,4 10,12", "23,12 23,20", "14,20 14,28"],
    "MBoost": ["2,23 2,15 7,7 16,4 25,7 30,15 30,23", "12,23 24,12", "3,22 8,22", "24,22 29,22"],
    "MShift": ["6,5 6,27", "16,5 16,27", "26,5 26,27", "6,16 26,16"],
    "MTemps": ["12,19 12,6 15,3 18,6 18,19 22,23 20,29 10,29 8,23 12,19", "23,8 29,8", "23,14 27,14"],
    "MLaunch": ["12,2 20,2", "16,2 16,6", "16,6 25,10 28,18 25,26 16,30 7,26 4,18 7,10 16,6", "16,18 22,12"],
    "MCodes": ["1,17 8,17 12,6 18,27 23,13 26,17 31,17"],
    "MService": ["4,6 28,6 28,29 4,29 4,6", "4,12 28,12", "10,2 10,9", "22,2 22,9", "11,20 15,24 22,16"],
    "SaveDiag": ["4,3 24,3 29,8 29,29 4,29 4,3", "10,3 10,12 22,12 22,3", "10,29 10,19 23,19 23,29"],
    "MGFlasher": ["2,24 10,16 16,21 29,7", "18,7 29,7 29,18"],
    "MStrobe": ["18,6 25,7 30,12 30,20 25,25 18,26 15,17 18,6", "3,9 11,9", "1,16 10,16", "3,23 11,23"],
}


def hover(app):
    im = Image.new("RGB", (preview.WIDTH, preview.HEIGHT), ember.INK)
    icon = Image.new("RGBA", (384, 384))
    for line in ICONS[app]:
        points = [tuple(int(v)*12 for v in pair.split(",")) for pair in line.split()]
        ImageDraw.Draw(icon).line(points, ember.BRONZE, 21, joint="curve")
    im.paste(icon.resize((128, 128), Image.Resampling.LANCZOS), (210, 105),
             icon.getchannel("A").resize((128, 128), Image.Resampling.LANCZOS))
    title = ember.header(app, 1280, 44, 3).crop((0, 0, 600, 44))
    title = title.crop(title.getbbox())
    im.paste(title, ((im.width-title.width)//2, 290), title)
    return im


def make_header(app):
    # Use the public M artwork, never a private tuning logo or a previously branded pack.
    from baitermin_inputs import PLUGIN, upstream
    from baitermin_resources import index
    data = upstream(PLUGIN / (app + "_screen.pak"))
    offset, _ = index(data)[55997]
    x, y, pic, _ = make_mapps.read_picture(memoryview(data).cast("I"), offset+1)
    result = Image.new("RGBA", (1280, 44))
    # Save Diagnostics has a descender on the last row. Leave one clear row.
    result.alpha_composite(pic.convert("RGBA"), (x, min(y, 43-pic.height)))
    if app == "MGFlasher":
        # Keep the original right-side compatibility credit.
        result.paste(0, (0, 0, 600, 44))
        mark = make_header("MTools").crop((0, 0, 89, 44))
        result.alpha_composite(mark)
        ImageDraw.Draw(result).text((91, 34), "GFlasher", font=ember.font(34), fill="#ECF0F4", anchor="ls")
    end = result.crop((0, 0, 600, 44)).getbbox()[2]
    # A thin focus line is independent of the logo slot and the M stripes.
    ImageDraw.Draw(result).line((end+18, 22, end+52, 22), fill=ember.BRONZE, width=2)
    result.alpha_composite(ember.wordmark(36), (end+66, 4))
    return result


if __name__ == "__main__":
    native = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(native.parent / "tools"))
    out = native / "art/ember"
    out.mkdir(exist_ok=True)
    headers = out / "headers"
    headers.mkdir(exist_ok=True)
    for app in ember.NAMES:
        make_header(app).save(headers / (app+".png"), optimize=True)
        hover(app).save(out / (app+".png"), optimize=True)
    images = native / "mtools/package/images"
    (images / "59000.png").write_bytes((out / "MTools.png").read_bytes())
    plain_page.picture("MTools", "Tools", 0x08090B).convert("RGB").save(images / "55998.png", optimize=True)
