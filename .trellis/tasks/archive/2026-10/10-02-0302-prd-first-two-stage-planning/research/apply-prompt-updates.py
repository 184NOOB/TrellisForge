from pathlib import Path

ROOT = Path('templates/embedded-c-overlay')
RULE = "Stage A first: draft/review `prd.md`, use grill-me only for unresolved user-owned decisions, present the PRD summary, and obtain the user's explicit PRD lock before creating or materially updating `design.md` / `implement.md` (Stage B). Record the lock as a free-text decision in `prd.md`. Exception: an explicit request for full planning / design+implement, or a request resolving every user-owned decision, may waive the separate PRD confirmation; still draft/review the PRD, resolve any remaining user-owned decisions, and record which exception applied. Neither a PRD lock nor an exception authorizes implementation: present the complete final planning summary and wait for subsequent explicit approval before `task.py start`."
STATE = "In Stage A, record requirement convergence in free text but keep overall Planning Convergence pending and planning_ready unset/false. Only after all required artifacts and technical decisions converge in Stage B may the overall plan become ready. PRD-only tasks may use the PRD summary as the final summary, with one subsequent implementation approval. Preserve old artifacts without inventing historical approval; before new/material design edits, review the current PRD lock or exception basis. If requirements materially change, update the PRD, revisit its lock/exception basis, and obtain fresh approval of the revised final summary."

def write(path, text):
    path.write_text(text, encoding='utf-8', newline='\n')

def replace(text, old, new, count=1):
    assert text.count(old) == count, (old, text.count(old))
    return text.replace(old, new)

p = ROOT/'.trellis/workflow.md'
s = p.read_text(encoding='utf-8')
s = replace(s, 'then run Grill Me and write planning artifacts', 'then converge the PRD before design/implement (see Stage A/B and exceptions below)')
s = replace(s, '- Lightweight tasks may be PRD-only. Complex tasks must have `prd.md`, `design.md`, and `implement.md` before `task.py start`.', '- Lightweight tasks may be PRD-only. Complex tasks must have `prd.md`, `design.md`, and `implement.md` before `task.py start`.\n\n'+RULE+'\n\n'+STATE)
s = replace(s, '(`prd.md`; complex tasks also need `design.md` + `implement.md`)', '(`prd.md` first; complex design/implement follow the PRD lock or an applicable exception below)')
for block in ('planning', 'planning-inline'):
    end='[/workflow-state:'+block+']'
    s=replace(s,end,RULE+'\n'+STATE+'\n'+end)
s = replace(s, 'missing `design.md` / `implement.md` is valid for lightweight tasks and incomplete planning for complex tasks.', 'missing `design.md` / `implement.md` is valid for lightweight tasks and for complex tasks still in Stage A; complex tasks need them before final plan readiness and start. See the Stage A/B rule and exceptions in Planning Artifacts.')
s = replace(s, '- PRD-only is valid for lightweight tasks; complex tasks need `design.md` + `implement.md`.', '- PRD-only is valid for lightweight tasks; complex tasks need `design.md` + `implement.md`.\n- '+RULE+'\n- '+STATE)
s = replace(s, '- For complex tasks, produce `design.md` and `implement.md` before implementation starts', '- For complex tasks, produce `design.md` and `implement.md` before implementation starts, after the PRD lock or an applicable exception below')
anchor='Before the final summary, persist this exact convergence block in `prd.md`:'
s = replace(s, anchor, 'Two-stage planning protocol:\n\n'+RULE+'\n\nResearch (step 1.2) is optional and repeatable during PRD drafting; persist useful findings in `research/`. Do not introduce a mandatory research-first phase.\n\n'+STATE+'\n\n'+anchor)
anchor='For lightweight tasks, `prd.md` can be enough.'
s = replace(s, anchor, RULE+'\n\n'+STATE+'\n\n'+anchor)
s = replace(s, '| `design.md` exists (complex tasks) | ✅ |', '| Complex design/implement were created or materially updated after the PRD lock or an applicable recorded exception (see Stage A/B above) | ✅ |\n| `design.md` exists (complex tasks) | ✅ |')
write(p,s)

