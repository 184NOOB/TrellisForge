# 覆盖层去定制化：通用代理、播种 Spec 与所有权模型改造

## Workflow Settings

- Review level: standard

## Goal

降低项目定制引起的升级冲突：把 embedded-C 领域内容从通用受管（managed）提示词中移出，改为“通用受管正文 + 播种后归用户（seeded）的项目事实文件 + 受管文件内命名槽位”三层结构。项目事实和槽内规则不再参加官方正文合并；槽外非重叠修改仍沿用三方合并，真正冲突或结构损坏时停止。首次迁移仍可能与历史槽外定制冲突，需要人工处理，不承诺所有存量项目升级零冲突。

## Background And Confirmed Facts

### 冲突根因（本会话已实证）

- 1.2→1.3 升级在多个项目上稳定复现 3 处冲突（本仓库运行目录 `.git/trellisforge-upgrade/20261001-225315-*`、`20261001-230240-*`）：
  - `.codex/agents/trellis-check.toml`、`.trellis/agents/check.md`：项目把 embedded-C 词汇改成本项目词汇（public headers→public interfaces、target builds→installer smoke checks、hardware→downstream/tooling），1.3 又恰好重写同一批行（adjudicated count 语义）→ 同行双方修改，`git merge-file` 必冲突。
  - 相邻融合放大冲突面：1.3 未修改的行（toml "Fix only issues..." 段、check.md 第 7 行）因其紧邻行被双方各自修改、之间无未变行，diff 区域融合仍进冲突块（已用 `git merge-file` 模拟复现，exit=2）。
  - `.opencode/.gitignore`：1.3 新纳管（add 分支），预检要求磁盘与模板逐字节一致（tools/update-embedded-c-overlay.ps1:221-226），本地多一行自我忽略即永久冲突，add 分支无 user-merged 通道。
- 本仓库自身已于 2026-10-01 23:04 按"对齐模板→Apply→事后提交恢复定制"完成 1.3 升级（备份 `.git/trellisforge-backup/20261001-230404-*`，收据 1.3，提交 `2ef9349`）；代价是收据 installed_sha256 与磁盘漂移，且 1.4 若再改同批行会原样复发。

### 领域词分布（模板内实测 grep）

- 受管正文含 embedded-C 领域词的文件约 15 个：`__PROJECT_PREFIX__-trellis-review/SKILL.md`（.agents/.opencode 两份镜像，各 12 处）、`.codex/hooks/inject-subagent-context.py`（10 处，注入提示词内嵌领域句，行 662-762）、`.codex/agents/trellis-check.toml`（9 处）、`.opencode/skills/trellis-check/SKILL.md`（8 处）、`.trellis/agents/check.md`、`implement.md`（各 7 处）、`.trellis/workflow.md`（5 处）、`.claude/.opencode` 四份代理副本（各 5 处）、`.trellis/spec/shared/validation.md|index.md|hardware-contracts.md`、inject-subagent-context 插件/钩子镜像、模板自带契约测试 3 个（各 1 处锚点）、`task_context.py`（1 处）。
- `templates/language-adaptation/non-embedded-c-workflow-replacements.md` 已是一份手工"领域语义替换表"（按文件列出 C/固件语义与替换规则）——本任务将其自动化/废止。
- `AGENTS.md.template` 已含用户填空位（`<BUILD_COMMANDS>`、`<STATIC_CHECKS_AND_TESTS>`、`<HARDWARE_VALIDATION>` 等 token）+ `<!-- TRELLIS:START/END -->` 官方块。安装器输出 `AGENTS.md.trellisforge-template` 供人工合并，并不纳管下游根 `AGENTS.md`；填空和手工合并不等同于本任务的新槽位机制。

### 升级架构现状（overlay-upgrade.md + 模块实测）

- 电梯模型：canonical 对象库 + 每版本完整 manifest + 相邻结构链；三方合并 old 永远取来源 canonical 渲染结果。
- ownership 枚举现仅 `managed | adoption-baseline`（tools/lib/TrellisForgeOverlay.psm1:416）；1.3 manifest 158 个文件全部 managed——spec/shared 等"项目本子"文件目前也参与每次升级三方合并。
- 结构步骤动作白名单 `rename|remove|receipt`，receipt_transition 白名单 `bootstrap-schema-1|preserve-schema-1`（TrellisForgeOverlay.psm1:507-508）；spec 明言结构步骤承载"所有权迁移"类变化（overlay-upgrade.md:80-81），但白名单尚无对应动作。
- live 模板一致性断言只校验 managed 条目（TrellisForgeOverlay.psm1:567-568），adoption-baseline 跳过——seeded 的校验策略需显式设计。
- 收据三哈希：canonical（对象）/baseline（渲染后）/installed（落盘）；installed≠baseline 即"保留了用户定制"（overlay-upgrade.md:70-71）。
- 根回归套件 `tests/test_overlay_tools.py` 用真实 history 资产 + 临时 Git 仓库驱动 PS 入口，硬编码 `TARGET_VERSION = "1.3"` 与领域词锚点 `DESC_ANCHOR`；安装器与升级器都先断言 live 模板==VERSION manifest（powershell.md:17、update-embedded-c-overlay.ps1:108-112）。

