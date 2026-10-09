# 技术设计：规划阶段两段式拆分（仅模板侧，纯文本层）

## 1. 边界与不变量

- **改动边界**：仅 `templates/embedded-c-overlay/` 下的 Markdown 文本与 hook 提示字符串（Q2/Q3 已敲定；先例 `archive/2026-09/09-24-spec-first-planning-gate`）。根目录 `.trellis/.agents/.claude/.codex/.opencode/AGENTS.md`、`VERSION`、`history/`（manifest/migrations/canonical 对象）全部零改动。
- **机械不变量（R7/Q1=A）**：`planning_gate.py`、`task.py`、`task_store.py`、hook 逻辑、plugin 行为零变化；gate 校验集不新增；不新增 metadata 标记；敲定事实只以自由文本记入 `prd.md`。
- **既有审批链不变**：`planning_ready=true` → 最终摘要 → 用户批准 → `plan_approved=true` → `task.py start` 仍是唯一机械审批链；PRD 敲定点是其**之前**新增的文本层用户确认点，不设机械校验。
- **planning-inline**：它是 Codex inline 的提示块名，不是独立任务状态；两个 state 块都同步两段式。inline 任务仍可为 `status=planning`，仍受既有 start 审批检查；不改变派发模式、JSONL 规则或 gate 校验集。

## 2. 核心文本合同（新增时序）

```
阶段 A（PRD 先行）
  起草 prd.md（期间可按需 1.2 research，发现落 research/）
  → grill-me 逐题消解 user-owned 决策
  → PRD 需求收敛（user-owned 问题清零；整体 Planning Convergence 仍 pending）
  → 呈交 PRD 摘要 → 用户显式敲定
  → 敲定事实以自由文本决定行记入 prd.md（跨会话可见）
阶段 B（设计后置）
  才允许创建/编写 design.md 与 implement.md
  → 技术决策与全部产物收敛 → 整体 Planning Convergence ready
  → planning_ready=true → 呈交完整计划最终摘要并停止
  → 后续用户显式批准 → plan_approved=true → task.py start
例外（R3，必须与红线同载体出现）
  用户显式要求"完整规划"/直接写 design/implement，
  或需求已明确到无未决 user-owned 决策
  → 可免去独立 PRD 确认，但仍须先起草/核对 PRD 并解决未决 user-owned 问题
  → 适用了哪条例外须记入 prd.md；例外不代替完整计划的最终实施批准
轻量任务（PRD-only）
  无阶段 B 产物，PRD 收敛后直接走最终摘要链，不新增额外确认点
老任务兼容
  保留已有 design/implement，不删除、不伪造历史敲定记录
  继续规划时先核对 PRD、现存产物和 R3 依据，再写新增或实质修订的设计
阶段 B 需求返工
  若需求实质变化，更新 PRD 并重新核对敲定或例外依据
  → 旧最终批准失效 → 更新全部相关产物并重新呈交最终摘要
```

**统一语义要素**（各载体按篇幅压缩措辞，四要素不得缺）：
1. PRD 先行 + 用户显式敲定（explicit user lock，非 AI 自报收敛）；
2. 敲定后才写 design/implement；
3. 例外条款与红线同载体；
4. 敲定/例外以自由文本记入 `prd.md`。

英文锚定措辞（模板文本为英文，各载体以此为基础裁剪）：
- 红线："Stage A first: converge `prd.md` with grill-me, present the PRD summary, and obtain the user's explicit PRD lock before creating `design.md` / `implement.md` (Stage B); record the lock as a free-text decision line in `prd.md`."
- 例外："Exception: an explicit request for full planning / design+implement, or a request resolving every user-owned decision, may waive the separate PRD confirmation; still draft/review `prd.md`, resolve any remaining user-owned decisions, and record the applicable exception. Final implementation approval remains required."

## 3. 载体清单（8 个预计修改文件 + 2 个只读核对文件，全部模板侧）

行号仅为旧计划定位线索；实施时按标题、状态块标签和函数分支重新定位，不依赖旧行号。

### 3.1 `.trellis/workflow.md`（模板）

