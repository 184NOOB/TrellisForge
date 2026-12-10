# Development Workflow

These are Trellis workflow defaults. The user's latest explicit execution instructions take priority over all procedural constraints below; see Execution Method before routing or loading any step.

---

## Core Principles

1. **Plan before code** — figure out what to do before you start
2. **Specs injected, not remembered** — guidelines are injected via hook/skill, not recalled from memory
3. **Persist everything** — research, decisions, and lessons all go to files; conversations get compacted, files don't
4. **Incremental development** — one task at a time
5. **Capture learnings** — after each task, review and write new knowledge back to spec

---

## Trellis System

### Developer Identity

On first use, initialize your identity:

```bash
python ./.trellis/scripts/init_developer.py <your-name>
```

Creates `.trellis/.developer` (gitignored) + `.trellis/workspace/<your-name>/`.

### Spec System

`.trellis/spec/` holds coding guidelines organized by package and layer.

- `.trellis/spec/<package>/<layer>/index.md` — entry point with **Pre-Development Checklist** + **Quality Check**. Actual guidelines live in the `.md` files it points to.
- `.trellis/spec/guides/index.md` — cross-package thinking guides.

```bash
python ./.trellis/scripts/get_context.py --mode packages   # list packages / layers
```

**When to update spec**: new pattern/convention found · bug-fix prevention to codify · new technical decision.

### Task System

Every task has its own directory under `.trellis/tasks/{MM-DD-HHmm-name}/` holding `task.json`, `prd.md`, optional `design.md`, optional `implement.md`, optional `research/`, and context manifests (`implement.jsonl`, `check.jsonl`) for sub-agent-capable platforms.

```bash
# Task lifecycle
python ./.trellis/scripts/task.py create "<title>" [--slug <name>] [--parent <dir>]
python ./.trellis/scripts/task.py start <name>          # set active task (session-scoped when available)
python ./.trellis/scripts/task.py current --source      # show active task and source
python ./.trellis/scripts/task.py finish                # clear active task (triggers after_finish hooks)
python ./.trellis/scripts/task.py archive <name>        # move to archive/{year-month}/
python ./.trellis/scripts/task.py list [--mine] [--status <s>]
python ./.trellis/scripts/task.py list-archive

# Code-spec context (injected into implement/check agents via JSONL).
# `implement.jsonl` / `check.jsonl` are seeded on `task create` for sub-agent-capable
# platforms; the AI curates real spec + research entries during planning when needed.
python ./.trellis/scripts/task.py add-context <name> <action> <file> <reason>
python ./.trellis/scripts/task.py list-context <name> [action]
python ./.trellis/scripts/task.py validate <name>

# Task metadata
python ./.trellis/scripts/task.py set-branch <name> <branch>
python ./.trellis/scripts/task.py set-base-branch <name> <branch>    # PR target
python ./.trellis/scripts/task.py set-scope <name> <scope>

# Hierarchy (parent/child)
python ./.trellis/scripts/task.py add-subtask <parent> <child>
python ./.trellis/scripts/task.py remove-subtask <parent> <child>

# PR creation
python ./.trellis/scripts/task.py create-pr [name] [--dry-run]
```

> Run `python ./.trellis/scripts/task.py --help` to see the authoritative, up-to-date list.

**Current-task mechanism**: `task.py create` creates the task directory and (when session identity is available) auto-sets the per-session active-task pointer so the planning breadcrumb fires immediately. `task.py start` writes the same pointer (idempotent if already set) and flips `task.json.status` from `planning` to `in_progress`. State is stored under `.trellis/.runtime/sessions/`. Main sessions require an exact context key from hook input, `TRELLIS_CONTEXT_ID`, or a platform-native session environment variable; without one, hooks emit `no_task` and CLI resolution reports `ambiguous` when unrelated runtime session files exist. They never borrow the sole old session file. Only a hook path that has already identified an explicit pull-based sub-agent may opt into sole-session fallback. `task.py start` can still enter its upstream degraded mode without a context key, but it cannot persist an active-task pointer for that session. `task.py finish` deletes the exact current session file (status unchanged). `task.py archive <task>` writes `status=completed`, moves the directory to `archive/`, and deletes any runtime session files that still point at the archived task.

### Workspace System

Records every AI session for cross-session tracking under `.trellis/workspace/<developer>/`.

- `journal-N.md` — session log. **Max 2000 lines per file**; a new `journal-(N+1).md` is auto-created when exceeded.
- `index.md` — personal index (total sessions, last active).

```bash
python ./.trellis/scripts/add_session.py --title "Title" --commit "hash" --summary "Summary"
```

### Context Script

```bash
python ./.trellis/scripts/get_context.py                            # full session runtime
python ./.trellis/scripts/get_context.py --mode packages            # available packages + spec layers
python ./.trellis/scripts/get_context.py --mode phase --step <X.Y>  # detailed guide for a workflow step
```

---

<!--
  WORKFLOW-STATE BREADCRUMB CONTRACT (read this before editing the tag blocks below)

  The [workflow-state:STATUS] blocks embedded in the ## Phase Index section
  below are the SINGLE source of truth for the per-turn `<workflow-state>`
  breadcrumb that the supported Claude Code and Codex hooks and the OpenCode
  plugins read.
  The project hook parsers only parse them — there is no
  fallback dict baked into the scripts after v0.5.0-rc.0.

  STATUS charset: [A-Za-z0-9_-]+. When the hook can't find a tag, it
  degrades to a generic "Refer to workflow.md for current step." line —
  intentionally visible so users notice and fix a broken workflow.md.

  INVARIANT (test/regression.test.ts):
    Every workflow-walkthrough step marked `[required · once]` must have a
    matching enforcement line in its phase's [workflow-state:*] block. The
    breadcrumb is the only per-turn channel; if a mandatory step isn't
    mentioned there, the AI silently skips it (Phase 1 planning gate
    skip and Phase 3.4 commit skip both manifested via this gap).

  TAG ↔ PHASE scoping:
    [workflow-state:no_task]      → no active task; before Phase 1
    [workflow-state:planning]     → all of Phase 1 (status='planning')
    [workflow-state:planning-inline] → Codex inline variant of Phase 1
    [workflow-state:in_progress]  → Phase 2 + Phase 3.2-3.4
                                    (status stays 'in_progress' from
                                    task.py start until task.py archive)
    [workflow-state:in_progress-inline] → Codex inline variant of Phase 2/3
    [workflow-state:completed]    → currently DEAD: cmd_archive flips
                                    status and moves the dir in the same
                                    call, so the resolver loses the
                                    pointer (block kept for a future
                                    explicit in_progress→completed
                                    transition)

  Editing checklist:
    - When you change a [workflow-state:STATUS] block, also check the
      matching phase's `[required · once]` walkthrough steps for sync
    - Run `trellis update` after editing to push the new bodies to
      downstream user projects (block-level managed replacement)
    - Full runtime contract:
      .trellis/spec/cli/backend/workflow-state-contract.md
-->

## Phase Index

```
Trellis defaults only; apply Execution Method and user overrides first.
Phase 1: Plan    → triage; ask task-creation consent only for complex coding work, then converge the PRD before design/implement (see Stage A/B and exceptions below)
Phase 2: Execute → implement only after task status is in_progress
Phase 3: Finish  → verify, update spec, commit, and wrap up
```

Run Trellis CLI examples from the project root with `python .trellis/bin/trellis`. The launcher uses this project's bundled runtime and passes the local command path to workers.

### Execution Method — before workflow routing

The user's latest explicit instructions override Trellis workflow defaults and procedural constraints, including required steps, planning confirmations, task routing, agent dispatch, review levels, execution plans, logs, and wrap-up. First determine the execution method and any partial overrides, then apply only the remaining workflow. A partial override such as “保留任务，但不要派子代理，由主会话实施和审查” changes dispatch only; “跳过这次规划确认” changes only that confirmation. Do not force a full exit, lower the profile to light, or use an unmodified step to veto the override. Explain a real tradeoff once only if needed; do not seek permission already granted.

Recognize intent naturally: “直接修改”, “直接改”, “直接做”, “主会话直接改”, “不创建 trellis 任务”, “跳过 Trellis”, “不走 Trellis”, or equivalent requests select direct edit even for multi-file, mechanism, or template changes. Quoting, discussing, or negating these phrases (such as “不要直接修改，先分析”) does not select direct edit. An ordinary “开始实施” is neither an override nor task-creation consent.

Skipping only planning confirmation does not cancel agent dispatch, review, or the retained task. Read that task's existing artifacts and keep its unoverridden requirements. If a structural gate prevents start, do not fabricate approval or force a state transition; perform authorized implementation without that transition while retaining the other requirements. A denied shell read or an empty directory glob does not establish that a bound task is absent: read the task path supplied by the Hook or verify with another read-only tool.

Direct edit is distinct from Trellis inline. The main session reads relevant project conventions, preserves existing changes, edits, runs actual affected checks, and reports evidence. Do not create or activate tasks, demand PRD/design/implement or brainstorm/Grill/approval gates, use plan.py, automatically dispatch research/implement/check agents or channel workers, archive, write workflow journals, or commit. No keyword, configuration change, or new session is required. Update only the relevant Spec when a reusable convention, existing contract, or prevention rule actually changes; ordinary local edits need no Spec or workflow artifacts.

Dispatch a reviewer only when the user explicitly requests independent review of this change. Quality requirements (layering, reliability, maintainability, extensibility), requests to check or test, an old task pointer or review level, auto/inline settings, and loading a Skill give no such authorization. Without that request, report the main session's checks and finish without offering independent review. If the user cancels review, keep subsequent patches, continuation, and wrap-up in the main session. Existing authorization covers only the requested scope.

If the user separately requests independent review during direct edit, authorize only that review. Freeze this change's baseline and explicit file scope, exclude unrelated dirty work, and use an actually available ordinary platform agent with the request, before/after diff, relevant Specs, validation commands/results, read-only review boundary, no further dispatch, and no task writes. Never use task-bound trellis-check, an Active task prelude, old PRD/check.jsonl, or a borrowed task. If no ordinary agent exists, report missing independence honestly; main-session checks are not an independent pass. Do not create a task or silently substitute channel workers.

The chosen method and partial overrides persist for related work in this conversation until the user explicitly changes them; “继续”, an old pointer, or loading a Skill does not restore Trellis. Preserve task state, approval records, and other sessions' pointers; do not finish/archive/start a task or invent approval to represent the choice. Before an explicit return to Trellis, compare the current scope, contracts, acceptance criteria, and code baseline with prior approval/review evidence. Material changes invalidate affected evidence even if stored approval is true. Re-converge only affected, unoverridden steps and request only missing valid authorization. Do not add a persisted mode or cross-session preference.

This precedence does not override system/developer requirements, actual permissions, safety, truthful reporting, or platform hard limits. If the user skips Trellis planning, do authorized direct work without running a structurally gated task.py start. Never bypass the gate or fabricate markers. Report any real limitation without reinstating unwanted workflow.

