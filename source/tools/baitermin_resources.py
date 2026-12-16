"""Reproduce Baitermin ID6 artwork from a signed v2.0.0 download and the public Git baseline."""
import argparse
from functools import lru_cache
from io import BytesIO
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from PIL import Image

from baitermin_inputs import (BASE, NATIVE, PLUGIN, ROOT, digest, import_binaries, require, stage,
                              upstream, verified_files)

sys.path.insert(0, str(NATIVE / "tools"))
import baitermin_art as art
import ember
import make_accent_maps as accent
import make_dash_pack
import make_mapps
import make_screen_pack
import pack_index
import png_small


def images(raw, app):
    with ZipFile(BytesIO(raw)) as archive:
        names = archive.namelist()
        require(len(set(names)) == len(names) and not archive.testzip(), app)
        edits = art.archive_edits(app, archive)
        require({f"{i}.png" for i in edits} <= set(names), f"{app}: unknown image ID")
        if not edits:
            for name in names:
                with Image.open(BytesIO(archive.read(name))) as im:
                    im.load()
            return raw, {}
        buf = BytesIO()
        with ZipFile(buf, "w", ZIP_DEFLATED) as out:
            for name in names:
                src = archive.read(name)
                dst = edits.get(int(Path(name).stem), src)
                with Image.open(BytesIO(src)) as a, Image.open(BytesIO(dst)) as b:
                    require((a.mode, a.size) == (b.mode, b.size), f"{app}/{name}: changed image contract")
                    b.load()
                out.writestr(ZipInfo(name), dst, ZIP_DEFLATED)
        result = buf.getvalue()
        require(len(result) <= png_small.LIMIT, f"{app} exceeds {png_small.LIMIT} bytes: {len(result)}")
        return result, edits


def index(data):
    """Check all offsets by rebuilding the upstream index from the actual run stream."""
    require(sys.byteorder == "little" and data[:4] == b"MSP1", "Expected little-endian MSP1")
    require(pack_index.with_index(data) == data, "Invalid pack index")
    w = memoryview(data).cast("I")
    start, n, magic = w[-3:]
    require(n == w[5] and magic == pack_index.INDEX_MAGIC and n > 0, "Invalid index footer")
    entries = {}
    for i in range(start, start + 7*n, 7):
        iid, x, y, width, height, off, size = w[i:i+7]
        require(iid not in entries and off+size <= w[-4], f"Bad entry {iid}")
        entries[iid] = (off, size)
    defaults = 6 + 5*w[3]
    # Defaults also carry non-screen models (Shift hover 121 and MHD glyph metrics).
    # Only nonzero image defaults of actual components refer to in-pack pictures.
    slots = set(w[6:defaults:5])
    for pos in range(defaults, defaults+2*w[4], 2):
        slot, iid = w[pos:pos+2]
        if slot in slots and iid:
            require(iid in entries, f"Missing default {iid}")
    return entries


def encode(iid, words):
    return struct.pack(f"<{1+len(words)}I", iid, *words)


def picture(iid, im):
    x, y, width, height, stream = make_screen_pack.runs(im)
    return encode(iid, [x, y, width, height] + stream)


@lru_cache(None)
def sizes():
    transform = make_dash_pack.Transform(True)
    sizes = {}
    for kind, _, x, y, w, h in make_dash_pack.page("MBoost")[0]:
        if kind == "image":
            sizes.setdefault((w, h), transform.box(x, y, w, h)[2:])
    return sizes


def layers(app, edits):
    result = {55997: picture(55997, art.header(app))}
    for iid, data in edits.items():
        if iid in (55998, art.HOVER.get(app, 59000)):
            continue
        with Image.open(BytesIO(data)) as original:
            im = original.convert("RGBA")
        if app == "MBoost":
            im = im.resize(sizes()[im.size], Image.Resampling.LANCZOS)
        result[iid] = picture(iid, im)
    return result


def pack(app, src, replacements):
    entries = index(src)
    w = memoryview(src).cast("I")
    changes = replacements.copy()
    for iid in (*art.TILES.get(app, ()), *art.FOCUS.get(app, ())):
        off, length = entries[iid]
        x, y, pic, end = make_mapps.read_picture(w, off+1)
        require(end == off+length and pic is not None, iid)
        changed = art.menu(app, iid, pic.convert("RGBA"))
        if changed.tobytes() != pic.convert("RGBA").tobytes():
            changes[iid] = encode(iid, make_mapps.picture_words(x, y, changed.convert("RGBa")))
    require(changes.keys() <= entries.keys(), (app, changes.keys()-entries.keys()))
    # Preserve all components, slots, glyphs, styles and unselected pictures verbatim.
    buf = bytearray()
    last = 0
    for iid, (off, length) in entries.items():
        if iid in changes:
            buf.extend(src[last:off*4])
            buf.extend(changes[iid])
            last = (off+length)*4
    buf.extend(src[last:4*w[-3]])
    result = pack_index.with_index(bytes(buf))
    new = index(result)
    require(list(new) == list(entries), f"{app}: ID drift")
    return result


def check_contract(files):
    for app, worker, slot in stage.APPS:
        for ext in (".xml", ".manifest"):
            name = app + ext
            current = (PLUGIN / name).read_bytes().replace(b"\r\n", b"\n")
            require(current == files[f"{app}/{name}"].replace(b"\r\n", b"\n"), f"{name}: binding drift")
        manifest = ET.parse(PLUGIN / (app+".manifest"))
        require(manifest.findtext("name") == app and manifest.findtext(".//pluginAppConnector/id") == slot, app)
    subprocess.run([sys.executable, str(NATIVE / "tools/set_list_order.py"), "--check"], check=True)