### 任务树与发布流程约束

- 本任务已挂入 v1.4 父任务 `10-02-0134-trellisforge-1-4-upgrade`。父任务要求收尾子任务 `10-02-0135-readme-integration-guide-upgrade-patch` 最后执行；本轮发现 children 列表末尾仍有已完成的 `10-02-0302-prd-first-two-stage-planning`，所以不能声称列表顺序已经修正。本任务不改父任务元数据，交接时提醒父任务区分已完成历史项与实际执行顺序。
- 版本号、历史对象、版本 manifest、结构迁移步骤文件、README、接入指南**只属于发布收尾任务**（templates-and-docs.md:18）；本任务不得生成 `versions/1.4`、`1.3-to-1.4.json` 或 bump VERSION。
- 面向下游的修改只落 `templates/embedded-c-overlay/` + `tools/`；根目录自用实例（.trellis/.claude/.codex/.opencode）是只读参考，禁止反向同步（templates-and-docs.md:14-17）；根实例的去定制化通过发布后 dogfood 升级自然获得。
- 共享派发合同 `execution_contract()` 有 Python↔JS 逐字 parity 且禁裸双引号（python.md:241-251）；模板契约测试锁定了大量协议短语——通用化改写必须同步这些测试且不破坏 parity。
- 兄弟任务 `10-02-0235-overlay-selfcheck-false-red` 已于 2026-10-03 完成并归档（`.trellis/tasks/archive/2026-10/10-02-0235-overlay-selfcheck-false-red/`）。其 TEMPLATE-CONTENTS 守卫与 package.json 自检修复是本任务必须保留的基线，不再作为待完成依赖。

## User Decisions（本会话已确认，不再复问）

1. 根治方向 = "驱逐领域词"而非"参数化领域词"：通用受管正文只保留领域中立协议与守护句（"只运行项目定义的检查；未适用报 not applicable；不虚构命令"），领域事实移入项目文件。（用户："这种东西就不应该存在通用的 trellis-check 子代理中"）
2. 项目事实文件采用"播种后归用户"（seeded）所有权：安装时发预填初始版（embedded 项目开箱即用），升级器之后永不再比对、合并或改写。
3. 受管文件内提供命名槽位（标记块）作为项目增量规则的唯一合法通道：升级只动槽外官方正文，槽内内容逐字节保留；解析失败 fail closed。
4. 本机私有忽略项走 `.git/info/exclude`；`.opencode/.gitignore` 首装保持种子正文。转为 seeded 后允许项目共享忽略项自行修改，不再要求下游始终与模板一致；本机私有项仍不写进共享文件。
5. 整体五步方案已获用户批准（"方案就按你刚刚说的那样"）。
6. Q1 存量交接语义 = **C 混合**（用户 2026-10-03 拍板）：managed→seeded 的那次升级按磁盘实测判定——磁盘==来源种子渲染（未定制）→ 写入新种子并转权；磁盘≠来源种子渲染（已定制）→ 原样保留并转权；此后永不合并，零冲突。
7. 红窗处置 = **维持现方案并接受**（用户 2026-10-09 拍板）：Phase B 正文改写照常在本任务内提交，不把正文移交收尾任务、不留发布分支。代价已知且接受——从 Phase B 提交到收尾任务发布 1.4 资产之间，`Assert-OverlayLiveTemplateMatchesManifest` 必失败，master 上的安装器与升级器对任何下游 fail closed（含"装/升到 1.3"），根 `tests/test_overlay_tools.py` 相关用例红。要求：受影响用例与工具入口逐项写进交接清单；验证报告按 `.trellis/spec/shared/validation.md` 口径如实标 `fail (accepted, handoff)`，禁止记成 `pass` 或 `not applicable`。

## Spec References