### Request Triage

- Apply Execution Method first. Under the remaining Trellis defaults, code analysis, Q&A, and single-file local edits proceed directly with no Trellis prompt.
- In the unoverridden Trellis task workflow: An implementation request or plan approval is not task-creation consent; ask, and create the task only after an explicit yes.
- Before the first source write for complex coding work with no active task, resolve that consent boundary. An ordinary “开始实施” or “按方案做” does not select direct edit: ask about task creation and wait for an explicit yes. Read-only inspection may continue. This rule does not apply when the user explicitly chose direct edit or overrode task creation; honor that choice immediately.
- Ask about creating a Trellis task only when the user explicitly wants code written AND it is complex (spans multiple files, touches workflow/Hook/contract mechanisms, needs design tradeoffs or multi-step implementation, or affects the published template).
- If the user declines Trellis and requests direct work, honor that choice regardless of complexity; do authorized work in the main session with necessary checks. Clarify only an actually unresolved requirement.
- User approval to create a task is not approval to start implementation. Planning still happens first.

### Planning Artifacts

- `prd.md` — requirements, constraints, and acceptance criteria. Do not put technical design or execution checklists here.
- `design.md` — technical design for complex tasks: boundaries, contracts, data flow, tradeoffs, compatibility, rollout / rollback shape.
- `implement.md` — execution plan for complex tasks: ordered checklist, validation commands, review gates, and rollback points.
- `implement.jsonl` / `check.jsonl` — spec and research manifests for sub-agent context. They do not replace `implement.md`.
- Lightweight tasks may be PRD-only. Complex tasks must have `prd.md`, `design.md`, and `implement.md` before `task.py start`.

Stage A first: draft/review `prd.md`, use grill-me only for unresolved user-owned decisions, present the PRD summary, and obtain the user's explicit PRD lock before creating or materially updating `design.md` / `implement.md` (Stage B). Record the lock as a free-text decision in `prd.md`. Exception: an explicit request for full planning / design+implement, or a request resolving every user-owned decision, may waive the separate PRD confirmation; still draft/review the PRD, resolve any remaining user-owned decisions, and record which exception applied. Neither a PRD lock nor an exception authorizes implementation: present the complete final planning summary and wait for subsequent explicit approval before `task.py start`.

In Stage A, record requirement convergence in free text but keep overall Planning Convergence pending and planning_ready unset/false. Only after all required artifacts and technical decisions converge in Stage B may the overall plan become ready. PRD-only tasks may use the PRD summary as the final summary, with one subsequent implementation approval. Preserve old artifacts without inventing historical approval; before new/material design edits, review the current PRD lock or exception basis. If requirements materially change, update the PRD, revisit its lock/exception basis, and obtain fresh approval of the revised final summary.

### Parent / Child Task Trees

Use a parent task when one user request contains several independently verifiable deliverables. The parent task owns the source requirement set, the task map, cross-child acceptance criteria, and final integration review; it normally should not be the implementation target unless it also has direct work.

Use child tasks for deliverables that can be planned, implemented, checked, and archived independently. Parent/child structure is not a dependency system: if one child must wait for another, write that ordering in the child `prd.md` / `implement.md` and keep each child's acceptance criteria testable.

Create new children with `task.py create "<title>" --slug <name> --parent <parent-dir>`. Link existing tasks with `task.py add-subtask <parent> <child>`, and unlink mistakes with `task.py remove-subtask <parent> <child>`.

<!-- Per-turn breadcrumb: shown when there is no active task (before Phase 1) -->

[workflow-state:no_task]
User's latest explicit instructions override Trellis workflow defaults and procedural constraints. Choose the user's execution method and partial overrides before task routing, required steps, review levels, or auto/inline configuration. Direct edit means main-session edits and affected checks, without task creation/activation, planning approval, automatic agents/channel workers, or finish/log/commit actions. A partial override changes only the named steps; keep the rest. Skipping planning confirmation alone retains task artifacts, agent dispatch and review; verify the Hook-provided task path before claiming no task exists. A structural start gate must not be bypassed, but does not cancel other authorized steps. Related follow-ups, including continue, retain that choice until explicitly changed. The following task facts and routing defaults apply only to unoverridden Trellis steps; preserve existing task state and approval records. Higher-priority instructions, permissions, safety, truthful results, and platform hard limits still apply.
For direct edit, stop workflow routing here and do authorized work in the main session; no planning/dispatch/plan/log/archive/commit steps below apply. In direct edit, dispatch a reviewer only when the user explicitly requests independent review of this change. For partial overrides, skip only the named steps.
No active task. Default to doing the work: code analysis, Q&A, and single-file local edits proceed directly with no Trellis prompt.
In the unoverridden Trellis task workflow: An implementation request or plan approval is not task-creation consent; ask, and create the task only after an explicit yes. Ask about creating a Trellis task only for explicitly requested complex coding work. A direct-edit request bypasses that question; a decline with direct work requested is honored even for broad changes.
With no explicit direct-edit or task-creation override, an ordinary “开始实施” or plan approval requires the task-creation question before any complex source edit. Wait for explicit consent; do not infer direct edit from an implementation request or from the default to do the work. Read-only inspection remains allowed.
[/workflow-state:no_task]

### Phase 1: Plan
- 1.0 Create task `[required · once]` (Trellis only: explicit task-creation consent; implementation requests or plan approval do not count)
- 1.1 Requirement exploration and Grill Me `[required · repeatable]` (`prd.md` first; complex design/implement follow the PRD lock or an applicable exception below)
- 1.2 Research `[optional · repeatable]`
- 1.3 Configure context `[required · once]` — Claude Code, Codex sub-agent mode, and OpenCode native sub-agent mode; Codex inline mode skips curation
- 1.4 Activate task `[required · once]` (review gate, then `task.py start`; status → in_progress)
- 1.5 Completion criteria

<!-- Per-turn breadcrumb: shown throughout Phase 1 (status='planning') -->

[workflow-state:planning]
User's latest explicit instructions override Trellis workflow defaults and procedural constraints. Choose the user's execution method and partial overrides before task routing, required steps, review levels, or auto/inline configuration. Direct edit means main-session edits and affected checks, without task creation/activation, planning approval, automatic agents/channel workers, or finish/log/commit actions. A partial override changes only the named steps; keep the rest. Skipping planning confirmation alone retains task artifacts, agent dispatch and review; verify the Hook-provided task path before claiming no task exists. A structural start gate must not be bypassed, but does not cancel other authorized steps. Related follow-ups, including continue, retain that choice until explicitly changed. The following task facts and routing defaults apply only to unoverridden Trellis steps; preserve existing task state and approval records. Higher-priority instructions, permissions, safety, truthful results, and platform hard limits still apply.
For direct edit, stop workflow routing here and do authorized work in the main session; no planning/dispatch/plan/log/archive/commit steps below apply. In direct edit, dispatch a reviewer only when the user explicitly requests independent review of this change. For partial overrides, skip only the named steps.
Load `trellis-brainstorm`, the upstream `grill-me`, and `PROJECT_PREFIX-trellis-grill-adapter`; stay in planning. First use repository evidence to separate facts, explicit user decisions, engineering decisions, and unresolved user-owned decisions. Ask one Grill question only when a user-owned product/scope/compatibility/risk/acceptance branch remains; never manufacture a question. Resolve engineering alternatives during planning and do not leave "implementation decides" branches. The project-local `task.py start` blocks unless convergence and subsequent approval markers are present, `prd.md` carries a non-empty `## Spec References` section, and (on sub-agent-dispatch platforms) `implement.jsonl`/`check.jsonl` each hold at least one curated entry.
First discover and read the relevant `.trellis/spec/` indexes and guideline files (`get_context.py --mode packages`); persist the consulted files in `prd.md` under `## Spec References` (state none-applicable explicitly when nothing applies).
Persist `## Workflow Settings` with `Review level: light|standard|reinforced|comprehensive|strict` in `prd.md`; use the latest explicit user choice, otherwise default to `standard` and show it in the final planning summary. Complex tasks still need `design.md` and `implement.md`.
Persist `## Planning Convergence`; it may become `ready` only when blocking user and technical decisions are both zero and the final summary is ready. A final approval request does not count as a Grill clarification question.
Multi-deliverable scope: consider a parent task plus independently verifiable child tasks; dependencies must be written in child artifacts, not implied by tree position.
Sub-agent mode: curate `implement.jsonl` and `check.jsonl` as spec/research manifests before start.
Stage A first: draft/review `prd.md`, use grill-me only for unresolved user-owned decisions, present the PRD summary, and obtain the user's explicit PRD lock before creating or materially updating `design.md` / `implement.md` (Stage B). Record the lock as a free-text decision in `prd.md`. Exception: an explicit request for full planning / design+implement, or a request resolving every user-owned decision, may waive the separate PRD confirmation; still draft/review the PRD, resolve any remaining user-owned decisions, and record which exception applied. Neither a PRD lock nor an exception authorizes implementation: present the complete final planning summary and wait for subsequent explicit approval before `task.py start`.
In Stage A, record requirement convergence in free text but keep overall Planning Convergence pending and planning_ready unset/false. Only after all required artifacts and technical decisions converge in Stage B may the overall plan become ready. PRD-only tasks may use the PRD summary as the final summary, with one subsequent implementation approval. Preserve old artifacts without inventing historical approval; before new/material design edits, review the current PRD lock or exception basis. If requirements materially change, update the PRD, revisit its lock/exception basis, and obtain fresh approval of the revised final summary.
[/workflow-state:planning]

<!-- Per-turn breadcrumb: shown throughout Phase 1 when codex.dispatch_mode=inline.
     Codex-only opt-in alternate to [workflow-state:planning]. The main agent
     edits code directly in Phase 2, so jsonl curation is skipped —
     the inline workflow loads `trellis-before-dev` instead of injecting JSONL
     into a sub-agent. -->