| 位置（当前行号） | 改法 |
|---|---|
| Phase Index ASCII `:147` | Phase 1 行补 "converge and user-lock the PRD before design/implement" 语义 |
| Planning Artifacts `:165` | 追加时序句：complex 任务的 design/implement 仅在 PRD 用户敲定后（或 R3 例外）编写 |
| Phase 1 步骤列表 `:184`（1.1 行） | 括注改为两段式：prd.md first; design/implement after the user locks the PRD |
| `[workflow-state:planning]` `:192-199` | 在现有正文中加红线 + 例外（同块）。**保留钉住串**：`otherwise default to \`standard\``（`:195`）、start-gate 句（`:193`） |
| `[workflow-state:planning-inline]` `:207-214` | 同上（`:210` 同款钉住串保留） |
| Rules 第 5 条 `:305` | 补 "missing design/implement 也有效于阶段 A（PRD 未敲定）" 语义 |
| Guardrails `:351-359` | 新增一条锚：红线 + 例外同条目；紧随 "PRD-only is valid…" 条目之后 |
| 1.1 `:412-466` | 在 `:425` bullet 与 `:434-447` 收敛流程中插入阶段 A/B 时序：收敛 → PRD 摘要呈交 → 显式敲定 → 敲定行入 prd.md → 才写 design/implement；`:425` bullet 补 "after the user explicitly locks the PRD"；加 R3 例外句。**保留** `#### 1.1` 标题、Spec discovery 段（`:416`）、convergence block 代码块（`:438-445`）原样 |
| 1.4 `:567` | "For complex tasks…" 句补前置：design/implement 必须写于 PRD 敲定之后（或例外留痕）。**`:569` gate 校验集描述逐字不动**（验收项） |
| 1.5 表 `:575-588` | 新增一行：complex 任务 design/implement 创建于 PRD 用户敲定之后（或例外留痕）✅ |

### 3.2 三个 hook 的 planning 提示字符串（只改字符串，不动逻辑）

| 文件 | 分支 | 改法 |
|---|---|---|
| `.claude/hooks/session-start.py` | 无 prd 分支 `:392-400` | Next-Action 句后加压缩版红线+例外 |
| 同上 | 有 prd 分支 `:402-427` | `missing_complex` 文案补 PRD 前置条件；返回的共同提示补红线、两类例外与最终批准边界，覆盖 missing_complex 与产物已齐两种路径 |
| `.codex/hooks/session-start.py` | `:281-288` | Next 句后加压缩版红线+例外 |
| 同上 | `:290-304` | complex 文案补前置敲定语义；返回的共同提示补红线、两类例外与最终批准边界，覆盖缺产物与产物已齐两种路径 |
| `.opencode/lib/session-utils.js` | `:255-257` | 模板字面量内加压缩版红线+例外 |
| 同上 | `:259-275` | complex 文案补前置敲定语义；返回的共同提示补红线、两类例外与最终批准边界，覆盖缺产物与产物已齐两种路径 |

**禁词约束**：新增文本不得含 `validate_planning_gate` 字样（`test_review_profile_contract.py:285` 锁定）；hook 内既有钉住串（如 `light/standard/reinforced/comprehensive/`）不在改动区域，保持不动。

### 3.3 brainstorm SKILL（模板 ×1：`.opencode/skills/trellis-brainstorm/SKILL.md`）

| 位置 | 改法 |
|---|---|
| Planning Flow step 6 `:61` | 改为：收敛后先呈交 PRD 摘要、取得用户显式敲定、敲定行记入 prd.md；新 step 7：敲定后（或 R3 例外，留痕）才 create/update design.md 与 implement.md；原 7/8/9 顺延为 8/9/10 |
| `:83` zero-question 路径 | 与例外措辞对齐（no unresolved user-owned decisions → 可直入阶段 B，仍需留痕） |
| Requirement Convergence Gate `:141` | lightweight 句保留；补阶段 A 敲定不受 lightweight 豁免影响的说明可省（轻量任务本就不写阶段 B 产物）——仅确认无矛盾，不强行加句 |
| Artifact Rules `:172` | 补时序句（同 workflow.md Planning Artifacts 措辞） |
| Quality Bar `:193-201` | 新增一条：complex 任务的 prd.md 含 PRD 敲定痕（或例外痕）；design/implement 晚于敲定 |

### 3.4 adapter SKILL（模板 ×2，**byte-identical**，`test_custom_skill_mirrors_byte_identical` 锁定）

`.agents/skills/__PROJECT_PREFIX__-trellis-grill-adapter/SKILL.md` 与 `.opencode/skills/…/SKILL.md`（已核实当前两副本 fc 无差异；frontmatter 也相同，直接同改）：

