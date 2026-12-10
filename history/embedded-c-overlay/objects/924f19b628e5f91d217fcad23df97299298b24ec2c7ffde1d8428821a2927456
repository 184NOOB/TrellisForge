---
name: trellis-check
description: "Quality verification for the current Trellis task under the project's five-level review profile. Uses the PROJECT_PREFIX-trellis-review Skill as the authoritative profile contract; fixes only mechanical, small, and determinate in-scope issues; reports static checks, tests, project-defined builds, and target validation separately. Use when code is written and needs quality verification, before commit preparation, or to catch context drift during long sessions."
---

# Code Quality Check

## Execution Method — before task or profile selection

The user's latest explicit instructions override Trellis workflow defaults and procedural constraints. Apply the workflow's Execution Method first, before reading a task PRD or defaulting to standard. Direct edit is not inline and does not enter the matrix below: the main session reviews the actual change and runs affected checks without automatic agents or task artifacts. An explicit no-agent partial override keeps the task and stored review level but puts implementation/review in the main session; do not lower the profile to light or invoke its independence loop. Other unoverridden steps remain applicable. These choices persist for related follow-ups until explicitly changed.

Dispatch a reviewer only when the user explicitly requests independent review of this change. Quality requirements (layering, reliability, maintainability, extensibility), requests to check or test, an old task pointer or review level, auto/inline settings, and loading a Skill give no such authorization. Without that request, report the main session's checks and finish without offering independent review. If the user cancels review, keep subsequent patches, continuation, and wrap-up in the main session. Existing authorization covers only the requested scope.

For separately authorized independent review during direct edit, freeze this request's baseline, explicit scope, before/after diff, relevant Specs, and validation commands/results. Use an available ordinary platform agent with read-only review, no further dispatch, and no task-write boundaries. Do not invoke task-bound trellis-check, pass an Active task prelude or old PRD/check.jsonl, borrow/create a task, or substitute channel workers. If ordinary agents are unavailable, report missing independence; main-session checks cannot count as an independent pass. This authorization opens only review, not the rest of Trellis.

Keep task state/approval records intact. Explicit restoration requires checking scope, contracts, acceptance criteria, and baseline against old approval/review evidence; stored true is not proof of validity after material changes. Higher-priority requirements, permissions, safety, truthfulness, and platform hard limits still apply; never invent approval or bypass a structural gate. Do not repeat requests for authorization already validly given.

The remaining profiles, dispatch requirements, and approval steps apply only where the user has not overridden them.

Project-scoped quality verification for the active Trellis task. The
authoritative review profile (scope, independence, rounds, evidence
invalidation, report fields) is the `PROJECT_PREFIX-trellis-review` Skill at
`.opencode/skills/PROJECT_PREFIX-trellis-review/SKILL.md` — read it first and
follow it. This Skill only defines the common verification procedure.

## Step 1: Identify What Changed

```bash
git diff --name-only HEAD
git status --short
```

The complete change set includes tracked diffs, task-directory untracked files
listed by `git status --short`, and `research/task-change-manifest.md` when
present. `git diff` alone is not a complete change set.

## Step 2: Read Task Artifacts and Applicable Specs

These task prerequisites are Trellis-only. Direct edit reads relevant project conventions and this change's explicit baseline/diff; it does not borrow a task.

Read the current task artifacts in order:

- `prd.md` — including its `Review level`
- `design.md` if present
- `implement.md` if present
- `check.jsonl` and every file it lists (starting point, not proof that
  unlisted applicable Specs can be skipped)

```bash
python ./.trellis/scripts/get_context.py --mode packages
```

For each changed package/layer, read the spec index and follow its **Quality
Check** section:

```bash
cat .trellis/spec/<package>/<layer>/index.md
```

Index files list the specific guideline docs to read when checking — the index
is a pointer, not the goal.

## Step 3: Select the Review Profile

Apply only unoverridden Trellis review requirements. An explicit no-agent choice uses the main session without changing the stored profile; direct edit never defaults into this matrix.

Read `Review level: <level>` from `prd.md` and the dispatch prompt. Accept only
`light`, `standard`, `reinforced`, `comprehensive`, or `strict`; missing or
invalid values use `standard` and must be reported. Execute exactly one round
of the selected profile per the review Skill's Profile Matrix — do not invent
rounds, do not waive blocking findings by lowering the profile.

## Step 4: Run Project-Defined Checks Only

Run only the affected static checks, tests, and project-defined builds explicitly
defined by the task PRD, `AGENTS.md`, or validation Specs. The command inventory is authoritative in AGENTS.md repository facts and
`.trellis/spec/shared/validation.md`; never invent undefined commands. Report each category
separately as `pass | fail | not run | not applicable` with reasons. Keep
user-confirmed target validation distinct from executable checks and never report
an unrun build, test, or target validation as passed.

## Step 5: Review Against the Change Set

Check layering, error handling, boundary conditions, and the risk categories
defined by project Specs: concurrency, resource lifetimes, platform/OS
contracts, and release compatibility. Trace each acceptance criterion to implementation or
validation evidence.

For retained, unoverridden Trellis execution plans only, verify there is no verification downgrade (direct edit does not run plan.py):

```bash
python ./.trellis/scripts/plan.py --task "<task path>" status
```

Renamed, dropped, or trivialized `required_checks` across plan revisions versus
the acceptance criteria in `prd.md` must be reported.

## Step 6: Handle Findings Within the Boundary

Classify each finding before writing:

- Simultaneously local, mechanical, small, determinate, and inside the current
  task scope → fix directly and record the fix plus its verification.
- Design/judgment, implementation-blocking, planning, or out-of-task-scope
  findings → report only, with location, severity, evidence, and routing
  (planning defects return to Phase 1; environment/permission blocks and
  out-of-scope findings are reported for the main session).
- Never dispatch or resume an Implement Agent, and never let fix ownership
  schedule an extra review round — review scheduling follows the selected
  profile and the evidence-invalidation rules in the review Skill.

After a fix, rerun only the affected checks. Report the full field set from the
review Skill's Report Contract and stop.
