# 执行计划：规划阶段两段式拆分（仅模板侧，纯文本层）

前置：`task.py start` 后进入 Phase 2；首个源编辑前须有批准的 `execution-plan.json`（`plan.py` 创建并批准）。改动全部位于 `templates/embedded-c-overlay/`；每组完成后跑该组验证，全部完成后跑终验。

## 有序清单

### Step 0：保存基线并核对合同

- [x] 保存实施前 `git status --porcelain`、8 个预计修改文件的内容/哈希和本任务产物清单到本任务 `research/`，区别其他已有任务目录；根侧禁改以基线差异核对，不能用“套件全绿”代替。
- [x] 实际运行根/模板单测，记录当前失败与跳过；不把历史“201+ 全绿”当作本次基线。
- [x] 按标题、标签和函数定位改动点；下列旧行号只用于导航。
- [x] 统一 R8/R9：阶段 A 只记录 PRD 需求收敛，整体仍 pending；阶段 B 全部产物/技术决策就绪后才标 ready。R3 免去独立 PRD 确认，不免去 PRD、未决 user-owned 澄清或后续最终实施批准。

### Step 1：workflow.md（模板 `.trellis/workflow.md`）

- [x] 1.1 Phase Index ASCII `:147` Phase 1 行补 PRD-first 语义
- [x] 1.2 Planning Artifacts `:165` 追加时序句（design/implement 仅在 PRD 用户敲定后或 R3 例外）
- [x] 1.3 Phase 1 步骤列表 `:184` 1.1 行括注改两段式
- [x] 1.4 `[workflow-state:planning]` `:192-199` 加红线+例外（同块）；保留 `otherwise default to \`standard\``、start-gate 句
- [x] 1.5 `[workflow-state:planning-inline]` `:207-214` 同款；保留同款钉住串
- [x] 1.6 Rules 第 5 条 `:305` 补阶段 A 缺产物也有效的语义
- [x] 1.7 Guardrails `:354` 后新增一条锚（红线+例外同条目）
- [x] 1.8 1.1 节 `:412-466`：`:425` bullet 补 "after the user explicitly locks the PRD"；收敛流程（`:434-447` 区域）插入 阶段A→PRD摘要→显式敲定→敲定行入prd.md→阶段B 时序与 R3 例外句；`#### 1.1` 标题、Spec discovery 段、convergence block 代码块逐字保留
- [x] 1.9 1.4 `:567` 补前置敲定句；`:569` gate 校验集描述**逐字不动**
- [x] 1.10 1.5 表 `:575-588` 新增一行（complex：design/implement 晚于 PRD 敲定或例外留痕 ✅）

验证 1（真实 CLI，workdir=`templates/embedded-c-overlay`）：

```powershell
python ./.trellis/scripts/get_context.py --mode phase --step 1.1
python ./.trellis/scripts/get_context.py --mode phase
python ./.trellis/scripts/get_context.py --mode phase --step 1.1 --platform opencode
python ./.trellis/scripts/get_context.py --mode phase --step 1.1 --platform claude
python ./.trellis/scripts/get_context.py --mode phase --step 1.1 --platform codex
```

预期：`#### 1.1` 出现；输出含两段式时序与例外条款；Phase Index 渲染正常；平台过滤正常（python.md:171 教训：不做纯文本断言）。

### Step 2：三个 hook 提示字符串（只改字符串）

- [x] 2.1 `.claude/hooks/session-start.py`：无 PRD 返回和有 PRD 共同返回均补红线、两类例外与最终批准边界，覆盖缺设计产物和产物已齐路径
- [x] 2.2 `.codex/hooks/session-start.py`：同上，保留分支结构和派发行为
- [x] 2.3 `.opencode/lib/session-utils.js`：同上，只编辑模板字面量，不改 plugin 逻辑

验证 2：

```powershell
python -m py_compile templates/embedded-c-overlay/.claude/hooks/session-start.py templates/embedded-c-overlay/.codex/hooks/session-start.py
node --check templates/embedded-c-overlay/.opencode/lib/session-utils.js
```

用 `rg` 自查：三个文件新增文本无 `validate_planning_gate` 字样。借用既有测试加载方式/Node harness，在临时任务目录调用实际 Hook 渲染入口，分别核对无 PRD、仅 PRD、设计产物已齐的输出；不是只读源文件。记录每个平台结果，不把 Python 输出当成 Node 已验证。

语法检查产生的 `.pyc`/`__pycache__` 不进入交付；基线区分已有缓存，只清理本次生成的文件或使用临时缓存目录。

### Step 3：brainstorm SKILL（模板 `.opencode/skills/trellis-brainstorm/SKILL.md`）

- [x] 3.1 Planning Flow step 6 `:61` 拆为 敲定点 step + 阶段 B step，原 7/8/9 顺延
- [x] 3.2 `:83` zero-question 路径与例外措辞对齐
- [x] 3.3 Artifact Rules `:172` 补时序句
- [x] 3.4 Quality Bar `:193-201` 新增敲定痕/例外痕条目
- [x] 3.5 `:141` lightweight 句仅确认无矛盾，不强行加句

