# Finish Work

First apply Execution Method in workflow.md: the user's latest explicit instructions override Trellis workflow defaults and procedural constraints. Direct edit finishes with main-session affected checks and an accurate report; no automatic archive, journal, commit, or agents. A standalone request authorizes only the specified wrap-up portion, not restoration of Trellis. Related follow-ups retain partial overrides and existing task/approval records. The following steps apply only within an authorized, unoverridden Trellis wrap-up; archive only completed tasks, and never treat this command as commit permission.

Run the project-local `trellis-finish-work` Skill to wrap up this session.
Code commits belong to workflow Phase 3.4, not this command.

1. Run `python ./.trellis/scripts/get_context.py --mode record`.
2. Classify dirty paths. If any non-bookkeeping path belongs to the current
   task, stop and return to Phase 3.4; do not commit from this command.
3. Archive the current task with `task.py archive` when applicable.
4. Record the session with `add_session.py`; show the archive/journal diff.
5. Obtain fresh user approval before any bookkeeping commit. Never push.

`.opencode/skills/trellis-finish-work/SKILL.md` is authoritative for exact
commands, task selection, reporting, and approval boundaries.
