# 规划阶段两段式拆分：PRD 先行收敛后再写 design/implement

## Workflow Settings

- Review level: standard

## Goal

把 planning 阶段从"三件套一次性生成"改为两段式，让与用户的真实讨论成为必经阶段：

- **阶段 A（PRD 先行）**：任务创建后，AI 只起草 `prd.md`（期间可按需 research，发现落 `research/` 防失忆），用 grill-me 逐题消解 user-owned 决策；PRD 收敛后呈交用户，**用户显式敲定 PRD**。
- **阶段 B（设计后置）**：PRD 敲定之后才允许创建/编写 `design.md` 与 `implement.md`，随后走既有最终摘要 → `plan_approved` → `task.py start` 链。

用户价值：需求不明确时 AI 不再抢跑写全套产物；讨论有具体文档靶子（PRD 草稿），grill-me 落位自然；design/implement 不再被未敲定的需求牵着返工。

## Confirmed Facts（仓库证据）

- 产物生成时序目前**无机械拦截**：规划门禁在 `task.py start` 时运行（`.trellis/scripts/common/planning_gate.py` 的 `validate_planning_gate`），不拦截规划文件写入；既有 brainstorm 已规定先解决 user-owned 决策再写 design/implement，本任务是在此基础上增加默认的 PRD 用户确认点，并非从完全无约束开始。
- 既有审批链只有**一个终点审批**：`planning_ready=true` → 最终摘要 → `plan_approved=true` → start（`.trellis/scripts/common/planning_gate.py:132-135`，模板同文件同行号同构）。无 PRD 中间敲定点。
- planning state 块（逐轮注入的行为来源）：根 `.trellis/workflow.md:192-199`（planning）、`:207-214`（planning-inline）；模板 `templates/embedded-c-overlay/.trellis/workflow.md:192` 起同构。
- hook 提示文本（planning 分支）：`.claude/hooks/session-start.py:399,426`、`.codex/hooks/session-start.py:287,303`、`.opencode/lib/session-utils.js:256,274`；模板侧同文件同行号同构。
- SKILL 副本分布：brainstorm 根 ×3（`.claude/.agents/.opencode skills/trellis-brainstorm/`）+ 模板 ×1（`.opencode/skills/trellis-brainstorm/`）；grill-adapter 根 ×2（`.agents/.opencode`）+ 模板 ×2（`.agents/.opencode` 的 `__PROJECT_PREFIX__-trellis-grill-adapter`）。grill-me 本体（`.agents/skills/grill-me/`）是上游通用访谈格式，预计**不需要改**。
- 根 `planning_gate.py` 已含校验 A（Spec References）/ B（jsonl 真实条目）——`python.md:135` "根 gate 尚未同步"表述已过时（本任务不负责修 spec，发现记录于此）。
- 文本同步义务（spec 既有合同，`python.md:150`）：改门禁校验集必须同步 workflow.md、state 块、1.4/1.5、start.md、SKILL、hook 提示；hook/lib 文本不得出现 `validate_planning_gate` 字样（`test_review_profile_contract.py` 锁定）。
- command 文档 planning 分支（`python.md:150` 同步义务含 start.md；09-24 先例验收亦包含）：模板 `.opencode/commands/trellis/start.md:51-62`（planning 路由：无 prd → 1.1；有 prd → stay in Phase 1，complex 需 design+implement，`planning_ready` 与用户批准链）、`.opencode/commands/trellis/continue.md:11`、`.claude/commands/trellis/continue.md:11`。
- 模板文本钉住测试分布：`test_step_detail_platform_hints.py` 锁 `--step 1.1` 真实 CLI 输出（必含 `#### 1.1` 与各平台 `--platform` 提示）；`test_review_profile_contract.py:285` 禁 hook 文本含 `validate_planning_gate`，并对 workflow/SKILL 短语大量 assertIn；`test_review_severity_adjudication_contract.py` 同类。改 1.1/state 块/SKILL 文本须保留钉住串。
- "仅改模板、根零改动"先例已核实：`.trellis/tasks/archive/2026-09/09-24-spec-first-planning-gate/prd.md` R6 明确根目录零改动，Out of Scope 明确 `VERSION`/`history/`/manifest/`migrations/` 归发布收尾任务（`overlay-upgrade.md:139-144` 维护契约：模板正文变化必须提升 VERSION 并生成新 manifest/对象，由发布收尾任务经 `gen_migration.py`/`verify_assets.py` 追加与校验）。当前根 `VERSION`=1.3，本仓库处于 v1.4-development 分支，1.4 升级任务 `10-02-0134-trellisforge-1-4-upgrade` 进行中。
- 既有测试基线：根 `python -B -m unittest discover -s .trellis/scripts/tests -p "test_*.py"`；模板 `-s templates/embedded-c-overlay/.trellis/scripts/tests`。

## Explicit User Decisions（对话中已定）

