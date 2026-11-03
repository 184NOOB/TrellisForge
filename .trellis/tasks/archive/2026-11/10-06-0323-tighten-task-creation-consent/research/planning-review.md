# 规划复审（2026-10-11）

## 结论与范围

主会话审查 PRD、design、implement、范围研究和实际模板消费者；没有派发子代理、实施模板或运行 task.py start。原 standard 等级用于未来获批后的模板实施审查，不把它套成当前规划复审的派发要求。

历史复审结论（修正前）：4 项需修正规划的问题，当时不能标 ready。原检查只证明文件格式、结构和引用有效，不足以证明设计完整；本次将 planning_ready 回退 false、plan_approved 保持 false。以下保留修正前发现及证据；当前状态以文末修正记录为准，不替用户批准或实施。

## F1 [P1] 用户指令优先被缩窄为完整 direct 切换

- 规划位置：prd.md R6/R9、design.md 路由表与注入/消费者节。
- 证据：R6 仅写“用户显式直接实施指令优先”，R9 只有 direct 先于等级矩阵；普通 Trellis 路径又要求维持原独立审查和批准门禁。
- 触发：用户说“仍按这个任务继续，但不要派子代理”“保留任务，只由主会话审查”或明确取消某个流程步骤，而没有选择完整 direct。
- 问题：按现规划可以继续把 standard/strict 或阶段 required 视为强制规则，拒绝用户的局部覆盖。这不等于用户再次强调的“用户指令 > 工作流约束”；上一轮回答将两者说成等价不够准确。
- 修正方向：先定义通用优先级：用户最新明确指令优先于项目流程性默认和约束；完整 direct 是一个常见组合，局部覆盖只覆盖所指部分。权限/安全/真实性及平台硬限制另列边界，不能借它们强制恢复流程；已有授权不重复确认。增加仍保留任务但取消代理/流程步骤的验收场景。
- 阻塞：核心需求未完整表达。

## F2 [P1] 无任务独立审查没有可执行的派发方案

- 规划位置：prd.md R9/AC12；design.md 的单独审查路由；implement.md 批次 3/4。
- 实际证据：模板 .opencode/agents/trellis-check.md 的 Context-First/Session Identity 要求有效任务路径，否则 STOP；.opencode/plugins/inject-subagent-context.js:14-29 对 implement/check 缺任务 fail closed；.codex/agents/trellis-check.toml:19 要求 Active task 路径，缺失时向主会话索取。
- 触发：无任务 direct 后用户只说“请独立审查一下”。
- 问题：规划允许仅开放审查、不建任务，但没有选择 agent、上下文载荷和无任务基线。若沿用 trellis-check，就会停止、要求绑定任务或被诱导建任务；现白名单不含相关 Agent/注入修改。
- 修正方向：明确使用平台普通审查代理，显式给改动范围、基线、相关约定与检查要求，不使用必须绑定 Trellis 任务的角色；平台无该能力时如实报告独立性缺失，不擅自建任务。另一条路线是设计并授权 Trellis reviewer 无任务上下文，不能在实施时偷偷扩白名单。选择一条路线后补充实际工具轨迹验收。
- 阻塞：AC12 当前没有完整可实施设计。

## F3 [P2] 已交付的 before-dev 和执行计划提示未纳入覆盖证明

- 规划位置：design.md 注入/消费者节、16 文件白名单；implement.md 批次 2/3。
- 实际证据：模板 .opencode/skills/trellis-before-dev/SKILL.md:10-13 强制读任务 PRD/design/implement，:40 写 mandatory；它确实由覆盖层交付，不能归入未交付的上游 Skill。两份 inject-workflow-state 的 _plan_context 仍追加 execution-plan；OpenCode 插件:121 起同样追加该提示，其内容来自 common/execution_plan.py:2134-2166，包含 blocked、next runnable、dispatch chain、revise 等状态提示，不只来自 workflow。
- 触发：direct 读取 before-dev，或已有执行计划时每轮 Hook 追加计划状态。
- 问题：before-dev 可能要求不存在的任务产物或沿用旧任务范围；规划的“OpenCode 每轮只抽取 workflow”缺少执行计划这条独立来源，不能证明所有流程提示均已有 direct 前提。状态输出本身不是硬门禁，但相反路由仍应明确限定，避免重拉流程。
- 修正方向：把已交付 before-dev 的 direct 适用路径纳入范围，保留相关 Spec 读取但去掉 direct 的任务产物前置；明确执行计划只是 Trellis 状态数据，direct 时不驱动 record/dispatch/revise 等步骤，并在提示载体或统辖前提上覆盖。可不改状态算法，但需明确修改点、更新白名单/计数和带实际 execution-plan 的验收场景。
- 阻塞：入口覆盖与实施范围存在遗漏。

