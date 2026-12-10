# 本任务变更归属

2026-10-24 用户批准实施。基线模板无 tracked 改动；其他未跟踪任务、历史临时目录及 Git Permission denied 警告不属本任务。原文件见 baseline/，SHA256 见 baseline-hashes.json。

允许19个模板文件，另允许本任务 research、execution-plan/audit 和报告。不修改根实现、安装器或发布资产。

最终审查修复补充：research新增compile_hook_syntax.py、recheck_installer.py及对应final-hook-syntax/final-installer-clean-cache日志、final-installer-recheck.json。语法编译输出固定在research/hook-syntax-cache。generated-hook-cache-evidence保存本任务先前py_compile生成的4个Hook缓存的字节备份（.bin）、原路径、SHA256与创建时间，核实归属后仅清理这4个精确文件；未清理其他既有缓存或目录。原fixed-installer.txt完整保留，以说明本任务验证过程曾污染失败原因及后续纠正。

final_evidence.py核对当前19模板哈希与diff范围、7个白名单漂移增量、缓存清理备份、安装器逐块裁决及报告/研究语法，更新fixed-check-results的当前安装器入口并保留历史记录。final-installer-initial-adjudication.json保留初次过严裁决；final-review-research-syntax.txt记录新增研究脚本语法检查。最终独立审查为independent-review-standard-round-2.md，原始blocking保留，修复后的主会话裁决位于final-report.md。

2026-10-25 补充归属：本任务research内拥有fixture生成/强度检查、真实Claude探测与逐项审批运行器、矩阵/同会话/受影响回归、证据索引/裁决/检查汇总脚本及其输出。入口为build_validation_fixture、verify_multimodule_fixture、run_host_probe、run_claude_behavior、run_behavior_matrix、run_behavior_followups、run_remaining_behavior、run_partial_regression、run_final_direct_regression、run_ordinary_final、inspect_behavior_evidence、adjudicate_behavior、verify_after_fixes、summarize_fixed_checks（均为.py），既有verify_consent/verify_routing_hints继续提供V0/V1。validation-results包含每轮prompt/JSONL/debug/权限/结果；validation-fixtures为逐结果before/after列表精确归属的合成夹具，均不发布。baseline目录和baseline日志保持实施前事实；旧审查/阻塞报告保留历史。最新入口：direct-edit-scenarios-2026-10-25.md、validation-results/v2-results.json、fixed-check-results.json与任务final-report.md。

- `templates/embedded-c-overlay/.trellis/workflow.md`
- `templates/embedded-c-overlay/.claude/hooks/session-start.py`
- `templates/embedded-c-overlay/.codex/hooks/session-start.py`
- `templates/embedded-c-overlay/.opencode/lib/session-utils.js`
- `templates/embedded-c-overlay/.opencode/commands/trellis/start.md`
- `templates/embedded-c-overlay/.opencode/skills/trellis-brainstorm/SKILL.md`
- `templates/embedded-c-overlay/AGENTS.md.template`
- `templates/embedded-c-overlay/.agents/skills/__PROJECT_PREFIX__-trellis-review/SKILL.md`
- `templates/embedded-c-overlay/.opencode/skills/__PROJECT_PREFIX__-trellis-review/SKILL.md`
- `templates/embedded-c-overlay/.agents/skills/__PROJECT_PREFIX__-trellis-grill-adapter/SKILL.md`
- `templates/embedded-c-overlay/.opencode/skills/__PROJECT_PREFIX__-trellis-grill-adapter/SKILL.md`
- `templates/embedded-c-overlay/.agents/skills/trellis-finish-work/SKILL.md`
- `templates/embedded-c-overlay/.opencode/skills/trellis-finish-work/SKILL.md`
- `templates/embedded-c-overlay/.opencode/skills/trellis-check/SKILL.md`
- `templates/embedded-c-overlay/.codex/hooks/inject-workflow-state.py`
- `templates/embedded-c-overlay/.claude/hooks/inject-workflow-state.py`
- `templates/embedded-c-overlay/.opencode/skills/trellis-before-dev/SKILL.md`
- `templates/embedded-c-overlay/.opencode/commands/trellis/continue.md`
- `templates/embedded-c-overlay/.opencode/commands/trellis/finish-work.md`
