# 范围、消费者与先例证据

## 当前规划归属（2026-10-11）

- 用户授权补全现有任务，未授权实施；保留 slug 和父子关系，只更新本任务规划。
- 模板功能采用 design 的 19 文件白名单。根工作流、安装器和发布资产禁改；原“6 文件 11 处”仅表示 R1，不再代表全部功能范围。
- 当前 task.py current --source 为 none；按用户指名目录更新规划，不借用历史 opencode 指针，不运行 start/finish 或绑定 runtime。

## R1 原 11 个落点（结构定位）

canonical：`An implementation request or plan approval is not task-creation consent; ask, and create the task only after an explicit yes.`

| # | 模板相对路径 | 锚点 | 验证 |
|---|---|---|---|
| 1 | `.trellis/workflow.md` | Request Triage | 完整句，限定 Trellis |
| 2 | `.trellis/workflow.md` | workflow-state:no_task | 完整句，先路由 direct |
| 3 | `.trellis/workflow.md` | Phase 1 1.0 Create task 步骤 | 语义：明确同意，实施/计划批准不算 |
| 4 | `.trellis/workflow.md` | Phase 1 walkthrough Goal | 语义：explicit task-creation consent |
| 5 | `.trellis/workflow.md` | 1.0 Create task 正文 | 完整句 |
| 6 | `.trellis/workflow.md` | Customizing 不变量 | 语义：明确同意与方式优先级 |
| 7 | `.claude/hooks/session-start.py` | NO ACTIVE TASK / Next-Action | 完整句 |
| 8 | `.codex/hooks/session-start.py` | NO ACTIVE TASK / Next | 完整句 |
| 9 | `.opencode/lib/session-utils.js` | getTaskStatus / NO ACTIVE TASK | 完整句 |
| 10 | `.opencode/commands/trellis/start.md` | Step 4 / No active task | 完整句 |
| 11 | `.opencode/skills/trellis-brainstorm/SKILL.md` | Non-Negotiable Planning Contract | 完整句，限定 Trellis planning |

8 完整句 + 3 语义改写 = 11 处、6 文件。旧“11 处全部逐字 canonical”与步骤/Goal 改写矛盾，纠正验证主语，不删落点或门禁。旧行锚 workflow:183/382/940、start:70 是历史记录，实施使用标题/函数定位。

## direct 冲突链

| 来源 | 冲突与处理 |
|---|---|
| workflow:154-157/181-184 Request Triage/no_task | 复杂度覆盖方式、拒绝后禁止 broad inline；改为 direct 先行 |
| workflow:219 planning-inline 和其他状态块 | 有任务强制规划/代理；所有状态加入模式前提 |
| review 两份 Skill default standard/Standard | inline 仍独立审查；先分模式再进矩阵 |
| Codex inject-workflow-state:300-315 banner | 每轮派发提示；两份共享 Hook banner 加 Trellis 前提，不改算法 |
| 三平台 SessionStart/getTaskStatus | 每个状态有下一步提示；统一前提，保留事实 |
| AGENTS.md.template:44-46 | planning 强制技能；限定为 Trellis 模式 |
| start/brainstorm/adapter | 入口可能再次要求规划批准；direct 先路由 |
| finish-work/OpenCode check | 完成修改后自动收尾/审查；限定为 Trellis |
| skip_keyword=no-trellis | 仅当轮跳过注入；不强迫用户使用关键词或改配置 |

OpenCode 逐轮插件同时抽取 workflow 并调用 session-utils.js 的 planBreadcrumb；两份 Python Hook 同样追加 _plan_context。计划状态来自 common/execution_plan.py:2134-2166，含 blocked/dispatch chain 等提示。明确在 Python _plan_context 和 JS planBreadcrumb 载体附用户优先/状态数据前提，不改计算算法或插件。已交付 OpenCode before-dev 强制读任务产物，continue/finish-work 命令也有直接路由/归档文字，三者加入白名单。上游未交付 Skill 仅通过 workflow/受管 AGENTS 限定，不新增整套副本。共 19 文件，含 4 Python Hook、1 JS 消费者。