p=ROOT/'.opencode/skills/trellis-brainstorm/SKILL.md'
s=p.read_text(encoding='utf-8')
s=replace(s, '6. When no user-owned decision remains, create or update `design.md` and `implement.md` for complex tasks.\n7. Run the requirement convergence gate, then the PRD convergence pass.\n8. Present the final planning summary and stop. Do not run `task.py start` or edit product code in the same turn.\n9. Only a subsequent user message', '6. When no user-owned decision remains, converge the PRD and present its summary; stop for the explicit PRD lock unless an exception below applies. Record the lock or applicable exception in `prd.md`.\n7. Only then create or materially update `design.md` and `implement.md` for complex tasks (Stage B); resolve technical decisions.\n8. Run the requirement convergence gate, then the PRD convergence pass. Set overall readiness only after all required artifacts converge.\n9. Present the final planning summary and stop. Do not run `task.py start` or edit product code in the same turn.\n10. Only a subsequent user message')
s=replace(s, '## Question Rules', '## Stage A / Stage B\n\n'+RULE+'\n\n'+STATE+'\n\nResearch (step 1.2) may run as needed while drafting the PRD; persist useful findings in `research/`. It is not a mandatory prerequisite phase.\n\n## Question Rules')
s=replace(s, 'In that case, proceed directly to the final planning summary, which still requires a subsequent explicit approval.', 'In that case, the resolved-request exception may waive the separate PRD confirmation; record it in `prd.md`, finish any required Stage B artifacts, and present the final planning summary, which still requires a subsequent explicit approval.')
s=replace(s, 'Lightweight tasks may have only `prd.md`. Complex tasks must have `prd.md`, `design.md`, and `implement.md` before `task.py start`.', 'Lightweight tasks may have only `prd.md`. Complex tasks must have `prd.md`, `design.md`, and `implement.md` before `task.py start`. Design/implement follow the PRD lock or recorded exception under Stage A / Stage B; a complete final summary and fresh approval are still required.')
s=replace(s, '- Complex tasks have `design.md` and `implement.md`.', '- Complex tasks have `design.md` and `implement.md`.\n- Complex tasks record the current PRD lock or exception basis in `prd.md`; overall ready markers reflect complete artifacts and technical convergence, not just the Stage A PRD summary.')
write(p,s)

p=ROOT/'.agents/skills/__PROJECT_PREFIX__-trellis-grill-adapter/SKILL.md'
s=p.read_text(encoding='utf-8')
s=replace(s, '   persist it in `prd.md`; update `design.md` and `implement.md` when the\n   decision changes design or execution.', '   persist it in `prd.md`; only in Stage B, after the PRD lock or applicable\n   exception below, update `design.md` and `implement.md` when the decision\n   changes design or execution.')
s=replace(s, '## Phase Boundary', '## Stage A / Stage B\n\n'+RULE+'\n\n'+STATE+'\n\nAfter the decision inventory resolves the user-owned branches, follow this protocol before completing technical design and setting the final readiness markers in Planning Integration steps 7-9. Research remains optional during PRD drafting; persist useful findings in `research/`.\n\n## Phase Boundary')
s=replace(s, '3 already resolve the plan; proceed to the final planning summary instead.', '3 already resolve the plan; apply the resolved-request exception below, finish the required artifacts, and proceed to the final planning summary instead.')
# Decision ownership must not require technical design while Stage A is open.
s=replace(s, '   select a safe design when it is an engineering decision; ask the user only', '   select a safe design in Stage B when it is an engineering decision; ask the user only') if '   select a safe design when it is an engineering decision; ask the user only' in s else s
write(p,s)
write(ROOT/'.opencode/skills/__PROJECT_PREFIX__-trellis-grill-adapter/SKILL.md',s)

p=ROOT/'.opencode/commands/trellis/start.md'
s=p.read_text(encoding='utf-8')
s=replace(s, '  `implement.md`. `prd.md` must carry', '  `implement.md` before start, after the PRD lock or a recorded exception.\n  '+RULE+'\n  In Stage A, overall readiness stays pending; the following ready requirements\n  apply at final review, after required design/implement artifacts converge.\n  `prd.md` must carry')
write(p,s)

# Append the same policy inside existing return literals, preserving AST logic.
for f in ('.claude/hooks/session-start.py','.codex/hooks/session-start.py'):
    p=ROOT/f; s=p.read_text(encoding='utf-8')
    anchor="'under \"## Spec References\".'"
    assert s.count(anchor)==2
    import json
    s=s.replace(anchor,anchor+'\n            '+json.dumps(' '+RULE+' '+STATE))
    write(p,s)
p=ROOT/'.opencode/lib/session-utils.js'; s=p.read_text(encoding='utf-8')
anchor='under "## Spec References".`'
assert s.count(anchor)==2
s=s.replace(anchor,'under "## Spec References". '+(RULE+' '+STATE).replace('`','\\`')+'`')
write(p,s)
print('Updated eight template files; runtime logic unchanged')
