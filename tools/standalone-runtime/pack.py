"""Build the text-transported runtime from a clean npm ci tree (release time only)."""
import argparse
import base64
import gzip
import hashlib
import io
import json
from pathlib import Path
import tarfile

RECIPE = Path(__file__).resolve().parent


def pack(build, output):
    lock = (RECIPE / "package-lock.json").read_bytes()
    if (build / "package-lock.json").read_bytes() != lock:
        raise ValueError("Build directory must use the release lockfile")
    packages = json.loads(lock)["packages"]
    archive = io.BytesIO()
    with gzip.GzipFile(fileobj=archive, mode="wb", mtime=0) as compressed:
        with tarfile.open(fileobj=compressed, mode="w|", format=tarfile.PAX_FORMAT) as tar:
            for name, expected in sorted(packages.items()):
                if not name:
                    continue
                root = build / name
                actual = json.loads((root / "package.json").read_bytes())
                if actual["version"] != expected["version"]:
                    raise ValueError(f"Unexpected package version at {name}")
                for path in sorted(root.rglob("*")):
                    parts = path.relative_to(root).parts
                    if "node_modules" in parts or not path.is_file():
                        continue
                    if path.is_symlink():
                        raise ValueError(f"Unexpected symlink at {path}")
                    data = path.read_bytes()
                    member = tarfile.TarInfo(path.relative_to(build).as_posix())
                    member.size = len(data)
                    tar.addfile(member, io.BytesIO(data))
    payload = archive.getvalue()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(hashlib.sha256(payload).hexdigest().encode() + b"\n" + base64.encodebytes(payload))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    pack(args.build, args.output)
