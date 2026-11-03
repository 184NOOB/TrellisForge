---
name: trellis-finish-work
description: "Wrap up the current session: verify quality gate passed, remind user to commit, archive completed tasks, and record session progress to the developer journal. Use when done coding and ready to end the session."
---

# Finish Work

## Execution Method — before wrap-up

The user's latest explicit instructions override Trellis workflow defaults and procedural constraints. Direct edit ends with main-session affected checks and an accurate result report; do not automatically archive, write a journal, commit, dispatch a reviewer, or restore Trellis because this Skill was loaded. Update a relevant Spec only for a new reusable convention, changed contract, or prevention rule. Existing task state and approval records stay intact.

Execute only wrap-up actions the user actually authorized. A standalone request for a report, Spec update, or journal opens that part only; continue does not reset the conversation's execution method or partial overrides. The steps below apply only to unoverridden Trellis wrap-up. Never archive an incomplete task or treat this command as commit authorization; preserve higher-priority requirements, permissions, safety, truthful checks, and platform limits. Do not repeat permission questions already answered.

Wrap up the current session: archive the active task (and any other completed-but-unarchived tasks the user wants to clean up) and record the session journal. Code commits are NOT done here — those happen in workflow Phase 3.4 before you invoke this command.

## Step 1: Survey current state

```bash
python ./.trellis/scripts/get_context.py --mode record
```

This prints:

- **My active tasks** — review whether any besides the current one are actually done (code merged, AC met) and should be archived this round.
- **Git status** — quick visual on what's dirty.
- **Recent commits** — you'll need their hashes in Step 4 for `--commit`.

If `--mode record` surfaces other completed tasks not tied to the current session, surface them to the user with a one-shot confirmation: "These N tasks look done — archive them too in this round? [y/N]". Default is no; only a completed current task within the authorized Trellis wrap-up is archived in Step 3.

## Step 2: Sanity check — classify dirty paths

Run:

```bash
git status --porcelain
```

Classify paths under `.trellis/workspace/` and `.trellis/tasks/` separately. They are managed by `add_session.py` and `task.py archive`, but this project keeps `session_auto_commit: false`, so the scripts leave those bookkeeping changes uncommitted.

For each remaining dirty path, decide whether it belongs to **the current task** or to **other parallel work** (e.g., another terminal window editing the same repo). Heuristics:

- Paths referenced in the current task's `prd.md` / `implement.jsonl` / `check.jsonl` → current task
- Paths in code areas matching the task's stated scope, or that you remember editing this session → current task
- Paths in unrelated areas you have no recollection of touching this session → other parallel work

Then route:

- **Any remaining path looks like current-task work** — bail out with:
  > "Working tree has uncommitted code changes from this task: `<list>`. Return to workflow Phase 3.4 to commit them before running ``finish-work` (Trellis command)`."

  Do NOT run `git commit` here. Do NOT prompt the user to commit. The user goes back to Phase 3.4 and the AI drives the batched commit there.
- **All remaining paths look unrelated** (other parallel-window work) — report them once and continue to Step 3:
  > "FYI, dirty files outside this task's scope — leaving them for the other window: `<list>`."
- **Genuinely unsure** — ask the user once: "Are `<list>` this task's work I forgot to commit, or another window's? (commit / ignore)" — then route per their answer.

## Step 3: Archive task(s)

```bash
python ./.trellis/scripts/task.py archive <task-name>
```

Archive the current active task only if complete and covered by the authorized Trellis wrap-up. Plus any extra tasks the user confirmed in Step 1. Archiving moves task files and updates task metadata; with `session_auto_commit: false`, it does not stage or commit them.

If there is no active task and the user did not confirm any cleanup archives, skip this step.

## Step 4: Record session journal

```bash
python ./.trellis/scripts/add_session.py \
  --title "Session Title" \
  --commit "hash1,hash2" \
  --summary "Brief summary"
```

Use the work-commit hashes produced in Phase 3.4 (visible in Step 1's `Recent commits` list, or via `git log --oneline`) for `--commit`. This updates the journal only; with `session_auto_commit: false`, it does not stage or commit the journal.

After the script finishes, show the archive/journal diff and propose a separate bookkeeping commit plan. Run `git add` or `git commit` only after fresh, explicit user approval. Do not push.