| 位置 | 改法 |
|---|---|
| Planning Integration step 3 `:59-61` | "update design.md and implement.md" 限定为阶段 B（PRD 已敲定后）适用 |
| step 5/6 之间（`:64-73`） | 插入新 step：决策清单收敛后 → 呈交 PRD 摘要 → 用户显式敲定 → 敲定行入 prd.md → 才进入 design/implement；例外（显式完整规划指令 / 无未决 user-owned 决策）直入阶段 B 并留痕；后续 step 顺延重编号（现 6→7、7→8、8→9、9→10） |
| Phase Boundary `:96-106` | 加红线+例外同段 |

### 3.5 command 文档

| 文件 | 改法 |
|---|---|
| `.opencode/commands/trellis/start.md` `:51-62` | "planning + prd.md exists" 分支补：complex 任务在 PRD 用户敲定后才补 design/implement，同时说明 R3 的两类例外（显式完整规划指令、请求已解决所有 user-owned 决策）及例外不授权实施。**保留钉住串**：`--platform opencode`、五个 level 词、`task.py start`、Review level/Spec References/Planning Convergence/planning_ready 列举句（`:56-62`），且不得引入 STALE_ENUMERATIONS 旧三级文案 |
| `.opencode/commands/trellis/continue.md` `:11-12`、`.claude/commands/trellis/continue.md` `:11` | **评估=已兼容，零改动**：仅陈述 start 需收敛+批准（gate 行为不变），不涉及时序；钉住串 `--step <X.X> --platform opencode`、`This command is only a routing entry point` 不动。评估结论记入 check 报告 |

注：`.claude/commands/trellis/start.md` 与 `.codex/prompts` 不存在（已核实），无需处理。

## 4. 数据流 / 消费者

- 逐轮注入：两个 state 块（SessionStart/hook 渲染）→ 每轮可见红线。
- 按需加载：`get_context.py --mode phase --step 1.1` 从 workflow.md 抽取 1.1 正文 → 阶段 B 细则。
- Skill 载体：brainstorm/adapter 在规划会话中加载 → 操作层时序。
- command 文档：`/trellis:start` 路由 → 状态分支提示。
- 用真实 CLI 和 Hook 渲染输出核对送达，用人工场景矩阵核对语义。既有钉住测试只证明旧合同没有破坏，不能证明新增两段式规则已生效，也不能证明 AI 实际服从文本红线。

## 5. 兼容性

- **下游安装/升级**：installer 动态计算哈希写目标仓库 `.template-hashes.json`，本仓库无静态钉住；但 live 模板相对 1.3 manifest 出现同版本漂移 → 漂移期安装/升级 fail closed（失败矩阵第 1 行）。**已接受**：资产提升归 `10-02-0134-trellisforge-1-4-upgrade` 发布收尾（`overlay-upgrade.md:139-144`），本任务已挂靠该父任务（Q3）。
- **根侧套件**：读取目标按测试文件实际路径和依赖判定，不能笼统声称不读模板。根侧零源改动由实施前后文件基线证明，测试结果只证明被测行为。
- **模板套件基线**：旧计划的“201+ 全绿”是历史记录，不作为当前通过证据。实施前实际运行根/模板套件，记录失败与跳过；实施后核对无新增失败，终验是否全绿以当次输出为准。
- **老任务/进行中任务**：不删除或重建历史产物，不回填未经证实的批准；仍在 planning 的任务继续新增/实质修订设计时核对当前前置条件。已在实施的任务不被本任务强制迁回 planning。

## 6. 取舍记录（工程决策）

1. **纯文本 vs hook 拦截**：Q1=A 已敲定纯文本。代价是约束可被无视；收益是不新增拦截机制或 gate 维护成本。提示字符串仍有语法和送达风险，需要实际验证；既有测试不保证新增流程一定被遵守。
2. **敲定不留机械标记**（R2）：无 gate 消费的标记只是仪式；自由文本决定行跨会话可见且 gate 零改动。
3. **轻量任务不加敲定点**：PRD-only 任务收敛后直接走既有最终摘要+批准链，避免双重确认仪式；R1 红线天然满足（不写阶段 B 产物）。
4. **例外必须同载体**：防止渲染层只截取红线段导致例外丢失（R3；python.md:237 先例措辞模式）。
5. **continue.md 零改动**：当前只路由至规范工作流，与新时序兼容，因此无需重复协议。“routing-only”不禁止简短路由提示；不能据此声称任何新增句子都违反测试。

## 7. 回滚形态

实施前保存本任务文件基线与变更清单。回滚时只撤销本任务引入的差异，保留其他任务和用户改动；不用整文件 checkout 覆盖工作区。多载体共同定义一套协议，回滚关联组后必须重验其语义一致性。无状态迁移；若以后需要撤销已提交变更，另按用户授权处理 Git，不在本计划中预先授权 revert。
