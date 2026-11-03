"""V0 protocol checks over real shipped files; this does not prove model behavior."""
from pathlib import Path
import ast
import hashlib
import json
import re
import subprocess

ROOT = Path(__file__).resolve().parents[4]
TASK = Path(__file__).resolve().parents[1]
TPL = ROOT / "templates/embedded-c-overlay"
CANON = "An implementation request or plan approval is not task-creation consent; ask, and create the task only after an explicit yes."
results = []


def check(name, condition):
    results.append({"check": name, "result": "pass" if condition else "fail"})
    print(("PASS " if condition else "FAIL ") + name)


def section(text, title, next_heading="### "):
    body = text.split(title + "\n", 1)[1]
    return body.split("\n" + next_heading, 1)[0]


def main():
    paths = json.loads((TASK / "research/whitelist.json").read_text())
    hashes = json.loads((TASK / "research/baseline-hashes.json").read_text())
    expected = {"templates/embedded-c-overlay/" + p for p in paths}
    actual = set(subprocess.check_output(["git", "diff", "--name-only"], cwd=ROOT, text=True).splitlines())
    check("AC2-AC7 exact 19-template scope", actual == expected)
    for rel in paths:
        raw = (TPL / rel).read_bytes()
        text = raw.decode("utf-8", errors="strict")
        old = (TASK / "research/baseline" / rel).read_bytes()
        check("baseline hash " + rel, hashlib.sha256(old).hexdigest() == hashes[rel])
        check("AC6 UTF8-LF-trailing " + rel, b"\r" not in raw and not raw.startswith(b"\xef\xbb\xbf") and not any(line.rstrip(" \t") != line for line in text.splitlines()))
        placeholders = lambda s: set(re.findall(r"(?:__[A-Z_]+__|\bPROJECT_(?:PREFIX|NAME)\b|<[A-Z][A-Z_]+>)", s))
        check("AC6 preserve placeholders " + rel, placeholders(text) == placeholders(old.decode("utf-8")))
        check("user-first entry " + rel, "latest explicit instructions override Trellis" in text or "用户最新明确指令优先于 Trellis" in text)

    wf = (TPL / ".trellis/workflow.md").read_text(encoding="utf-8")
    for state in ("no_task", "planning", "planning-inline", "in_progress", "in_progress-inline", "completed"):
        body = re.search(r"\[workflow-state:" + state + r"\]\n(.*?)\n\[/workflow-state:" + state + r"\]", wf, re.S)[1]
        check("AC8-AC17 state precondition " + state, body.startswith("User's latest explicit instructions override Trellis") and "For direct edit, stop workflow routing" in body)
    anchors = [section(wf, "### Request Triage"), re.search(r"^\[workflow-state:no_task\]\n(.*?)^\[/workflow-state:no_task\]", wf, re.S | re.M)[1], section(wf, "#### 1.0 Create task `[required · once]`", "#### ")]
    for rel in (".claude/hooks/session-start.py", ".codex/hooks/session-start.py", ".opencode/lib/session-utils.js", ".opencode/commands/trellis/start.md", ".opencode/skills/trellis-brainstorm/SKILL.md"):
        anchors.append((TPL / rel).read_text(encoding="utf-8"))
    check("AC1 eight canonical anchors", len(anchors) == 8 and all(a.count(CANON) == 1 for a in anchors) and wf.count(CANON) == 3)
    check("AC1 step semantic anchor", "Trellis only: explicit task-creation consent; implementation requests or plan approval do not count" in wf)
    check("AC1 goal semantic anchor", "obtain explicit task-creation consent (implementation requests and plan approval do not count)" in wf)
    check("AC1 customizing semantic anchor", "Only in the unoverridden Trellis workflow, ask for explicit task-creation consent" in wf)
    check("AC8 absolute broad-edit ban removed", "If the user says no, do not do broad inline implementation" not in wf)
    for needle in ("Direct edit is distinct from Trellis inline", "ordinary platform agent", "Material changes invalidate affected evidence", "Quoting, discussing, or negating", "Do not add a persisted mode", "without running a structurally gated task.py start"):
        check("AC9-AC14 contract " + needle, needle in wf)
    for skill in ("__PROJECT_PREFIX__-trellis-review", "__PROJECT_PREFIX__-trellis-grill-adapter", "trellis-finish-work"):
        check("mirror " + skill, (TPL / (".agents/skills/" + skill + "/SKILL.md")).read_bytes() == (TPL / (".opencode/skills/" + skill + "/SKILL.md")).read_bytes())
    # Preserve status algorithms and the exact plan renderer; carrier changes only.
    for rel in (".claude/hooks/session-start.py", ".codex/hooks/session-start.py"):
        old = ast.parse((TASK / "research/baseline" / rel).read_text(encoding="utf-8"))
        new = ast.parse((TPL / rel).read_text(encoding="utf-8"))
        old_func = next(n for n in old.body if isinstance(n, ast.FunctionDef) and n.name == "_get_task_status")
        new_func = next(n for n in new.body if isinstance(n, ast.FunctionDef) and n.name == "_task_status_data")
        old_branches = [ast.dump(n.test) for n in ast.walk(old_func) if isinstance(n, ast.If)]
        new_branches = [ast.dump(n.test) for n in ast.walk(new_func) if isinstance(n, ast.If)]
        check("status branching unchanged " + rel, old_branches == new_branches)
    result = {"level": "V0-static-protocol", "model_behavior_proven": False, "checks": results}
    (TASK / "research/consent-results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    raise SystemExit(0 if all(r["result"] == "pass" for r in results) else 1)


if __name__ == "__main__":
    main()
