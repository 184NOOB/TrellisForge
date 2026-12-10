# 技术设计

## 边界与现状

此次只强化 `templates/embedded-c-overlay/` 的直接修改审查合同。根目录自用 Trellis 为只读参考，不回改；不新增执行方式持久化字段、自然语言分类器、Hook 派发拦截或新的审批系统。

现有模板工作区已经加入 Execution Method：直接修改先于任务/profile 判断，不自动派代理；有单独授权时使用普通只读代理。缺口是授权含义未逐项界定，且 `test_review_profile_contract.py` 目前锁定五级 profile 和镜像一致性，没有直接修改审查授权的专项断言。

## 决策顺序

1. 先根据当前对话中有效的用户意图判断直接修改、Trellis 任务与局部覆盖，引用的聊天记录不能改变本次执行方式。
2. 若为直接修改，主会话完成检查；只有用户明确要求对当前这次改动做独立审查，才进入已有普通代理审查例外。不存在授权时立即结束审查派发路由，不读旧 PRD 取得默认 standard。
3. 泛化质量要求、测试/自检要求、旧任务等级、加载 Skill、auto/inline 和“继续”均不是该明确要求。用户取消后仍走主会话；不得以换代理种类规避。
4. 若为未被覆盖的正式 Trellis 任务，继续使用原五级 profile；显式无代理的局部覆盖沿用现有规则，不修改存储等级。

独立审查授权只适用于用户要求的本次范围，已有同范围有效授权不重复索取；复用既有基线、文件范围、差异、Spec、验证记录及只读/不得再次派发/不得写任务的边界。

## 具体修改面

- `AGENTS.md.template`：在已有直接修改约束中写明本次明确要求与质量要求的区别。
- `.trellis/workflow.md`：Execution Method 作为权威语义；在已有 workflow-state 和 Phase 2 审查送达片段中补充必要的短约束，确保按阶段截取仍可看到禁止默认派发。
- `.agents/skills/__PROJECT_PREFIX__-trellis-review/SKILL.md` 及 `.opencode/skills/` 同名镜像：在读取 PRD、选择 standard 之前落实同一判断，保留现有五级矩阵。
- `.opencode/skills/trellis-check/SKILL.md`：同步其前置判断，避免通用检查入口重启 profile 路由。
- `.trellis/scripts/tests/test_review_profile_contract.py`：复用现有夹具，扩展直接修改授权、负例、普通代理例外、注入片段可达性与镜像一致性断言。

SessionStart、每轮 Hook、OpenCode session-utils 和 finish-work 只读核对其实际送达内容，复用它们已有的直接修改早返回规则，不新增修改面。若实际证据证明上述范围不足，先报告并更新规划，不无声扩大到根目录或运行时机制。

## 测试与限制

模板以自然语言指导模型，回归测试能验证关键约束存在、先于 profile 选择且在支持的平台送达，不证明任意模型输出都受机械强制。测试应覆盖完整语义段、顺序、负例和受影响阶段的实际上下文导出，避免只搜索单个关键词就宣称行为已经执行验证。

保留既有五级 profile 测试；不为直接修改降级为 light，不改变正式 Trellis 的审查强度。没有网络或外部产品依赖。

## 兼容与回滚

在当前未提交模板改动基础上叠加最小差异，实施前保存相关文件哈希与快照；回滚只移除本任务增量，不用 HEAD 全文件覆盖。无 schema、安装器覆盖清单或版本发布变化。