- 采用方案二（PRD 先行、敲定后写 design/implement），不采用"research 前置成独立大阶段"的方案一；research 保持按需（1.2 optional·repeatable），发现持久化到 `research/` 防失忆。
- PRD 敲定必须是**用户显式确认**，不是 AI 自报收敛（针对"门禁只验产物结构、AI 可自问自答"的缺陷）。
- 讨论阶段要真实发生：AI 起草 PRD 时应把不确定处显式标为 open questions，供 grill 逐条消解。
- **Q1 = A 纯文本红线**：不新增 hook 写入拦截、不改 start gate 代码；时序约束只落文本层。
- **例外条款**：用户显式要求"完整规划"或直接写 design/implement 等字眼，或用户的提示词已把需求写得非常明确（无未决 user-owned 决策）时，AI 可跳过阶段 A 直接写 design/implement。措辞遵循既有"默认口径 + 用户显式指令优先"模式（python.md:237 先例）。
- **Q2 = 仅模板侧**：改动范围敲定为只改 `templates/embedded-c-overlay/`，根目录 `.trellis/.claude/.codex/.opencode` 零改动（沿用 09-24 任务"仅改模板、根零改动"先例；后果：本仓库自用规划流程本次不受益）。
- **Q3 = 挂靠 1.4 发布父任务**：本任务经 `task.py add-subtask` 挂到 `10-02-0134-trellisforge-1-4-upgrade` 下（对齐 09-24 挂靠 1.3 发布父任务先例）；VERSION 提升与 manifest/migrations 资产由该发布收尾任务生成，本任务不碰（见 Out of Scope）。

## Requirements（已收敛）

- R1 时序红线（默认口径）：`status=planning` 任务在 PRD 敲定前不得创建 `design.md` / `implement.md`；轻量任务（PRD-only）天然满足，不受新增限制。
- R2 PRD 敲定点：PRD 收敛后向用户呈交 PRD 摘要并获得显式确认后才进入阶段 B。敲定**不新增机械标记**（metadata/gate 均不改，与 Q1=A 一致）；敲定事实以自由文本记入 `prd.md`（如决策记录行"PRD 已由用户于对话中敲定"），跨会话可见即可——工程决策，理由：任何持久化标记若无 gate 消费就只是仪式，而加 gate 消费违背 Q1=A。
- R3 例外条款（用户显式指令优先）：用户明确要求完整规划/直接写 design/implement，或需求已明确到无未决 user-owned 决策时，可直接进入阶段 B；该例外必须与 R1 红线出现在同一文本载体中，防止只渲染红线不渲染例外。
- R4 文本层同步（范围=模板侧）：模板 workflow.md（Phase Index、1.1、两个 state 块、Guardrails、1.4/1.5）、模板 brainstorm SKILL、模板 adapter SKILL、模板 3 个 hook 的 planning 分支提示、模板 command 文档 planning 分支（`.opencode/commands/trellis/start.md` 与 `.opencode/.claude` 两份 `commands/trellis/continue.md`），全部体现两段式、阶段 B 前置条件（PRD 已敲定）与 R3 例外。
- R5 research 定位：1.1 文本注明起草 PRD 期间可按需执行 1.2 research，发现写 `research/`；不新增强制前置 research 阶段。
- R6 改动范围：**仅模板侧**（`templates/embedded-c-overlay/`），根目录 `.trellis/.claude/.codex/.opencode` 零改动（Q2 已敲定）。
- R7 零代码约束：本任务不改任何 Python/JS 逻辑（gate、task.py、hook 代码、plugin）；hook 只改提示字符串。既有文本钉住测试（`test_review_profile_contract.py` 禁 `validate_planning_gate` 字样、`test_step_detail_platform_hints.py` 锁 `--step 1.1` 输出结构、`test_opencode_platform_contract.py`、`test_review_severity_adjudication_contract.py` 等）不得被新文本击穿。
- R8 审批边界：PRD 敲定或 R3 例外只允许编写规划产物，不授权实施。复杂任务的 `Planning Convergence: ready`、`Final summary ready: yes` 与 `planning_ready=true` 只能在 design/implement 和技术决策都完成后设置；阶段 A 用自由文本记录需求收敛，整体状态仍为 pending。完整计划最终摘要仍须后续用户显式批准。轻量 PRD-only 任务可将 PRD 摘要作为最终摘要，不额外增加一次确认。
- R9 例外与返工：保留 R3 两类例外，但明确“无需额外 PRD 确认”不等于“可以跳过 PRD、证据检查或未决 user-owned 决策”；有此类未决问题仍须先澄清，不得用完整规划指令代替用户决策。设计中发现需求实质变化时，更新 PRD，重新核对敲定记录或例外依据，并重新呈交最终摘要；旧批准不覆盖新计划。

## Acceptance Criteria（已收敛，范围=仅模板侧）

