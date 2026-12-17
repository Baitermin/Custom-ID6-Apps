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


BRANDING = Path(__file__).resolve().parents[2] / "web/branding"


def wordmark(height, accent=BRONZE):
    """Use only the supplied alpha mask, with uniform aspect-preserving scaling."""
    from PIL import Image
    with Image.open(BRANDING / "wordmark.png") as original:
        alpha = original.getchannel("A")
        width = round(alpha.width * height / alpha.height)
        if width > 200 or width < 1:
            raise ValueError("Check the master wordmark aspect ratio")
        mark = Image.new("RGBA", (width, height), accent)
        mark.putalpha(alpha.resize(mark.size, Image.Resampling.LANCZOS))
        return mark