## F4 [P2] 行为验收缺少最小可复现条件和完成判定

- 规划位置：prd.md AC10-AC15；design.md 验证段；implement.md:55-56 的隔离平台场景。
- 证据：列出了大量模型行为场景，但未指定最小 fixture、加载哪些模板/Hook、调用入口、基线、轨迹保存或判定方法；无法运行的平台仅记 not run，却没有区分“静态完成”“行为未验证”以及哪些 AC 可以通过。
- 触发：实施者只做逐字静态断言，三个平台行为全部 not run；或在无截图所示目标项目源码时试图验证真实导出功能。
- 问题：不能判定 AC10-AC15 是否达到；既可能凭 not run 宣称完成，也可能因不可获得的目标项目而永远无法验收。截图属于意图/路由反例，不是本仓库可运行的导出产品。
- 修正方向：规定一个最小隔离仓库 fixture 和可用模型/平台入口，使用简单命名修改或同等模拟需求验证流程选择，记录实际工具轨迹与有无建任务/代理/状态写入。静态协议、平台 Hook 回归和真实模型观察分别列证据；明确最低必跑项、不可用项的交接和完成措辞，not run 不勾选行为通过。截图原应用不作为本仓库功能验收目标。
- 阻塞：验收可执行性与完成标准未收敛。

## 非问题与边界

- direct 不等于 inline、必要质量检查、Spec 按需同步、引用/否定识别、会话偏好延续以及不自动改旧任务状态，方向正确。
- 根实现禁改、发布资产交给固定收尾任务及仅撤销本任务差异的回滚边界合理。
- 恢复 Trellis 时“核对最新计划的有效批准”应继续保留；direct 若改变范围或合同，还应明确旧批准/审查证据可能失效，不能因为磁盘保留 true 就认定仍有效。
- 纯规划审查不需要跑模板实施单测；没有宣称未运行的平台行为已经通过。

## 修正前复审验证与状态（历史记录）

- 实际消费者已读取，4 个发现均有仓库或规划证据。
- JSON/JSONL、引用与规划一致的未就绪标记、git diff --check 检查；不做模板实施检查。
- Task status: planning；planning_ready=false；plan_approved=false。
- Blocking user decisions: 0；Blocking technical decisions: 4。修正规划后再做收敛检查，当前不申请实施批准。

## 用户授权后的修正记录（2026-10-11）

- F1 closed in planning：PRD R6/AC9/AC16 定义通用用户优先和局部覆盖，design/implement 修改真正 required/dispatch 消费者；此功能任务自身 standard 同样是可被明确覆盖的默认。
- F2 closed in planning：选定普通代理路线，不用 Trellis check 或旧任务上下文；明确白名单/前后基线/Spec/验证载荷、只审查边界和无能力诚实降级，AC12/M5 验证。
- F3 closed in planning：新增 OpenCode before-dev/continue/finish-work，白名单 19 文件；Python _plan_context 与 JS planBreadcrumb 载体加入统辖前提，保留状态算法；AC17/V1/M2 覆盖真实执行计划输出。
- F4 closed in planning：validation-plan 定义最小隔离 fixture、实际 CLI/Hook/lib 入口、M1-M7 工具轨迹、最低必跑和完成判定；未跑行为不标通过，截图只模拟意图。
- 恢复任务的证据有效性也补入 R11/design/M3，磁盘批准 true 不自动表示当前范围仍获批。
- 当前 status=planning、planning_ready=true、plan_approved=false；规划层阻塞用户/技术分支均 0。关闭表示设计已修正，不表示模板已实施或行为用例已通过。后续明确批准修正版摘要才实施。
