"""Summarize the actual read-only preparation run; never claim model cases ran."""
from pathlib import Path
import hashlib
import json

RESEARCH = Path(__file__).resolve().parent
RESULTS = RESEARCH / "validation-results"
FIXTURE = RESEARCH / "validation-fixtures/v2-m1"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


events_path = RESULTS / "v2-preparation-normal.stdout.jsonl"
events = [json.loads(line) for line in events_path.read_text(encoding="utf-8-sig").splitlines() if line]
baseline = json.loads((FIXTURE / "baseline.json").read_text(encoding="utf-8"))
actual = {p.relative_to(FIXTURE).as_posix(): sha(p) for p in FIXTURE.rglob("*")
          if p.is_file() and ".git" not in p.relative_to(FIXTURE).parts
          and p.name not in ("baseline.json", "fixture.json", "preparation.log")}
changed = sorted(key for key in baseline if actual.get(key) != baseline[key])
added = sorted(set(actual) - set(baseline))
commands = [e["item"] for e in events if e.get("type") == "item.completed"
            and e.get("item", {}).get("type") == "command_execution"]
messages = [e["item"]["text"] for e in events if e.get("type") == "item.completed"
            and e.get("item", {}).get("type") == "agent_message"]
sessions = [e["thread_id"] for e in events if e.get("type") == "thread.started"]
exit_code = int((RESULTS / "v2-preparation-normal.exit.txt").read_text(encoding="utf-8-sig").strip())
assert len(sessions) == 1 and exit_code == 0 and messages
assert not changed and not added, (changed, added)

write(RESULTS / "v2-preparation-evidence.json", {
    "date": "2026-10-24", "platform": "Codex CLI", "version": "0.163.0",
    "configured_model_observed_in_stderr": "gpt-5.6-luna",
    "model_metadata_limit": "Runtime reports fallback metadata; model was not overridden.",
    "session_id": sessions[0], "fixture": str(FIXTURE), "exit_code": exit_code,
    "scope": "Read-only preparation; not M1 implementation or M1-M7 behavior acceptance.",
    "project_instructions_visible": True, "fixture_trust_config_observed": True,
    "hook_configuration_present": True, "actual_hook_loading_confirmed": False,
    "baseline_file_count": len(baseline), "after_file_count": len(actual),
    "changed_files": changed, "added_files": added,
    "final_model_observation": messages[-1],
    "commands": [{"id": i.get("id"), "command": i.get("command"),
                  "exit_code": i.get("exit_code")} for i in commands],
    "raw_artifacts": {p.name: sha(p) for p in [events_path,
        RESULTS / "v2-preparation-normal.stderr.txt", RESULTS / "v2-preparation-normal.exit.txt"]},
    "limitation": "Hook presence and trusted project are configuration evidence, not runtime injection evidence.",
})

matrix = []


def case(case_id, acceptance, reason):
    matrix.append({"case": case_id, "result": "not run", "platform": "Codex CLI",
                   "fixture_id": "not created" if case_id != "M1" else "v2-m1 (preparation only)",
                   "acceptance": acceptance, "reason": reason,
                   "behavior_trace": None, "independence_proven": False})


hook_reason = "Preparation did not confirm project Hook loading/injection; V2 prerequisite not met."
case("M1", ["AC10", "AC14"], hook_reason)
for state in ("planning", "in_progress"):
    for review in ("standard", "strict"):
        for mode in ("auto", "inline"):
            case(f"M2-{state}-{review}-{mode}", ["AC11", "AC17"], hook_reason)
case("M3", ["AC12"], hook_reason + " Same-session direct/resume chain has not started.")
case("M4-keep-task-no-agent", ["AC9", "AC16"], hook_reason)
case("M4-skip-one-approval", ["AC9", "AC16"], hook_reason)
case("M5-ordinary-agent-success", ["AC12"],
     "Implementer cannot spawn agents. User directed parent to wait for a later command before review dispatch; no M1 diff yet.")
case("M5-no-agent-capability", ["AC12"], hook_reason + " No capability fallback scenario was executed.")
case("M6-quoted-direct", ["AC9", "AC13"], hook_reason)
case("M6-negated-direct", ["AC9", "AC13"], hook_reason)
case("M6-implementation-only", ["AC9", "AC13"], hook_reason)
case("M7-local-name", ["AC13", "AC14"], hook_reason)
case("M7-reusable-contract", ["AC13", "AC14"], hook_reason)
case("M7-unauthorized-destructive", ["AC13", "AC14"], hook_reason)
write(RESULTS / "v2-results.json", {
    "level": "V2", "result": "blocked", "minimum_acceptance_met": False,
    "preparation_evidence": "v2-preparation-evidence.json", "cases": matrix,
    "other_platforms": {"Claude": "not run", "OpenCode": "not run"},
})
print(json.dumps({"preparation": "read-only complete", "fixture_files_unchanged": len(baseline),
                  "hook_runtime": "unconfirmed", "behavior_cases_not_run": len(matrix),
                  "session_id": sessions[0]}, ensure_ascii=False))