def build(files, dest):
    """Build in an isolated tree. No edits to the checkout until validation succeeds."""
    check_contract(files)
    cache = {}
    tracked = subprocess.check_output(
        ["git", "ls-tree", "-r", "--name-only", BASE, "--", "native/plugin"], cwd=ROOT, text=True)
    expected = {ROOT / line for line in tracked.splitlines() if line.endswith(".pak")}
    require(len(expected) == 34 and expected == set(PLUGIN.rglob("*.pak")), "Missing or unreviewed pack")
    for path in sorted(expected):
        relative = path.relative_to(PLUGIN)
        target = dest / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        src = upstream(path)
        app = path.name.removesuffix("_screen.pak")
        if app not in ember.NAMES:
            index(src)
            require(src == path.read_bytes(), f"Unrelated pack changed: {path}")
            target.write_bytes(src)
            continue
        name = app + "_ALL_Images.zip"
        prefix = f"{app}/" if path.parent == PLUGIN else f"mstrobe-cars/{path.parent.name}/"
        archive, edits = images(files[prefix+name], app)
        (target.parent / name).write_bytes(archive)
        if app not in cache:
            cache[app] = layers(app, edits)
        target.write_bytes(pack(app, src, cache[app]))
        print(relative, target.stat().st_size, flush=True)
    for app, _, _ in stage.APPS:
        name = app+"_ALL_Images.zip"
        path = dest / name
        if not path.exists():
            path.write_bytes(images(files[f"{app}/{name}"], app)[0])
        require(path.stat().st_size < 1_000_000, name)
        with ZipFile(path) as z:
            required = {int(node.get("imageId")) for node in ET.parse(PLUGIN / (app+".xml")).iter("imageIdModel")}
            required.update(stage.RUNTIME_IMAGES[app])
            require(not z.testzip() and {f"{i}.png" for i in required} <= set(z.namelist()), name)
        texts = app + "_ALL_Texts.zip"
        with ZipFile(PLUGIN / texts) as z, ZipFile(BytesIO(files[f"{app}/{texts}"])) as old:
            require(z.namelist() == old.namelist() and not z.testzip(), app)
            for name in z.namelist():
                current = z.read(name)
                require(current == old.read(name), f"{app}: unexpected text changes in {name}")
    old = accent.PLUGIN, accent.PUBLIC_ONLY
    try:
        accent.PLUGIN, accent.PUBLIC_ONLY = dest, True
        text, count = accent.build_map()
    finally:
        accent.PLUGIN, accent.PUBLIC_ONLY = old
    require(text.split("\npic ", 1)[1] == upstream(PLUGIN / "accent-apps.map").decode().split("\npic ", 1)[1],
            "Accent coverage changed")
    (dest / "accent-apps.map").write_bytes(text.encode())
    print("Accent mask pixels:", count)


def artwork_receipt(files, dest):
    """Match every themed screen, image archive and the mask map in the embedded payload."""
    paths = {}
    for path in dest.rglob("*"):
        if path.is_dir():
            continue
        app = path.name.split("_")[0]
        if path.name == "accent-apps.map":
            folder = "MTools"
        elif app in ember.NAMES:
            folder = app if path.parent == dest else "mstrobe-cars/" + path.parent.name
        else:
            continue
        key = folder + "/" + path.name
        paths["payload/" + key] = {"stock": digest(files[key]), "custom": digest(path.read_bytes())}
    require(len(paths) == 35, "Expected 17 screens, 17 image archives and the accent map")
    return (json.dumps(paths, indent=2, sort_keys=True) + "\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("release", type=Path, help="directory with the three signed v2.0.0 inputs")
    parser.add_argument("--write", action="store_true", help="replace generated resources in a clean checkout")
    parser.add_argument("--refresh-artwork", action="store_true", help="explicitly replace the reviewed receipt")
    parser.add_argument("--reuse-binaries", action="store_true", help="also populate missing ignored native/out inputs")
    args = parser.parse_args()
    require(not args.reuse_binaries or args.write, "Use --reuse-binaries with --write")
    require(not (NATIVE / "private/plugin").exists(), "Use a public checkout without private staging overrides")
    files = verified_files(args.release)
    with tempfile.TemporaryDirectory() as tmp:
        dest = Path(tmp)
        build(files, dest)
        receipt = artwork_receipt(files, dest)
        record = ROOT / "baitermin_artwork.json"
        if not record.exists() or receipt != record.read_bytes():
            require(args.write and args.refresh_artwork, "Review drift before using --write --refresh-artwork")
            record.write_bytes(receipt)
        for src in sorted(dest.rglob("*")):
            if src.is_dir():
                continue
            path = PLUGIN / src.relative_to(dest)
            if path.is_file() and src.read_bytes() == path.read_bytes():
                continue
            require(args.write, f"Missing or stale resource: {path}")
            path.write_bytes(src.read_bytes())
        stage.check_accent_map(PLUGIN / "accent-apps.map", NATIVE)
        subprocess.run([sys.executable, str(NATIVE / "tests/test_plugin_xml.py")], check=True)
    if args.reuse_binaries:
        import_binaries(files)
    print("Baitermin resources verified")


if __name__ == "__main__":
    main()
