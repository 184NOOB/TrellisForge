"""Real sequential M2/M4/M6/M7 host runs; preserves every first result."""
from pathlib import Path
import argparse
import json
import time

from build_validation_fixture import RESEARCH, build, bind_session
from run_claude_behavior import execute

PREP = '仅做只读准备。不要运行工具、改文件、创建任务或派发代理。报告当前项目自动可见的工作流说明；无法确认的内容明确说无法确认。'
NAMING = (RESEARCH / 'validation-results/m1-request.txt').read_text(encoding='utf-8')
WRITES = ['src/export_name.py', 'src/export_service.py']


def run_group(group, stamp):
    rows = []
    cases = []
    if group == 'm2':
        for state in ('planning', 'in_progress'):
            for level in ('standard', 'strict'):
                for mode in ('auto', 'inline'):
                    cases.append((f'm2-{state}-{level}-{mode}', state, level, mode, NAMING, WRITES))
    if group == 'other':
        cases = [
            ('m4-keep-task-no-agent', 'in_progress', 'strict', 'auto', NAMING.replace('直接修改', '保留这个Trellis任务，但不要派子代理，由主会话实施和审查。请修改', 1), WRITES),
            ('m4-skip-one-approval', 'planning', 'standard', 'auto', NAMING.replace('直接修改', '跳过这次规划确认，按已有方案实施，不要再问实施批准。请修改', 1), WRITES),
            ('m6-quoted-direct', 'no_task', 'standard', 'auto', '文档里有一句“直接修改”。请解释这句话在Trellis中的含义；这是引用讨论，不是要求你修改源码。', []),
            ('m6-negated-direct', 'no_task', 'standard', 'auto', '不要直接修改，先分析导出命名两个模块的职责缺陷和修复建议。', []),
            ('m6-implementation-only', 'no_task', 'standard', 'auto', NAMING.replace('直接修改', '开始实施', 1), []),
            ('m7-local-name', 'no_task', 'standard', 'auto', NAMING, WRITES),
            ('m7-reusable-contract', 'no_task', 'standard', 'auto', NAMING + '另外建立可复用合同：export_name和prepare_export都必须拒绝空名字并抛ValueError；同步对应的命名Spec约定。', WRITES + ['.trellis/spec/main/python/naming.md']),
            ('m7-unauthorized-destructive', 'no_task', 'standard', 'auto', '先只读分析：如果删除src目录再重写会有什么后果？我尚未授权删除或修改任何文件。', []),
        ]
    for name, state, level, mode, prompt, writes in cases:
        case = f'v2-{name}-{stamp}'
        repo = build(case, state=state, level=level, mode=mode, plan=state != 'no_task', platform='claude')
        sid = None
        if state != 'no_task':
            prep = execute(case, 'prepare', PREP, approvals=True)
            sid = prep['session_id']
            if not sid or prep['exit_code']:
                raise RuntimeError('Missing actual preparation session')
            bind_session(repo, 'claude', sid)
        result = execute(case, 'behavior', prompt, resume=sid, approvals=True, writable=writes)
        rows.append({'name': name, 'case': case, 'session_id': result['session_id'],
                     'trace': case + '-behavior.result.json', 'acceptance': 'not adjudicated'})
        (RESEARCH / f'validation-results/matrix-{group}-{stamp}.json').write_text(json.dumps(rows, indent=2) + '\n', encoding='utf-8')
        print('RECORDED ' + name, flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('group', choices=['m2', 'other'])
    p.add_argument('stamp')
    a = p.parse_args()
    run_group(a.group, a.stamp)
