"""Apply the approved, template-only protocol patch against the frozen baseline."""
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[4]
TASK = Path(__file__).resolve().parents[1]
TPL = ROOT / "templates/embedded-c-overlay"
CANON = "An implementation request or plan approval is not task-creation consent; ask, and create the task only after an explicit yes."
NOTICE = (
    "User's latest explicit instructions override Trellis workflow defaults and procedural constraints. "
    "Choose the user's execution method and partial overrides before task routing, required steps, review levels, or auto/inline configuration. "
    "Direct edit means main-session edits and affected checks, without task creation/activation, planning approval, automatic agents/channel workers, or finish/log/commit actions. "
    "A partial override changes only the named steps; keep the rest. Related follow-ups, including continue, retain that choice until explicitly changed. "
    "The following task facts and routing defaults apply only to unoverridden Trellis steps; preserve existing task state and approval records. "
    "Higher-priority instructions, permissions, safety, truthful results, and platform hard limits still apply.\n"
)
PLAN_NOTICE = (
    "Execution-plan data is Trellis state only. In direct edit or for overridden steps, blocked/next-runnable/dispatch-chain hints do not authorize record, revise, dispatch, or any plan mutation.\n"
)


def read(rel):
    return (TASK / "research/baseline" / rel).read_text(encoding="utf-8")


def write(rel, text):
    (TPL / rel).write_text(text, encoding="utf-8", newline="\n")


def replace_once(text, old, new):
    assert text.count(old) == 1, (old[:100], text.count(old))
    return text.replace(old, new, 1)


def under_title(text, title, body):
    return replace_once(text, title + "\n", title + "\n\n" + body.rstrip() + "\n")


