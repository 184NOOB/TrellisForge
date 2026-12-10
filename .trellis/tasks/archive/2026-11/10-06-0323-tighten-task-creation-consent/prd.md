# 加严任务创建同意与补全直接修改模式

## Workflow Settings

- Review level: standard
- 此等级用于本模板功能任务获批后的实施审查，不是下游“直接修改”的默认审查等级。

## Goal

用户明确说“直接修改”“直接做”“主会话直接改”“不走 Trellis”或等义表达时，AI 由主会话完成修改、必要验证和结果说明，不创建 Trellis 任务，不进入规划审批，不自动派发实施或审查子代理，仅在必要时同步 Spec。复杂度、已有任务、默认审查等级和 Codex dispatch 配置不能将该请求拉回流程。

总优先级明确为：用户最新明确指令 > Trellis 流程性默认和约束。既支持完整 direct，也支持“保留任务但不派代理”等局部覆盖；只覆盖用户指定部分，其余流程照常。未被用户覆盖时，实施请求或计划批准不等于建任务同意，建任务与离开规划的默认授权边界仍分别保留。

## Background

- 模板 `.trellis/workflow.md:154-157`、`:181-184` 只允许问答、代码分析和单文件局部修改直接进行；复杂改动会询问建任务，拒绝后又禁止大范围 inline 实施。
- `.opencode/commands/trellis/start.md:74` 则写“用户拒绝后跳过 Trellis”，与上述禁令相反。旧研究中的 `:70`、`workflow.md:183/382/940` 是历史锚点，现以标题/函数定位，见 research/scope-and-precedents.md。
- review Skill `:22-24` 缺省使用 standard，`:80-82` 明确 inline 也进行独立审查；workflow planning-inline `:219` 同样要求审查代理。截图所示“口头直接改，仍派发实施/审查”与此一致。
- Codex inject-workflow-state `_codex_mode_banner` 每轮注入 auto/inline 派发说明；当前 skip_keyword 为 no-trellis，只跳过当轮提示注入，不等于识别中文直接修改意图或持续退出流程。
- 本功能只交付下游模板。1.4 live/manifest 漂移由固定收尾任务 10-02-0135 收口，不反向改根工作流或提前更新发布资产。

## User Decisions

- 2026-10-11：用户明确要求“只要用户说直接修改什么的，就不要按 Trellis 流程走，只在必要时同步 spec”，并指出实施、审查子代理是主要困扰。
- 本轮“请你补全”授权补全现有 PRD、design、implement 和验收条件；不授权实施模板，不授权新建任务。
- 上一轮建议的会话持续偏好、主会话验证和明确恢复 Trellis 边界一并补入现有任务，无需额外澄清。
- Stage A/B 依据：用户要求补全整套规划并在复审后要求修正，适用完整规划例外，可同步 design/implement；不是历史 PRD 锁定或实施批准。
- 用户再次强调“用户指令 > 工作流约束”；本次“请你修正”授权修正复审 F1-F4 的设计/验收缺口，不授权实施模板。

## Requirements

- R1 保留实施请求/计划批准不等于建任务同意的加严规则。统一句：
  `An implementation request or plan approval is not task-creation consent; ask, and create the task only after an explicit yes.`
  适用范围先限定为已选择的 Trellis 任务流程；直接修改请求不是建任务同意，也不触发建任务询问。原 6 文件 11 落点保留，完整句与语义改写分开核对，不要求 11 处全部逐字命中。
