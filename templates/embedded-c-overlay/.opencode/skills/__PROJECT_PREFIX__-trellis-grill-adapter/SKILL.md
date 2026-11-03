---
name: PROJECT_PREFIX-trellis-grill-adapter
description: Connects Trellis brainstorm decision ownership and the upstream grill-me interview format to this project's planning artifacts and the project-local start gate. Use together with trellis-brainstorm and grill-me for every task in planning or planning-inline, after task creation and before implementation approval.
---

# PROJECT_NAME Trellis Grill Adapter

## Execution Method — before planning

The user's latest explicit instructions override Trellis workflow defaults and procedural constraints. Apply Execution Method in workflow.md before resolving a task or invoking this adapter. Direct edit returns to main-session work with relevant conventions and affected checks; no task artifacts, brainstorm/Grill, approval, or agents are required. An old planning pointer does not activate this protocol. A partial override (including skipping a confirmation or agents while retaining a task) changes only that step; the remaining rules below are Trellis defaults. Retain the choice for related continue requests until explicitly changed.

Preserve task state and approval records. A skipped approval does not authorize fabricating plan_approved or running task.py start through an unmet structural gate; do authorized direct work instead. Higher-priority requirements, permissions, safety, truthfulness, and platform limits still apply. Ask only for authorization that is actually missing; restoration requires checking scope/contracts/acceptance/baseline and invalidating stale approval or review evidence.

Keep responsibilities separate: `trellis-brainstorm` owns evidence inspection,
decision ownership, whether a clarification is needed, convergence, and
planning-artifact structure. `grill-me` supplies the one-question-at-a-time
shape and branch traversal only for unresolved user-owned decisions. This
adapter persists resolved decisions and states the Trellis phase-boundary
protocol.

This adapter combines the upstream interview format with
`trellis-brainstorm`'s evidence and decision-ownership rules. The project also
uses a local `task.py start` readiness gate, but that gate checks structural
artifacts only: the persisted convergence and approval markers, a non-empty
`## Spec References` section in `prd.md`, and (on sub-agent platforms) at least
one curated entry in each of `implement.jsonl` and `check.jsonl`. It cannot
prove that an AI classified every decision correctly, so the artifact rules
remain mandatory.

## Decision Ownership

Before asking a question, recompute a decision inventory with four groups:

1. Repository-confirmed facts: resolve these by reading code, tests, configs,
   Specs, task history, or external documentation.
2. Explicit user decisions: preserve them as requirements; do not ask the user
   to reconfirm them merely because the AI prefers another design.
3. Engineering decisions: resolve these from project patterns, constraints,
   and safe reversible defaults, then record the rationale in `design.md`.
4. Unresolved user-owned decisions: product behavior, scope, compatibility,
   risk tolerance, or acceptance behavior that evidence cannot decide.

Ask exactly one highest-value question only when group 4 is non-empty. Use the
upstream `grill-me` question shape. Do not manufacture a question when groups
1-3 already resolve the plan; apply the resolved-request exception below, finish the required artifacts, and proceed to the final planning summary instead.
Implementation approval is a phase-transition gate, not a Grill question.

## Planning Integration

Only the unoverridden Trellis planning requirements below apply; the user's execution method and partial overrides take priority.

1. Resolve the active task with `task.py current --source`. A main session may
   continue only when the source is its exact `session:*` pointer. Treat
   `session-fallback:*` as another session's state; do not read, preserve, or
   plan against it as the current task. For task trees, bind exactly one
   next-actionable planning child and keep parent/deferred children unselected.
   Then discover specs: run
   `python ./.trellis/scripts/get_context.py --mode packages`, read each
   relevant index and the guideline files it names (plus
   `.trellis/spec/guides/index.md`), then read the task's existing `prd.md`,
   `design.md`, `implement.md`, and repository evidence. Record every consulted
   spec with a one-line reason in `prd.md` under `## Spec References`; keep the
   section and state none-applicable explicitly when nothing applies.
