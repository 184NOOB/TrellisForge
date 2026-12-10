"""Assemble the standalone distribution from the current Forge release manifest."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile

RECIPE = Path(__file__).resolve().parent
ROOT = RECIPE.parents[1]
HISTORY = Path("history/embedded-c-overlay")


def assemble(dest):
    dest = dest.resolve()
    if any(dest.is_relative_to(ROOT / tree) for tree in ("templates", "history", "migrations", "tools")):
        raise ValueError("Output must be outside the release input trees")
    if dest.exists():
        raise FileExistsError(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as stage:
        package = Path(stage) / "package"
        write_package(package)
        package.rename(dest)
    return dest


def write_package(dest):
    version = (ROOT / "VERSION").read_text(encoding="ascii").strip()
    manifest = json.loads((ROOT / HISTORY / "versions" / version / "manifest.json").read_bytes())
    lock = json.loads((RECIPE / "package-lock.json").read_bytes())
    if (manifest["trellisforge_version"] != version or
            lock["packages"]["node_modules/@mindfoldhq/trellis"]["version"] != manifest["trellis_version"]):
        raise ValueError("Release manifest, VERSION and runtime lock must agree")

    dest.mkdir(parents=True, exist_ok=False)
    for name in ("VERSION", "README.md", "docs/接入指南.md",
                 "tools/install-embedded-c-overlay.ps1", "tools/update-embedded-c-overlay.ps1",
                 "tools/lib/TrellisForgeOverlay.psm1",
                 "templates/language-adaptation/non-embedded-c-workflow-replacements.md"):
        target = dest / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, target)
    objects = set()
    for path in (ROOT / HISTORY / "versions").glob("*/manifest.json"):
        target = dest / path.relative_to(ROOT)
        target.parent.mkdir(parents=True)
        shutil.copyfile(path, target)
        objects.update(entry["canonical_sha256"] for entry in json.loads(path.read_bytes())["files"])
    object_dir = HISTORY / "objects"
    (dest / object_dir).mkdir()
    for digest in objects:
        if not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError(f"Invalid object identifier: {digest}")
        data = (ROOT / object_dir / digest).read_bytes().replace(b"\r\n", b"\n")
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"Corrupt release object: {digest}")
        (dest / object_dir / digest).write_bytes(data)
    migrations = Path("migrations/embedded-c-overlay/structural")
    (dest / migrations).mkdir(parents=True)
    versions = sorted((dest / HISTORY / "versions").iterdir(),
                      key=lambda path: tuple(map(int, path.name.split("."))))
    for old, new in zip(versions, versions[1:]):
        step = migrations / f"{old.name}-to-{new.name}.json"
        shutil.copyfile(ROOT / step, dest / step)
    recipe_target = dest / "tools/standalone-runtime"
    recipe_target.mkdir()
    for name in ("assemble.py", "pack.py", "package.json", "package-lock.json", "README.md", "additional-files.txt"):
        shutil.copyfile(RECIPE / name, recipe_target / name)
    template = Path("templates/embedded-c-overlay")
    for entry in manifest["files"]:
        name = entry["path"]
        if name == "AGENTS.md.trellisforge-template":
            name = "AGENTS.md.template"
        relative = Path(name)
        if relative.anchor or ".." in relative.parts:
            raise ValueError(f"Invalid template path: {name}")
        source = ROOT / template / relative
        source.resolve().relative_to(ROOT / template)
        data = source.read_text(encoding="utf-8-sig").encode()
        if hashlib.sha256(data).hexdigest() != entry["canonical_sha256"]:
            raise ValueError(f"Live template differs from release manifest: {name}")
        target = dest / template / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    shutil.copyfile(ROOT / template / "TEMPLATE-CONTENTS.md", dest / template / "TEMPLATE-CONTENTS.md")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="new output directory")
    print(assemble(parser.parse_args().destination))