### Step 4：adapter SKILL ×2（byte-identical）

- [x] 4.1 `.opencode/skills/__PROJECT_PREFIX__-trellis-grill-adapter/SKILL.md`：step 3 `:59-61` 限定阶段 B；step 5/6 间插入敲定点新 step（例外留痕），后续 step 顺延重编号；Phase Boundary `:96-106` 加红线+例外
- [x] 4.2 `.agents/skills/__PROJECT_PREFIX__-trellis-grill-adapter/SKILL.md` 同步为**逐字节相同**

验证 4：

```powershell
python -c "import pathlib; a=pathlib.Path(r'templates/embedded-c-overlay/.agents/skills/__PROJECT_PREFIX__-trellis-grill-adapter/SKILL.md').read_bytes(); b=pathlib.Path(r'templates/embedded-c-overlay/.opencode/skills/__PROJECT_PREFIX__-trellis-grill-adapter/SKILL.md').read_bytes(); assert a==b, 'adapter mirror drift'; print('IDENTICAL')"
```

### Step 5：command 文档

- [x] 5.1 `.opencode/commands/trellis/start.md` planning+prd 分支补前置敲定、R3 两类例外及最终批准边界；保留钉住串（`--platform opencode`、五个 level、`task.py start`、列举句）；不引入 STALE_ENUMERATIONS
- [x] 5.2 两份 `continue.md` 零改动；把"已兼容"评估结论写入 check 报告

### Step 6：终验（全绿后才可报完成）

```powershell
python -B -m unittest discover -s templates/embedded-c-overlay/.trellis/scripts/tests -p "test_*.py"
python -B -m unittest discover -s .trellis/scripts/tests -p "test_*.py"
git diff --check
git status --porcelain
```

- [x] 模板套件全绿（数量按实际输出记录；重点：test_step_detail_platform_hints、test_review_profile_contract、test_opencode_platform_contract、test_review_severity_adjudication_contract、test_review_fix_ownership_contract、test_dispatch_chain_contract）；跳过项单独说明
- [x] 根套件回归全绿；若存在基线失败，报告具体原因与归属，不冒称通过，也不扩大任务修复范围
- [x] 相对 Step 0 基线，本任务新增差异只位于模板允许文件与本任务目录；保留其他已有任务目录。`VERSION`、`history/`、根自用工作流/Hook/SKILL 与 `AGENTS.md` 没有本任务引入的变化
- [x] `rg` 与实际输出联合复核：state 块 / 1.1 / Guardrails / Hook 各返回分支 / SKILL / start.md 中红线与两类例外均同载体出现；只匹配关键词不等于验收通过
- [x] 人工核对 PRD Acceptance Criteria 的场景矩阵，特别是阶段 A pending、inline 非豁免、例外不授权实施、旧文件保留以及需求变化后旧批准失效
- [x] 发布交接记录列明模板变更文件、漂移窗口及接收任务 `10-02-0135-readme-integration-guide-upgrade-patch`（归属 1.4 父任务）；发布前由收尾任务重建/校验资产并验证安装升级。本子任务单测通过不等于可以立即发布

## 风险文件与回滚点

| 载体 | 风险 | 回滚 |
|---|---|---|
| workflow.md | 钉住串及 runtime 解析结构破坏 | 按 Step 0 基线撤销本任务差异，保留用户改动 |
| session-utils.js / 两个 session-start.py | 字符串引号/转义或输出分支遗漏 | 撤销本任务字符串差异，重跑语法和实际渲染检查 |
| adapter ×2 | 两副本漂移 | 对照基线和本任务差异同步修正，保留非本任务改动 |
| start.md | STALE_ENUMERATIONS / level 钉住或遗漏一类例外 | 撤销本任务差异并核对路由语义 |

这些文件共同定义同一协议，不能宣称任意单步回滚仍然一致；关联载体回滚后重新核对完整文本合同，不使用整文件 checkout 清除用户改动。

## Review gate

- Review level: `standard`（prd.md Workflow Settings）→ Phase 2.2 派发一次独立 `trellis-check` agent，范围=affected-scope（本任务完整差异、直接消费者、一跳依赖和相关 Spec）；修复后主会话复验，只有证据失效才新增独立审查。此约定用于将来的实施审查。
- check 报告须分开陈述：静态检查（py_compile/node --check/git diff --check）、模板套件、根回归、真实 CLI 1.1 验证、下游影响（漂移窗口归属 1.4 发布收尾）。

## start 前置（Phase 1.3/1.4 收尾）

- [x] `implement.jsonl` / `check.jsonl` 已策展（种子行已删）
- [x] `planning_ready=true` → 最终摘要呈交 → 用户批准 → `plan_approved=true` → `task.py start`

## Execution Results

执行计划 revision 2 已保留根单测 fail；根回归证据改为可重放哈希/失败归属核对。所有已勾选项的例外和真实执行结果以 final-report.md 为准，勾选不表示根单测全绿。
