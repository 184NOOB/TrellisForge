# Trellis 维护合同

本文件保护项目级 Trellis 定制不被上游更新意外覆盖。它是通用模板，不能替代
目标仓库自己的 `AGENTS.md` 或产品 Spec。

## 更新前

1. 确认目标仓库 Git 工作区状态并保存当前差异。
2. 从目标 Forge 版本的发布根运行 `tools/update-embedded-c-overlay.ps1 -TargetRoot <项目根>` 预检，检查冲突报告及备份范围后加 `-Apply`。
3. Forge 1.4 随包提供基于 Trellis 0.6.10 的运行时。目标工程使用 `python .trellis/bin/trellis`，后续上游基线随 Forge 版本交付。

## 受保护的项目定制

- `.trellis/workflow.md`
- `.trellis/agents/`
- `.trellis/scripts/common/planning_gate.py` 及其任务/会话隔离依赖和测试
- `.trellis/spec/shared/` 中的项目维护与验证合同
- `.agents/skills/` 项目级 Skill，特别是定制 `trellis-finish-work`
- `.claude/` 和 `.codex/` 的项目代理、Hook 与平台配置
- 根 `AGENTS.md` 的 Trellis 管理块及项目规则

不得复制或覆盖 `.trellis/tasks/`、`.trellis/workspace/`、`.trellis/.runtime/`
或 `.trellis/.template-hashes.json` 等目标仓库运行状态。

## 更新后

重新检查规划门禁、会话隔离、Grill Me/adapter、审查 profile、auto/inline 派发、
上下文注入、禁止自动提交和未跟踪任务审查。至少运行：

```powershell
python -B ./.trellis/scripts/tests/test_planning_gate.py
python -B ./.trellis/scripts/tests/test_active_task_session_isolation.py
$hooks = @(Get-ChildItem .claude/hooks,.codex/hooks -File -Filter *.py | ForEach-Object { $_.FullName })
python -m py_compile $hooks
git diff --check
```

最后创建一个小型文档任务做规划、审批、`task.py start`、代理派发和 Hook 注入
冒烟验证，再接受本次升级。