- R2 模板实施不得修改根目录自用 .trellis/.agents/.claude/.codex/.opencode 实现；本任务规划文件和任务本地验证产物可写，属有意分叉。
- R3 VERSION/history/migrations/README/docs 与发布清单由固定收尾任务更新，本功能不修改。
- R4 不新增永久模板测试文件、不削弱既有契约断言。任务本地校验检查文案/范围，既有套件验证兼容性，场景记录验证路由；文本断言不等于模型行为保证。
- R5 修改文件保持 UTF-8、LF，无尾随空白或新增占位符残留；保留既有模板占位符。
- R6 用户最新明确指令优先于所有 Trellis 流程性默认和约束，包括任务分流、规划询问、代理派发、审查等级、步骤顺序、日志和收尾。支持整体 direct 与局部覆盖（如“保留这个任务，但主会话实施和审查”“不要再问规划批准”）；局部覆盖仅改变指定部分，不擅自退出或恢复全流程，不把未改动部分当作理由否决明确指令。只有实际需要说明的权衡才说明一次，已有授权不重复确认。该规则不覆盖系统/开发者要求、实际权限与安全边界、结果真实性或平台硬限制；硬限制如实报告，不能虚构批准或靠关闭门禁绕过。用户明确跳过 Trellis 规划时可直接实施但不运行受结构门禁约束的 task.py start；普通“开始实施”本身不推断为覆盖或建任务同意。
- R7 按自然语言意图识别“直接修改”“直接改”“直接做”“请由主会话直接进行修改，不创建 trellis 任务”“跳过 Trellis”“不走 Trellis”等指令，不要求关键词或配置。引用/举例/讨论或否定“不要直接修改”不触发切换；多文件、机制或模板改动的复杂度不能覆盖明确选择。
- R8 direct 由主会话完成，不创建/激活任务、不自动写流程要求的 PRD/design/implement、不进入 brainstorm/Grill/实施批准门禁、不自动派发 research/implement/check 子代理或 channel worker，不自动归档、记 Trellis 日志或提交。不得要求用户改配置、重开会话或补说 no-trellis 才执行。
- R9 direct 与 Trellis inline 是不同方式。用户执行方式和局部覆盖先于 auto/inline 与 light/standard/reinforced/comprehensive/strict 等级选择；direct 不因已有任务或 Hook 提示触发代理/审批，不用降为 light 伪装退出。用户单独授权独立审查时使用平台普通代理，显式传递本次差异、基线、相关约定和验证要求，不调用要求任务绑定的 trellis-check、不借用旧任务、不建任务。没有可用普通代理时如实报告独立性不可用，主会话检查不能算独立审查通过；禁止擅自用 channel worker 或其他方式补派。仅开放获授权部分。
- R10 主会话读取确实相关的项目约定，运行受影响的真实检查，保留已有改动并准确报告结果。仅形成可复用新约定、改变现有合同或修复需预防的同类问题时同步相关 Spec；普通局部修改不强制 Spec、日志或任务产物。
- R11 明确执行方式及局部覆盖在当前会话后续相关工作中持续有效，直到用户明确改变相应偏好；“继续”、旧指针或再次读 Skill 不算恢复。保留任务状态、批准记录和其他会话指针，不自动 finish/archive/start、不写假批准。恢复时对照 direct 前后的任务范围、合同、验收和代码基线判断旧批准/审查证据是否仍有效；实质变更使相应证据失效，磁盘 true 不能代替有效性判断。未覆盖部分按原规则重新收敛，需要授权时结合用户最新指令判断，不重复索取已有有效授权。不新增磁盘模式或跨会话持久化。

## Acceptance Criteria

