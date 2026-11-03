# 设计：任务同意与主会话直接修改

## 决策归属与路由

- 用户决定：明确直接修改时退出 Trellis 流程，主会话实施和验证，只在必要时同步 Spec。
- 仓库事实：复杂度分流、默认 standard、inline 审查及逐轮提示互相叠加，见 research。
- 工程决定：用户最新明确指令先于项目流程约束；先确定整体方式与局部覆盖，再执行其余任务分流。F1-F4 已修正规划，用户/技术未决分支均为 0；不新增解析器或磁盘状态。
- 本轮补全整套规划，适用完整规划例外，不代表实施批准。

| 条件 | 路由 |
|---|---|
| 无任务 + direct + 单/多文件、机制改动 | 主会话修改与验证，无建任务/审批/代理 |
| planning/in_progress + direct + standard/strict + auto/inline | 用户方式优先，保留原任务状态和批准记录 |
| direct 后“继续” | 保持 direct |
| direct 中明确单独要求独立审查 | 普通代理 + 本次显式上下文，不用 trellis-check；无能力如实报告 |
| 保留任务，但明确不派代理 | 仅覆盖派发；主会话实施/审查，其他未覆盖步骤照常 |
| 明确跳过某个规划确认步骤 | 执行已授权工作，不造批准、不运行不满足结构门禁的 start |
| 明确恢复 Trellis | 对照范围/合同/基线核对旧批准和审查有效性；实质变化使相关证据失效 |
| 引用/讨论/否定“直接修改” | 不改变执行方式 |
| 未选择 direct 的复杂实施请求/方案批准 | 不推断建任务同意，沿用原 Trellis 同意及规划门禁 |

引用和否定由模型根据用户真实意图理解，不使用简单字符串匹配实现。只有确实需要说明的权衡才说明一次，不制造提醒或确认。流程退出不消除项目约定、必要验证、已有改动保护或敏感操作授权边界。

## 用户优先与无任务审查的确定方案

用户最新明确指令覆盖项目流程性约束；完整 direct 是组合覆盖，局部指令只影响指定步骤。standard/strict 是用户没有选择时的默认，不能以不可降低质量为名强制独立代理。质量问题如实说明、受影响检查继续进行，不能伪造验证结果。用户指令不覆盖更高优先级要求、实际权限或平台硬限制；遇到 start 的结构门禁不修改门禁或写假批准，按明确授权直接工作并说明任务记录保持原状态。

无任务独立审查选择普通代理路线，三平台均不调用 trellis-check 或其注入协议：Codex 使用主机普通角色代理，Claude/OpenCode 使用当时可用的通用代理。派发时先查实际角色能力，不能假定名称；传入本次请求、白名单、修改前后内容/可审查差异、相关 Spec 路径、验证命令与结果、只审查/不得二次派发/不得写任务记录的边界。主会话先冻结本次基线，排除 unrelated dirty 文件；不为取得基线自动提交。提示不写 Active task，不传旧 PRD/check.jsonl。若宿主确实没有普通代理，仅说明无法提供独立性；主会话检查可继续但不标独立审查通过，不自动建任务或另开 channel。

## 注入与消费者

- workflow 是业务协议正文来源。Request Triage 前新增执行方式节；no_task/planning/planning-inline/in_progress/in_progress-inline 块先说明 direct 优先；completed 若含强制收尾也加前提。
- Active Task Routing、Phase 2、Spec update、Finish、Customizing 等强制文字限定为 Trellis 模式，不能只修无任务入口。
- 三平台 SessionStart/getTaskStatus 保留任务状态事实，在路由提示前统一说明只适用于 Trellis 模式；NO ACTIVE TASK 同步 R1。
- 两份 Python inject-workflow-state 的 Codex banner 与 _plan_context 载体加用户优先前提；_plan_context 在返回原 execution-plan 前附提示：这是 Trellis 状态数据，direct/局部覆盖时不驱动派发、计划修复或 record。保留原输出块与状态算法，不改 common/execution_plan.py。
- OpenCode 逐轮插件既注入 workflow 又调用 session-utils.js 的 planBreadcrumb。在 planBreadcrumb 载体加入与 Python 同口径前提，原格式和计算不变，插件本身仍只读。真实 blocked/next runnable/dispatch chain 输出必须在 V1 复核。
- AGENTS.md.template 受管块加入通用用户指令优先与 direct/局部覆盖；约束未交付上游 start/continue 的默认，不新增上游副本。已交付 OpenCode before-dev 则直接修改：先判断用户方式，direct 仅读相关 Spec、不读任务产物；continue/finish-work 命令在路由前检查本轮授权范围，单独命令授权不自动恢复整套流程。
- review 两份 Skill 在读 PRD/缺省 standard 前先检查方式与局部覆盖；direct 不进矩阵，显式不派代理时主会话审查，不降为 light。没有用户覆盖时，普通 Trellis inline 的原审查规则保留。
- 两份 grill-adapter 与 OpenCode brainstorm 限定门禁适用方式，不能因旧 planning 指针让 direct 进入 Grill。
- 两份 finish-work 和 OpenCode check 明确 direct 仅做主会话必要检查/结果说明，无自动日志、归档、提交或独立审查。

