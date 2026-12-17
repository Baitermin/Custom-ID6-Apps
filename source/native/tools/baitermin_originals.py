"""Render matching simulated frames using the pinned, unmodified public packs."""
from pathlib import Path
import tempfile
import sys
import baitermin_frames as frames

sys.path.insert(0, str(frames.NATIVE.parent / "tools"))
from baitermin_inputs import PLUGIN, upstream


def main():
    frames.OUT = frames.OUT.parents[1] / "v2/original"
    frames.OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        frames.dash.NATIVE = Path(tmp)
        folder = Path(tmp) / "plugin"
        folder.mkdir()
        frames.shift.PACK = folder / "MShift_screen.pak"
        for app, models, texts in frames.samples():
            name = app + "_screen.pak"
            (folder / name).write_bytes(upstream(PLUGIN / name))
            frames.render(app, models, texts)
            print(app)


if __name__ == "__main__":
    main()
