"""Compare actual suite failure identities and actual release-manifest drift."""
from pathlib import Path
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[4]
R = Path(__file__).resolve().parent
TPL = ROOT / "templates/embedded-c-overlay"
checks = {}
for suite in ("template", "root", "installer"):
    a = (R / ("baseline-" + suite + ".txt")).read_bytes().decode("utf-8", errors="replace")
    b = (R / ("after-" + suite + ".txt")).read_bytes().decode("utf-8", errors="replace")
    old = re.findall(r"^(?:FAIL|ERROR): (.+)$", a, re.M)
    new = re.findall(r"^(?:FAIL|ERROR): (.+)$", b, re.M)
    summary = lambda s: re.findall(r"Ran \d+ tests[^\r\n]*|FAILED \([^\r\n]*|^OK[^\r\n]*", s, re.M)
    checks[suite] = {"baseline_failures": old, "after_failures": new, "added": sorted(set(new)-set(old)), "removed": sorted(set(old)-set(new)), "baseline_summary": summary(a), "after_summary": summary(b)}
    assert not checks[suite]["added"]
version = (ROOT / "VERSION").read_text().strip()
manifest = json.loads((ROOT / "history/embedded-c-overlay/versions" / version / "manifest.json").read_text())
hashes = json.loads((R / "baseline-hashes.json").read_text())
white = set(hashes)
before, after = [], []
for f in manifest["files"]:
    p = f["path"]
    # Match the actual Assert-OverlayLiveTemplateMatchesManifest subject.
    if f["ownership"] not in ("managed", "seeded") or p == "AGENTS.md.trellisforge-template":
        continue
    old = (R / "baseline" / p).read_bytes() if p in white else (TPL / p).read_bytes()
    norm = lambda d: d.removeprefix(b"\xef\xbb\xbf").replace(b"\r\n", b"\n")
    if hashlib.sha256(norm(old)).hexdigest() != f["canonical_sha256"]:
        before.append(p)
    if hashlib.sha256(norm((TPL / p).read_bytes())).hexdigest() != f["canonical_sha256"]:
        after.append(p)
added = sorted(set(after) - set(before))
assert set(added) <= white
checks["manifest_drift"] = {"version": version, "baseline": before, "after": after, "added": added, "all_added_whitelisted": True}
(R / "suite-comparison.json").write_text(json.dumps(checks, indent=2) + "\n", encoding="utf-8", newline="\n")
for k, v in checks.items():
    print(k, json.dumps({"added": v["added"], "baseline_summary": v.get("baseline_summary"), "after_summary": v.get("after_summary")}))
