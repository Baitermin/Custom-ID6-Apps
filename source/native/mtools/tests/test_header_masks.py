"""Feasibility test only. Temporary masks, in-memory recolour, no installed files."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

NATIVE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(NATIVE / "tools"))
import ember
import make_accent_maps as ref


def main():
    receipt = json.loads((NATIVE.parent / "baitermin_artwork.json").read_bytes())
    files, pictures, paths = [], [], []
    for app in ember.NAMES:
        path = NATIVE / "plugin" / (app + "_screen.pak")
        data = path.read_bytes()
        sha = hashlib.sha256(data).hexdigest()
        if sha != receipt[f"payload/{app}/{path.name}"]["custom"]:
            raise ValueError(f"Unreviewed artwork for {app}")
        files.append(f"file {app} {path.name} {sha}")
        paths.append(path)
        # Restrict the experiment to the line and the supplied wordmark. No buttons or telemetry.
        ox, oy, _, _, pixels = ref.pak_images(data)[55997]
        start = 390 if app == "SaveDiag" else 110
        points = {p for p, colour in pixels.items()
                  if start <= ox+p[0] < 650 and oy+p[1] < 44 and ref.orange(colour)}
        spans = ref.spans(points)
        if not spans:
            raise ValueError(app)
        pictures.append(f"pic {app} {path.name} 55997 g {len(spans)}")
        pictures.extend(f"{y} {x} {n}" for y, x, n in spans)
    with tempfile.TemporaryDirectory() as tmp:
        binary = Path(tmp) / "host-test"
        scratch = Path(tmp) / "headers.map"
        scratch.write_text("\n".join(["MTOOLS-ACCENT-APPS 1", *files, *pictures, "end", ""]))
        subprocess.run(["cc", "-O2", str(Path(__file__).with_name("test_public_art.c")),
                        "-lz", "-lm", "-o", binary], check=True)
        for colour in [c[1:] for c in ember.ACCENTS.values()] + ["27C8BB"]:
            subprocess.run([binary, scratch, colour, *paths], check=True)


if __name__ == "__main__":
    main()
