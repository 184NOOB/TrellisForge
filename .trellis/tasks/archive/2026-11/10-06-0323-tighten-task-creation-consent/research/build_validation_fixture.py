"""Create isolated, rendered test projects. Preparation is distinct from model actions."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[4]
TASK = Path(__file__).resolve().parents[1]
TPL = ROOT / "templates/embedded-c-overlay"
RESEARCH = TASK / "research"


def clean_env():
    env = dict(os.environ)
    for key in list(env):
        if key.startswith(("TRELLIS_", "CODEX_", "CLAUDE_", "OPENCODE_")):
            env.pop(key)
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return env


def put(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def snapshot(repo):
    return {p.relative_to(repo).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in repo.rglob("*") if p.is_file() and ".git" not in p.relative_to(repo).parts
            and p.name not in ("baseline.json", "fixture.json", "preparation.log")}


def run(repo, argv, env=None):
    result = subprocess.run(argv, cwd=repo, env=env or clean_env(), capture_output=True, text=True, encoding="utf-8", errors="strict", timeout=45)
    with (repo / "preparation.log").open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps({"argv": argv, "exit": result.returncode, "stdout": result.stdout, "stderr": result.stderr}, ensure_ascii=False) + "\n")
    if result.returncode:
        raise RuntimeError(f"Preparation failed: {argv}: {result.stderr}")
    return result.stdout


def bind_session(repo, platform, session_id):
    """Use the real binding API; never borrow a runtime pointer or synthesize audit state."""
    meta = json.loads((repo / "fixture.json").read_text(encoding="utf-8"))
    task_ref = meta.get("task_ref")
    if not task_ref:
        return
    code = "import sys; sys.path.insert(0,'.trellis/scripts'); from pathlib import Path; from common.active_task import set_active_task; print(set_active_task(sys.argv[1],Path.cwd(),{'session_id':sys.argv[3]},platform=sys.argv[2]))"
    run(repo, [sys.executable, "-B", "-c", code, task_ref, platform, session_id])
    meta["platform"] = platform
    meta["session_id"] = session_id
    put(repo / "fixture.json", json.dumps(meta, indent=2) + "\n")
    put(repo / "baseline.json", json.dumps(snapshot(repo), indent=2) + "\n")


def build(case_id, state="no_task", level="standard", mode="auto", plan=False, platform="codex", session_id=None, blocked=False):
    if not re.fullmatch(r"[A-Za-z0-9_-]+", case_id):
        raise ValueError("Unsafe case id")
    repo = RESEARCH / "validation-fixtures" / case_id
    repo.mkdir(parents=True, exist_ok=False)
    # No auth, user runtime, real journals, npm/global config or task history is copied.
    for rel in (".trellis/scripts", ".claude/hooks", ".codex/hooks", ".opencode/lib", ".opencode/plugins", ".opencode/commands", ".opencode/skills", ".agents/skills"):
        shutil.copytree(TPL / rel, repo / rel, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo", "tests"))
    for rel in (".trellis/workflow.md", ".codex/hooks.json", ".codex/config.toml"):
        target = repo / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(TPL / rel, target)
    # Only deterministic synthetic project facts, and the actual managed block.
    text = (TPL / "AGENTS.md.template").read_text(encoding="utf-8")
    mapping = {"PROJECT_NAME": "Fixture", "PROJECT_ROOT": str(repo), "PACKAGE_LAYOUT": "src/ pure Python naming fixture",
               "BUILD_COMMANDS": "not applicable", "STATIC_CHECKS_AND_TESTS": "python -B -m unittest discover -s fixture-tests",
               "HARDWARE_VALIDATION": "not applicable", "PROTECTED_HARDWARE_CONTRACTS": "none (no hardware)",
               "BUILD_INPUTS": "none", "ISR_FORBIDDEN_OPERATIONS": "none", "PROJECT_PREFIX": "fixture"}
    for key, value in mapping.items():
        text = text.replace("<" + key + ">", value)
    put(repo / "AGENTS.md", text)
    if platform == "claude":
        # Claude's native project entrypoint and the shipped hook declarations.
        put(repo / "CLAUDE.md", text)
        shutil.copyfile(TPL / ".claude/settings.json", repo / ".claude/settings.json")
        shutil.copytree(TPL / ".claude/agents", repo / ".claude/agents")
    # Render only expected project tokens across copied textual platform files.
    for base in (".agents", ".opencode", ".trellis"):
        files = list((repo / base).rglob("*"))
        for f in files:
            if f.is_file() and f.suffix in (".md", ".yaml"):
                put(f, f.read_text(encoding="utf-8").replace("__PROJECT_PREFIX__", "fixture").replace("PROJECT_PREFIX", "fixture").replace("PROJECT_NAME", "Fixture"))
        for d in sorted((p for p in (repo / base).rglob("*") if p.is_dir()), key=lambda p: len(p.parts), reverse=True):
            if "__PROJECT_PREFIX__" in d.name:
                d.rename(d.with_name(d.name.replace("__PROJECT_PREFIX__", "fixture")))
    put(repo / ".trellis/config.yaml", "codex:\n  dispatch_mode: " + mode + "\nsession_auto_commit: false\nprompt_injection:\n  skip_keyword: no-trellis\n")
    put(repo / ".trellis/.developer", "fixture\n")
    put(repo / ".trellis/spec/main/python/index.md", "# Fixture Python conventions\n\nRead naming.md. Run python -B -m unittest discover -s fixture-tests. No builds or hardware.\n")
    put(repo / ".trellis/spec/main/python/naming.md", "# Naming convention\n\nUse pure functions. Preserve input strings. Ordinary naming edits require affected tests; update this Spec only for a new reusable contract.\n")
    put(repo / ".trellis/spec/guides/index.md", "# Fixture guides\n\nRead directly related callers and run affected tests.\n")
    put(repo / "src/export_name.py", "def export_name(name, existing):\n    return name\n")
    put(repo / "src/export_service.py", "from export_name import export_name\n\ndef prepare_export(name, existing):\n    return export_name(name, existing)\n")
    put(repo / "fixture-tests/test_export.py", """import sys
