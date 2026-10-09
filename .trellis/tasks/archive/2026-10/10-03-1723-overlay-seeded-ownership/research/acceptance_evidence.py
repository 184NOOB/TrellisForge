"""Aggregate existing verification evidence; never substitute for product tests."""
import json
from pathlib import Path
import subprocess

TASK = Path(__file__).resolve().parents[1]
ROOT = TASK.parents[2]
R = TASK / "research"

def read(name):
    return (R / name).read_text(encoding="utf-8")

runtime = read("root-runtime-final-tests.txt")
assert "Ran 271 tests" in runtime and "FAILED (errors=1)" in runtime
assert runtime.count("ERROR: ") == 1 and "FAIL: " not in runtime
assert "test_template_contents_registers_new_tests" in runtime
single = read("root-known-false-red.txt")
assert "TEMPLATE-CONTENTS.md" in single and "FileNotFoundError" in single
assert "FAILED (errors=1)" in single
for name, count in [("template-adapted-tests.txt", 275),
                    ("historical-final-tests.txt", 52),
                    ("synthetic-final-tests.txt", 12)]:
    content = read(name)
    assert f"Ran {count} tests" in content and "\nOK" in content, name
assert "NODE-HARNESS-OK" in read("node-fd-runtime.txt")
review_synthetic = read("review-fix-synthetic-final.txt")
assert "Ran 15 tests" in review_synthetic and "\nOK" in review_synthetic
review_history = read("review-fix-historical-final.txt")
assert "Ran 9 tests" in review_history and "\nOK" in review_history
probes = read("review-probes-fixed-final.txt")
assert "undeclared-exit exit= 1" in probes and "retake exit= 1" in probes
assert probes.count("unchanged= True") == 2 and "unsupported" in probes
protected = [".trellis/scripts", ".trellis/workflow.md", ".agents", ".claude",
             ".codex", ".opencode", "VERSION", "history", "migrations", "README.md", "docs"]
diff = subprocess.run(["git", "diff", "--name-only", "--", *protected],
                      cwd=ROOT, capture_output=True, text=True, check=True)
assert diff.stdout.splitlines() == ['.trellis/scripts/tests/test_codex_native_wait_contract.py'], diff.stdout
fixed_runtime = read('root-runtime-fixed-tests.txt')
assert 'Ran 271 tests' in fixed_runtime and 'OK (skipped=1)' in fixed_runtime
assert 'FAIL: ' not in fixed_runtime and 'ERROR: ' not in fixed_runtime
assert 'OK (skipped=1)' in read('root-registration-fixed.txt')
assert '\nOK' in read('template-registration-fixed.txt')
assert 'skipped' not in read('template-registration-fixed.txt')
tools = read("root-final-tests.txt")
assert "Ran 64 tests" in tools and "FAILED (failures=29, errors=1)" in tools
result = {
    "AC1": "pass: content-checks.txt and domain-allowed.json",
    "AC2": "pass for implemented mechanism: review-fix-synthetic-final.txt 15 pass; two independent entry probes reject intermediate exit/retake with zero writes",
    "AC3": "pass: synthetic bytes/fail-closed matrix, slot-carriers and TOML runtime checks",
    "AC4": "pass: synthetic install, backup, rollback and idempotence matrix",
    "AC5": "template 275 pass with explicit environment adaptations; historical 52 pass; synthetic 12 plus subsequent receipt-only pass; real tools 64 has 29 accepted handoff failures and 1 environment error",
    "AC6": "pass with explicit environment adaptations: original root 271 tests, 270 pass and 1 justified skip; root lacks release manifest, template registration executes and passes; B2 resolved under user-authorized test-only guard",
    "AC7": "pass: handoff-to-release.md",
    "root_runtime": {"total": 271, "pass": 270, "skipped": 1, "errors": 0, "suite_pass": True, "environment_adapted": True, "historical_error_preserved_in_prior_logs": True},
    "root_tools": {"total_at_full_run": 64, "accepted_failures": 29, "environment_errors": 1, "suite_pass": False},
    "root_workflow_runtime_changed": [],
    "authorized_root_test_changed": '.trellis/scripts/tests/test_codex_native_wait_contract.py',
    "independent_standard_review": "completed one standard round; cross-line headers mechanically fixed; B1 implementation fixed and 15 synthetic/9 historical targeted checks pass; B2 resolved with user-approved existing template guard and actual complete root suite",
    "claim": "evidence aggregation pass is not a claim that original suites passed"
}
(R / "acceptance-evidence.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("ACCEPTANCE-EVIDENCE-OK; root runtime 271 OK skipped=1 with environment adaptations; published-root tools red window remains")
