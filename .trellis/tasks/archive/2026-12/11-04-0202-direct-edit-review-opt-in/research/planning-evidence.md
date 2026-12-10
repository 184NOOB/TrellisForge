# 规划证据与决策盘点

## 基线与归属

- 日期：2026-11-04；当前分支 v1.4-development；HEAD 为 5cab3aa。
- 本轮开始时工作区已有 35 项变更，包括模板 Execution Method、审查 Skill、三平台上下文、会话记录和其他任务资料；不能把这些既有差异归本任务，也不能覆盖恢复到 HEAD。
- 当前任务由本轮用户明确要求创建，精确 session 指针为 `.trellis/tasks/11-04-0202-direct-edit-review-opt-in`，状态 planning，尚未启动实施。

## 已确认事实

- 根目录 `.agents/skills/trellisforge-trellis-review/SKILL.md` 的缺省 standard 及独立审查要求没有模板当前新增的 Execution Method 前置节，但根目录不是此次下游功能的交付目标。
- 模板 `.trellis/workflow.md:155` 起定义 Execution Method；约 163 行禁止直接修改自动代理，约 165 行描述单独请求独立审查的普通平台代理路径。
- 模板 `.agents/skills/__PROJECT_PREFIX__-trellis-review/SKILL.md:8` 起已有前置规则，12 行已有单独授权审查例外，随后才读取 PRD/profile。
- 模板 `AGENTS.md.template` 与 OpenCode check Skill 已有同类覆盖规则，必须在当前内容上增强，不能重新实现另一套执行模式。
- 模板 `test_review_profile_contract.py` 验证五级 profile、缺省 standard、报告字段与 OpenCode 镜像，但搜索未发现直接修改授权的专项合同测试。
- 项目 `templates-and-docs.md` 明确：下游行为修复默认只写模板，根目录自用运行时仅作只读参考；新测试优先加到既有文件。

## 决策盘点

- 用户已明确：直接修改且未明确要求本次独立审查时，禁止派发审查 agent；示例中的质量要求不构成该要求。
- 工程决定：强化已有模板边界及实际送达片段，复用既有 profile 测试文件；不新增模式状态、自然语言解析或 Hook 机械 gate。
- 范围决定：只改下游覆盖层；本任务正式走 Trellis，审查 default standard；不把示例对话的“不需要审查”误当作本任务的用户覆盖。
- 未解决用户决策：0。未解决技术决策：0。适用 grill-me 的零问题收敛分支，仍需最终摘要后的后续实施批准。
- 现有文件与本轮提供的原始对话已足够建立事实，没有额外读取历史会话的必要。

## 验证状态

本轮只创建规划文档；尚未修改发布模板，尚未运行实施测试，也未派发任何代理。
