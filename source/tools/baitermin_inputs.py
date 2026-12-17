"""Verify the frozen public release before using any input. No network or execution."""
import base64
import hashlib
import json
from pathlib import Path
import re
import subprocess
from zipfile import ZipFile

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

import stage_payload as stage

ROOT = Path(__file__).resolve().parents[1]
NATIVE = ROOT / "native"
PLUGIN = NATIVE / "plugin"
BASE = "f13636246799e43c9ec53953ffeb14e5504ccb13"
MANIFEST_SHA = "3234894f34433e5a5b4ed87fe66305bec1824461aa5f726e735e33f45beaee2d"


def require(condition, message):
    if not condition:
        raise ValueError(str(message))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def upstream(path):
    name = path.relative_to(ROOT.parent).as_posix()
    return subprocess.check_output(["git", "show", f"{BASE}:{name}"], cwd=ROOT.parent)


def verified_files(directory):
    raw = (directory / "ID6-App-Files.json").read_bytes()
    signature = (directory / "ID6-App-Files.json.sig").read_bytes()
    key = re.search(rb'var packPublicKey = "([^"]+)"', (ROOT / "appfiles_key.go").read_bytes())[1]
    Ed25519PublicKey.from_public_bytes(base64.b64decode(key, validate=True)).verify(signature, raw)
    require(digest(raw) == MANIFEST_SHA, "Unreviewed release metadata")
    info = json.loads(raw)
    require(info["version"] == "v2.0.0" and info["format"] == 1, "Wrong release")
    require(info["apps"] == json.loads((ROOT / "apps.json").read_bytes()), "Catalogue drift")
    path = directory / "ID6-App-Files.zip"
    require(path.stat().st_size == info["zip_size"], "Wrong archive length")
    # Hash and parse the very same bytes. Only retain payload entries in memory.
    from io import BytesIO
    data = path.read_bytes()
    require(digest(data) == info["zip_sha256"], "Wrong archive SHA-256")
    files = {}
    with ZipFile(BytesIO(data)) as archive:
        require(sorted(archive.namelist()) == sorted(info["files"]), "Unexpected or duplicate entry")
        for name, sha in info["files"].items():
            value = archive.read(name)
            require(digest(value) == sha, name)
            if name.startswith("payload/"):
                files[name[8:]] = value
    print("Verified CalgonDD v2.0.0, Ed25519, size, archive and", len(info["files"]), "file hashes")
    return files


def binary_inputs(files):
    # Explicit staging allowlist. Never import arbitrary paths or private frameworks.
    result = {"appinstaller-fileops": files["tools/appinstaller-fileops"]}
    for app, worker, _ in stage.APPS:
        names = [f"lib{app}.so"] + ([worker] if worker.endswith("-qnx") else [])
        names.extend(name for folder, name in stage.EXTRAS.get(app, ()) if folder == "out")
        for name in names:
            data = files[f"{app}/{name}"]
            require(result.setdefault(name, data) == data, f"Conflicting copies of {name}")
    return result


def import_binaries(files):
    out = NATIVE / "out"
    binaries = binary_inputs(files)
    for name, value in binaries.items():
        path = out / name
        require(not path.exists() or path.read_bytes() == value, f"Local output differs: {name}")
    out.mkdir(exist_ok=True)
    for name, value in binaries.items():
        path = out / name
        if not path.exists():
            with path.open("xb") as dest:
                dest.write(value)
        stage.require_arm(path, 3 if name.endswith(".so") else 2)
    print("Verified unchanged upstream ARM inputs for local staging only:", len(binaries))