- [x] 模板侧 planning 任务的逐轮注入文本（两个 state 块 + 3 个 hook planning 分支提示）明确两段式时序，且红线与例外条款同载体出现。
- [x] 模板 1.1 步骤文本经**真实 CLI** 验证（`get_context.py --mode phase --step 1.1`，cwd=`templates/embedded-c-overlay`）含两段式时序与例外条款，不做纯文本断言（python.md:171 教训）。
- [x] 模板 workflow.md 的 Phase Index、Guardrails、1.4/1.5 与新时序一致；1.4 门禁校验集描述不变（gate 无新增校验）。
- [x] 模板侧受影响 SKILL 副本同步一致（brainstorm 模板 ×1；adapter 模板 ×2），command 文档 planning 分支（start.md + 两份 continue.md）与新时序一致，无残留矛盾旧表述；根侧 SKILL/hook/workflow/command 副本零改动。
- [x] 三个平台的 Hook 输出覆盖无 PRD、仅 PRD、design/implement 已齐三种分支；每种输出都同时说明适用的红线、两类例外和实施仍需最终批准，不能只在无 PRD 分支出现。两个 continue.md 只核对兼容性，不重复定义规划协议。
- [x] 人工场景核对覆盖：默认复杂任务、两类 R3 例外、轻量 PRD-only、Codex inline、旧任务继续规划、阶段 B 需求返工；阶段 A 不提前标记整体 ready，例外不消除未决问题或最终批准。
- [x] 零代码逻辑改动：diff 仅限模板侧 Markdown 文本与 hook 提示字符串；`planning_gate.py`、`task.py`、hook 逻辑、plugin 行为零变化；`VERSION`、`history/`（manifest/migrations/对象）零变化。
- [x] 模板测试套件全绿（`-s templates/embedded-c-overlay/.trellis/scripts/tests`；既有文本钉住测试不被新文本击穿）；根套件回归全绿；基线失败/跳过单独记录，不冒称通过。根侧零源改动以实施前后文件基线证明。受影响 hook 文件 `py_compile` / `node --check` 通过；`git diff --check` 干净。

## Out of Scope

- hook 写入拦截（Q1 的 B 档）与 start gate 新增校验（C 档）——用户已明确选 A，不做。
- 不做 transcript 级"用户真实发言轮次"校验（上轮讨论的重方案，未选）。
- 不改 Phase 2 / Phase 3 行为。
- 不改 grill-me 上游 SKILL 本体。
- 不改变 Codex inline 的派发/JSONL 规则或 start gate 校验集。`planning-inline` 是工作流提示块名，不是另一种任务状态；inline 任务仍可为 `status=planning`，同样适用两段式文本约束与既有审批规则。
- 不修复 `python.md:135` 过时表述（属 spec 更新，Phase 3.3 或独立任务处理）。
- 不改 `VERSION`、`history/`（manifest/migrations/canonical 对象）、README、集成指南：按 `overlay-upgrade.md:139-144` 维护契约与 09-24 先例，模板正文变化对应的资产提升归 v1.4 发布收尾任务（`10-02-0134-trellisforge-1-4-upgrade`）经 `gen_migration.py`/`verify_assets.py` 处理；接受发布分支内 live 模板相对 1.3 manifest 的已知漂移窗口（失败矩阵第 1 行：漂移期安装/升级 fail closed，与 09-24 先例同模式）。

## Spec References

- `.trellis/spec/main/tooling/index.md` — 工具仓库规范索引；质量检查命令（单测/py_compile/git diff --check）与开发前检查清单。
- `.trellis/spec/main/tooling/python.md` — 规划门禁既有合同（校验 A/B、文本同步义务、hook 禁词）、根/模板分叉声明与"不得以同步名义回改"约束、测试写法约定（真实 CLI 送达验证）。
- `.trellis/spec/guides/index.md` — 跨层思考触发条件（本变更横跨 workflow/SKILL/hook/gate 多层文本与代码合同）、修改前先搜索消费者规则。
- `.trellis/spec/guides/cross-layer-thinking-guide.md` — 核对 workflow 文本到 CLI、Hook 和平台提示的实际送达链。
- `.trellis/spec/main/tooling/templates-and-docs.md` — 模板侧交付与根侧禁改的单向同步边界。
- `.trellis/spec/main/tooling/overlay-upgrade.md` — live 模板漂移、版本资产维护和发布收尾责任。
- `.trellis/spec/shared/trellis-maintenance.md` — 保留工作流定制和目标仓库运行状态。

## Planning Convergence

- PRD 已由用户于对话中显式敲定（2026-10-06，用户指令"开始写design和implement吧"即 R2 敲定 + R3 例外条款触发的阶段 B 准入）。
- Status: ready
- Blocking user decisions: 0
- Blocking technical decisions: 0
- Final summary ready: yes

- 2026-10-09 计划审查：已修正 inline 口径、阶段 A/B ready 边界、Hook 分支覆盖、验收与回滚说明。此次请求授权计划修订；`plan_approved` 仍为 false，未启动实施。

## Notes

- Keep `prd.md` focused on requirements, constraints, and acceptance criteria.
- Lightweight tasks can remain PRD-only.
- For complex tasks, add `design.md` for technical design and `implement.md` for execution planning before `task.py start`.

## Implementation Results

2026-10-09 用户批准并要求主会话直接实施；八个模板文件已完成。验收结果详见 final-report.md：模板 273 OK；根套件有一项无关缺文件失败，不能视为全绿；范围基线及独立审查确认未引入根源回归。
