"""Baitermin presentation tokens. Keys are stable plugin names, never install aliases."""
from pathlib import Path

NAMES = {
    "MTools": "Baitermin Studio", "MBoost": "Baitermin Boost", "MShift": "Baitermin Shift",
    "MTemps": "Baitermin Thermal", "MLaunch": "Baitermin Performance", "MCodes": "Baitermin Diagnostics",
    "MService": "Baitermin Service", "SaveDiag": "Baitermin Recorder", "MGFlasher": "Baitermin Tuning",
    "MStrobe": "Baitermin Lights",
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
    from PIL import Image, ImageDraw
    s = scale
    im = Image.new("RGBA", (width*s, height*s))
    draw = ImageDraw.Draw(im)
    for colour, points in [
        (BRONZE, [(25,9),(49,9),(55,14),(53,20),(48,22),(52,25),(50,31),(44,35),(17,35)]),
        (0, [(32,14),(45,14),(43,19),(30,19)]),
        (0, [(29,24),(42,24),(40,30),(27,30)]),
    ]:
        draw.polygon([(x*s, y*s) for x, y in points], fill=colour)
    face = font(28*s)
    draw.text((70*s,32*s), "Baitermin", font=face, anchor="ls", fill=BRONZE)
    x = 81*s + draw.textlength("Baitermin", font=face)
    draw.text((x,32*s), NAMES[app].split(" ", 1)[1], font=face, anchor="ls", fill=TEXT)
    if app == "MGFlasher":
        draw.text(((width-20)*s, 30*s), "works with MG Flasher", font=font(21*s), anchor="rs", fill=DIM)
    return im.resize((width, height), Image.Resampling.LANCZOS)