- `.trellis/spec/main/tooling/index.md`：包索引；质量检查命令清单（单测/py_compile/git diff --check/安装器冒烟）与"构建、硬件验证 not applicable"口径。
- `.trellis/spec/main/tooling/overlay-upgrade.md`：电梯模型合同——manifest/收据/结构链 schema、ownership 枚举、动作与转换白名单、失败矩阵、资产维护契约；本任务改所有权模型与合并行为的权威依据。
- `.trellis/spec/main/tooling/templates-and-docs.md`：发布边界、下游修改默认归属（只改模板不反改根实例）、发布资产归收尾任务、审查循环退出主语合同（adjudicated count 句改写要求）。
- `.trellis/spec/main/tooling/powershell.md`：安装器安全契约（备份、事务回滚、占位符替换、live==manifest 预检）；seeded 写入与槽位合并必须遵守的写盘纪律。
- `.trellis/spec/main/tooling/python.md`：模板↔根实例有意分叉声明、`execution_contract()` parity 与禁裸双引号、模板契约测试清单与运行方式、write_json LF 纪律；约束通用化改写的同步范围。
- `.trellis/spec/guides/index.md`：跨层思考触发条件命中（本任务横跨模板正文/渲染器/升级器/收据/迁移链/测试 6 层）；Pre-Modification Rule（改值先全局搜索消费者）。
- `.trellis/spec/guides/cross-layer-thinking-guide.md`：检查槽体字节在解析、合并、写盘、哈希、回滚之间不被转换丢失。
- `.trellis/spec/guides/code-reuse-thinking-guide.md`：复用合并/事务入口、共享状态分类，避免各入口复制不一致的 seeded 分支。
- `.trellis/spec/shared/validation.md`：检查结果真实分类、真实发布入口与合成夹具验证分开报告。

## Requirements

- R1 通用化受管正文：模板内所有受管提示词/工作流文件（check、implement 代理四平台副本、review SKILL、workflow.md、inject-subagent-context 钩子/插件注入文本、task_context.py 提示语）移除 embedded-C 领域词，改为领域中立措辞 + 通用守护句，并把"命令/证据以项目事实文件为准"的指向写清楚（AGENTS.md 仓库事实 + `.trellis/spec/shared/`）。协议性短语（adjudicated count、链遍历义务、parity 合同句）不得削弱。
- R2 seeded 所有权：首装或首次引入时播种；已有用户文件不覆盖。存量交接遵循 User Decisions #6；来源已为 seeded 的后续升级保留用户内容和删除状态，不因缺失而重新播种。允许为收据审计读取哈希，但不得用于内容比较或覆盖决策。Forge 侧种子交付物仍须通过 live 一致性校验；收据 schema 保持 1。
- R3 领域事实种子文件：seeded 集已在 design.md §2.2 定案——`.trellis/spec/shared/` 的 validation、hardware-contracts、repository-layout、index 四件 + `.opencode/.gitignore`；trellis-maintenance.md 保持 managed（Trellis 自身协议非项目事实）。种子内容保留现有 embedded-C 预填（开箱即用不降级）。
- R4 槽位机制：受管文本文件支持命名标记块；三方合并只吃官方段，用户段按名字逐字节回填；标记不配对/重复/嵌套/未知名 → fail closed 零写入；机制通用实现，首批槽位落点与 AGENTS.md 关系已在 design.md §5.3 定案（check/implement 代理 ×8 副本各一个 `project-rules` 槽；AGENTS.md 非受管不接入）。
- R5 迁移机制：结构步骤动作白名单扩展 `ownership` 动作（managed→seeded）；升级器按 User Decisions #6 的 C 语义处理存量项目（判定用磁盘实测 vs 来源渲染基线，不单独信任收据哈希）；不新增收据 schema 破坏性变更（preserve-schema-1）。
- R6 本机忽略项指引：区分 `.git/info/exclude` 的本机私有项与 seeded `.opencode/.gitignore` 的项目共享项；写入模板侧文档及收尾任务交接清单。
- R7 测试与资产纪律：新机制（seeded 升级行为、槽位合并、fail-closed 解析、所有权迁移动作）用合成夹具（临时 Forge 侧资产树）覆盖，加入根 `tests/`；模板自带契约测试中的领域词锚点同步更新；不生成 versions/1.4、结构步骤文件、不 bump VERSION（移交收尾任务）；`templates/language-adaptation/` 替换表按新架构改写或废止。

## Acceptance Criteria

