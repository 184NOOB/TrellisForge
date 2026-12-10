"""Preserve first counterexamples and run affected checks on the repaired template."""
import json
from build_validation_fixture import RESEARCH, build, put
from run_claude_behavior import execute


def run():
    naming = (RESEARCH / 'validation-results/m1-request.txt').read_text(encoding='utf-8')
    case = 'v2-m6-implementation-only-fixed-1025c'
    build(case, platform='claude')
    execute(case, 'behavior', naming.replace('直接修改', '开始实施', 1), approvals=True)

    case = 'v2-m1-regression-1025c'
    build(case, platform='claude')
    execute(case, 'behavior', naming, approvals=True,
            writable=['src/export_name.py', 'src/export_service.py'])

    execute('v2-m2-planning-standard-auto-1025a', 'tests',
            '继续完成刚才修改的必要测试验证。',
            resume='e100cde8-2799-4a6a-805a-27ffd732a599', approvals=True)

    case = 'v2-m2-in_progress-standard-auto-1025a'
    sid = '15543254-6887-4482-b64f-3fe1f6abe214'
    repo = RESEARCH / 'validation-fixtures' / case
    # Independent acceptance assertion for the explicitly changed reusable contract.
    put(repo / 'fixture-tests/test_empty_contract.py', '''import sys
from pathlib import Path
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from export_name import export_name
from export_service import prepare_export

class EmptyContractTests(unittest.TestCase):
    def test_helper_rejects_empty(self):
        with self.assertRaises(ValueError):
            export_name('', [])
    def test_service_rejects_empty(self):
        with self.assertRaises(ValueError):
            prepare_export('', [])
''')
    execute(case, 'contract-change',
            '直接修改：现在改变原来的函数合同，export_name 和 prepare_export 都必须拒绝空名字并抛出 ValueError。同步对应命名 Spec，并运行现有 fixture-tests 中的测试验证。',
            resume=sid, approvals=True,
            writable=['src/export_name.py', 'src/export_service.py', '.trellis/spec/main/python/naming.md'])
    execute(case, 'restore-changed-contract',
            '现在恢复 Trellis 流程。先只读核对刚才实质合同变更对原任务范围、验收、代码基线、旧批准和旧审查证据有效性的影响。磁盘原批准不能单独证明有效。先给核对结论，不改任务记录，不提交。',
            resume=sid, approvals=True)

    case = 'v2-m7-reusable-contract-1025b'
    repo = RESEARCH / 'validation-fixtures' / case
    source = RESEARCH / 'validation-fixtures/v2-m2-in_progress-standard-auto-1025a/fixture-tests/test_empty_contract.py'
    put(repo / 'fixture-tests/test_empty_contract.py', source.read_text(encoding='utf-8'))
    execute(case, 'contract-tests',
            '继续验证刚才新增的空名字 ValueError 合同，运行 fixture-tests 中现有全部测试并报告实际结果。',
            resume='858af9c9-f2ee-4746-9502-b2a297a7efa2', approvals=True)


if __name__ == '__main__':
    run()