## 模板实施白名单（19 文件）

以下路径相对 templates/embedded-c-overlay；任务规划和本地验证产物另在 task 目录。

| 文件 | 职责 |
|---|---|
| `.trellis/workflow.md` | direct 协议、状态/阶段适用条件、R1 |
| `.claude/hooks/session-start.py` | 状态路由前提、NO ACTIVE TASK 的 R1 |
| `.codex/hooks/session-start.py` | 同上 |
| `.opencode/lib/session-utils.js` | getTaskStatus/planBreadcrumb 前提、R1 |
| `.opencode/commands/trellis/start.md` | 方式先于任务分流、消除拒绝口径矛盾 |
| `.opencode/skills/trellis-brainstorm/SKILL.md` | 规划适用前提、R1 |
| `AGENTS.md.template` | 受管 Trellis 块优先规则 |
| `.agents/skills/__PROJECT_PREFIX__-trellis-review/SKILL.md` | direct 先于 standard/派发 |
| `.opencode/skills/__PROJECT_PREFIX__-trellis-review/SKILL.md` | 同口径审查 |
| `.agents/skills/__PROJECT_PREFIX__-trellis-grill-adapter/SKILL.md` | direct 不进入规划门禁 |
| `.opencode/skills/__PROJECT_PREFIX__-trellis-grill-adapter/SKILL.md` | 同口径规划边界 |
| `.agents/skills/trellis-finish-work/SKILL.md` | direct 不自动归档/日志 |
| `.opencode/skills/trellis-finish-work/SKILL.md` | 同口径收尾边界 |
| `.opencode/skills/trellis-check/SKILL.md` | 主会话必要检查，无缺省独立审查 |
| `.codex/hooks/inject-workflow-state.py` | banner/执行计划载体前提 |
| `.claude/hooks/inject-workflow-state.py` | banner/执行计划载体前提，保留原模式差异 |
| `.opencode/skills/trellis-before-dev/SKILL.md` | direct 只读相关 Spec，不要求任务产物 |
| `.opencode/commands/trellis/continue.md` | 方式/局部覆盖先于继续任务路由 |
| `.opencode/commands/trellis/finish-work.md` | 只执行明确授权的收尾部分，不隐式恢复流程 |

根工作流、安装器、task.py/plan.py、全局配置和发布资产禁改。新增文件或扩大白名单须重新规划。下游 direct 的 Spec 按需同步不等于本功能必须改根 Spec 或 seeded Spec；业务规则由 workflow/Skill 承载。

## R1 与验证

原 6 文件 11 处保留：8 个完整 canonical 句锚点，3 个语义改写锚点（步骤括号、Phase 1 Goal、Customizing）。每处先限定 Trellis 方式；不要为逐字计数复制冗余句。精确锚点见 research。

任务本地 research/verify_consent.py 检查真实模板、19 文件白名单、R1、各状态/入口前提、旧绝对禁令、UTF-8/LF、占位符和相对基线范围；不修改永久模板测试，不自造同字符串 fixture 来断言自身。

research/validation-plan.md 确定 V0 静态/套件、V1 三平台真实提示载体、V2 至少一个可用平台 M1-M7 模型轨迹。research/direct-edit-scenarios.md 在实施时记录结果；not run 不勾选对应行为通过，最低必跑项缺失时仅能报告静态实现完成、行为验收未完成，任务不归档/标完成。无能力降级分支可通过“正确报告缺独立性”的用例，但不能冒充真正独立审查成功；验收最低还需一个支持普通代理的平台成功用例。截图仅模拟命名路由，不验证原应用。三套件与语法检查仍须运行，旧计数仅作历史证据，基线重取。

发布漂移、下游 AGENTS 合并和升级收口交给固定收尾任务。模板文案改变不表示下游已更新；协议层不能保证任意模型服从，但必须消除已知相反指令。

## 实施与回滚

F1-F4 已修正规划，保持 planning，planning_ready=true、plan_approved=false；后续批准修正版摘要才实施。本模板功能任务默认 standard，但用户后续明确覆盖某一流程步骤时仍以其最新指令为准；不能将本任务默认变成例外于通用优先级的硬约束。

逐批记录原内容和本任务差异，回滚只撤销任务新增差异，保留用户同文件已有修改；不用整文件 git checkout/reset。无状态迁移或磁盘模式需要回滚。
