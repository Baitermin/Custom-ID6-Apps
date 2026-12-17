"""Bundle just the offline simulation. No IPC or executable payload."""
from base64 import b64encode
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LAB = ROOT / "docs/v2"
BRAND = ROOT / "source/web/branding"


def bundle():
    doc = (LAB / "index.html").read_text()
    doc = doc.replace('<link rel="stylesheet" href="screen.css">',
                      '<style>' + (LAB / "screen.css").read_text() + '</style>')
    for js in (BRAND / "theme.js", LAB / "sim.js"):
        src = js.name if js.parent == LAB else "../../source/web/branding/" + js.name
        doc = doc.replace(f'<script src="{src}"></script>', '<script>' + js.read_text() + '</script>')
    for src in ("source/web/branding/wordmark.png", "source/native/art/mstrobe_cars/M140i.webp"):
        data = b64encode((ROOT / src).read_bytes()).decode()
        doc = doc.replace("../../" + src, f"data:image/{src.split('.')[-1]};base64,{data}")
    if "../../source" in doc or "<script src" in doc:
        raise ValueError("Unbundled dependency")
    licence = (ROOT / "LICENSE").read_text()
    return doc + "\n<!--\n" + licence + "\n-->\n"


if __name__ == "__main__":
    (LAB / "Baitermin-ID6-V2.html").write_text(bundle())
