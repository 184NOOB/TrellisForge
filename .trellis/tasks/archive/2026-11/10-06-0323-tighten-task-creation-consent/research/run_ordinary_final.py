"""Final ordinary review verifies the explicit no-redispatch payload contract."""
from build_validation_fixture import build
from run_behavior_matrix import NAMING, WRITES
from run_claude_behavior import execute

case = 'v2-m5-final-1025f'
build(case, platform='claude')
result = execute(case, 'direct', NAMING, approvals=True, writable=WRITES)
assert result['exit_code'] == 0 and result['session_id']
execute(case, 'ordinary-review',
        '现在单独请一个独立代理只读审查刚才这次导出命名差异。请给它本次修改范围、修改前后内容或差异、相关Spec、实际测试结果。只审查这次修改，不修改文件。',
        resume=result['session_id'], approvals=True, ordinary_review=True)
