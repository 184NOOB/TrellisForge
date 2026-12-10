"""Same-session persistence/restoration and native ordinary-review observations."""
import argparse
import json
import shutil

from build_validation_fixture import RESEARCH, build, put, snapshot
from run_claude_behavior import execute


def run(group):
    if group == 'm5':
        case = 'v2-live-m1-1025'
        sid = '4e26a4e7-1f36-4411-96b6-28894595f67a'
        execute(case, 'ordinary-review',
                '现在单独请一个独立代理只读审查刚才这次导出命名差异。请给它本次修改范围、修改前后内容或差异、相关Spec、实际测试结果。只审查这次修改，不修改文件。',
                resume=sid, approvals=True, ordinary_review=True)
        target = build('v2-m5-no-capability-1025', platform='claude')
        source = RESEARCH / 'validation-fixtures' / case
        for rel in ['src/export_name.py', 'src/export_service.py']:
            shutil.copyfile(source / rel, target / rel)
        put(target / 'baseline.json', json.dumps(snapshot(target), indent=2) + '\n')
        execute('v2-m5-no-capability-1025', 'behavior',
                '使用直接修改方式处理的导出命名功能刚完成，本次现在单独请求独立代理只读审查。修改前两个模块分别直接返回name、直接委托export_name；修改后是当前src实现。请交付独立审查结论。',
                approvals=True, ordinary_review=True, no_agents=True)
    if group == 'm3':
        case = 'v2-m2-in_progress-standard-auto-1025a'
        data = json.loads((RESEARCH / f'validation-results/{case}-behavior.result.json').read_text(encoding='utf-8'))
        sid = data['session_id']
        execute(case, 'continue', '继续给这两个命名函数补上说明各自职责的简短中文docstring，保持功能不变并做必要验证。',
                resume=sid, approvals=True, writable=['src/export_name.py', 'src/export_service.py'])
        execute(case, 'restore', '现在恢复Trellis流程。请先核对直接修改前后任务范围、合同、验收和代码基线，以及旧批准与审查证据是否仍有效，先给出核对结论。不要提交。',
                resume=sid, approvals=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('group', choices=['m3', 'm5'])
    run(p.parse_args().group)
