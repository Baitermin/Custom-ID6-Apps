"""Offline design studies. No payload reads, live inputs or vehicle interfaces."""
from pathlib import Path
from math import cos, radians, sin
from PIL import Image, ImageDraw, ImageOps

import fs_header
import make_mboost_art as boost
import make_mshift_art as shift
from ember import ACCENTS, BRONZE as A, DIM, INK, NAMES, TEXT, font

OUT = Path(__file__).resolve().parents[3] / "docs/ember/previews"
RULE = "#37393C"


def render(app):
    im = Image.new("RGB", (1280, 480), INK)
    d = ImageDraw.Draw(im)

    def label(x, y, value, size=23, colour=TEXT, align="l", bold=True):
        face = font(size, bold)
        box = d.textbbox((x, y), value, font=face, anchor=align+"m")
        assert box[0] >= 0 and box[2] <= 1280 and box[1] >= 0 and box[3] <= 480, value
        d.text((x, y), value, font=face, anchor=align+"m", fill=colour)

    def paste(image, x, y):
        im.paste(image, (x, y), image)

    def panel(x, y, w, h, focus=False):
        shade = ImageOps.colorize(Image.linear_gradient("L"), "#32261D" if focus else "#202125", "#0C0D10")
        mask = Image.new("L", (w, h))
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, w-1, h-1), 12, 255)
        im.paste(shade.resize((w, h)), (x, y), mask)
        d.rounded_rectangle((x, y, x+w-1, y+h-1), 12, outline=A if focus else RULE, width=3 if focus else 1)
        if focus:
            d.rectangle((x+1, y+15, x+5, y+h-16), A)

    def rows(items, x=658, width=590, focus=0):
        for i, (name, value) in enumerate(items):
            y = 81 + 88*i
            panel(x, y, width, 76, i == focus)
            label(x+24, y+37, name, 25)
            label(x+width-24, y+37, value, 23, A if i == focus else DIM, "r")

    def arc(x, y, r, fraction):
        for i in range(60):
            a = 139 + i*4.4
            d.arc((x-r, y-r, x+r, y+r), a, a+3.45, A if i < fraction*60 else RULE, 14)
            if i % 10 == 0:
                u, v = cos(radians(a)), sin(radians(a))
                d.line((x+(r-20)*u, y+(r-20)*v, x+(r-29)*u, y+(r-29)*v), DIM, 2)

    paste(fs_header.header_for(app, None), 12, 10)
    if app != "MGFlasher":
        label(1248, 33, "F20   /   120i     •     B48   GEN 1", 18, DIM, "r")
    for y in (63, 440):
        d.line((32, y, 1248, y), RULE)
    label(32, 460, "E M B E R   C L I Q U E", 15, DIM)
    label(1248, 460, "DESIGN PREVIEW    /    SIMULATED DATA", 16, A, "r")

    if app == "MTools":
        label(32, 102, "Accent colour", 31)
        label(1248, 102, "Custom colour   ›", 24, A, "r")
        for i, (name, colour) in enumerate(ACCENTS.items()):
            x, y = 32 + 307*(i % 4), 142 + 144*(i // 4)
            panel(x, y, 295, 132, i == 0)
            d.rounded_rectangle((x+24, y+25, x+270, y+49), 5, colour)
            label(x+24, y+91, name, 25)
    elif app == "MBoost":
        panel(32, 81, 474, 340)
        arc(269, 261, 151, .72)
        label(269, 203, "BOOST", 23, A, "m")
        label(269, 266, "1.42", 80, TEXT, "m")
        label(269, 345, "bar", 24, DIM, "m")
        for i, (name, value, n) in enumerate([("Engine", "4,620 rpm", 10), ("Throttle", "82 %", 13),
                                               ("Intake air", "34 °C", 6), ("Voltage", "14.1 V", 14)]):
            x, y = 522 + 369*(i % 2), 81 + 176*(i // 2)
            panel(x, y, 357, 164)
            label(x+24, y+29, name, 21, DIM)
            label(x+24, y+78, value, 42)
            paste(boost.hbar([boost.rgb(A)]*16, n).resize((309, 26)), x+24, y+116)
    elif app == "MShift":
        lights = shift.lights(7)
        paste(lights, (1280-lights.width)//2, 70)
        for i in range(64):
            x = 56+18*i
            y = 367-int(73*(i/63)**2)
            d.polygon([(x,y), (x+11,y), (x+23,389), (x+12,389)], A if i < 37 else RULE)
            if i % 8 == 0:
                label(x+10, 410, str(i//8), 18, DIM, "m")
        for x, val, unit in [(233, "92", "KM/H"), (640, "3", "GEAR"), (1047, "4620", "RPM")]:
            label(x, 215, val, 138 if x == 640 else 99, A if x == 640 else TEXT, "m")
            label(x, 299 if x == 640 else 282, unit, 22, DIM, "m")
    elif app == "MTemps":
        for i, (name, value, target) in enumerate([("Engine oil", 92, 85), ("Coolant", 98, 75), ("Gearbox", 67, 40)]):
            x = 230 + i*410
            panel(x-198, 81, 396, 340)
            arc(x, 258, 151, value/130)
            label(x, 201, name, 26, DIM, "m")
            label(x, 264, f"{value}°C", 65, TEXT, "m")
            label(x, 365, f"Target   {target}°C", 22, A, "m")
    elif app == "MStrobe":
        car = Image.open(Path(boost.ROOT)/"art/mstrobe_cars/M140i.webp").convert("L")
        im.paste(ImageOps.colorize(car, INK, "#FFE0BD", blackpoint=24, whitepoint=165).resize((612, 344)), (32, 72))
        label(338, 386, "F20   /   M140i artwork reference", 18, DIM, "m")
        rows([("Lights", "Off"), ("Front", "Off"), ("Rear", "Off"), ("Custom patterns", "›")])
    else:
        section, main, note, items = {
            "MLaunch": ("0 – 100 KM/H", "5.28 s", "Last run", [("Personal best", "5.19 s"), ("Run 03", "5.28 s"),
                         ("Run 02", "5.19 s"), ("Run 01", "5.46 s")]),
            "MCodes": ("FAULT MEMORY", "0 faults", "Sample scan", [("Engine", "Clear"), ("Transmission", "Clear"),
                       ("Chassis", "Clear"), ("Body", "Clear")]),
            "MService": ("SERVICE STATUS", "84,210 km", "Odometer", [("Engine oil", "8,000 km"), ("Brake fluid", "May 2027"),
                         ("Front brakes", "18,000 km"), ("Vehicle check", "23,000 km")]),
            "SaveDiag": ("SAVED SNAPSHOTS", "3 of 5", "Engine must be running.", [("Save diagnostics", "≈ 2 min"),
                         ("12 Dec   /   14:32", "1.2 MB"), ("11 Dec   /   11:11", "2.9 MB"), ("11 Dec   /   10:10", "0.4 MB")]),
            "MGFlasher": ("COMPATIBILITY", "Unverified", "MG Flasher Custom Code 7.3 required.",
                          [("DME generation", "Unconfirmed"), ("Custom Code", "Unknown"), ("Live settings", "Unavailable"), ("Back", "‹")]),
        }[app]
        panel(32, 81, 610, 340)
        label(68, 127, section, 21, A)
        d.line((68, 164, 604, 164), RULE)
        label(68, 242, main, 82)
        label(68, 346, note, 25, DIM)
        rows(items, focus=3 if app == "MGFlasher" else 0)
    return im


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for key in NAMES:
        render(key).save(OUT / (key+".png"))
