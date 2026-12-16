"""EMBER presentation tokens. Keys are stable plugin names, never install aliases."""
from pathlib import Path

NAMES = {
    "MTools": "EMBER Studio", "MBoost": "EMBER Boost", "MShift": "EMBER Shift",
    "MTemps": "EMBER Thermal", "MLaunch": "EMBER Performance", "MCodes": "EMBER Diagnostics",
    "MService": "EMBER Service", "SaveDiag": "EMBER Recorder", "MGFlasher": "EMBER Tuning",
    "MStrobe": "EMBER Lights",
}
# Design swatches only. Factory restoration remains a separate native operation.
ACCENTS = {
    "EMBER Bronze": "#E5A365", "Motorsport Red": "#FF525C", "Electric Blue": "#48ADFF",
    "Deep Purple": "#AE89FF", "Emerald Green": "#43D397", "Ice White": "#EDF5FF",
    "Golden Amber": "#FFBE3F", "Factory Orange": "#F28C00",
}
BRONZE = ACCENTS["EMBER Bronze"]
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
    for i, length in enumerate((34, 24, 30)):
        x, y = 24 - i*3, 10 + i*9
        draw.polygon([(a*s, b*s) for a, b in ((x,y), (x+length,y), (x+length-3,y+6), (x-3,y+6))],
                     fill=BRONZE)
    face = font(28*s)
    draw.text((70*s,32*s), "EMBER", font=face, anchor="ls", fill=BRONZE)
    x = 81*s + draw.textlength("EMBER", font=face)
    draw.text((x,32*s), NAMES[app].split(" ", 1)[1], font=face, anchor="ls", fill=TEXT)
    if app == "MGFlasher":
        draw.text(((width-20)*s, 30*s), "works with MG Flasher", font=font(21*s), anchor="rs", fill=DIM)
    return im.resize((width, height), Image.Resampling.LANCZOS)