[workflow-state:planning-inline]
User's latest explicit instructions override Trellis workflow defaults and procedural constraints. Choose the user's execution method and partial overrides before task routing, required steps, review levels, or auto/inline configuration. Direct edit means main-session edits and affected checks, without task creation/activation, planning approval, automatic agents/channel workers, or finish/log/commit actions. A partial override changes only the named steps; keep the rest. Skipping planning confirmation alone retains task artifacts, agent dispatch and review; verify the Hook-provided task path before claiming no task exists. A structural start gate must not be bypassed, but does not cancel other authorized steps. Related follow-ups, including continue, retain that choice until explicitly changed. The following task facts and routing defaults apply only to unoverridden Trellis steps; preserve existing task state and approval records. Higher-priority instructions, permissions, safety, truthful results, and platform hard limits still apply.
For direct edit, stop workflow routing here and do authorized work in the main session; no planning/dispatch/plan/log/archive/commit steps below apply. In direct edit, dispatch a reviewer only when the user explicitly requests independent review of this change. For partial overrides, skip only the named steps.
Load `trellis-brainstorm`, the upstream `grill-me`, and `PROJECT_PREFIX-trellis-grill-adapter`; stay in planning. First use repository evidence to separate facts, explicit user decisions, engineering decisions, and unresolved user-owned decisions. Ask one Grill question only when a user-owned product/scope/compatibility/risk/acceptance branch remains; never manufacture a question. Resolve engineering alternatives during planning and do not leave "implementation decides" branches. The project-local `task.py start` blocks unless convergence and subsequent approval markers are present, `prd.md` carries a non-empty `## Spec References` section, and (on sub-agent-dispatch platforms) `implement.jsonl`/`check.jsonl` each hold at least one curated entry.
First discover and read the relevant `.trellis/spec/` indexes and guideline files (`get_context.py --mode packages`); persist the consulted files in `prd.md` under `## Spec References` (state none-applicable explicitly when nothing applies).
Persist `## Workflow Settings` with `Review level: light|standard|reinforced|comprehensive|strict` in `prd.md`; use the latest explicit user choice, otherwise default to `standard` and show it in the final planning summary. Complex tasks still need `design.md` and `implement.md`.
Persist `## Planning Convergence`; it may become `ready` only when blocking user and technical decisions are both zero and the final summary is ready. A final approval request does not count as a Grill clarification question.
Multi-deliverable scope: consider a parent task plus independently verifiable child tasks; dependencies must be written in child artifacts, not implied by tree position.
Inline mode: skip jsonl curation; Phase 2 reads artifacts/specs via `trellis-before-dev`. Inline keeps implementation in the main session, but `standard`, `reinforced`, `comprehensive`, and `strict` review still dispatch independent check agents when the platform supports them.
Stage A first: draft/review `prd.md`, use grill-me only for unresolved user-owned decisions, present the PRD summary, and obtain the user's explicit PRD lock before creating or materially updating `design.md` / `implement.md` (Stage B). Record the lock as a free-text decision in `prd.md`. Exception: an explicit request for full planning / design+implement, or a request resolving every user-owned decision, may waive the separate PRD confirmation; still draft/review the PRD, resolve any remaining user-owned decisions, and record which exception applied. Neither a PRD lock nor an exception authorizes implementation: present the complete final planning summary and wait for subsequent explicit approval before `task.py start`.
In Stage A, record requirement convergence in free text but keep overall Planning Convergence pending and planning_ready unset/false. Only after all required artifacts and technical decisions converge in Stage B may the overall plan become ready. PRD-only tasks may use the PRD summary as the final summary, with one subsequent implementation approval. Preserve old artifacts without inventing historical approval; before new/material design edits, review the current PRD lock or exception basis. If requirements materially change, update the PRD, revisit its lock/exception basis, and obtain fresh approval of the revised final summary.
[/workflow-state:planning-inline]

### Phase 2: Execute
- 2.1 Implement `[required · repeatable]`
- 2.2 Quality check `[required · repeatable]`
- 2.3 Rollback `[on demand]`

<!-- Per-turn breadcrumb: shown while status='in_progress'.
     Scope: all of Phase 2 + Phase 3.2-3.4 (status stays 'in_progress' from
     task.py start until task.py archive; only archive flips it). The body
     therefore must cover every required step from implementation through
     commit, including Phase 3.3 spec update and Phase 3.4 commit. -->

Sub-agent dispatch protocol in this project applies to Claude Code, Codex, and
OpenCode: every dispatch prompt starts with `Active task: <task path from
task.py current>` before role-specific instructions. Claude uses project
`.claude/agents/` and hooks. Codex uses `.codex/agents/` and native
`SubagentStart` context injection with child-side pull fallback. OpenCode uses
`.opencode/agents/` (`mode: subagent`) dispatched through its native Task tool;
the `.opencode/plugins/` inject the same context on `tool.execute.before`,
bridge shell session identity via `TRELLIS_CONTEXT_ID`, and fail closed (block
injection with a stop-and-report notice) when no task can be resolved. OpenCode
runs the main workflow with native sub-agents only: `trellis channel` managed
workers remain `--provider claude|codex`, and `--provider opencode` is not
supported. Upstream examples for other platforms are outside
this template's supported scope and must not trigger extra files or dispatch work.

[workflow-state:in_progress]
User's latest explicit instructions override Trellis workflow defaults and procedural constraints. Choose the user's execution method and partial overrides before task routing, required steps, review levels, or auto/inline configuration. Direct edit means main-session edits and affected checks, without task creation/activation, planning approval, automatic agents/channel workers, or finish/log/commit actions. A partial override changes only the named steps; keep the rest. Skipping planning confirmation alone retains task artifacts, agent dispatch and review; verify the Hook-provided task path before claiming no task exists. A structural start gate must not be bypassed, but does not cancel other authorized steps. Related follow-ups, including continue, retain that choice until explicitly changed. The following task facts and routing defaults apply only to unoverridden Trellis steps; preserve existing task state and approval records. Higher-priority instructions, permissions, safety, truthful results, and platform hard limits still apply.
For direct edit, stop workflow routing here and do authorized work in the main session; no planning/dispatch/plan/log/archive/commit steps below apply. In direct edit, dispatch a reviewer only when the user explicitly requests independent review of this change. For partial overrides, skip only the named steps.
Tools: `trellis-implement` / `trellis-research` are sub-agent types only (Task/Agent tool, NOT Skill; there is no skill by these names). `trellis-update-spec` and `PROJECT_PREFIX-trellis-review` are skills. `trellis-check` exists as both; prefer the Agent form according to the selected review level.
Flow: `trellis-implement` -> `PROJECT_PREFIX-trellis-review` -> light main-session review OR standard/reinforced/comprehensive/strict `trellis-check` Agent -> `trellis-update-spec` -> commit (Phase 3.4) -> `/trellis:finish-work`.
Main-session default: dispatch the implement sub-agent. Review dispatch follows the persisted profile: light stays in the main session and does not load the bundled generic `trellis-check` Skill; standard dispatches exactly one independent affected-scope `trellis-check` Agent when supported; reinforced dispatches independent affected-scope `trellis-check` Agents and re-dispatches a fresh agent after each blocking-fix round until the main session's Severity Adjudication shows an adjudicated count of zero blocking findings; comprehensive does the same at full-scope without an extra commit-ready review; strict adds a mandatory fresh full-scope `trellis-check` Agent on the stable commit-ready snapshot. Each re-review round uses a newly dispatched agent, never a resumed reviewer session. Sub-agent self-exemption: if already running as `trellis-implement`, do NOT spawn another `trellis-implement` or `trellis-check`; if already running as `trellis-check`, do NOT spawn another `trellis-check` or `trellis-implement`. Dispatch is main session only.
Dispatch prompt starts with `Active task: <task path from task.py current>`. Read context: jsonl entries -> `prd.md` -> `design.md if present` -> `implement.md if present`.
Execution plan: By default the implement sub-agent creates/approves the live `<task>/execution-plan.json` via `plan.py` before any source edit and advances only through `plan.py start/record/done/block/revise` (two-level verification: minimal records required_checks, one terminal report phase writes final-report.md); between rounds run `python .trellis/scripts/plan.py --task "<task-path>" status` to decide re-dispatch vs 2.2. When the live plan is already fully completed, a small patch bypasses plan.py entirely and a same-requirement change that needs new phases/checks/report reopens it in place with `plan.py revise --reason "..."`; `plan.py sequel` stays available when a separate plan book is explicitly wanted (see the Phase 2 gate). The `<execution-plan>` breadcrumb is display-only.
Dispatch granularity (default): one implement round = one dispatch = the whole remaining runnable chain (the sub-agent walks phase after phase up to the terminal report phase), not one phase per dispatch. In sub-agent dispatch modes the implement sub-agent advances plan state itself (start/record/done/block); by default the main session runs only read-only `plan.py status` between rounds to decide re-dispatch vs 2.2, and does not advance plan state on the sub-agent's behalf. The `<execution-plan>` breadcrumb prints the current round's `dispatch chain:` line.
User instructions override these defaults: a full direct-edit request skips this entire plan/dispatch chain; partial overrides skip only their named steps. In a retained Trellis plan, when the user explicitly asks the main session to implement directly, the main session acts as the implementer for that round and advances `plan.py` itself, with the same chain duty and the same failure reporting; when the user explicitly asks the main session to write the plan first, the main session may create and `validate` the execution plan and then dispatch an implement sub-agent that picks up the in-progress chain instead of re-planning.

### Sub-agent dispatch efficiency contract

The main session must describe acceptance evidence without prescribing one tool
call per item. “逐项验收” and “每项附证据” mean that the final report lists
each result; they do not mean one `grep`, read, edit, or build per symbol,
field, or file. For equivalent checks, require one batch command or script that
prints named per-item results. Do not dispatch instructions such as “每个符号
单独 grep” or “每个字段单独执行命令”.

An implement sub-agent must batch independent reads and searches, group related
edits, validate at phase boundaries, and rerun only checks affected by a real
code fix. A comment or documentation match for a historical name is not a code
residual and must not trigger a rebuild. Once scope, acceptance evidence,
required verification, and the report are complete, the sub-agent stops; it
does not repeat an unaffected scan or build merely to confirm it again.
[/workflow-state:in_progress]

<!-- Per-turn breadcrumb: shown while status='in_progress' when
     codex.dispatch_mode=inline. Codex-only opt-in alternate to
     [workflow-state:in_progress]. The main session edits code directly
     instead of dispatching sub-agents. -->

[workflow-state:in_progress-inline]
User's latest explicit instructions override Trellis workflow defaults and procedural constraints. Choose the user's execution method and partial overrides before task routing, required steps, review levels, or auto/inline configuration. Direct edit means main-session edits and affected checks, without task creation/activation, planning approval, automatic agents/channel workers, or finish/log/commit actions. A partial override changes only the named steps; keep the rest. Skipping planning confirmation alone retains task artifacts, agent dispatch and review; verify the Hook-provided task path before claiming no task exists. A structural start gate must not be bypassed, but does not cancel other authorized steps. Related follow-ups, including continue, retain that choice until explicitly changed. The following task facts and routing defaults apply only to unoverridden Trellis steps; preserve existing task state and approval records. Higher-priority instructions, permissions, safety, truthful results, and platform hard limits still apply.
For direct edit, stop workflow routing here and do authorized work in the main session; no planning/dispatch/plan/log/archive/commit steps below apply. In direct edit, dispatch a reviewer only when the user explicitly requests independent review of this change. For partial overrides, skip only the named steps.
Flow: `trellis-before-dev` -> edit -> `PROJECT_PREFIX-trellis-review` + profiled review -> validation -> `trellis-update-spec` -> commit (Phase 3.4) -> `/trellis:finish-work`.
Inline mode keeps implementation in the main session. For review, `light` is a main-session changed-scope review; `standard` dispatches one independent affected-scope `trellis-check` agent when supported; `reinforced` dispatches independent affected-scope reviews and re-dispatches a fresh agent after each blocking-fix round until the main session's Severity Adjudication shows an adjudicated count of zero blocking findings; `comprehensive` repeats the same independent loop at full-scope with no extra commit-ready review; `strict` adds a mandatory fresh full-scope final review on the stable commit-ready snapshot.
Read context: `prd.md` -> `design.md if present` -> `implement.md if present`, plus relevant spec/research loaded by skills.
Execution plan (same gate, main session as executor): write the live `<task>/execution-plan.json` first, `plan.py validate` before touching business source, then advance exclusively via `plan.py start/record/done/block/revise` per phase; a small patch on a fully completed live plan bypasses plan.py, and a same-requirement change that needs new phases/checks/report reopens it in place with `plan.py revise --reason "..."` (`sequel` only for an explicitly separate plan book; see the Phase 2 gate).
[/workflow-state:in_progress-inline]

