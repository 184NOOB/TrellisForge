# Continue Current Task

First apply Execution Method in workflow.md: the user's latest explicit instructions override Trellis workflow defaults and procedural constraints. Continue retains direct edit and partial overrides for related work; it never restores planning, agents, plan.py, or wrap-up from an old pointer. Direct edit continues in the main session with relevant Specs and affected checks. Explicit restoration requires comparing scope, contracts, acceptance criteria, and baseline with prior approval/review evidence; invalidate stale evidence, preserve records, and seek only actually missing authorization. Execute only the requested portion; the remaining route below is Trellis-only.

Resume the current task by following `.trellis/workflow.md` and the project
local Trellis Skills.

1. Run `python ./.trellis/scripts/get_context.py` and
   `python ./.trellis/scripts/get_context.py --mode phase`.
2. Route from the task status and artifact presence; do not infer a phase from
   memory.
3. Load the specific step with `--step <X.X> --platform opencode`.
4. Keep unoverridden required steps in order. `task.py start` still requires planning
   convergence and subsequent user approval.

This command is only a routing entry point; the workflow and Skills are
canonical.
