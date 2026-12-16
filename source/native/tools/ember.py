"""Baitermin presentation tokens. Keys are stable plugin names, never install aliases."""
from pathlib import Path

NAMES = {
    "MTools": "MTools", "MBoost": "MBoost", "MShift": "MShift",
    "MTemps": "MTemps", "MLaunch": "MLaunch", "MCodes": "MCodes",
    "MService": "MService", "SaveDiag": "Save Diagnostics", "MGFlasher": "MGFlasher",
    "MStrobe": "MStrobe",
}
# Design swatches only. Factory restoration remains a separate native operation.
ACCENTS = {
    "Baitermin Bronze": "#E5A365", "Motorsport Red": "#FF525C", "Electric Blue": "#48ADFF",
    "Deep Purple": "#AE89FF", "Emerald Green": "#43D397", "Ice White": "#EDF5FF",
    "Golden Amber": "#FFBE3F", "Factory Orange": "#FF5500",
}
BRONZE = ACCENTS["Baitermin Bronze"]
INK, TEXT, DIM = "#060709", "#F5F5F4", "#ABB1BB"


def font(size, bold=True):
    from PIL import ImageFont
    from system_fonts import FONTS
    try:
        path = FONTS / ("arialbd.ttf" if bold else "arial.ttf")
    except FileNotFoundError:
        path = Path("/usr/share/fonts/truetype/liberation") / (
            "LiberationSans-Bold.ttf" if bold else "LiberationSans-Regular.ttf")
        if not path.exists():
            path = path.parent.with_name("liberation2") / path.name
    return ImageFont.truetype(str(path), size)


def header(app, width, height, scale):
    """Use the reviewed raster so source fonts cannot move the title on rebuild."""
    from PIL import Image
    path = Path(__file__).resolve().parents[1] / "art/ember/headers" / (app + ".png")
    with Image.open(path) as im:
        if im.size != (width, height):
            raise ValueError(f"{app}: wrong header geometry")
        return im.convert("RGBA")


def badge():
    from PIL import Image, ImageDraw
    s = 4
    im = Image.new("RGBA", (144*s, 44*s))
    draw = ImageDraw.Draw(im)
    draw.line((2*s, 11*s, 2*s, 33*s), "#59534F", s)
    for colour, points in [
        (BRONZE, [(25,9),(49,9),(55,14),(53,20),(48,22),(52,25),(50,31),(44,35),(17,35)]),
        (0, [(32,14),(45,14),(43,19),(30,19)]),
        (0, [(29,24),(42,24),(40,30),(27,30)]),
    ]:
        draw.polygon([((5+x*.66)*s, (8+y*.66)*s) for x, y in points], fill=colour)
    draw.text((47*s, 29*s), "Baitermin", font=font(19*s), anchor="ls", fill=BRONZE)
    return im.resize((144, 44), Image.Resampling.LANCZOS)