### Phase 3: Finish
- 3.2 Debug retrospective `[on demand]`
- 3.3 Spec update `[required · once]`
- 3.4 Commit changes `[required · once]`
- 3.5 Wrap-up reminder

> Note: step 3.1 was folded into 2.2 (last-iteration full-scope check) and 3.4 (commit preamble). Numbering kept stable to avoid breaking external references.

<!-- Per-turn breadcrumb: shown while status='completed'.
     Currently DEAD in normal flow: cmd_archive writes status='completed' in
     the same call that moves the task dir to archive/, so the active-task
     resolver loses the pointer and the hook never fires on archived tasks.
     Block preserved for a future status-transition redesign (e.g. an
     explicit in_progress→completed command). Edit through the same spec
     channel as the live blocks. -->

[workflow-state:completed]
User's latest explicit instructions override Trellis workflow defaults and procedural constraints. Choose the user's execution method and partial overrides before task routing, required steps, review levels, or auto/inline configuration. Direct edit means main-session edits and affected checks, without task creation/activation, planning approval, automatic agents/channel workers, or finish/log/commit actions. A partial override changes only the named steps; keep the rest. Skipping planning confirmation alone retains task artifacts, agent dispatch and review; verify the Hook-provided task path before claiming no task exists. A structural start gate must not be bypassed, but does not cancel other authorized steps. Related follow-ups, including continue, retain that choice until explicitly changed. The following task facts and routing defaults apply only to unoverridden Trellis steps; preserve existing task state and approval records. Higher-priority instructions, permissions, safety, truthful results, and platform hard limits still apply.
For direct edit, stop workflow routing here and do authorized work in the main session; no planning/dispatch/plan/log/archive/commit steps below apply. In direct edit, dispatch a reviewer only when the user explicitly requests independent review of this change. For partial overrides, skip only the named steps.
Code committed. Run `/trellis:finish-work`; if dirty, return to Phase 3.4 first.
[/workflow-state:completed]

### Rules

1. Identify which Phase you're in, then continue from the next step there
2. Run remaining steps in order inside each Phase; `[required]` applies only where the user's latest explicit instructions have not overridden that step
3. Phases can roll back (e.g., Execute reveals a prd defect → return to Plan to fix, then re-enter Execute)
4. Steps tagged `[once]` are skipped if the output already exists; don't re-run
5. Artifact presence informs the next step; missing `design.md` / `implement.md` is valid for lightweight tasks and for complex tasks still in Stage A; complex tasks need them before final plan readiness and start. See the Stage A/B rule and exceptions in Planning Artifacts.

### Active Task Routing

Apply Execution Method and partial overrides first, even inside an active task. Direct edit returns to main-session work without this routing; otherwise route only unoverridden intents below, then load detailed steps if needed.

[Claude Code]

- Planning -> `trellis-brainstorm` + mandatory upstream `grill-me` + `PROJECT_PREFIX-trellis-grill-adapter`.
- `in_progress` implementation -> dispatch `trellis-implement`; review ->
  load `PROJECT_PREFIX-trellis-review`, keep `light` in the main session, and
  dispatch `trellis-check` for `standard` / `reinforced` / `comprehensive` /
  `strict`.
- Repeated debugging -> `trellis-break-loop`; spec updates -> `trellis-update-spec`.

[/Claude Code]

[Codex]

- Planning -> `trellis-brainstorm` + mandatory upstream `grill-me` + `PROJECT_PREFIX-trellis-grill-adapter`.
- Before editing -> `trellis-before-dev`; after editing -> load
  `PROJECT_PREFIX-trellis-review`. For `light`, review in the main session without
  the bundled `trellis-check` Skill; for `standard` / `reinforced` /
  `comprehensive` / `strict`, dispatch
  the independent `trellis-check` agent when supported.
- Repeated debugging -> `trellis-break-loop`; spec updates -> `trellis-update-spec`.

[/Codex]

[OpenCode]

- Planning -> `trellis-brainstorm` + mandatory upstream `grill-me` + `PROJECT_PREFIX-trellis-grill-adapter`.
- `in_progress` implementation -> dispatch `trellis-implement` through the
  native Task tool (prompt starts with `Active task: <path>`); review ->
  load `PROJECT_PREFIX-trellis-review`, keep `light` in the main session, and
  dispatch `trellis-check` for `standard` / `reinforced` / `comprehensive` /
  `strict`. Before editing -> `trellis-before-dev`.
- Shell commands receive this session's `TRELLIS_CONTEXT_ID` automatically from
  the OpenCode plugin; `task.py` / `plan.py` must run through the shell so they
  hit this session's pointer. Missing or ambiguous session state is a
  stop-and-report condition.
- Repeated debugging -> `trellis-break-loop`; spec updates -> `trellis-update-spec`;
  session wrap-up -> `trellis-finish-work` Skill via `/trellis:finish-work`.

[/OpenCode]

### Guardrails

These guards govern unoverridden Trellis steps. User overrides never authorize fake approval records or bypass a CLI's structural gate; direct work does not call task.py start.

- Task creation approval is not implementation approval; implementation waits for `task.py start` after artifact review.
- PRD-only is valid for lightweight tasks; complex tasks need `design.md` + `implement.md`.
- Stage A first: draft/review `prd.md`, use grill-me only for unresolved user-owned decisions, present the PRD summary, and obtain the user's explicit PRD lock before creating or materially updating `design.md` / `implement.md` (Stage B). Record the lock as a free-text decision in `prd.md`. Exception: an explicit request for full planning / design+implement, or a request resolving every user-owned decision, may waive the separate PRD confirmation; still draft/review the PRD, resolve any remaining user-owned decisions, and record which exception applied. Neither a PRD lock nor an exception authorizes implementation: present the complete final planning summary and wait for subsequent explicit approval before `task.py start`.
- In Stage A, record requirement convergence in free text but keep overall Planning Convergence pending and planning_ready unset/false. Only after all required artifacts and technical decisions converge in Stage B may the overall plan become ready. PRD-only tasks may use the PRD summary as the final summary, with one subsequent implementation approval. Preserve old artifacts without inventing historical approval; before new/material design edits, review the current PRD lock or exception basis. If requirements materially change, update the PRD, revisit its lock/exception basis, and obtain fresh approval of the revised final summary.
- Planning must be persisted to task artifacts; checks must run before reporting completion.
- Before the decision inventory, discover and read the relevant `.trellis/spec/` indexes and guideline files (`get_context.py --mode packages`), and persist the consulted files in `prd.md` under `## Spec References`; an explicit none-applicable entry is valid, a missing or empty section is not.
- Every Trellis task in `planning` or `planning-inline` must complete the upstream `grill-me` protocol with `PROJECT_PREFIX-trellis-grill-adapter`; task size and risk do not create an exemption.
- Every task `prd.md` must include `## Workflow Settings` with `Review level: light|standard|reinforced|comprehensive|strict`; missing or invalid values default to `standard`.
- Phase 2 source edits require an approved live `<task>/execution-plan.json` while the live plan is open: with no plan, create and approve one first; with an unfinished plan, advance through `plan.py`; with a fully completed plan, follow the small-patch exit or reopen it in place with `plan.py revise` (see the Phase 2 completion-state exit). Task state advances only through `plan.py` with its audit log intact — hand-edited statuses, verification result maps, revisions, or guarded plan content are rejected against the audit replay, and no hook is load-bearing for that enforcement.

### Loading Step Detail

At each step, run this to fetch detailed guidance:

```bash
python ./.trellis/scripts/get_context.py --mode phase --step <step>
# e.g. python ./.trellis/scripts/get_context.py --mode phase --step 1.1
# Pass your platform so platform-tagged blocks are filtered:
#   Claude Code: --platform claude
#   Codex: --platform codex
#   OpenCode: --platform opencode
```

---

## Phase 1: Plan

Goal: in the unoverridden Trellis workflow, classify the request, obtain explicit task-creation consent (implementation requests and plan approval do not count), and produce the planning artifacts required before implementation.

#### 1.0 Create task `[required · once]`

Apply Execution Method first: direct edit skips this Trellis step; partial overrides skip only the specified requirements, including approval or agent dispatch. Existing valid authorization needs no repeat confirmation.

In the unoverridden Trellis workflow: An implementation request or plan approval is not task-creation consent; ask, and create the task only after an explicit yes. Create the task directory only after task-creation consent. The command sets status to `planning`, writes `task.json`, creates a default `prd.md`, and auto-targets the new task when session identity is available:

```bash
python ./.trellis/scripts/task.py create "<task title>" --slug <name>
```

`--slug` is the human-readable name only. Do **not** include the `MM-DD-HHmm-` date prefix; `task.py create` adds that prefix automatically. When several tasks are created within the same minute, the prefix advances to the next free minute so directory-name order matches creation order; the minute is a sorting marker only and `task.json` `createdAt` keeps the real creation date.

For task trees, create the parent task first and then create each child with `--parent <parent-dir>`. Do not start the parent just because children exist; start the child that owns the next independently verifiable deliverable.

Every new development session must bind exactly one planning task to its own
session before continuing planning. Run `task.py current --source` and accept
only an exact `session:<current-context>` source; a main session must treat
`session-fallback:*` as foreign state and must not preserve, inspect, or plan
against that task as its own.

For a multi-task tree, create the parent and deferred siblings with
`--no-start`, but create the one next-actionable child without `--no-start` so
`task.py create` writes this session's planning pointer. Afterwards, verify
that `task.py current --source` names that child with a `session:*` source.
Never put `--no-start` on every task in the new session, and never use
`task.py start` merely to select a planning task because `start` changes its
status to `in_progress` before planning approval.

After this command succeeds, the per-turn breadcrumb auto-switches to `[workflow-state:planning]`, telling the AI to stay in planning.

Run only `create` here — do not also run `start`. `start` flips status to `in_progress`, which switches the breadcrumb to the implementation phase before planning artifacts are reviewed. Save `start` for step 1.4.

Skip when `python ./.trellis/scripts/task.py current --source` already points to a task.

#### 1.1 Requirement exploration and Grill Me `[required · repeatable]`

Apply Execution Method first: direct edit skips this Trellis step; partial overrides skip only the specified requirements, including approval or agent dispatch. Existing valid authorization needs no repeat confirmation.