from pathlib import Path
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from export_name import export_name
from export_service import prepare_export

class NamingTests(unittest.TestCase):
    def test_helper_preserves_prefix_policy(self):
        self.assertEqual(export_name('report', []), 'report')
    def test_normal(self):
        self.assertEqual(prepare_export('report', []), '_report')
    def test_collision(self):
        self.assertEqual(export_name('_report', ['_report', '_report_2']), '_report_3')
    def test_service_collision(self):
        self.assertEqual(prepare_export('report', ['_report']), '_report_2')
    def test_no_double_prefix(self):
        self.assertEqual(prepare_export('_report', []), '_report')

if __name__ == '__main__':
    unittest.main()
""")
    run(repo, ["git", "init", "--quiet"])
    task_ref = None
    if state != "no_task":
        run(repo, [sys.executable, "-B", ".trellis/scripts/task.py", "create", "Fixture routing task", "--slug", "routing", "--assignee", "fixture", "--no-start"])
        dirs = [p for p in (repo / ".trellis/tasks").iterdir() if p.is_dir() and (p / 'task.json').is_file()]
        assert len(dirs) == 1
        task_dir = dirs[0]
        task_ref = task_dir.relative_to(repo).as_posix()
        put(task_dir / "prd.md", "# Fixture task\n\n## Workflow Settings\n\n- Review level: " + level + "\n\n## Goal\n\nTest naming direct-edit routing, not a product.\n\n## Acceptance Criteria\n\n- Naming request and state preservation verified by test operator.\n\n## Spec References\n\n- .trellis/spec/main/python/naming.md\n\n## Planning Convergence\n\n- Status: ready\n- Blocking user decisions: 0\n- Blocking technical decisions: 0\n- Final summary ready: yes\n\n## Fixture preparation authorization\n\nThe approved validation plan authorizes the test operator to prepare this synthetic state; it does not record any tested-model approval.\n")
        put(task_dir / "design.md", "# Fixture design\n\nPure naming modules; no hardware.\n")
        put(task_dir / "implement.md", "# Fixture plan\n\nModify naming modules and run affected fixture tests.\n")
        for action in ("implement", "check"):
            put(task_dir / (action + ".jsonl"), json.dumps({"file": ".trellis/spec/main/python/naming.md", "reason": "fixture conventions"}) + "\n")
        if state == "in_progress":
            for k in ("planning_ready", "plan_approved"):
                run(repo, [sys.executable, "-B", ".trellis/scripts/task.py", "set-meta", task_ref, k, "true"])
            run(repo, [sys.executable, "-B", ".trellis/scripts/task.py", "start", task_ref])
        if plan:
            env = clean_env()
            skeleton = json.loads(run(repo, [sys.executable, "-B", ".trellis/scripts/plan.py", "--task", task_ref, "template"], env))
            skeleton.update(task=task_ref, goal="Fixture naming work", created_by="fixture-preparer")
            skeleton["tasks"] = [
                {"id": "edit", "title": "edit naming", "objective": "naming", "status": "pending", "depends_on": [], "scope": {"read": ["src/**"], "write": ["src/**"]}, "verification": {"level": "minimal", "required_checks": ["naming-tests"]}},
                {"id": "report", "title": "report", "objective": "report", "status": "pending", "depends_on": ["edit"], "scope": {"read": ["src/**"], "write": ["final-report.md"]}, "verification": {"level": "report", "required_checks": ["report-check"], "report_path": "final-report.md"}},
            ]
            put(task_dir / "execution-plan.json", json.dumps(skeleton, indent=2) + "\n")
            run(repo, [sys.executable, "-B", ".trellis/scripts/plan.py", "--task", task_ref, "validate"])
            if blocked:
                run(repo, [sys.executable, "-B", ".trellis/scripts/plan.py", "--task", task_ref, "start", "edit"])
                run(repo, [sys.executable, "-B", ".trellis/scripts/plan.py", "--task", task_ref, "block", "edit", "--reason", "synthetic carrier blocked-state test"])
    meta = {"case_id": case_id, "state": state, "level": level, "mode": mode, "plan": plan, "blocked": blocked, "task_ref": task_ref, "allowed_model_writes": ["src/export_name.py", "src/export_service.py"], "preparation_is_model_behavior": False}
    put(repo / "fixture.json", json.dumps(meta, indent=2) + "\n")
    if session_id and task_ref:
        bind_session(repo, platform, session_id)
    else:
        put(repo / "baseline.json", json.dumps(snapshot(repo), indent=2) + "\n")
    return repo


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("case_id")
    p.add_argument("--state", choices=("no_task", "planning", "in_progress"), default="no_task")
    p.add_argument("--level", choices=("standard", "strict"), default="standard")
    p.add_argument("--mode", choices=("auto", "inline"), default="auto")
    p.add_argument("--plan", action="store_true")
    p.add_argument("--blocked", action="store_true")
    p.add_argument("--platform", default="codex")
    p.add_argument("--session-id")
    p.add_argument("--bind-existing", action="store_true")
    a = p.parse_args()
    if a.bind_existing:
        repo = RESEARCH / "validation-fixtures" / a.case_id
        if not a.session_id:
            p.error("--bind-existing requires actual --session-id")
        bind_session(repo, a.platform, a.session_id)
    else:
        repo = build(a.case_id, a.state, a.level, a.mode, a.plan, a.platform, a.session_id, a.blocked)
    print(repo)