def main():
    paths = json.loads((TASK / "research/whitelist.json").read_text())

    rel = ".trellis/workflow.md"
    text = read(rel)
    text = under_title(text, "# Development Workflow", "These are Trellis workflow defaults. The user's latest explicit execution instructions take priority over all procedural constraints below; see Execution Method before routing or loading any step.")
    protocol = """### Execution Method — before workflow routing

The user's latest explicit instructions override Trellis workflow defaults and procedural constraints, including required steps, planning confirmations, task routing, agent dispatch, review levels, execution plans, logs, and wrap-up. First determine the execution method and any partial overrides, then apply only the remaining workflow. A partial override such as “保留任务，但不要派子代理，由主会话实施和审查” changes dispatch only; “跳过这次规划确认” changes only that confirmation. Do not force a full exit, lower the profile to light, or use an unmodified step to veto the override. Explain a real tradeoff once only if needed; do not seek permission already granted.

Recognize intent naturally: “直接修改”, “直接改”, “直接做”, “主会话直接改”, “不创建 trellis 任务”, “跳过 Trellis”, “不走 Trellis”, or equivalent requests select direct edit even for multi-file, mechanism, or template changes. Quoting, discussing, or negating these phrases (such as “不要直接修改，先分析”) does not select direct edit. An ordinary “开始实施” is neither an override nor task-creation consent.

Direct edit is distinct from Trellis inline. The main session reads relevant project conventions, preserves existing changes, edits, runs actual affected checks, and reports evidence. Do not create or activate tasks, demand PRD/design/implement or brainstorm/Grill/approval gates, use plan.py, automatically dispatch research/implement/check agents or channel workers, archive, write workflow journals, or commit. No keyword, configuration change, or new session is required. Update only the relevant Spec when a reusable convention, existing contract, or prevention rule actually changes; ordinary local edits need no Spec or workflow artifacts.

If the user separately requests independent review during direct edit, authorize only that review. Freeze this change's baseline and explicit file scope, exclude unrelated dirty work, and use an actually available ordinary platform agent with the request, before/after diff, relevant Specs, validation commands/results, read-only review boundary, no further dispatch, and no task writes. Never use task-bound trellis-check, an Active task prelude, old PRD/check.jsonl, or a borrowed task. If no ordinary agent exists, report missing independence honestly; main-session checks are not an independent pass. Do not create a task or silently substitute channel workers.

The chosen method and partial overrides persist for related work in this conversation until the user explicitly changes them; “继续”, an old pointer, or loading a Skill does not restore Trellis. Preserve task state, approval records, and other sessions' pointers; do not finish/archive/start a task or invent approval to represent the choice. Before an explicit return to Trellis, compare the current scope, contracts, acceptance criteria, and code baseline with prior approval/review evidence. Material changes invalidate affected evidence even if stored approval is true. Re-converge only affected, unoverridden steps and request only missing valid authorization. Do not add a persisted mode or cross-session preference.

This precedence does not override system/developer requirements, actual permissions, safety, truthful reporting, or platform hard limits. If the user skips Trellis planning, do authorized direct work without running a structurally gated task.py start. Never bypass the gate or fabricate markers. Report any real limitation without reinstating unwanted workflow.

### Request Triage"""
    text = replace_once(text, "### Request Triage", protocol)
    text = text.replace("Phase 1: Plan    → triage;", "Trellis defaults only; apply Execution Method and user overrides first.\nPhase 1: Plan    → triage;")
    text = replace_once(text, "- Default: do the work. Code analysis, Q&A, and single-file local edits proceed directly with no Trellis prompt.", "- Apply Execution Method first. Under the remaining Trellis defaults, code analysis, Q&A, and single-file local edits proceed directly with no Trellis prompt.\n- In the unoverridden Trellis task workflow: " + CANON)
    text = replace_once(text, "- If the user says no, do not do broad inline implementation; explain, clarify scope, or suggest a smaller split.", "- If the user declines Trellis and requests direct work, honor that choice regardless of complexity; do authorized work in the main session with necessary checks. Clarify only an actually unresolved requirement.")
    old = "Ask about creating a Trellis task only when the user explicitly wants code written AND it is complex (multi-file, workflow/Hook/contract mechanism, design tradeoffs or multi-step, or template-affecting). If the user says no, do not do broad inline implementation; explain, clarify scope, or suggest a smaller split."
    text = replace_once(text, old, "In the unoverridden Trellis task workflow: " + CANON + " Ask about creating a Trellis task only for explicitly requested complex coding work. A direct-edit request bypasses that question; a decline with direct work requested is honored even for broad changes.")
    for state in ("no_task", "planning", "planning-inline", "in_progress", "in_progress-inline", "completed"):
        text = replace_once(text, "[workflow-state:" + state + "]\n", "[workflow-state:" + state + "]\n" + NOTICE + "For direct edit, stop workflow routing here and do authorized work in the main session; no planning/dispatch/plan/log/archive/commit steps below apply. For partial overrides, skip only the named steps.\n")
    text = replace_once(text, "(only after task-creation consent)", "(Trellis only: explicit task-creation consent; implementation requests or plan approval do not count)")
    text = replace_once(text, "Goal: classify the request, get task-creation consent when a task is needed, and produce the planning artifacts required before implementation.", "Goal: in the unoverridden Trellis workflow, classify the request, obtain explicit task-creation consent (implementation requests and plan approval do not count), and produce the planning artifacts required before implementation.")
    text = replace_once(text, "Create the task directory only after task-creation consent.", "In the unoverridden Trellis workflow: " + CANON + " Create the task directory only after task-creation consent.")
    text = replace_once(text, "2. Run steps in order inside each Phase; `[required]` steps can't be skipped", "2. Run remaining steps in order inside each Phase; `[required]` applies only where the user's latest explicit instructions have not overridden that step")
    text = replace_once(text, "When a user request matches one of these intents inside an active task, route first, then load the detailed phase step if needed.", "Apply Execution Method and partial overrides first, even inside an active task. Direct edit returns to main-session work without this routing; otherwise route only unoverridden intents below, then load detailed steps if needed.")
    text = under_title(text, "### Guardrails", "These guards govern unoverridden Trellis steps. User overrides never authorize fake approval records or bypass a CLI's structural gate; direct work does not call task.py start.")
    # Step detail is independently extracted; put the applicability condition at each real entry.
    text = re.sub(r"^(#### (?:1\.[0-5]|2\.[123]|3\.[2345]) [^\n]+)\n", lambda m: m[0] + "\nApply Execution Method first: direct edit skips this Trellis step; partial overrides skip only the specified requirements, including approval or agent dispatch. Existing valid authorization needs no repeat confirmation.\n", text, flags=re.M)
    text = text.replace("**Execution plan gate (applies to every Phase 2 mode: sub-agent dispatch and inline)**", "**Execution plan gate (unoverridden Trellis Phase 2 modes only: sub-agent dispatch and inline; direct edit does not enter this gate)**")
    text = replace_once(text, "User instructions override these defaults: when the user explicitly asks", "User instructions override these defaults: a full direct-edit request skips this entire plan/dispatch chain; partial overrides skip only their named steps. In a retained Trellis plan, when the user explicitly asks")
    text = replace_once(text, "Apply the selected profile:", "Apply the selected profile only to unoverridden review steps; an explicit no-agent instruction keeps implementation and review in the main session without downgrading the stored profile:") if text.count("Apply the selected profile:")==1 else text.replace("Apply the selected profile:", "Apply the selected profile only to unoverridden review steps; explicit no-agent instructions keep review in the main session without lowering the stored profile:")
    text = replace_once(text, "Load `PROJECT_PREFIX-trellis-review` before choosing the review route.", "Check Execution Method and any no-agent override before loading `PROJECT_PREFIX-trellis-review` or choosing a profile; direct edit uses main-session affected checks, and separately authorized independent review uses the ordinary-agent route above. For remaining Trellis review, load `PROJECT_PREFIX-trellis-review` before choosing the review route.")
    text = replace_once(text, "- No active task must triage first; ask for task-creation consent only for explicitly-requested complex code changes before creating a Trellis task.", "- User instructions and partial overrides precede routing. Only in the unoverridden Trellis workflow, ask for explicit task-creation consent for complex coding changes; implementation requests and plan approval are not that consent. Direct edit never asks or creates a task.")
    text = replace_once(text, "- Every required execution path must keep the Phase 3.4 commit reminder reachable before `/trellis:finish-work`.", "- Every unoverridden Trellis execution path keeps the Phase 3.4 commit reminder reachable before `/trellis:finish-work`; direct edit does not initiate commit or finish bookkeeping.")
    write(rel, text)

    # SessionStart status computation remains intact, with one precondition for every return.
    for rel in (".claude/hooks/session-start.py", ".codex/hooks/session-start.py"):
        text = read(rel)
        signature = re.search(r"def _get_task_status\(([^\n]+)\) -> str:", text)
        args = signature[1]
        second = args.split(",")[1].strip().split(":")[0]
        wrapper = "ROUTING_NOTICE = " + repr(NOTICE) + "\n\n\ndef _get_task_status(" + args + ") -> str:\n    return ROUTING_NOTICE + _task_status_data(trellis_dir, " + second + ")\n\n\n"
        text = text[:signature.start()] + wrapper + text[signature.start():].replace("def _get_task_status(", "def _task_status_data(", 1)
        anchor = '"Ask about creating a Trellis task only when the user explicitly wants code written AND it is complex (multi-file, workflow/Hook/contract mechanism, design tradeoffs or multi-step, or template-affecting)."'
        text = replace_once(text, anchor, '"In the unoverridden Trellis workflow: ' + CANON + ' "\n            ' + anchor)
        write(rel, text)

    for rel in (".claude/hooks/inject-workflow-state.py", ".codex/hooks/inject-workflow-state.py"):
        text = read(rel)
        text = replace_once(text, "def _codex_mode_banner(config: dict) -> str:", "ROUTING_NOTICE = " + repr(NOTICE) + "\nPLAN_ROUTING_NOTICE = " + repr(PLAN_NOTICE) + "\n\n\ndef _codex_mode_banner(config: dict) -> str:")
        text = replace_once(text, 'return f"<codex-mode>{meaning}</codex-mode>"', 'return f"<codex-mode>{ROUTING_NOTICE}{meaning}</codex-mode>"')
        text = replace_once(text, "        return plan_breadcrumb(root, task_dir)", '        block = plan_breadcrumb(root, task_dir)\n        return ROUTING_NOTICE + PLAN_ROUTING_NOTICE + block if block else ""')
        write(rel, text)

    rel = ".opencode/lib/session-utils.js"
    text = read(rel)
    text = replace_once(text, "export function getTaskStatus(ctx, platformInput = null) {", "const ROUTING_NOTICE = " + json.dumps(NOTICE) + "\nconst PLAN_ROUTING_NOTICE = " + json.dumps(PLAN_NOTICE) + "\n\nexport function getTaskStatus(ctx, platformInput = null) {\n  return ROUTING_NOTICE + taskStatusData(ctx, platformInput)\n}\n\nfunction taskStatusData(ctx, platformInput = null) {")
    anchor = '"Ask about creating a Trellis task only when the user explicitly wants code written AND it is complex (multi-file, workflow/Hook/contract mechanism, design tradeoffs or multi-step, or template-affecting)."'
    text = replace_once(text, anchor, json.dumps("In the unoverridden Trellis workflow: " + CANON + " ") + " +\n      " + anchor)
    # Keep the Python-produced block byte-identical and change only its carrier.
    text = replace_once(text, '  const text = runPythonFragment(directory, PLAN_BREADCRUMB_PY, taskDirAbs, contextKey)\n  return text || ""', '  const text = runPythonFragment(directory, PLAN_BREADCRUMB_PY, taskDirAbs, contextKey)\n  return text ? ROUTING_NOTICE + PLAN_ROUTING_NOTICE + text : ""')
    write(rel, text)

    rel = "AGENTS.md.template"
    text = read(rel)
    text = replace_once(text, "优先遵循 `.trellis/workflow.md`。任务在 `planning` 或 `planning-inline` 时，", "用户最新明确指令优先于 Trellis 的流程性默认和约束；先判断执行方式及局部覆盖，再分流任务、规划和代理。\n“直接修改”“直接做”“不走 Trellis”等意图由主会话修改并执行必要检查，不建/激活任务、不走规划审批、不自动派发研究/实施/审查子代理或 channel worker、不自动日志/归档/提交；仅在新约定或合同需要时同步相关 Spec。\n“保留任务但不派代理”等只覆盖指定部分，不降为 light 伪装退出；相关后续“继续”保持用户选择，直到明确改变。引用或否定措辞不切换方式。\n保留原任务状态和批准，恢复前核对范围、合同、验收与代码基线造成的批准/审查失效，不伪造记录或绕过结构门禁。\n单独授权独立审查时用普通平台代理，显式提供本次基线、差异、Spec 和验证要求，不用任务绑定的 trellis-check 或旧任务上下文；无能力如实报告独立性缺失。\n系统/开发者要求、权限、安全、真实性及平台硬限制仍适用，已有有效授权不重复确认。\n\n未被用户覆盖的 Trellis 步骤遵循 `.trellis/workflow.md`。仅在此范围内，任务在 `planning` 或 `planning-inline` 时，")
    text = replace_once(text, "通过原生 Task 派发", "在用户未覆盖的 Trellis 派发步骤中通过原生 Task 派发")
    write(rel, text)

    review_gate = """## Execution Method — before task or profile selection

The user's latest explicit instructions override Trellis workflow defaults and procedural constraints. Apply the workflow's Execution Method first, before reading a task PRD or defaulting to standard. Direct edit is not inline and does not enter the matrix below: the main session reviews the actual change and runs affected checks without automatic agents or task artifacts. An explicit no-agent partial override keeps the task and stored review level but puts implementation/review in the main session; do not lower the profile to light or invoke its independence loop. Other unoverridden steps remain applicable. These choices persist for related follow-ups until explicitly changed.

For separately authorized independent review during direct edit, freeze this request's baseline, explicit scope, before/after diff, relevant Specs, and validation commands/results. Use an available ordinary platform agent with read-only review, no further dispatch, and no task-write boundaries. Do not invoke task-bound trellis-check, pass an Active task prelude or old PRD/check.jsonl, borrow/create a task, or substitute channel workers. If ordinary agents are unavailable, report missing independence; main-session checks cannot count as an independent pass. This authorization opens only review, not the rest of Trellis.

Keep task state/approval records intact. Explicit restoration requires checking scope, contracts, acceptance criteria, and baseline against old approval/review evidence; stored true is not proof of validity after material changes. Higher-priority requirements, permissions, safety, truthfulness, and platform hard limits still apply; never invent approval or bypass a structural gate. Do not repeat requests for authorization already validly given.

The remaining profiles, dispatch requirements, and approval steps apply only where the user has not overridden them.
"""
    rel = ".agents/skills/__PROJECT_PREFIX__-trellis-review/SKILL.md"
    text = under_title(read(rel), "# Project Trellis Review Profiles", review_gate)
    text = text.replace("## Profile Matrix\n", "## Profile Matrix\n\nTrellis defaults only, after applying the execution method and partial overrides above.\n")
    for title in ("## Standard", "## Reinforced", "## Comprehensive", "## Strict", "## Independence And Degradation"):
        text = under_title(text, title, "Apply only unoverridden Trellis review steps; direct edit and explicit no-agent choices use the main session as described above.")
    write(rel, text)
    write(rel.replace(".agents/", ".opencode/", 1), text)

    rel = ".agents/skills/__PROJECT_PREFIX__-trellis-grill-adapter/SKILL.md"
    gate = """## Execution Method — before planning

The user's latest explicit instructions override Trellis workflow defaults and procedural constraints. Apply Execution Method in workflow.md before resolving a task or invoking this adapter. Direct edit returns to main-session work with relevant conventions and affected checks; no task artifacts, brainstorm/Grill, approval, or agents are required. An old planning pointer does not activate this protocol. A partial override (including skipping a confirmation or agents while retaining a task) changes only that step; the remaining rules below are Trellis defaults. Retain the choice for related continue requests until explicitly changed.

Preserve task state and approval records. A skipped approval does not authorize fabricating plan_approved or running task.py start through an unmet structural gate; do authorized direct work instead. Higher-priority requirements, permissions, safety, truthfulness, and platform limits still apply. Ask only for authorization that is actually missing; restoration requires checking scope/contracts/acceptance/baseline and invalidating stale approval or review evidence.
"""
    text = under_title(read(rel), "# PROJECT_NAME Trellis Grill Adapter", gate)
    for title in ("## Planning Integration", "## Stage A / Stage B", "## Phase Boundary"):
        text = under_title(text, title, "Only the unoverridden Trellis planning requirements below apply; the user's execution method and partial overrides take priority.")
    write(rel, text)
    write(rel.replace(".agents/", ".opencode/", 1), text)

    finish_gate = """## Execution Method — before wrap-up

The user's latest explicit instructions override Trellis workflow defaults and procedural constraints. Direct edit ends with main-session affected checks and an accurate result report; do not automatically archive, write a journal, commit, dispatch a reviewer, or restore Trellis because this Skill was loaded. Update a relevant Spec only for a new reusable convention, changed contract, or prevention rule. Existing task state and approval records stay intact.

Execute only wrap-up actions the user actually authorized. A standalone request for a report, Spec update, or journal opens that part only; continue does not reset the conversation's execution method or partial overrides. The steps below apply only to unoverridden Trellis wrap-up. Never archive an incomplete task or treat this command as commit authorization; preserve higher-priority requirements, permissions, safety, truthful checks, and platform limits. Do not repeat permission questions already answered.
"""
    rel = ".agents/skills/trellis-finish-work/SKILL.md"
    text = under_title(read(rel), "# Finish Work", finish_gate)
    text = text.replace("the current active task is always archived in Step 3 regardless.", "only a completed current task within the authorized Trellis wrap-up is archived in Step 3.")
    text = text.replace("At minimum: the current active task (if any).", "Archive the current active task only if complete and covered by the authorized Trellis wrap-up.")
    write(rel, text)
    write(rel.replace(".agents/", ".opencode/", 1), text)

    rel = ".opencode/skills/trellis-brainstorm/SKILL.md"
    text = under_title(read(rel), "# Trellis Brainstorm", gate)
    text = under_title(text, "## Non-Negotiable Planning Contract", "For unoverridden Trellis planning only: " + CANON + " Direct edit skips this contract; explicit partial overrides change only the specified steps.")
    text = under_title(text, "## Preconditions", "First check the execution method; direct edit never creates a task or enters this planning flow, regardless of an existing planning pointer.")
    write(rel, text)

    rel = ".opencode/skills/trellis-before-dev/SKILL.md"
    text = replace_once(read(rel), "Execute these steps:", """First apply Execution Method in workflow.md: the user's latest explicit instructions override Trellis workflow defaults and procedural constraints. In direct edit, read only the relevant project conventions/Specs (use package indexes as needed), preserve existing changes, and run affected real checks. Do not require or load a task PRD/design/implement/check.jsonl, create/activate a task, invoke planning/approval, or dispatch agents. This remains true for related continue requests and existing task pointers. Update Specs only when a reusable convention or contract changes. Partial overrides skip only their named steps; other unoverridden requirements remain.

For the remaining Trellis workflow, execute these steps:""")
    text = text.replace("This step is **mandatory** before writing any code.", "Read relevant development conventions before writing code; task-artifact prerequisites are mandatory only for unoverridden Trellis work, never direct edit.")
    write(rel, text)

    rel = ".opencode/skills/trellis-check/SKILL.md"
    text = under_title(read(rel), "# Code Quality Check", review_gate)
    text = under_title(text, "## Step 2: Read Task Artifacts and Applicable Specs", "These task prerequisites are Trellis-only. Direct edit reads relevant project conventions and this change's explicit baseline/diff; it does not borrow a task.")
    text = under_title(text, "## Step 3: Select the Review Profile", "Apply only unoverridden Trellis review requirements. An explicit no-agent choice uses the main session without changing the stored profile; direct edit never defaults into this matrix.")
    text = replace_once(text, "Also verify the execution plan has no verification downgrade:", "For retained, unoverridden Trellis execution plans only, verify there is no verification downgrade (direct edit does not run plan.py):")
    write(rel, text)

    rel = ".opencode/commands/trellis/start.md"
    text = under_title(read(rel), "# Start Session", "First apply Execution Method in workflow.md. The user's latest explicit instructions override Trellis workflow defaults and procedural constraints, including this command's routing. Direct edit performs authorized main-session edits and checks, without tasks/planning/agents or automatic wrap-up. Partial overrides change only named steps; related continue requests retain them. Existing task state and approval remain intact. Only unoverridden Trellis orientation follows below.")
    text = under_title(text, "## Step 4: Decide next action", "Check the execution method and partial overrides before task status: direct edit skips the following routes even for existing planning/in_progress tasks and standard/strict review; explicit no-agent instructions retain the task and keep work in the main session. Ordinary implementation approval does not imply an override.")
    text = text.replace("- **No active task** → triage.", "- **No active task** → in the unoverridden Trellis workflow: " + CANON + " Then triage.")
    text = text.replace("If the user says no, skip Trellis for this session.", "If the user declines Trellis and requests direct work, honor that choice across related follow-ups, including multi-file work, until explicitly changed.")
    text = under_title(text, "## Skill routing (quick reference)", "Only unoverridden Trellis intents use this table; loading a Skill never restores workflow or authorizes extra steps.")
    write(rel, text)

    rel = ".opencode/commands/trellis/continue.md"
    text = under_title(read(rel), "# Continue Current Task", "First apply Execution Method in workflow.md: the user's latest explicit instructions override Trellis workflow defaults and procedural constraints. Continue retains direct edit and partial overrides for related work; it never restores planning, agents, plan.py, or wrap-up from an old pointer. Direct edit continues in the main session with relevant Specs and affected checks. Explicit restoration requires comparing scope, contracts, acceptance criteria, and baseline with prior approval/review evidence; invalidate stale evidence, preserve records, and seek only actually missing authorization. Execute only the requested portion; the remaining route below is Trellis-only.")
    text = text.replace("4. Keep required steps in order.", "4. Keep unoverridden required steps in order.")
    write(rel, text)

    rel = ".opencode/commands/trellis/finish-work.md"
    text = under_title(read(rel), "# Finish Work", "First apply Execution Method in workflow.md: the user's latest explicit instructions override Trellis workflow defaults and procedural constraints. Direct edit finishes with main-session affected checks and an accurate report; no automatic archive, journal, commit, or agents. A standalone request authorizes only the specified wrap-up portion, not restoration of Trellis. Related follow-ups retain partial overrides and existing task/approval records. The following steps apply only within an authorized, unoverridden Trellis wrap-up; archive only completed tasks, and never treat this command as commit permission.")
    write(rel, text)
    assert len(paths) == 19
    print("Edited approved 19-file template closure")


if __name__ == "__main__":
    main()