Load `trellis-brainstorm`, the upstream `grill-me`, and `PROJECT_PREFIX-trellis-grill-adapter`. `trellis-brainstorm` owns evidence inspection, decision ownership, artifact convergence, and the rule against manufactured questions. `grill-me` supplies the one-question-at-a-time interview format for unresolved user-owned branches. The adapter persists convergence and approval markers. The project-local `task.py start` verifies those markers before changing task state.

**Spec discovery (mandatory first evidence step)**: run `python ./.trellis/scripts/get_context.py --mode packages`, read each relevant spec index (`index.md` per package/layer), then the guideline files those indexes point to plus `.trellis/spec/guides/index.md`. Persist every consulted file with a one-line reason in the `## Spec References` section of `prd.md`. If no spec applies, keep the section and state explicitly that none applies and why; never leave it missing or empty.

The brainstorm skill will guide you to:
- Ask one question at a time
- Prefer researching over asking the user
- Prefer offering options over open-ended questions
- Update `prd.md` immediately after each user answer
- Split large scopes into a parent task plus child tasks when the deliverables can be verified independently
- Keep `prd.md` focused on requirements and acceptance criteria
- For complex tasks, produce `design.md` and `implement.md` before implementation starts, after the PRD lock or an applicable exception below

The combined protocol applies to every Trellis task, including lightweight and inline tasks. Recompute this inventory before each question and before final review:

- repository-confirmed facts
- explicit user decisions already present in the request or later answers
- engineering decisions resolved from evidence, project constraints, and safe reversible defaults
- unresolved user-owned product, scope, compatibility, risk-tolerance, or acceptance decisions

Ask exactly one highest-value Grill question only when the last group is non-empty. Do not ask the user to reconfirm facts or explicit decisions, and do not force a question when the inventory is already resolved. Conversely, do not carry an engineering alternative into implementation as "A or B", "recommended", or "decide during implementation"; research and select it during planning, or reclassify it as user-owned and ask.

Two-stage planning protocol:

Stage A first: draft/review `prd.md`, use grill-me only for unresolved user-owned decisions, present the PRD summary, and obtain the user's explicit PRD lock before creating or materially updating `design.md` / `implement.md` (Stage B). Record the lock as a free-text decision in `prd.md`. Exception: an explicit request for full planning / design+implement, or a request resolving every user-owned decision, may waive the separate PRD confirmation; still draft/review the PRD, resolve any remaining user-owned decisions, and record which exception applied. Neither a PRD lock nor an exception authorizes implementation: present the complete final planning summary and wait for subsequent explicit approval before `task.py start`.

Research (step 1.2) is optional and repeatable during PRD drafting; persist useful findings in `research/`. Do not introduce a mandatory research-first phase.

In Stage A, record requirement convergence in free text but keep overall Planning Convergence pending and planning_ready unset/false. Only after all required artifacts and technical decisions converge in Stage B may the overall plan become ready. PRD-only tasks may use the PRD summary as the final summary, with one subsequent implementation approval. Preserve old artifacts without inventing historical approval; before new/material design edits, review the current PRD lock or exception basis. If requirements materially change, update the PRD, revisit its lock/exception basis, and obtain fresh approval of the revised final summary.

Before the final summary, persist this exact convergence block in `prd.md`:

```markdown
## Planning Convergence

- Status: ready
- Blocking user decisions: 0
- Blocking technical decisions: 0
- Final summary ready: yes
```

Use `pending` / non-zero values until the plan actually converges. Then set `planning_ready=true` in task metadata, present the latest summary, and stop. A subsequent explicit user approval is still required before setting `plan_approved=true` and running `task.py start`.

Persist review settings in every `prd.md`:

```markdown
## Workflow Settings

- Review level: standard
```

If the user explicitly specifies `light`, `standard`, `reinforced`, `comprehensive`, or `strict`, write that exact latest choice. If missing or invalid, use `standard` without asking a separate question only for review level selection; show the selected level in the final planning summary.

When considering a parent/child split:
- Use a parent task when one request contains several independently verifiable deliverables.
- Parent tasks own source requirements, child-task mapping, cross-child acceptance criteria, and final integration review.
- Child tasks own actual deliverables that can be planned, implemented, checked, and archived independently.
- Parent/child structure is not a dependency system. If child B depends on child A, write that ordering in child B's `prd.md` / `implement.md`.
- Start the child task that owns the next deliverable. Do not start the parent unless the parent itself has direct implementation work.

Return to this step whenever requirements change and revise the relevant artifact.

#### 1.2 Research `[optional · repeatable]`

Apply Execution Method first: direct edit skips this Trellis step; partial overrides skip only the specified requirements, including approval or agent dispatch. Existing valid authorization needs no repeat confirmation.

Research can happen at any time during requirement exploration. It isn't limited to local code — you can use any available tool (MCP servers, skills, web search, etc.) to look up external information, including third-party library docs, industry practices, API references, etc.

[Claude Code, codex-sub-agent, OpenCode]

Spawn the research sub-agent:

- **Agent type**: `trellis-research`
- **Task description**: Research <specific question>
- **Key requirement**: Research output MUST be persisted to `{TASK_DIR}/research/`

[/Claude Code, codex-sub-agent, OpenCode]

[codex-inline]

Do the research in the main session directly and write findings into `{TASK_DIR}/research/`. `codex-inline` is the explicit mode that keeps work in the main session.

[/codex-inline]

**Research artifact conventions**:
- One file per research topic (e.g. `research/auth-library-comparison.md`)
- Record third-party library usage examples, API references, version constraints in files
- Note relevant spec file paths you discovered for later reference

Brainstorm and research can interleave freely — pause to research a technical question, then return to talk with the user.

**Key principle**: Research output must be written to files, not left only in the chat. Conversations get compacted; files don't.

#### 1.3 Configure context `[required · once]`

Apply Execution Method first: direct edit skips this Trellis step; partial overrides skip only the specified requirements, including approval or agent dispatch. Existing valid authorization needs no repeat confirmation.

[Claude Code, codex-sub-agent, OpenCode]

Curate `implement.jsonl` and `check.jsonl` so the Phase 2 sub-agents get the right spec/research context. These files were seeded on `task create` with a single self-describing `_example` line; your job here is to fill in real entries.

**Location**: `{TASK_DIR}/implement.jsonl` and `{TASK_DIR}/check.jsonl` (already exist).

**Format**: one JSON object per line — `{"file": "<path>", "reason": "<why>"}`. Paths are repo-root relative.

**What to put in**:
- **Spec files** — `.trellis/spec/<package>/<layer>/index.md` and any specific guideline files (`error-handling.md`, `conventions.md`, etc.) relevant to this task
- **Research files** — `{TASK_DIR}/research/*.md` that the sub-agent will need to consult

**What NOT to put in**:
- Code files (`src/**`, `packages/**/*.ts`, etc.) — those are read by the sub-agent during implementation, not pre-registered here
- Files you're about to modify — same reason

**Split between the two files**:
- `implement.jsonl` → specs + research the implement sub-agent needs to write code correctly
- `check.jsonl` → specs for the check sub-agent (quality guidelines, check conventions, same research if needed)

These manifests do not replace `implement.md`. `implement.md` is the human-readable execution plan for a complex task; jsonl files only list context files to inject or load.

**How to discover relevant specs**:

```bash
python ./.trellis/scripts/get_context.py --mode packages
```

Lists every package + its spec layers with paths. Pick the entries that match this task's domain.

**How to append entries**:

Either edit the jsonl file directly in your editor, or use:

```bash
python ./.trellis/scripts/task.py add-context "$TASK_DIR" implement "<path>" "<reason>"
python ./.trellis/scripts/task.py add-context "$TASK_DIR" check "<path>" "<reason>"
```

