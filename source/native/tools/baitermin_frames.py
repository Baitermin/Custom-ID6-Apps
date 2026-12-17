"""Simulated snapshots from the host C renderers. Only the test doubles use UDP loopback."""
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw

import ember
import make_mservice as service

NATIVE = Path(__file__).resolve().parents[1]
OUT = NATIVE.parents[1] / "docs/ember/host"
sys.path.insert(0, str(NATIVE / "tests"))
import test_dash_screen as dash
import test_mshift_screen as shift


def samples():
    yield "MTools", {650: 55960, 660: 55940, 661: 55942, 662: 55944, 663: 55946,
                     664: 55947, 680: 63000, 681: 55931, 682: 64003, 683: 64303}, {771: "Amber"}
    captions = ["OIL TEMP", "COOLANT", "TRANS TEMP", "INTAKE AIR", "VOLTAGE", "RAIL PRESS.", "TIMING", "AFR", "BOOST"]
    values = ["92 °C", "98 °C", "67 °C", "34 °C", "14.1 V", "2611 psi", "12.5 deg", "14.7", "1.42"]
    texts = {119: "Sample measurements"}
    models = {361: 55311, 362: 55451}
    for i, (caption, value) in enumerate(zip(captions, values)):
        texts[370+i], texts[300+i] = caption, value
        if i < 8:
            models[320+i] = 55000 + 48 + (9, 10, 7, 5, 14, 11, 8, 10)[i]
    yield "MBoost", models, texts
    yield "MShift", {}, {}
    temps = {54: 58160}
    for i, (value, step, target) in enumerate([(92, 15, 85), (98, 17, 75), (67, 16, 40)]):
        temps[60+i] = 58100+step
        temps[88+i] = 58740+(target-30)//5
        for model, digit in zip((70, 71, 72, 79), (value//10, value % 10, 12, 11)):
            temps[model+3*i] = 58720+digit
    yield "MTemps", temps, {53: "All up to temperature"}
    yield "MLaunch", {761: 58705, 762: 58713, 763: 58895, 764: 58721, 765: 58732, 766: 58744,
                      770: 58768, 771: 58771, 772: 58772, 773: 58774, 781: 58780}, {
        791: "5.19", 792: "102", 793: "5.19 s", 794: "5.19 s", 795: "5.28 s", 796: "5.46 s",
        797: "0-30 1.92 s", 798: "PEAK 102 KM/H", 799: "-0.09 s"}
    yield "MCodes", {700: 56900, 710: 56910, 711: 56911, 712: 56912, 730: 56940}, {}
    buttons = {service.tile_model(i): service.tile_image(i) for i in [0, 1, 2, 3, 4, 55]}
    yield "MService", {700: 56900, **buttons, 850: 56980}, {
        60: "Service history", 61: "1 / 1", 62: "12 Dec 25", 63: "84,210 km", 64: "Engine oil",
        65: "19 Jun 24", 66: "69,215 km", 67: "Microfilter"}
    yield "SaveDiag", {700: 56900, 710: 56910, 770: 57210}, {
        60: "Ready", 62: "Save diagnostics", 63: "14:32   12 Dec    1.2 MB", 64: "11:11   11 Dec    2.9 MB"}
    yield "MGFlasher", {702: 56902, 743: 56943, 744: 56944, 745: 56945, 804: 57218}, {76: "Unverified"}
    yield "MStrobe", {50: 57600, 240: 55978}, {52: "Off"}


def render(app, models, texts):
    if app == "MShift":
        runner = shift.MShiftScreenTest()
        runner.setUp()
    else:
        dash.PORTS.setdefault(app, (42891, 42892, 1309))
        runner = dash.DashScreenTest()
        runner.start(app)
    try:
        if app == "MShift":
            runner.run_for(.8, 4620, 92, "show 10 1 1 7")
            frame = runner.frame_image()
        else:
            if (1, 1) not in runner.show(.8, 1, models, texts):
                raise RuntimeError(f"No frame acknowledgement for {app}")
            frame = runner.frame()
        if frame.size != (1280, 480):
            raise ValueError(frame.size)
        # Keep every pixel of the actual host surface. Label outside the display.
        sheet = Image.new("RGB", (1280, 516), "#1E1F22")
        sheet.paste(frame)
        draw = ImageDraw.Draw(sheet)
        draw.text((20, 498), ember.NAMES[app], anchor="lm", fill=ember.BRONZE, font=ember.font(18))
        draw.text((1260, 498), "HOST RENDER   /   SIMULATED DATA   /   1280 × 480", anchor="rm",
                  fill=ember.TEXT, font=ember.font(16))
        sheet.save(OUT / (app+".png"))
    finally:
        runner.tearDown()
        shutil.rmtree(runner.dir)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for app, models, texts in samples():
        if not sys.argv[1:] or app in sys.argv[1:]:
            render(app, models, texts)
            print(app)