- [ ] AC1 原 6 文件 11 个 R1 落点核对通过：8 个完整句锚点与 3 个语义锚点分别检查；同意门禁只约束 Trellis 模式，不与 direct 出口矛盾。
- [ ] AC2 根实现及发布资产无本任务修改；规划/任务本地产物不误计为模板实施越界（R2/R3）。
- [ ] AC3 模板 Python 套件通过，保留既有断言；实际例数以实施前基线为准（R4）。
- [ ] AC4 根套件失败集不比实施前基线扩大；逐项保留失败证据，不用旧计数忽略新问题（R4）。
- [ ] AC5 安装器新增失败仅限已证明的 live/manifest 漂移，文件属于本任务白名单及已有漂移集合；其他新增失败阻塞（R3/R4）。
- [ ] AC6 改动的 Python Hook 通过 py_compile，JS 通过 node --check；检查 UTF-8/LF、占位符、git diff --check，不可执行项记 not run（R5）。
- [ ] AC7 模板实施仅修改 design 的 19 文件白名单；无新永久文件、运行时状态、全局配置或发布资产，安装器/task.py/plan.py 行为不变（R2-R5/R11）。
- [ ] AC8 三平台入口与 no_task/planning/planning-inline/in_progress/in_progress-inline 提示均先检查用户方式；拒绝后禁止 inline 不再作为绝对禁令（R6/R7/R11）。
- [ ] AC9 没有明确覆盖指令时，复杂实施请求/计划批准不推断建任务同意，默认门禁仍有效；明确局部覆盖时只覆盖指定流程步骤，权限/安全与真实性边界仍遵守（R1/R6）。
- [ ] AC10 无任务“直接修改”单/多文件均由主会话完成，没有 create/start、brainstorm/Grill、原生子代理或 channel spawn（R7/R8）。
- [ ] AC11 planning/in_progress + standard/strict + Codex auto/inline 时 direct 仍不自动派发或要求规划批准，不改任务状态/批准记录；Claude/OpenCode 同口径（R8/R9/R11）。
- [ ] AC12 direct 后“继续”保持方式；恢复前对照范围/合同/基线判断旧批准与审查有效性。单独审查授权只派普通代理，传入显式上下文，无建任务/借旧任务/trellis-check 派发；无能力时报告独立性未验证，不假通过（R9/R11）。
- [ ] AC13 引用/讨论或否定“直接修改”不误切模式；已授权可逆工作不重问，未授权敏感操作不越界（R6/R7）。
- [ ] AC14 普通命名等局部修改只做必要检查；新合同/约定才同步对应 Spec，无强制日志、归档或提交（R8/R10）。
- [ ] AC15 按 research/validation-plan.md 的 V0/V1/V2 三级方案验收：三平台真实提示载体回归与普通代理路线均有证据，至少一平台完成 M1-M7 模型场景并有实际工具轨迹；not run 不勾选行为通过、不将任务标完成。截图只模拟路由意图，不验证原应用功能（R4/R7-R11）。
- [ ] AC16 保留已有任务及 standard/strict 时，用户明确“不要派子代理，由主会话实施和审查”被执行；只跳过规划确认的指令也不被 required 文案否决，未覆盖步骤保持原规则，不伪造 start/批准（R6）。
- [ ] AC17 OpenCode before-dev 的 direct 分支只读取相关 Spec，不要求任务产物；continue/finish-work 入口先判断用户授权范围。带有效执行计划、blocked/dispatch chain 的三平台逐轮输出有用户优先和仅作状态数据的前提，不诱导 direct 执行 record/revise/dispatch（R6/R8/R11）。

## Out Of Scope

- 根工作流同步、上游/全局 npm 包修改、新增未交付的上游 start/continue Skill。
- 发布收尾、安装器改造、task.py/plan.py 机械门禁修改。
- 自然语言关键词解析器、Hook 输入逻辑改变、新磁盘执行模式或跨会话持久化。
- 取消其他会话已运行代理、重写历史批准、扩大模板文件白名单、新增永久模板测试。

## Spec References

- `.trellis/spec/main/tooling/index.md`：主包规范与真实检查命令。
- `.trellis/spec/main/tooling/templates-and-docs.md`：模板归属、单向同步和测试主语。
- `.trellis/spec/main/tooling/overlay-upgrade.md`：live/manifest 漂移与发布收口。
- `.trellis/spec/main/tooling/powershell.md`：安装器路径、冲突、备份和发布边界。
- `.trellis/spec/main/tooling/python.md`：规划门禁、根/模板分叉及测试约定。
- `.trellis/spec/shared/validation.md`：真实检查与 pass/fail/not run/not applicable 报告。
- `.trellis/spec/guides/index.md`：共享思维指南索引。
- `.trellis/spec/guides/cross-layer-thinking-guide.md`：入口、注入和消费者一致性。
- `.trellis/spec/guides/code-reuse-thinking-guide.md`：重复消费者搜索与漂移控制。

## Planning Convergence

- Status: ready
- Blocking user decisions: 0
- Blocking technical decisions: 0
- Final summary ready: yes
- F1-F4 已在规划中修正并核对：通用优先级、普通代理审查、19 文件消费者闭包、V0/V1/V2 与 M1-M7 可执行验收方案。详见复审报告修正记录。
- 任务保持 planning，planning_ready=true、plan_approved=false；本轮仅修正规划，后续实施需针对修正版最终摘要明确批准。规划收敛不表示实现或行为验收已经通过。