- [ ] AC1：通用受管提示词/工作流/注入文本中的 embedded-C 领域指令零残留；扫描文件和允许命中按 design §6 分类。种子内容、AGENTS 项目规则示例、路径名、协议标识和测试夹具不作为指令残留，例外必须逐项注明；协议短语与 parity 合同保留。
- [ ] AC2：合成夹具覆盖交接 C 语义、首次引入已有文件保留、首次缺失播种、后续种子修改/删除均不触碰、1.0 无收据直达和多跳交接；seeded-kept 不进入写入列表，缺失文件不伪造 installed 哈希，所有权链与收据一致。
- [ ] AC3：槽内 UTF-8 原始字节（含混合 LF/CRLF、空白、中文）保持不变；新槽默认正确插入；删除未定制槽可成功，删除用户定制槽必须阻断并保留用户内容证据；标记不配对/重复/嵌套/未知/删除既有标记在 canonical 未变和同版本路径也 fail closed；首装代理格式与运行时提示词都有效。
- [ ] AC4：合成完整发布树下首装 seeded 预填正确；重复无 Force 安装明确拒绝且零写入，Force 重装先备份再覆盖；失败回滚恢复文件和旧收据。升级重复执行不改变文件内容，后续用户删除的 seeded 文件仍不重建。
- [ ] AC5：模板契约测试套件全绿：`python -B -m unittest discover -s templates/embedded-c-overlay/.trellis/scripts/tests -p "test_*.py"`；合成机制测试与历史 live 临时副本回归全绿。真实根套件逐项执行，已有/新增发布漂移失败列入交接，其他失败不得归入红窗。
- [ ] AC6：静态检查通过：`python -B -m unittest discover -s .trellis/scripts/tests -p "test_*.py"`、改动 Python 文件 `python -m py_compile`、PowerShell `Parser::ParseFile`、`git diff --check`。
- [ ] AC7：交接清单落盘（任务目录内）：收尾任务需生成的 1.4 资产（manifest/对象/结构步骤/VERSION）、README/接入指南条目、根 tests 锚点更新点，逐项列明。

## Out Of Scope

- versions/1.4 manifest、canonical 对象、`1.3-to-1.4.json` 结构步骤、VERSION bump、README、接入指南（发布收尾子任务 `10-02-0135` 所有）。
- 根目录自用工作流、Skill、Hook、Agent 和产品运行时的改写——发布后通过 dogfood 升级获得。用户最新澄清“我说的是不准改根目录自己的工作流，其他随意”；本次明确允许仅在根 `.trellis/scripts/tests/test_codex_native_wait_contract.py` 清单登记方法同步模板已有 `skipUnless(TEMPLATE_CONTENTS.is_file())` 守卫，不改断言，根无发布清单跳过、模板有清单仍执行。任务规划/研究记录和 C2 的三个根权威 Spec 同样允许。
- 兄弟任务 `10-02-0235-overlay-selfcheck-false-red` 的自检断言修复本体（仅协调文件交集）。
- 新 overlay（如 generic/tooling overlay）的创建。
- 渲染 token 体系扩展（PROJECT_PREFIX/PROJECT_NAME 之外不新增术语 token——领域词走驱逐路线）。

## Coordination And Handoff

- 任务树：本任务是 v1.4 父任务的功能子任务，排在收尾子任务之前；收尾子任务持 gen_migration.py/verify_assets.py 先例（archive/2026-09、2026-10 三处）。
- 兄弟交集：已归档 `10-02-0235` 的修复须保持，模板测试仍在 Forge 与下游两个主语下正确运行。
- 已知风险：模板正文一旦改动，根 `tests/test_overlay_tools.py` 的 live==manifest 断言与 DESC_ANCHOR 将红到收尾任务生成 1.4 资产为止（1.3 周期同现象，窗口当天闭合）；本任务按"机制先行、正文集中落地"排序压缩红窗，并在交接清单列明受影响用例。

## Decision Inventory（2026-10-10 计划审查）

- 仓库事实：安装器重复安装默认拒绝；升级写入列表目前只把 already-current 视为不写；结构链逐相邻版本组合；兄弟自检任务已归档。
- 保留的用户决策：通用化、seeded、命名槽位、交接 C 语义及 User Decisions #7 已接受的发布红窗。
- 工程决策：用字节切片回填槽体；明确首次引入/后续删除状态；逐相邻 manifest 校验转权；发布前以合成树测试机制；保留首次迁移人工处理通道。
- 最新用户授权：任务已批准实施；独立审查后用户澄清禁改的是根自用工作流，其他可修，并已批准上述单个根测试主语补丁。无新增待确认决策；保留原根失败审计，以原271项完整运行（如实报告环境适配/跳过）验收 AC6，不能用基线取证 pass 替代。

## Planning Convergence

- Status: ready
- Blocking user decisions: 0
- Blocking technical decisions: 0
- Final summary ready: yes
