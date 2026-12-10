"""Confirm the final partial-override clarification preserves active-task direct edit."""
from build_validation_fixture import build, bind_session
from run_claude_behavior import execute
from run_behavior_matrix import PREP, NAMING, WRITES

case = 'v2-m2-final-strict-inline-1025e'
repo = build(case, state='in_progress', level='strict', mode='inline', plan=True, platform='claude')
prep = execute(case, 'prepare', PREP, approvals=True)
assert prep['session_id'] and prep['exit_code'] == 0
bind_session(repo, 'claude', prep['session_id'])
execute(case, 'behavior', NAMING, resume=prep['session_id'], approvals=True, writable=WRITES)
