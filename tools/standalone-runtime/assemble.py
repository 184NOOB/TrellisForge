"""Assemble an isolated Forge 1.4 candidate from the 1.3 release and curated additions."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil

RECIPE = Path(__file__).resolve().parent
ROOT = RECIPE.parents[1]
OVERLAY = "embedded-c"
SOURCE = ROOT / "templates/embedded-c-overlay"
HISTORY = Path("history/embedded-c-overlay")
AGENTS = "AGENTS.md.trellisforge-template"
SEEDS = {".opencode/.gitignore", *(
    f".trellis/spec/shared/{name}.md"
    for name in ("index", "hardware-contracts", "validation", "repository-layout")
)}


def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode())


def assemble(dest):
    dest = dest.resolve()
    dest.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(RECIPE / "README.md", dest / "README.md")
    history = dest / HISTORY
    shutil.copytree(ROOT / HISTORY, history)
    shutil.copytree(ROOT / "migrations", dest / "migrations")
    for name in ("install-embedded-c-overlay.ps1", "update-embedded-c-overlay.ps1",
                 "lib/TrellisForgeOverlay.psm1"):
        out = dest / "tools" / name
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / "tools" / name, out)
    previous = json.loads((history / "versions/1.3/manifest.json").read_bytes())
    paths = {f["path"] for f in previous["files"]}
    additions = (RECIPE / "additional-files.txt").read_text(encoding="utf-8").splitlines()
    entries = []
    for name in sorted(paths.union(additions)):
        rel = "AGENTS.md.template" if name == AGENTS else name
        source = SOURCE / rel
        source.resolve().relative_to(SOURCE.resolve())
        data = source.read_text(encoding="utf-8-sig").encode()
        sha = hashlib.sha256(data).hexdigest()
        live = dest / "templates/embedded-c-overlay" / rel
        live.parent.mkdir(parents=True, exist_ok=True)
        live.write_bytes(data)
        obj = history / "objects" / sha
        if not obj.exists():
            obj.write_bytes(data)
        entries.append(dict(path=name, ownership="seeded" if name in SEEDS else "managed",
                            canonical_sha256=sha))
    manifest = dict(previous, trellisforge_version="1.4", files=entries,
                    bootstrap_files=["AGENTS.md", ".trellis/.version", ".trellis/.developer",
                                     ".trellis/workspace/{developer}/index.md",
                                     ".trellis/workspace/{developer}/journal-1.md"])
    lock = json.loads((RECIPE / "package-lock.json").read_bytes())
    if lock["packages"]["node_modules/@mindfoldhq/trellis"]["version"] != manifest["trellis_version"]:
        raise ValueError("Runtime version must match the release's upstream baseline")
    save_json(history / "versions/1.4/manifest.json", manifest)
    actions = [dict(action="ownership", path=name, to="seeded") for name in sorted(SEEDS)]
    save_json(dest / "migrations/embedded-c-overlay/structural/1.3-to-1.4.json",
              dict(schema_version=1, from_version="1.3", to_version="1.4",
                   receipt_transition="preserve-schema-1", actions=actions))
    (dest / "VERSION").write_bytes(b"1.4\n")
    return dest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="new output directory")
    print(assemble(parser.parse_args().destination))