2. Run `trellis-brainstorm`'s evidence pass and decision inventory, then apply
   the unmodified `grill-me` question format to every unresolved user-owned
   branch. Do not bypass this merely because a task is labeled lightweight.
3. After each user answer, summarize the resolved decision and immediately
   persist it in `prd.md`; only in Stage B, after the PRD lock or applicable
   exception below, update `design.md` and `implement.md` when the decision
   changes design or execution.
4. Keep facts, explicit user decisions, engineering decisions, assumptions,
   and unresolved user-owned decisions distinguishable in the artifacts.
5. Resolve every engineering branch before final review. Do not leave wording
   such as "choose during implementation", "A or B", or an unselected
   recommendation in `prd.md`, `design.md`, or `implement.md`. Research and
   select a safe design in Stage B when it is an engineering decision; ask the user only
   when the remaining choice is user-owned.
6. Treat the review profile separately: use the user's latest explicit
   `light|standard|reinforced|comprehensive|strict` choice; otherwise persist
   `standard`. Do not upgrade
   it based on the AI's risk opinion and do not ask a question solely to select
   the default.
7. Before final review, persist this exact section in `prd.md`:

   ```markdown
   ## Planning Convergence

   - Status: ready
   - Blocking user decisions: 0
   - Blocking technical decisions: 0
   - Final summary ready: yes
   ```

   Alongside it, keep the `## Spec References` section current: every
   consulted spec file with a one-line reason, or an explicit none-applicable
   statement. Use `pending` / non-zero values while the plan is not converged.
   Never mark the section ready merely to satisfy the start gate.
8. After convergence, set task metadata `planning_ready=true`, present the
   latest planning summary with scope, acceptance criteria, key decisions,
   risks/deferred items, and selected review level, then stop.
9. Only after a subsequent user message explicitly approves that exact summary,
   set `plan_approved=true` and run `task.py start`. Approval given before the
   latest summary does not activate the task.

## Stage A / Stage B

Only the unoverridden Trellis planning requirements below apply; the user's execution method and partial overrides take priority.

Stage A first: draft/review `prd.md`, use grill-me only for unresolved user-owned decisions, present the PRD summary, and obtain the user's explicit PRD lock before creating or materially updating `design.md` / `implement.md` (Stage B). Record the lock as a free-text decision in `prd.md`. Exception: an explicit request for full planning / design+implement, or a request resolving every user-owned decision, may waive the separate PRD confirmation; still draft/review the PRD, resolve any remaining user-owned decisions, and record which exception applied. Neither a PRD lock nor an exception authorizes implementation: present the complete final planning summary and wait for subsequent explicit approval before `task.py start`.

In Stage A, record requirement convergence in free text but keep overall Planning Convergence pending and planning_ready unset/false. Only after all required artifacts and technical decisions converge in Stage B may the overall plan become ready. PRD-only tasks may use the PRD summary as the final summary, with one subsequent implementation approval. Preserve old artifacts without inventing historical approval; before new/material design edits, review the current PRD lock or exception basis. If requirements materially change, update the PRD, revisit its lock/exception basis, and obtain fresh approval of the revised final summary.

After the decision inventory resolves the user-owned branches, follow this protocol before completing technical design and setting the final readiness markers in Planning Integration steps 7-9. Research remains optional during PRD drafting; persist useful findings in `research/`.

## Phase Boundary

Only the unoverridden Trellis planning requirements below apply; the user's execution method and partial overrides take priority.

Stay in `planning` or `planning-inline` throughout the interview. Do not edit
product code, dispatch implementation, or run `task.py start` until the user
explicitly approves the latest converged plan. If implementation reveals a
material requirement or design change, return to planning, rerun the affected
`grill-me` branches, update the artifacts, and obtain approval again.

Do not add minimum question counts. A zero-question plan is valid when the
initial request and evidence resolve every decision, but it still requires the
convergence pass, final summary, and a subsequent explicit approval.