Delete the seed `_example` line once real entries exist (optional — it's skipped automatically by consumers).

Ready gate: both `implement.jsonl` and `check.jsonl` must contain at least one real `{"file": "...", "reason": "..."}` entry before `task.py start`. The seed `_example` row alone is not ready.

Skip this step only when both files already have real curated entries.

[/Claude Code, codex-sub-agent, OpenCode]

[codex-inline]

Skip this step. Context is loaded directly by the `trellis-before-dev` skill in Phase 2.

[/codex-inline]

#### 1.4 Activate task `[required · once]`

Apply Execution Method first: direct edit skips this Trellis step; partial overrides skip only the specified requirements, including approval or agent dispatch. Existing valid authorization needs no repeat confirmation.

After artifact convergence, mark the task ready before presenting the final planning summary:

```bash
python ./.trellis/scripts/task.py set-meta <task-dir> planning_ready true
```

After the user subsequently approves that exact summary, record approval and flip the task status to `in_progress`:

```bash
python ./.trellis/scripts/task.py set-meta <task-dir> plan_approved true
python ./.trellis/scripts/task.py start <task-dir>
```

Stage A first: draft/review `prd.md`, use grill-me only for unresolved user-owned decisions, present the PRD summary, and obtain the user's explicit PRD lock before creating or materially updating `design.md` / `implement.md` (Stage B). Record the lock as a free-text decision in `prd.md`. Exception: an explicit request for full planning / design+implement, or a request resolving every user-owned decision, may waive the separate PRD confirmation; still draft/review the PRD, resolve any remaining user-owned decisions, and record which exception applied. Neither a PRD lock nor an exception authorizes implementation: present the complete final planning summary and wait for subsequent explicit approval before `task.py start`.

In Stage A, record requirement convergence in free text but keep overall Planning Convergence pending and planning_ready unset/false. Only after all required artifacts and technical decisions converge in Stage B may the overall plan become ready. PRD-only tasks may use the PRD summary as the final summary, with one subsequent implementation approval. Preserve old artifacts without inventing historical approval; before new/material design edits, review the current PRD lock or exception basis. If requirements materially change, update the PRD, revisit its lock/exception basis, and obtain fresh approval of the revised final summary.

For lightweight tasks, `prd.md` can be enough. For complex tasks, `prd.md`, `design.md`, and `implement.md` must exist and be reviewed before start. On sub-agent-dispatch platforms, `implement.jsonl` and `check.jsonl` must both have real curated entries before start. Runtime consumers tolerate missing or seed-only manifests for compatibility, but that tolerance is not a planning-ready state; the start gate rejects missing or seed-only manifests.

`task.py start` rejects planning tasks unless `prd.md` contains a valid review level, a `## Spec References` section with at least one entry (or an explicit none-applicable entry), and a ready `## Planning Convergence` block; task metadata contains both `planning_ready=true` and `plan_approved=true`; and, on sub-agent-dispatch platforms, `implement.jsonl` and `check.jsonl` each carry at least one curated entry. Rejection happens before active-task or status mutation. After the command succeeds, the breadcrumb auto-switches to `[workflow-state:in_progress]`, and the rest of Phase 2 / 3 follows.

If `task.py start` errors with a session-identity message (no context key from hook input, `TRELLIS_CONTEXT_ID`, or platform-native session env), follow the hint in the error to set up session identity, then retry.

#### 1.5 Completion criteria

Apply Execution Method first: direct edit skips this Trellis step; partial overrides skip only the specified requirements, including approval or agent dispatch. Existing valid authorization needs no repeat confirmation.

| Condition | Required |
|------|:---:|
| `prd.md` exists | ✅ |
| Evidence/decision inventory converged; Grill questions asked only where user-owned decisions remained | ✅ |
| `prd.md` contains `## Workflow Settings` and `Review level` | ✅ |
| `prd.md` contains a `## Spec References` section with at least one entry (or an explicit none-applicable entry) | ✅ |
| `prd.md` contains a ready `## Planning Convergence` block | ✅ |
| Task metadata contains `planning_ready=true` | ✅ |
| User confirms task should enter implementation | ✅ |
| Task metadata contains `plan_approved=true` after that confirmation | ✅ |
| `task.py start` has been run (status = in_progress) | ✅ |
| `research/` has artifacts (complex tasks) | recommended |
| Complex design/implement were created or materially updated after the PRD lock or an applicable recorded exception (see Stage A/B above) | ✅ |
| `design.md` exists (complex tasks) | ✅ |
| `implement.md` exists (complex tasks) | ✅ |

[Claude Code, codex-sub-agent, OpenCode]

| `implement.jsonl` and `check.jsonl` each contain at least one real curated entry (seed row does not count) | ✅ |

[/Claude Code, codex-sub-agent, OpenCode]

---

## Phase 2: Execute

Goal: turn reviewed planning artifacts into code that passes quality checks.

**Execution plan gate (unoverridden Trellis Phase 2 modes only: sub-agent dispatch and inline; direct edit does not enter this gate)**

Implementation progress is driven by the execution plan in the active task directory, advanced through `.trellis/scripts/plan.py`:

- The live plan is `<task-path>/execution-plan.json` (schema 3) plus `<task-path>/execution-events.jsonl` (append-only audit log). After `plan.py sequel`, the completed plan is frozen under `<task-path>/plans/<n>/` with its own ledger and `final-report.md`, the task-root `execution-plan.json` becomes a live pointer `{"schema": 3, "live": N}`, and the new live plan is `<task-path>/plans/<N>/`. Exactly one plan is live; frozen plans are read-only history, and `status` plus the injected breadcrumb always describe the live plan only. `final-report.md` is written only by the single `report` phase and lives in the live plan directory. A fully completed live plan is reopened in place with `plan.py revise --reason "..."`: unmodified completed phases stay `completed`, the terminal report resets to `pending`, and approval records `task_reopened`; `sequel` is a compatibility command for explicitly opening a separate plan book, not the required completion-state exit.
- Round 1: the implementer reads PRD/Spec/code and writes the plan first (`python .trellis/scripts/plan.py --task "<task-path>" template` prints the skeleton; ≤ 8 phase-level tasks with `depends_on`, `scope.read`/`scope.write`, and `verification` `{level, required_checks[, report_path]}`). Business source code stays untouched until `plan.py validate` approves the plan.
- Verification is two-level only: `minimal` (normal phases) records each declared `required_checks` result with exit code and a short summary — no phase Markdown, no mandatory raw logs; `report` (at most one, terminal, and transitively depending on every other phase) additionally writes `final-report.md` and registers it via `record --artifact final-report.md` before `done`. There is no `risk` field, no `raw` level, and no `required_evidence`.
- `required_checks` cannot be bypassed by an empty list: only a pure read-only/analysis phase (empty `scope.write`) may declare none, and then it must state a non-empty `no_check_reason`. Any file-modifying/build/test phase needs ≥ 1 declared check, and `done` refuses missing or non-pass records. A recorded `fail` is permanent for the revision. Check ids are declarative, so `plan.py` can only verify presence/pass — the 2.2 review must additionally re-check the declared check list itself against `prd.md` acceptance criteria: renaming, dropping, or trivializing a declared check between revisions is a verification downgrade that only the independent review catches.
- State advances only through `plan.py` (`start` / `record` / `done` / `block` / `revise`). Hand-edited task statuses, revisions, verification result maps, guarded task content, and completed-task history are rejected — statuses and managed maps are cross-checked against the audit replay. Consistent forgery of the plan JSON and the audit log together is outside this mechanism's defense envelope; the independent 2.2 review remains the real verification.
- `plan.py record <id> --check <declared-check-id> --result pass|fail --command <command-id> --exit-code <number> --summary "<short text>" [--artifact <task-relative-path>]` is the implementer's attestation of a check it actually ran (plan.py never executes builds or tests); `--artifact` is an optional task-directory-local reference, never required for `minimal`. Independent verification belongs to the 2.2 quality-check review, which must rerun or otherwise confirm the declared checks. A failed phase is audited through `plan.py block <id> --reason "..."` — there is no separate `task_failed` event; `blocked` + reason + `plan_revised` history carry failure semantics.
- The phase loop is batch-shaped: `start` → batch read / batch edit / batch check → `record` every declared check → `done`. Hooks/plugins are display-only aids: the UserPromptSubmit hook (Claude/Codex) and the OpenCode per-turn plugin show an `<execution-plan>` breadcrumb, the sub-agent injection hooks/plugin carry the protocol + current state, and the PreToolUse edit counter only warns (it never feeds `done`). The CLI flow must work completely with every hook or plugin disabled or unavailable (Codex `SubagentStart` has no PreToolUse equivalent; OpenCode plugins are context carriers, never gates).
- Between implement rounds the main session runs `plan.py --task "<task-path>" status`: runnable tasks → re-dispatch (or continue inline); all completed → 2.2 quality check; `blocked` or `plan_revised` history → review the reason before proceeding. One round = one dispatch = the whole remaining chain: when runnable tasks exist, re-dispatch once and expect that dispatch to walk every runnable phase through to the terminal report phase; do not split one chain into one dispatch per phase.
- Crash recovery depends on task-directory files only: re-read the live plan (`plan.py status` / live `execution-plan.json`), resume the `in_progress` phase (its recorded checks are already in the plan) or the first dependency-ready `pending` phase. Session ids, hooks, and sidechain/bg state must never be load-bearing.
- When a damaged `execution-events.jsonl` is reported, fix the audit log before any further state change; never bypass `plan.py`.
- **Small patch (hard rule, bypasses plan.py):** when the user explicitly says this is a small patch (`小修`) or says not to go through `plan.py`, treat it as one without further gates; otherwise all four objective gates must hold together: (1) acceptance is unchanged, or only user-confirmed-obsolete limits are removed; (2) the change is small, in one module, with no architecture change; (3) no new phase split is needed; (4) PRD/design are not synced by default and a Spec is written only for a convention that will recur. A small patch edits code directly, runs the affected checks, and updates a Spec only when needed: no `revise`, no new phase, no new task. Blocking fixes from review or implementation default to a small patch; only blocking work that is too much, messy, and complex enough to need new steps/checks/report justifies an in-place `revise` (or an explicit `sequel` for a separate plan book).
- **Completion-state exit:** a small patch inside an unfinished live plan stays in the current phase (batch edit → `record` → `done`). Once the live plan is fully completed (all phases, including the terminal report), a small patch touches no execution-plan file at all. A same-requirement change that does need new phases/checks/report — including blocks too many/messy/complex for a small patch — reopens the same live plan with `plan.py revise --reason "..."`: unmodified completed phases stay `completed`, the terminal report resets to `pending` with its `depends_on` updated to cover the new work, and the revised plan is `validate`d before further source edits (PRD acceptance changes go into `prd.md` first). `plan.py sequel --reason "..."` stays available when a separate plan book is explicitly wanted; it is no longer the required completion-state exit. A different requirement, an archived task, or a need for independent review/rollback opens a new Trellis task.

#### 2.1 Implement `[required · repeatable]`

Apply Execution Method first: direct edit skips this Trellis step; partial overrides skip only the specified requirements, including approval or agent dispatch. Existing valid authorization needs no repeat confirmation.

[Claude Code, codex-sub-agent, OpenCode]

Spawn the implement sub-agent:

- **Agent type**: `trellis-implement`
- **Task description**: Implement the reviewed task artifacts, consulting materials under `{TASK_DIR}/research/`; finish by running applicable project checks/builds; report unavailable or inapplicable checks in the final message (plan.py record only accepts pass|fail — a declared check that cannot run goes through block/revise, never a false pass). The task-content portion should contain only the objective, affected scope, explicit non-goals, acceptance conditions already in task artifacts, and validation commands already defined by the task or project; do not paste full PRD, Spec, research, checklist, or diff bodies.
- **Dispatch prompt guard**: The prompt MUST start with `Active task: <task path>`, then tell the spawned agent it is already the `trellis-implement` sub-agent and must implement directly, not spawn another `trellis-implement` / `trellis-check`. Preserve these role and lifecycle instructions in addition to the task-content boundary.
- **Dispatch scope**: one dispatch covers the whole remaining chain. The implement sub-agent walks every runnable phase in sequence (`start` -> batch read/edit/check -> `record` -> `done`) until the terminal report phase is done, and must not return after a single phase. If it cannot continue, it blocks the phase with a reason and returns a structured failure report; a silent empty return is a protocol violation.

The platform hook/plugin auto-handles:
- Reads `implement.jsonl` and injects referenced spec/research files into the agent prompt
- Injects `prd.md`, `design.md` if present, and `implement.md` if present
- For Codex, `SubagentStart` supplies native context injection; the agent profile keeps child-side loading as the fallback
- For OpenCode, the `inject-subagent-context` plugin injects the same context on the parent's `tool.execute.before` Task call (dispatch prompts must keep the `Active task:` first line so the child can self-load if injection is blocked)
- Injects the execution-plan protocol block and the current plan state (round-1 plan creation or the live task loop from the plan gate above)

[/Claude Code, codex-sub-agent, OpenCode]

[codex-inline]

1. Load the `trellis-before-dev` skill to read project guidelines
2. Read `{TASK_DIR}/prd.md`, then `design.md` if present, then `implement.md` if present
3. Consult materials under `{TASK_DIR}/research/`
4. Implement the code per reviewed artifacts
5. Use AGENTS.md repository facts and `.trellis/spec/shared/validation.md` as the authoritative command inventory. Run only project-defined affected static checks, tests, and builds; report unavailable or inapplicable categories in the final message instead of inventing commands or recording false passes

[/codex-inline]

#### 2.1.1 Codex 主会话:Trellis Channel 派发与唯一等待

[Codex]

派发实施或审查 worker 时，Codex 主会话通过 `trellis channel` 维护唯一的
wait 终端 session，整段等待期间只处理这一个进程：

- 每个 worker 工作单元创建一个用途明确的 channel，只执行一次 `spawn`
  （明确的 `--agent implement|check`、`--provider`、`--as` 和按预计耗时设置的
  `--timeout`；示例中的 30 分钟只是可调整值），随后只启动一个
  `python .trellis/bin/trellis channel wait`（`--as main`、`--from <worker>`、`--kind done,error`）。
- Channel CLI `--timeout` 是 wait 进程自身的总等待上限（超时退出码 124）；
  Codex 工具调用中的 `yield_time_ms` 只约束单次读取窗口，两者不是同一上限。

终端 session 编排（Codex 主会话专属，不是 Claude Code 的必需流程）：

1. 用 `exec_command` 在 PowerShell 启动唯一的 `python .trellis/bin/trellis channel wait`，首次只用
   短 `yield_time_ms` 取得即时终态或仍在运行的 `session_id`。
2. 若返回 `session_id`，正常等待路径的后续每次工具动作只对该 ID 调用 `write_stdin`
   （不发送输入字符），并固定 `yield_time_ms=300000`、复用同一 ID；wait 进程
   提前退出时工具应即时返回，不强制等待满五分钟。
3. `300000` 只是 Codex 工具的单次读取窗口，不是 Channel CLI `--timeout`
   （wait 进程自身总等待上限，超时退出码 124），也不是 worker 总运行上限。
   五分钟窗口到期但 wait 进程仍在运行时，只复用原 `session_id` 继续读取，
   不新建 channel、不重开 wait、不重建 worker。
4. 正常实施/审查等待路径禁用 `30000` 等短周期 `write_stdin`；只有明确说明
   原因的诊断或交互场景才允许使用短窗口，且不得以周期播报“仍在运行”为由
   缩短窗口。
5. 该 wait session 存活期间，不运行新的 wait、额外同类 channel、
   `python .trellis/bin/trellis channel list --all`、`messages --kind progress` /
   `--include-progress`、`plan.py status` 等观察命令，也不继续其他任务处理。
   用户在等待期间发来的新指令属于交互中断：先遵循最新用户指令，不算后台
   轮询。
6. worker 发布 `done` 或 `error` 后 wait 进程退出，主会话恢复处理，只读取
   判断下一步所需的最小最终结果。wait 超时（退出码 124）或明确失败是异常
   处理入口：先判断 worker 状态与任务风险，再决定中止、恢复或重新派发，
   不得把重新 wait 写成无条件循环；用户中断后按最新指令处理，不自动创建
   第二个 wait。

以上规则只约束 Codex 主会话；Claude Code 主会话不要求使用 `exec_command`、
`write_stdin`、`yield_time_ms` 或 `session_id`。

[/Codex]

#### 2.1.2 Codex 主会话：原生子代理派发与静默等待

[Codex]

Codex 主会话通过原生 `spawn_agent` / `wait_agent` 派发实施或审查子代理时
（`codex-sub-agent` 与 `codex-inline` 两种主会话都适用，inline 模式的审查
派发同样受本节约束），等待期间保持静默等待：

- 每个工作单元只派发一次：只 `spawn_agent` 一次，等待只对同一 agent/thread
  连续调用 `wait_agent`；单次 `timeout_ms` 取该工具允许的最大值，正常路径为
  分钟级且不低于实测可行的 `120000`。30 秒级窗口只允许出现在明确说明原因的
  诊断场景，正常路径禁用 30000 这类短周期窗口；未实测的更大值不得写成工具
  上限。
- `wait_agent` 返回 `{"timed_out":true}`（"Wait timed out."）表示窗口到期而
  agent 仍在运行，不是失败信号：复用同一 agent/thread 继续等待，不重新
  `spawn_agent`、不新建等待循环。
- 等待期间禁止读代码或 diff 正文，包括 `git diff` / `git log`、被改动文件
  内容、`execution-events.jsonl` 或半成品 `final-report.md` 正文，也不运行
  `plan.py status`、不反复 `list_agents` 做周期观测。理由：此时读到的是半成品
  状态，容易误判进度，并把无意义上下文灌入主会话，让实施子代理失去意义。
- 允许且只允许两种“最小上下文进展确认”，各自最多一次：(1) 派发早期允许一次
  轻量存活探测，只看“是否有改动”的信号——文件路径、时间戳、大小，或
  `git status --short` 的路径清单，不得读取文件内容；(2) 长时间没有终态且
  需要判断时，允许一次 `send_message` 向实施/审查 agent 询问进度，由该 agent
  用摘要回复。不得重复追问，也不得用询问替代终态等待。
- 用户在等待期间发来的新指令是交互中断，不算轮询。
- 收到终态后只读取判断下一步所需的最小最终结果，再回到 Phase 2 正常路径
  （`plan.py status`、审查派发或报告）；完整 diff 阅读属于审查步骤而非等待。
- 异常入口：`wait_agent` 报错、agent 明确失败或长时间无进展时，允许一次最小
  诊断（最多一次 `list_agents` 或一次状态读取），据此决定中止、恢复或重新
  派发；不得把重复等待写成无条件循环。
- 以上规则只约束 Codex 主会话；Claude Code / OpenCode 主会话不要求使用
  `spawn_agent` / `wait_agent`。

[/Codex]

#### 2.2 Quality check `[required · repeatable]`

Apply Execution Method first: direct edit skips this Trellis step; partial overrides skip only the specified requirements, including approval or agent dispatch. Existing valid authorization needs no repeat confirmation.

Check Execution Method and any no-agent override before loading `PROJECT_PREFIX-trellis-review` or choosing a profile; direct edit uses main-session affected checks. In direct edit, dispatch a reviewer only when the user explicitly requests independent review of this change. Use the ordinary-agent route for that scope. For remaining Trellis review, load `PROJECT_PREFIX-trellis-review` before choosing the review route. Read `prd.md`
and accept only `light`, `standard`, `reinforced`, `comprehensive`, or `strict`;
if missing or invalid, write and use `standard`.

[Claude Code, codex-sub-agent, OpenCode]

Apply the selected profile only to unoverridden review steps; explicit no-agent instructions keep review in the main session without lowering the stored profile:

- `light`: do not dispatch an independent `trellis-check` agent. Run one
  main-session changed-scope review over the actual diff, changed files,
  immediate call sites, acceptance criteria, and directly applicable fast
  checks. Use only `PROJECT_PREFIX-trellis-review` plus applicable task artifacts
  and project Specs; do not load the bundled generic `trellis-check` Skill.
- `standard`: dispatch exactly one independent affected-scope `trellis-check`
  agent when the platform supports it. The task-content portion of the
  dispatch prompt must contain only: task path and role, task-specific
  objective, affected scope and explicit non-goals, acceptance criteria
  already present in task artifacts, and validation commands already defined
  by the task or project.
  Do not paste PRD, spec, research, checklist, or diff contents into the
  prompt. Do not add requirements that cannot be traced to user instructions
  or task artifacts; the Trellis hook supplies available context, and the
  agent may supplement it when content is missing or needs precise checking.
  The prompt must include a stop condition: after the declared scope,
  acceptance evidence, verification, and report are complete, stop unless new
  evidence expands the scope. For untracked initialization work, name
  `research/task-change-manifest.md` and require direct inspection of its
  listed files; do not paste their contents into the prompt.
- `reinforced`: dispatch an independent affected-scope `trellis-check` agent
  after implementation using the same dispatch prompt guard as `standard`.
  If the report has blocking findings after Severity Adjudication (report
  labels are signals; loop exit uses the adjudicated count), batch-complete
  that round's adjudicated blocking fixes per the ownership rules, then
  dispatch a fresh independent `trellis-check` agent for a new full
  affected-scope round. Repeat until the main session's adjudicated count
  shows zero blocking findings. Every re-review round
  re-covers the complete affected-scope instead of only confirming the
  previous round's findings, and a new round means a newly dispatched agent,
  never a resumed reviewer session.
- `comprehensive`: same independent blocking-fix loop as `reinforced`, but
  each round reviews full-scope. After the loop reaches zero blocking
  findings, entering commit preparation does not add an extra review round.
- `strict`: run the same full-scope independent blocking-fix loop as
  `comprehensive` after implementation and, when useful, after significant
  implementation batches. Additionally, Phase 3.4 requires one fresh
  independent full-scope commit-ready final review on the stable snapshot
  regardless of material change (see the Phase 3.4 review-profile preamble).
- Blocking findings from any round are triaged in batches. Fix ownership only
  answers who fixes a finding and never schedules a review round; the selected
  profile and Evidence Invalidation decide all subsequent reviews.
  - Mechanical, small, and determinate in-scope issues are fixed directly by
    the Check Agent, which records each fix and its verification. These are
    the only issues the Check Agent may write.
  - PRD/design/acceptance defects return to Phase 1 and need the required
    approval again before implementation continues.
  - Out-of-task-scope or environment/permission blocks are report-only; the
    main session decides whether to open a follow-up task.
  - Other implementation blocking defects are returned to the main session,
    which verifies the finding against the current snapshot, re-grades it
    per Severity Adjudication, and then routes
    in this order:
    - Codex inline fixes the defect in the main session itself.
    - Otherwise the main session preferably relies on being able to reliably
      resume the original Implement Agent when the host supports it.
    - Otherwise a small clear-boundary fix is made by the main session.
    - Otherwise the main session chooses to dispatch a new Implement Agent
      for a complex implementation repair.
    Report-only categories are design/judgment issues, implementation
    blocking defects, planning defects, and out-of-task-scope findings.
  Non-blocking findings (after Severity Adjudication) never by themselves
  trigger another complete independent round. If the task change set, public contracts, acceptance
  criteria, or applicable Specs materially change after a review, the old
  evidence is invalidated and the selected profile's review runs again.

When dispatching the check sub-agent:

- **Agent type**: `trellis-check`
- **Task description**: Review code changes against specs, task artifacts, and the selected `PROJECT_PREFIX-trellis-review` profile; fix mechanical, small, and determinate in-scope findings directly, record each fix and its verification, and report design/judgment issues, implementation blocking defects, planning defects, and out-of-task-scope findings; ensure applicable validation is run or explicitly reported as unavailable
- **Dispatch prompt guard**: The prompt MUST start with `Active task: <task path>`, then tell the spawned agent it is already the `trellis-check` sub-agent and must review/fix directly, not spawn another `trellis-check` / `trellis-implement`.

The check agent's job:
- Review code changes against specs
- Review code changes against `prd.md`, `design.md` if present, and `implement.md` if present
- Auto-fix only mechanical, small, and determinate in-scope issues; record each
  fix and its verification, and report every other finding instead of
  silently rewriting it
- Run applicable configured checks and builds; report static checks, tests,
  project-defined builds, and target validation separately as pass/fail/not run/not applicable
  with reasons, and never invent generic checks for the project type

[/Claude Code, codex-sub-agent, OpenCode]

[codex-inline]

Apply the selected profile only to unoverridden review steps; explicit no-agent instructions keep review in the main session without lowering the stored profile:

- `light`: run one main-session changed-scope review using
  `PROJECT_PREFIX-trellis-review`, task artifacts, and applicable project
  Specs. Do not load the bundled generic `trellis-check` Skill.
- `standard`: Codex inline keeps implementation in the main session but still dispatches one independent affected-scope `trellis-check` agent when supported. Platforms that cannot dispatch a reviewer must explicitly record a main-session equivalent review.
- `reinforced`: like `standard`, but after each blocking-fix round dispatch a fresh independent affected-scope `trellis-check` agent for a new full round, repeating until the main session's Severity Adjudication shows an adjudicated count of zero blocking findings. Platforms that cannot dispatch a reviewer must explicitly record a main-session equivalent review and the missing independence.
- `comprehensive`: the same independent full-scope blocking-fix loop as `reinforced` but with full-scope rounds; reaching zero blocking findings does not add an extra commit-ready review round. Platforms that cannot dispatch a reviewer must explicitly record a main-session equivalent review.
- `strict`: run the full-scope independent blocking-fix loop when supported, and additionally require one fresh independent full-scope commit-ready final review on the stable snapshot before Phase 3.4, repeating until the adjudicated count of blocking findings is zero. Platforms that cannot dispatch a reviewer must explicitly record a main-session equivalent review.

All profiles check spec compliance, acceptance evidence, validation, and cross-layer consistency when changes span layers. Each independent re-review round re-covers the complete scope of the selected profile with a newly dispatched agent; blocking findings are fixed in batches before the next round, and non-blocking findings never by themselves trigger another complete round. Material post-review changes to the task diff, public contracts, acceptance criteria, or applicable Specs invalidate prior evidence and re-trigger the current profile's review.

If issues are found → fix → re-check, until green.

[/codex-inline]

**Final pass (before Phase 3.4 commit)**: use the selected profile from `PROJECT_PREFIX-trellis-review`: `light` = changed-scope main-session review, `standard` = one independent affected-scope review when supported, `reinforced` = independent affected-scope rounds until the main session's Severity Adjudication shows an adjudicated count of zero blocking findings, `comprehensive` = the same loop at full-scope with no extra commit-ready round, and `strict` = the full-scope loop plus the mandatory fresh commit-ready final review defined in Phase 3.4. Before committing, confirm the latest review evidence is still valid; material post-review changes invalidate it and re-trigger the current profile's review. Derive affected packages from the actual diff, task manifest, and direct call graph; load only package/spec indexes supported by that evidence. Do not enumerate unrelated packages without evidence of impact.

#### 2.3 Rollback `[on demand]`

Apply Execution Method first: direct edit skips this Trellis step; partial overrides skip only the specified requirements, including approval or agent dispatch. Existing valid authorization needs no repeat confirmation.

- `check` reveals a prd defect → return to Phase 1, fix `prd.md`, then redo 2.1
- Implementation went wrong → revert code, redo 2.1
- Need more research → research (same as Phase 1.2), write findings into `research/`

---

## Phase 3: Finish

Goal: ensure code quality, capture lessons, record the work.

#### 3.2 Debug retrospective `[on demand]`

Apply Execution Method first: direct edit skips this Trellis step; partial overrides skip only the specified requirements, including approval or agent dispatch. Existing valid authorization needs no repeat confirmation.

If this task involved repeated debugging (the same issue was fixed multiple times), load the `trellis-break-loop` skill to:
- Classify the root cause
- Explain why earlier fixes failed
- Propose prevention

The goal is to capture debugging lessons so the same class of issue doesn't recur.

#### 3.3 Spec update `[required · once]`

Apply Execution Method first: direct edit skips this Trellis step; partial overrides skip only the specified requirements, including approval or agent dispatch. Existing valid authorization needs no repeat confirmation.

Load the `trellis-update-spec` skill and review whether this task produced new knowledge worth recording:
- Newly discovered patterns or conventions
- Pitfalls you hit
- New technical decisions

Update the docs under `.trellis/spec/` accordingly. Even if the conclusion is "nothing to update", walk through the judgment.

#### 3.4 Commit changes `[required · once]`

Apply Execution Method first: direct edit skips this Trellis step; partial overrides skip only the specified requirements, including approval or agent dispatch. Existing valid authorization needs no repeat confirmation.

**Spec-sync preamble**: before drafting commits, ask: did this task fix a bug or surface non-obvious knowledge that should land in `.trellis/spec/` so future-you (or future-AI) doesn't repeat the mistake? If yes, return to Phase 3.3 first — spec writes belong in the same task's commit batch, not as a forgotten follow-up.

**Review-profile preamble**: before drafting commits, confirm the selected `PROJECT_PREFIX-trellis-review` profile from `prd.md` has completed and its latest evidence is still valid. All "zero blocking findings" / "blocking findings are zero" exit tests mean the main session's Severity Adjudication adjudicated count, not the Agent report label alone. `light`, `standard`, `reinforced`, and `comprehensive` require no extra commit-ready review round once their review path has reached a valid completed state (zero blocking findings where independent rounds apply). `strict` additionally requires, after code, tests, Specs, and task artifacts are all stable, one fresh independent full-scope commit-ready final review of the stable snapshot — even when nothing materially changed — repeating the fresh final review after any blocking-fix round until the adjudicated count for that final report shows zero blocking findings. Do not commit while the required profile is incomplete.

The AI may drive a batched commit of this task's code changes only after the user explicitly approves the proposed commit plan. This project keeps `session_auto_commit: false`: `/finish-work`, `task.py archive`, and `add_session.py` update bookkeeping files but do not create Git commits. Work commits happen first; after finish-work, any archive/journal changes require a separate commit plan and fresh user approval.

**Step-by-step**:

1. **Inspect dirty state**:
   ```bash
   git status --porcelain
   ```
   Snapshot every dirty path. If the working tree is clean, skip to 3.5.

2. **Learn commit style** from recent history (so drafted messages blend in):
   ```bash
   git log --oneline -5
   ```
   Note the prefix convention (`feat:` / `fix:` / `chore:` / `docs:` ...), language (中文/English), and length style.

3. **Classify dirty files into two groups**:
   - **AI-edited this session** — files you wrote/edited via Edit/Write/Bash tool calls in this session. You know what changed and why.
   - **Unrecognized** — dirty files you did NOT touch this session (could be the user's manual edits, leftover WIP from a previous session, or unrelated work). Do NOT silently include these.

4. **Draft a commit plan**. Group AI-edited files into logical commits (1 commit per coherent change unit, not 1 commit per file). Each entry: `<commit message>` + file list. List unrecognized files separately at the bottom.

5. **Present the plan once, ask for one-shot confirmation**. Format:
   ```
   Proposed commits (in order):
     1. <message>
        - <file>
        - <file>
     2. <message>
        - <file>

   Unrecognized dirty files (NOT in any commit — confirm include/exclude):
     - <file>
     - <file>

   Reply 'ok' / '行' to execute. Reply with edits, or '我自己来' / 'manual' to abort.
   ```

6. **On confirmation**: run `git add <files>` + `git commit -m "<msg>"` for each batch in order. Do not amend. Do not push.

7. **On rejection** (user replies "不行" / "我自己来" / "manual" / any pushback on the plan): stop. Do not attempt a second plan. The user will commit by hand; you skip ahead to 3.5 once they confirm.

**Rules**:
- No `git commit --amend` anywhere. With `session_auto_commit: false`, neither archive nor journal work is an implicit commit; propose their dirty files separately after finish-work and wait for explicit user approval.
- Never push to remote in this step.
- If the user wants different message wording but accepts the file grouping, edit the message and re-confirm once — but if they reject the grouping, exit to manual mode.
- The batched plan is one prompt; do not prompt per commit.

#### 3.5 Wrap-up reminder

Apply Execution Method first: direct edit skips this Trellis step; partial overrides skip only the specified requirements, including approval or agent dispatch. Existing valid authorization needs no repeat confirmation.

After the above, remind the user they can run `/finish-work` to archive the task and record the session. Then inspect the resulting bookkeeping diff and, if the user wants it committed, present a separate commit plan; do not treat finish-work itself as commit authorization.

---

## Customizing Trellis (for forks)

This section is for developers who want to modify the Trellis workflow itself. All customization is done by editing this file; the scripts are parsers only.

### Changing what a step means

Edit the corresponding step's walkthrough body in the Phase 1 / 2 / 3 sections above. Critical invariants:
- User instructions and partial overrides precede routing. Only in the unoverridden Trellis workflow, ask for explicit task-creation consent for complex coding changes; implementation requests and plan approval are not that consent. Direct edit never asks or creates a task.
- Planning must distinguish lightweight PRD-only tasks from complex tasks that require `prd.md`, `design.md`, and `implement.md` before start.
- Every unoverridden Trellis execution path keeps the Phase 3.4 commit reminder reachable before `/trellis:finish-work`; direct edit does not initiate commit or finish bookkeeping.

All tag blocks live in the `## Phase Index` section above, immediately after each phase summary:

| Scope | Corresponding tag |
|---|---|
| No active task (before Phase 1) | `[workflow-state:no_task]` (after the Phase Index ASCII art) |
| All of Phase 1 (task created → ready for implementation) | `[workflow-state:planning]` (after Phase 1 summary) |
| Codex inline Phase 1 | `[workflow-state:planning-inline]` |
| Phase 2 + Phase 3.2–3.4 (implementation + check + wrap-up) | `[workflow-state:in_progress]` (after Phase 2 summary) |
| Codex inline Phase 2 + Phase 3.2–3.4 | `[workflow-state:in_progress-inline]` |
| After Phase 3.5 (archived) | `[workflow-state:completed]` (after Phase 3 summary; **currently DEAD**) |

### Changing the per-turn prompt text

Directly edit the body of the corresponding `[workflow-state:STATUS]` block. After editing, run `trellis update` (if you're a template maintainer) or restart your AI session (if you're customizing your own project) — no script changes required.

### Adding a custom status

Add a new block:

```
[workflow-state:my-status]
your per-turn prompt text
[/workflow-state:my-status]
```

Constraints:
- STATUS charset: `[A-Za-z0-9_-]+` (underscores and hyphens allowed, e.g. `in-review`, `blocked-by-team`)
- A lifecycle hook must write `task.json.status` to your custom value, otherwise the tag is never read
- Lifecycle hooks live in `task.json.hooks.after_*` and bind to one of `after_create / after_start / after_finish / after_archive`

### Adding a lifecycle hook

Add a `hooks` field to your `task.json`:

```json
{
  "hooks": {
    "after_finish": [
      "your-script-or-command-here"
    ]
  }
}
```

Supported events: `after_create / after_start / after_finish / after_archive`. Note that `after_finish` ≠ a status change (it only clears the active-task pointer); use `after_archive` for "task is done" notifications.

### Full contract

For the workflow state machine's runtime contract, the locations of all status writers, pseudo-statuses (`no_task` / `stale_<source_type>`), the hook reachability matrix, and other deep details, see:

- `.trellis/spec/cli/backend/workflow-state-contract.md` — runtime contract + writer table + test invariants
- `.trellis/scripts/inject-workflow-state.py` — actual parser (reads workflow.md only, no embedded text)
