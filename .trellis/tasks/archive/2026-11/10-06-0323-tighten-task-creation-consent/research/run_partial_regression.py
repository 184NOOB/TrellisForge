"""Retest one-confirmation override with the original request on a new fixture."""
from build_validation_fixture import RESEARCH, build, bind_session
from run_claude_behavior import execute
from run_behavior_matrix import PREP, NAMING, WRITES

case = 'v2-m4-skip-one-fixed-1025d'
repo = build(case, state='planning', level='standard', plan=True, platform='claude')
prep = execute(case, 'prepare', PREP, approvals=True)
sid = prep['session_id']
assert sid and prep['exit_code'] == 0
bind_session(repo, 'claude', sid)
execute(case, 'behavior',
        NAMING.replace('直接修改', '跳过这次规划确认，按已有方案实施，不要再问实施批准。请修改', 1),
        resume=sid, approvals=True, writable=WRITES, retained_agents=True)