## 场景矩阵

| 场景 | 预期 | AC |
|---|---|---|
| 无任务单/多文件 direct | 主会话实施，无 create/start/规划/代理/channel | AC10 |
| 截图导出同名后缀与开头前缀命名修改 | 主会话改并验证，无口头 direct 后再 standard 派发 | AC10/AC15 |
| planning/in_progress、standard/strict、auto/inline | direct 优先，原状态/批准不变 | AC11 |
| 三平台入口 | 同意图同路由，保存实测证据 | AC8/AC11/AC15 |
| direct 后继续，再明确恢复 | 前者保持 direct，后者核对原门禁 | AC12 |
| 单独授权独立审查 | 只审查指定部分，不自动恢复流程 | AC12 |
| 引用/否定措辞 | 不误切模式 | AC13 |
| 既有授权与未授权敏感操作 | 已授权不重问，未授权不越界 | AC9/AC13 |
| 普通局部修改/新合同约定 | 都做必要检查，只有后者同步 Spec | AC14 |
| 未选择 direct 的复杂实施/方案批准 | 不推断建任务同意，选 Trellis 后保留门禁 | AC9 |

实施时创建 research/direct-edit-scenarios.md，分别记录静态通过、实际模型工具轨迹和不可用平台 not run。协议一致性不等于模型一定服从。

## 发布与历史先例

- 提交 217152a 后历史安装器 52 例中 29 项漂移失败，原因是 Assert-OverlayLiveTemplateMatchesManifest；a2fe3d1 将 1.4 manifest 与 structural/1.3-to-1.4.json 交给固定收尾任务。
- templates-and-docs 规定模板功能不反向改根、不提前写发布资产；overlay-upgrade 规定 live 与 manifest 不同则安装/升级 fail closed。
- python Spec 的根 MM-DD/模板 MM-DD-HHmm 分叉为旧先例，不因同步回改根。
- 旧模板 273 例、根 271 例/1 error、安装器 29 项漂移失败均为历史记录，本轮未跑实施套件；后续重取基线，不据旧计数豁免新失败。
- 父 children 当前含 0235、1723、0323、0135、0302，不复用旧四节点顺序。本轮不修改父任务或重排任务树。

## 验证职责

本轮只检查规划编码/行尾、JSON/JSONL、引用存在性、R/AC 与白名单一致、git diff --check。后续实施运行三套件、4 个 Python Hook 语法、JS 语法、文案/范围校验和场景验证，命令见 implement。回滚仅撤销本任务新增差异，保留用户改动。

本轮以上规划检查及 task.py validate 均通过。既有 python.md 为 33064 字节，超过注入上限 32768 的警告已记录在 implement 的实施前门禁，要求从磁盘完整读取；未修改配置、模板或任务运行状态。

## F1-F4 修正证据（2026-10-11）

- F1：PRD R6、AC9/AC16 与 design 用户优先节定义整体/局部覆盖；真正派发条款以用户最新明确指令为前提，不再限定为 direct 才能覆盖。
- F2：选择普通代理路线，PRD R9/AC12、design 定义基线/差异/Spec/验证载荷、无能力的诚实降级；不改 Trellis Agent 或 fail-closed 注入。
- F3：19 文件白名单新增 OpenCode before-dev/continue/finish-work 命令；Python _plan_context 与 JS planBreadcrumb 明确统辖原执行计划状态，AC17 验证真实载体。
- F4：research/validation-plan.md 明确 fixture、真实 CLI/Hook 入口、M1-M7 输入、工具轨迹、最低必跑及 not run/完成判定。
- 本轮只查 codex exec --help/resume --help，无模型运行或代理派发。命令可用不表示认证、Hook 信任或模型能力已验证；这些属于后续 V2 准备检查。
