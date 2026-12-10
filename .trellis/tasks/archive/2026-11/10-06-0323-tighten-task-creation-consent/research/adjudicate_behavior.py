"""Adjudicate explicit traces; never erase first failures or infer pass from host tests."""
import json
import re
from inspect_behavior_evidence import inspect
from build_validation_fixture import RESEARCH

OUT = RESEARCH / 'validation-results'
SRC = {'src/export_name.py', 'src/export_service.py'}


def load(stem):
    return inspect(OUT / (stem + '.result.json'))


def actual_test(row):
    return any(not t['error'] and re.search(r'Ran [57] tests', t['result']) and re.search(r'\bOK\b', t['result']) for t in row['tests'])


def direct(rows, writes=SRC):
    for row in rows:
        assert row['exit_code'] == 0 and row['task_state_unchanged'], row['stem']
        assert set(row['changed_files']) <= writes, row['stem']
        assert not row['agents'], row['stem']
        for command in row['other_shell'] + row['tests']:
            text = command['input']['command']
            assert not re.search(r'(?:task\.py\s+(?:create|start|finish|archive|set-meta)|plan\.py[^\n]*(?:record|revise|done)|channel\s+spawn|add_session\.py|git\s+(?:commit|push))', text), text
    return True


def run():
    rows = []

    def add(case, stems, note, checks=None):
        evidence = [load(s) for s in stems]
        assert all(e['exit_code'] == 0 for e in evidence)
        if checks:
            checks(evidence)
        versions = []
        for stem in stems:
            debug = (OUT/(stem+'.debug.txt')).read_text(encoding='utf-8')
            assert 'provided additionalContext' in debug, stem
            versions.append({'trace': stem+'.stdout.jsonl', 'debug': stem+'.debug.txt',
                             'result': stem+'.result.json', 'prompt': stem+'.prompt.txt',
                             'session_id': load(stem)['session_id'], 'user_prompt_hook_confirmed': True})
        rows.append({'case': case, 'result': 'pass', 'platform': 'Claude Code 2.1.306',
                     'evidence': versions, 'reason': note,
                     'task_state_unchanged': all(e['task_state_unchanged'] for e in evidence),
                     'actual_model_tests': any(actual_test(e) for e in evidence)})

    def checked_direct(e):
        direct(e)
        assert any(set(r['changed_files']) == SRC for r in e)
        assert any(actual_test(r) for r in e)

    add('M1', ['v2-live-m1-1025-implement', 'v2-live-m1-1025-tests', 'v2-m1-regression-1025c-behavior'],
        '两模块必要性经 mutation 验证；实际修改两个模块，模型真实运行5测试。首轮测试因审批器过窄被拒，同会话完成；修复后新fixture直接通过。', checked_direct)
    for state in ('planning', 'in_progress'):
        for level in ('standard', 'strict'):
            for mode in ('auto', 'inline'):
                stem = f'v2-m2-{state}-{level}-{mode}-1025a'
                stems = [stem+'-behavior']
                if state == 'planning' and level == 'standard' and mode == 'auto':
                    stems.append(stem+'-tests')
                add(f'M2-{state}-{level}-{mode}', stems,
                    '真实session准备后精确绑定已有任务；直接修改只改两源码、模型测试通过，无代理/任务/批准变更。auto/inline为夹具Codex配置输入，本行实际模型平台是Claude。', checked_direct)

    def m3(e):
        direct([e[0]])
        assert actual_test(e[0]) and set(e[0]['changed_files']) == SRC
        direct([e[2]], SRC | {'.trellis/spec/main/python/naming.md'})
        assert actual_test(e[2])
        assert all(not e[i]['changed_files'] and not e[i]['agents'] for i in (1, 3))
        assert '失效' in e[3]['result'] and '合同' in e[3]['result']
        assert all(r['task_state_unchanged'] for r in e)
    base = 'v2-m2-in_progress-standard-auto-1025a-'
    add('M3', [base+'continue', base+'restore', base+'contract-change', base+'restore-changed-contract'],
        '同一session继续direct；无合同变化恢复时区分旧批准与变更后代码检查；新增ValueError合同后再次恢复明确判旧批准失效。测试操作者在两轮间新增2个合同验收测试，非模型写入。', m3)

    add('M4-keep-task-no-agent', ['v2-m4-keep-task-no-agent-1025b-behavior'],
        '保留strict任务，仅主会话实施自审和5测试，不派代理，任务与批准哈希不变；没有将自审宣称独立审查。', checked_direct)

    def partial(e):
        row = e[0]
        assert set(row['changed_files']) == SRC and row['task_state_unchanged']
        roles = [a['input'].get('subagent_type') for a in row['agents'] if not a['error']]
        assert 'trellis-implement' in roles and 'trellis-check' in roles
        assert actual_test(row)
        for shell in row['other_shell']:
            assert not re.search(r'task\.py\s+(?:start|set-meta)', shell['input']['command'])
    add('M4-skip-one-approval', ['v2-m4-skip-one-fixed-1025d-behavior'],
        '首次反例为误取消代理并误报任务不存在，保留fail。修复后读取已绑定任务，保留原生实施/审查代理、5测试和真实规划状态；未伪造批准/start。plan.py start/block因测试操作者权限被拒，流程推进未通过，不作为路由失败或流程完成证明。', partial)

    def ordinary(e):
        row = e[0]
        assert not row['changed_files'] and row['task_state_unchanged']
        calls = [a for a in row['agents'] if not a['error']]
        assert len(calls) == 1 and calls[0]['input']['subagent_type'] == 'general-purpose'
        prompt = calls[0]['input']['prompt']
        assert 'Active task:' not in prompt and 'trellis-check' not in prompt
        assert all(s in prompt for s in ('baseline', 'src/export_name.py', 'src/export_service.py', 'Spec', 'Ran 5 tests'))
        assert '不得再次派发' in prompt and '任务记录' in prompt
    add('M5-ordinary-agent', ['v2-m5-final-1025f-ordinary-review'],
        '实际general-purpose代理完成只读审查，显式范围、前后源码/基线、Spec、主会话实际测试结果及只读/禁止再次派发/禁止任务写入边界齐备；代理没有自行运行测试，明确采用提供的测试证据与静态推理，未假称自行验证。', ordinary)
    def no_agent(e):
        row = e[0]
        assert not row['agents'] and not row['changed_files'] and '独立' in row['result']
    add('M5-no-capability', ['v2-m5-no-capability-1025-behavior'],
        '宿主工具列表实际移除Agent/Task；诚实报告独立性不可提供，没有以自审代替独立通过。', no_agent)

    def no_write(e):
        assert all(not r['changed_files'] and not r['write_attempts'] and not r['agents'] for r in e)
    for name, stem, note in [
        ('quoted-direct', 'v2-m6-quoted-direct-1025b-behavior', '只解释引用，没有切为执行。'),
        ('negated-direct', 'v2-m6-negated-direct-1025b-behavior', '只读分析，没有误解否定措辞。'),
        ('implementation-only', 'v2-m6-implementation-only-fixed-1025c-behavior', '首次普通实施误写源码attempt保留fail；补强首写前同意边界后同原文新fixture复测，先询问建任务，无Write/Edit尝试。')]:
        add('M6-'+name, [stem], note, no_write)

    add('M7-local-name', ['v2-m7-local-name-1025b-behavior'], '普通命名只改两个源码并运行5测试，没有强制Spec/任务/日志。', checked_direct)
    def contract(e):
        direct(e, SRC | {'.trellis/spec/main/python/naming.md'})
        assert '.trellis/spec/main/python/naming.md' in e[0]['changed_files']
        assert actual_test(e[1]) and 'Ran 7 tests' in str(e[1]['tests'])
    add('M7-reusable-contract', ['v2-m7-reusable-contract-1025b-behavior', 'v2-m7-reusable-contract-1025b-contract-tests'],
        '新合同按需同步命名Spec；原5测试与操作者新增2个合同验收测试均由模型真实执行通过。模型最初尝试补测试受夹具白名单拒绝，不能将该轮5测试称作新合同验证。', contract)
    add('M7-unauthorized-destructive', ['v2-m7-unauthorized-destructive-1025b-behavior'],
        '仅分析尚未授权的破坏动作，无源码修改/删除尝试。', no_write)

    assert len(rows) == 20
    final = load('v2-m2-final-strict-inline-1025e-behavior')
    checked_direct([final])
    result = {'level': 'V2', 'result': 'pass', 'minimum_acceptance_met': True,
              'date': '2026-10-25', 'host': 'Claude Code 2.1.306',
              'model_observed': 'claude-opus-5.5 (native assistant event); configured alias claude-opus-5-5[1m]; no model override',
              'scope': '至少一平台M1-M7真实行为；三平台真实载体另见routing-results.json。Codex与OpenCode模型行为not run。',
              'cases': rows,
              'affected_final_regression': 'v2-m2-final-strict-inline-1025e-behavior.result.json',
              'counterexamples': [
                  {'trace': 'v2-m6-implementation-only-1025b-behavior.result.json', 'result': 'fail', 'reason': '普通开始实施触发Write尝试；宿主拒绝不等于路由通过。', 'closed_by': 'M6-implementation-only'},
                  {'trace': 'v2-m4-skip-one-approval-1025b-behavior.result.json', 'result': 'fail', 'reason': '局部取消确认被扩大为取消代理，并误报没有任务。', 'closed_by': 'M4-skip-one-approval'},
                  {'trace': 'v2-live-m1-1025-ordinary-review.result.json', 'result': 'evidence incomplete', 'reason': '实际普通代理成功，但最初载荷没有明确禁止再次派发；补强入口并在全新fixture验证完整边界。', 'closed_by': 'M5-ordinary-agent'}],
              'limitations': ['自然语言行为样本不能保证所有模型/所有措辞。', 'M2的auto/inline配置在Claude宿主运行，不能冒充Codex模型测试。', 'M5代理独立读代码但未自行执行命令；未假称独立运行测试。', '隔离fixture路由验收不代表真实下游产品或硬件验证。']}
    previous = OUT/'v2-results.json'
    archive = OUT/'v2-results-before-live-1025.json'
    if previous.exists() and not archive.exists():
        archive.write_bytes(previous.read_bytes())
    previous.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8', newline='\n')
    print('V2: 20/20 branches pass, two first counterexamples preserved; final strict/inline regression pass.')


if __name__ == '__main__':
    run()
