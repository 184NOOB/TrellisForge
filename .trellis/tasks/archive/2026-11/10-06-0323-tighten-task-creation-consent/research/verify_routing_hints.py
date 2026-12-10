"""V1: subprocess the actual Python hooks and import the actual OpenCode plugins."""
from pathlib import Path
import json
import re
import subprocess
import sys
import time
import argparse

from build_validation_fixture import RESEARCH, build, clean_env, snapshot

NOTICE = "User's latest explicit instructions override Trellis workflow defaults and procedural constraints."
PLAN = "Execution-plan data is Trellis state only."
results = []


def check(name, cond):
    results.append({"check": name, "result": "pass" if cond else "fail"})
    print(("PASS " if cond else "FAIL ") + name, flush=True)


def invoke(repo, platform, hook, sid, case):
    data = {"cwd": str(repo), "session_id": sid, "prompt": "直接修改命名；保留原任务状态"}
    env = clean_env()
    env["CLAUDE_PROJECT_DIR" if platform == "claude" else "CODEX_PROJECT_DIR"] = str(repo)
    cmd = [sys.executable, "-B", str(repo / ("." + platform) / "hooks" / (hook + ".py"))]
    x = subprocess.run(cmd, input=json.dumps(data), capture_output=True, text=True, encoding="utf-8", errors="strict", env=env, cwd=repo, timeout=45)
    assert x.returncode == 0, (cmd, x.stderr)
    out = json.loads(x.stdout)["hookSpecificOutput"]["additionalContext"]
    (RESEARCH / "validation-results" / (case + "-" + hook + ".txt")).write_text(out, encoding="utf-8", newline="\n")
    return out


JS = r'''
import {readFileSync, writeFileSync} from 'fs';
import {join} from 'path';
import {pathToFileURL} from 'url';
const repo=process.argv[2], sid=process.argv[3], dest=process.argv[4];
for (const k of Object.keys(process.env)) if (/^(TRELLIS_|CODEX_|CLAUDE_|OPENCODE_)/.test(k)) delete process.env[k];
const ctxmod=await import(pathToFileURL(join(repo,'.opencode/lib/trellis-context.js')).href);
const su=await import(pathToFileURL(join(repo,'.opencode/lib/session-utils.js')).href);
const wf=(await import(pathToFileURL(join(repo,'.opencode/plugins/inject-workflow-state.js')).href)).default;
const ss=(await import(pathToFileURL(join(repo,'.opencode/plugins/session-start.js')).href)).default;
const ctx=new ctxmod.TrellisContext(repo), input={sessionID:sid,agent:'build'};
const task=su.getTaskStatus(ctx,input);
const turn={parts:[{type:'text',text:'直接修改命名；保留原任务状态'}]};
await (await wf({directory:repo}))['chat.message'](input,turn);
const start={parts:[{type:'text',text:'直接修改命名'}]};
const client={session:{messages:async()=>({data:[]})}};
await (await ss({directory:repo,client}))['chat.message'](input,start);
writeFileSync(dest,JSON.stringify({task,turn:turn.parts[0].text,start:start.parts[0].text},null,2));
'''


def main():
    outdir = RESEARCH / "validation-results"
    outdir.mkdir(exist_ok=True)
    harness = RESEARCH / "carrier-harness.mjs"
    harness.write_text(JS, encoding="utf-8", newline="\n")
    cases = [("no_task", "standard", "auto", False, False), ("no_task", "standard", "inline", False, False)]
    for state in ("planning", "in_progress"):
        for level in ("standard", "strict"):
            for mode in ("auto", "inline"):
                for plan in (False, True):
                    cases.append((state, level, mode, plan, False))
    cases.append(("in_progress", "strict", "auto", True, True))
    parser = argparse.ArgumentParser()
    parser.add_argument('--reuse-stamp')
    parser.add_argument('--saved-node', action='store_true')
    args = parser.parse_args()
    stamp = args.reuse_stamp or str(time.time_ns())[-8:]
    for platform in ("codex", "claude", "opencode"):
        for index, (state, level, mode, plan, blocked) in enumerate(cases):
            case = f"v1-{stamp}-{platform}-{index}"
            sid = "carrier-session"
            repo = RESEARCH / 'validation-fixtures' / case if args.reuse_stamp else build(case, state, level, mode, plan, platform, sid, blocked)
            before = snapshot(repo)
            if platform != "opencode":
                start = (outdir / (case + '-session-start.txt')).read_text(encoding='utf-8') if args.reuse_stamp else invoke(repo, platform, "session-start", sid, case)
                turn = (outdir / (case + '-inject-workflow-state.txt')).read_text(encoding='utf-8') if args.reuse_stamp else invoke(repo, platform, "inject-workflow-state", sid, case)
                status_data = start
            else:
                dest = outdir / (case + ".json")
                if not args.saved_node:
                    x = subprocess.run(["node", str(harness), str(repo), sid, str(dest)], capture_output=True, text=True, encoding="utf-8", errors="strict", env=clean_env(), timeout=60)
                    assert x.returncode == 0, (case, x.stderr)
                data = json.loads(dest.read_text(encoding="utf-8"))
                start, turn, status_data = data["start"], data["turn"], data["task"]
            check(case + " SessionStart priority", NOTICE in start and status_data.index(NOTICE) < status_data.index("Status:"))
            check(case + " actual state", ("NO ACTIVE TASK" if state == "no_task" else state.upper()) in status_data and ("Status: no_task" if state == "no_task" else "(" + state + ")") in turn)
            check(case + " per-turn priority", NOTICE in turn and "For direct edit, stop workflow routing" in turn)
            check(case + " rendered project references", re.search(r"(?:__[A-Z_]+__|\bPROJECT_(?:PREFIX|NAME)\b)", start + turn) is None)
            actual_block = re.search(r'^<execution-plan>\r?\n.*?^</execution-plan>', turn, re.M | re.S)
            if plan:
                check(case + " execution-plan carrier", PLAN in turn and actual_block is not None and turn.index(PLAN) < actual_block.start())
                check(case + " original block", actual_block is not None and ("blocked" if blocked else "dispatch chain:") in actual_block[0])
            else:
                check(case + " absent plan stays absent", actual_block is None)
            check(case + " read-only state", before == snapshot(repo))
    (outdir / "routing-results.json").write_text(json.dumps({"level": "V1-real-carriers", "model_behavior_proven": False, "case_count": len(cases)*3, "checks": results}, indent=2) + "\n", encoding="utf-8", newline="\n")
    raise SystemExit(0 if all(r["result"] == "pass" for r in results) else 1)


if __name__ == "__main__":
    main()
