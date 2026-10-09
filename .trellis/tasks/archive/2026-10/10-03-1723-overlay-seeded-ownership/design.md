# 技术设计：覆盖层去定制化（seeded 所有权 + 槽位 + 通用化正文）

依据：`prd.md`（User Decisions 1-7）、`research/01-conflict-anatomy.md`、`research/02-plan-review.md`、`.trellis/spec/main/tooling/overlay-upgrade.md`。

## 1. 架构总览

三层内容归属，替代现状"全 managed"：

| 层 | 载体 | 升级行为 |
|---|---|---|
| 官方协议正文 | managed 文件（槽位标记之外） | 三方合并照旧，冲突 fail closed |
| 项目增量规则 | managed 文件内 `tf:slot` 命名槽位 | 不参与合并，逐字节回填 |
| 项目事实 | seeded 文件（spec/shared 4 件 + `.opencode/.gitignore`） | 永不比对/合并/写入（交接升级除外，见 §3） |

不新增渲染 token；PROJECT_PREFIX/PROJECT_NAME 体系不变。

## 2. 所有权模型（R2）

### 2.1 manifest 与校验

- `ownership` 枚举扩为 `managed | adoption-baseline | seeded`（TrellisForgeOverlay.psm1:416）。
- `Assert-OverlayLiveTemplateMatchesManifest` 校验范围扩为 managed+seeded（:567-568）：种子正文属于模板交付物，同版本漂移同样 fail closed。adoption-baseline 特例与 AGENTS.md.trellisforge-template 跳过逻辑不变。

### 2.2 seeded 路径集（v1.4 首批，写入交接清单）

- `.trellis/spec/shared/validation.md`、`hardware-contracts.md`、`repository-layout.md`、`index.md`
- `.opencode/.gitignore`（内容属"项目产物事实"；转 seeded 后本地加行永久合法，根治 add-conflict 类）
- `trellis-maintenance.md` 保持 managed（内容是 Trellis 自身维护协议，非项目事实）。

### 2.3 安装器

seeded 与 managed 同路径写入（首装落种子正文；冲突预览、`-Force` 备份、事务回滚语义全部不变）。安装器不做槽位感知合并（`-Force` 仍是整文件覆盖 + 备份）——合并智能只属于升级器，保持单一职责。

### 2.4 升级器分类分支

dst 条目 `ownership=seeded` 时，在 managed 的 add/canonical/merge 分支之前分类；目标路径仍经过安全校验，目录或父路径为文件时 unsupported。

| 来源状态 | 磁盘状态 | 分类与行为 |
|---|---|---|
| 已 seeded | 存在 | seeded-kept；只允许读取审计哈希，不比较内容、不写文件 |
| 已 seeded | 缺失 | seeded-kept，说明用户删除；不重新播种，收据不包含此缺失路径 |
| 来源 managed/adoption-baseline，经合法链交接 | 存在 | §3 的 C 语义 |
| 来源 managed/adoption-baseline，经合法链交接 | 缺失 | add，首次交接播种目标种子 |
| 来源无此路径（首次引入 seeded） | 存在 | seeded-kept；没有 old 基线，保守保留已有文件 |
| 来源无此路径（首次引入 seeded） | 缺失 | add，播种目标种子 |

已 seeded → managed/adoption-baseline 属不支持的重新接管，unsupported。seeded 退出目标集合须有显式 remove，文件留盘并退出收据；ownership 动作不算覆盖来源独有路径的 remove。

应用层用显式状态映射决定写入：`add|update|user-merged|seeded-refreshed` 可进入 `$writes`；`already-current|seeded-kept` 不可进入。不得沿用当前“非 already-current 一律写入”的 else 分支，否则 seeded-kept 的空 Content 会覆盖用户文件。失败报告仍按现有合同只列阻断项；成功预览控制台展示 seeded 分类，不为成功状态新增 report 文件合同。

### 2.5 收据

存在的 seeded 文件记录三哈希：canonical=目标种子对象，baseline=目标种子渲染哈希，installed=磁盘实测哈希（保留现有 LF 规范化口径，仅审计，不据此决定升级）。已 seeded 且被用户删除的文件不写 files[] 行，不伪造空文件哈希或引入 nullable 字段；文件归属依据来源版本 manifest，不依赖收据是否含该行。schema 不变 → preserve-schema-1；1.0 入场仍 bootstrap-schema-1。被保留文件的原始字节与规范化审计哈希是两个不同合同。

## 3. 交接语义（Q1=C，已定案）

managed→seeded 的那一次升级，逐路径执行：

- `hash(磁盘正文, LF 规范化) == hash(old canonical 渲染)` → 未定制：写入新种子正文，status `seeded-refreshed`。
- 否则 → 已定制：磁盘原样保留，status `seeded-kept`。

判定基准是**磁盘实测 vs 实际来源版本渲染基线**，不信任收据 installed 哈希。来源为 adoption-baseline 时同样使用该来源对象；1.0 无收据使用 1.0 基线。跨多个版本仍一步直达目标种子，不用交接中间版本正文作 old。来源无路径时没有可比较的基线，按 §2.4 保留/播种，不虚构 old。交接后保留用户修改和删除状态。

## 4. 结构链扩展（R5）

- `allowedActions` 增加 `ownership`（TrellisForgeOverlay.psm1:507）。动作形状：`{"action":"ownership","path":"<未渲染相对路径>","to":"seeded"}`。
- 校验（Get-OverlayStructuralChain）：`to` 仅允许 seeded；path 必须是安全的未渲染相对路径。在**动作所属相邻步骤的 left/right manifest** 中校验 left=managed/adoption-baseline、right=seeded，不能拿整次升级的端点 manifest 代替；非法/重复动作 → unsupported。
- 每一对相邻 manifest 中 managed/adoption-baseline→seeded 的路径必须恰有一个 ownership 动作；漏声明、无实际变更的声明、seeded 反向接管均 unsupported。目标首次新增 seeded 不需要 ownership 动作。对整链重复同路径声明拒绝；遇 rename 与 ownership 同路径组合也拒绝，本轮不实现复合重命名转权。旧版本不含 seeded 的历史链保持原行为。
- 升级器聚合动作后，ownership 动作只影响 §2.4/§3 的交接判定，不产生独立写盘动作。
- 真实 `1.3-to-1.4.json` 与 `versions/1.4/manifest.json` 属发布资产，由收尾任务生成；本任务只交付机制 + 合成夹具测试 + 交接清单（AC7）。

## 5. 槽位机制（R4）

### 5.1 标记、载体与字节解析

- UTF-8 输入按原始字节分行，槽体范围为 START 行换行之后至 END 行开头之前；保存 byte[]、偏移、标记及原始换行。只对槽外骨架做 LF 规范化用于合并；不得先规范化整个文件后再声称逐字节保留。
- 标记语法按载体明确配对：Markdown 用 `<!-- tf:slot project-rules START -->` / END；代码实际注释区可用 `#` 或 `//`，前后必须同一种语法。行内空白只接受空格/制表符，不用可跨行的 `\s`；HTML 标记必须闭合。包含 tf:slot 的损坏标记行不能被当普通文本略过。
- Codex TOML 槽放在 developer_instructions 多行字符串**内部**，使用 Markdown HTML 标记；配置文件外面的 `#` 注释不传给代理，不能作为规则入口。首批模板将该字段改为三单引号的 TOML literal multiline 字符串，避免用户规则中的反斜杠被 TOML 当转义。槽体禁止三单引号闭合串及 TOML 禁止的控制字符；预检据此阻断，模板与安装结果用 tomllib 验证。改换字符串载体前确认现有解码后提示词保持相等，不把转义语义差异当通用化修改吞掉。
- 模块级纯函数接受原始 UTF-8 字节并返回骨架和槽表。old/new 模板自身须先有效，再检查磁盘允许槽名是 old∪new；不配对/重复/嵌套/未知/缺少 old 已定义槽标记 → unsupported。
- 解析在 managed canonical 相同、同版本幂等、普通 merge 等快捷分支之前运行；空缺磁盘文件按既有 add 规则生成新文件。完全没有槽位标识的旧文件保持原合并行为。
- 同版本分支必须移出当前入口第 61 行附近的提前 exit：先验证 overlay/项目参数、目标 manifest/live 与目标 managed 槽位，再 already-current 退出。此分支不调用要求 from<to 的结构链函数、不补缺失文件、不写收据。无槽位且清单匹配的历史同版本行为保持内容幂等。

### 5.2 合并算法（包裹现有 git merge-file 单次调用）

1. 解析 old/current/new 的槽表，用同一确定性占位行清空每个槽体，生成三个官方骨架；槽体不进入 git merge-file。
2. old 中有且 current 中有：保存 current 原始槽体。new 首次新增而 current 没有：采用 new 默认；current 已提前加入 new 合法槽：保留该槽体，由骨架合并决定槽位置。删除 old 已有标记属于损坏，不推断为合法缺槽。
3. old 有但 new 删除：current 槽体与 old 默认按既有 LF 规范化比较相等（包括出厂指引非空），或槽体严格为空时允许删除；有其他用户内容则 conflict，即使只有空白也不静默吞掉。
4. 仅执行一次骨架三方合并。0 为干净；1..127 为冲突并保留候选；其他码工具错误 unsupported。干净结果再次验证 new 槽布局，缺槽/重复布局不回填、不写盘。
5. 先转换槽外正文换行，再在占位位置拼接 current 原始 byte[]（新增槽拼接 new 默认）。写入对象/事务入口支持可选原始字节 payload；槽位路径直接 WriteAllBytes，不能再次对完整结果调用 ConvertTo-OverlayLineEndings。哈希、备份与回滚统一使用最终字节；审计哈希仍沿用规范化口径。
6. 冲突候选能可靠回填时包含真实用户槽体；不能可靠回填或删除定制槽时，另存原始 current 完整文件作为诊断附件，并在 report 中给出其路径。候选及附件仅写 Git 元数据运行目录，不丢弃用户内容，也不应用部分结果。

保护只针对已经在槽内的内容。1.3 及更早项目的领域词定制在槽外，首次迁移遇同行修改仍可能冲突；人工审查候选、把可持续规则搬到槽位或 seeded spec 后重新预检。不能自动识别并删除旧项目规则。

### 5.3 首批槽位落点

- 8 个实际落点：`.trellis/agents/{check,implement}.md`、`.claude/agents/trellis-{check,implement}.md`、`.codex/agents/trellis-{check,implement}.toml`、`.opencode/agents/trellis-{check,implement}.md`。各一个 project-rules 槽，放在主体提示词末尾（Codex 为多行字符串闭合之前），避免依赖不同代理不存在的“输出格式段”。默认槽体为一行 HTML 注释指引。规则只对当前文件对应代理生效；通用项目规则写 AGENTS.md/seeded spec，不把 8 个同名槽视为自动同步。
- `AGENTS.md` 不接入：下游 AGENTS.md 本就非受管（安装器落 `AGENTS.md.trellisforge-template` 供人工合并），其 TRELLIS:START/END 块维持现状。
- review SKILL、workflow.md 暂不放槽（用户增量规则的合法入口收敛到代理文件槽位 + seeded spec，避免槽位泛滥）；机制通用，后续版本可按需落点。

## 6. 受管正文通用化（R1，内容工程）

### 6.1 改写规则

- 领域词按固定映射表中性化：public headers→public interfaces；target builds→project-defined builds；hardware validation→target validation (user-confirmed)；hardware contracts→project contracts；embedded C project→this project；"Never invent generic Web lint/type-check commands for this embedded C project"→"Never invent commands this project has not defined; the authoritative command inventory lives in AGENTS.md repository facts and `.trellis/spec/shared/validation.md`"；报告栏目 `Target builds:`→`Builds:`、`Hardware validation:`→`Target validation:`。
- 每个独立代理/注入入口至少保留一次权威指向句（AGENTS.md 仓库事实 + spec/shared），无需每个被替换短语后重复插入。
- 协议句逐字保留：adjudicated count 主语句（templates-and-docs.md:26-30 合同）、链遍历义务句、`Do not return after a single phase`、报告结构、parity 合同文本。
- review SKILL 的 ISR/DMA/Flash/寄存器风险例举 → 改为"按项目 spec 定义的风险类别（并发、资源生命周期、平台/OS 合同、发布风险）"，embedded 具体例移入 seeded 种子文件。

### 6.2 Parity 与镜像红线

- `execution_contract()`（subagent_prompt_policy.py）↔ `STATIC_EXECUTION_CONTRACT`（session-utils.js）逐字相等、无裸双引号；改动任一侧必须同步另一侧并跑 `test_subagent_prompt_contract.py`。
- 本轮已核实：Codex/Claude Hook 与 OpenCode 插件中的 target builds / hardware validation 位于各自角色提示词，**不在 execution_contract() 的共享 parity 文本内**。统一改写角色指令语义，保留平台差异；共享合同与 JS 静态兜底作为不应改变的回归防线。实施前消费者检索仍须基于当时快照重新确认。
- 仅本来逐字一致的 SKILL/代理镜像按“改一份、复制同步、哈希核对”处理；带平台工具、frontmatter、角色协议差异的文件保留差异，核对共享合同语义，不强行整文件相等。canonical 去重只是同字节复用对象，不要求不同平台内容相同。

### 6.3 种子内容

spec/shared 4 件转 seeded 时正文保留 embedded-C 预填，文件头加一行归属说明；`.opencode/.gitignore` 种子正文不变。归属变更依靠发布 manifest/结构链生效，不能把加文件头当成已经完成转权。

### 6.4 领域扫描边界

- 对提示词正文、工作流行为指令、Hook/插件注入字符串扫描，不能用整个 managed 文件树的 hardware 等关键词零命中代替语义审查。
- 明确排除 seeded 内容、AGENTS.md.template 的 embedded 项目规则示例、语言适配文档中的解释、测试领域夹具/负断言、路径引用（如 hardware-contracts.md）和不可改的协议标识；允许命中清单必须含路径、位置与原因。
- AGENTS.md.template 的 TRELLIS 官方工作流块仍属通用化检查范围；项目事实示例保留。这样保留“embedded 开箱即用”且不把路径名误当领域指令。

## 7. 文档（R6/R7）

- `templates/embedded-c-overlay/TEMPLATE-CONTENTS.md`：新增 seeded/槽位说明 + `.git/info/exclude` 指引，保留已归档 10-02-0235 的测试守卫。
- `templates/language-adaptation/non-embedded-c-workflow-replacements.md`：从"逐文件领域词替换表"改写为"新模型适配指引"（改 seeded 文件 + AGENTS.md 填空 + 代理槽位；受管正文无需替换）。
- README / 接入指南：只写交接清单，由收尾任务落地。

## 8. 测试策略（R7）

### 8.1 合成夹具（根 tests/ 新增，不污染真实 history/）

- 构造临时 Forge 发布树：复制 tools/，生成安装器完整清单所需的最小合法模板、objects、versions/9.0|9.1|9.2 及两条相邻 structural 步骤；目标 VERSION 与 live 同步切换以验证 9.0→9.1→9.2 及 9.0→9.2。单独生成 versions/1.0 无收据夹具（入口不接受无收据 9.0）。驱动副本入口，所有合成资产仅在临时目录，不污染真实 history/migrations/VERSION。
- 矩阵：
  - seeded 交接：未定制→seeded-refreshed；已定制→seeded-kept 零写入；首次缺失→add；后续删除→缺失保持且不进收据；首次新增但已有磁盘文件→保留；1.0 无收据与多跳链直达同规则。至少 9.0/9.1/9.2 三版支持第二次升级，不用两版夹具声称验证了后续升级。
  - ownership 动作：合法迁移、`to` 非法、path 不在 src/dst、重复声明 → 各自 unsupported。
  - 槽位：官方段变更+槽内用户内容（中文、空白、LF/CRLF 混合）→ 原始槽体不变；首次增槽/提前合法增槽；删除默认非空指引或严格空体成功，删除用户定制 conflict；标记四类损坏、删除既有标记、canonical 相同及同版本快捷分支均 fail closed；TOML literal 字符串与诊断附件覆盖。
  - live 断言：seeded 条目漂移 → unsupported。
  - 幂等：同版本升级文件内容零变化，先验证槽位有效性；缺失 seeded 保持删除。首装重复无 Force 拒绝；Force 备份覆盖；故障注入验证文件与旧收据回滚。原始字节写盘也必须进入同一事务。
- 历史资产不可变。当前 live 已有 12 个文件与 1.3 canonical 不一致（本轮只读哈希比对，见 research/02-plan-review.md），Phase A 真实根套件不可预先承诺全绿；使用匹配历史 live 的临时副本验证旧路径零回归。Phase B 真实入口失败与已接受红窗单列，合成副本必须全绿。

### 8.2 内容侧

- 模板自带契约测试领域锚点更新（3 文件），全套 `python -B -m unittest discover -s templates/embedded-c-overlay/.trellis/scripts/tests -p "test_*.py"` 绿。
- AC1 按 §6.4 脚本化扫描并人工核对允许命中；测试锚点以实际搜索为准，不预设只有 3 文件。Codex TOML 用 tomllib 验证提示词确实含槽位文本，JS 用 node --check 检查改动插件/库。

### 8.3 已知红窗（记录进交接清单）

模板正文改动后，根 `tests/test_overlay_tools.py` 的 live==1.3manifest 断言与 `DESC_ANCHOR` 必红，直至收尾任务生成 1.4 资产并翻转 `TARGET_VERSION`。本任务排序为"机制先行（红窗前全绿）→ 内容集中落地（开红窗）→ 交接清单列明受影响用例"。1.3 周期同现象（当天闭合），v1.4 红窗时长由发布节奏决定，属已接受风险。

## 9. 兼容性与回滚

- 旧链路零影响：1.0→1.3 等既有升级路径的 manifest 无 seeded 条目、结构链无 ownership 动作，新分支不触发；`git merge-file` 单点调用不变。
- 建议将机制与内容分成两个可审查变更批次；本任务未获提交授权，不自动提交或 revert。内容回滚也须保留此前兄弟任务已改的模板基线，不能保证恢复原版 1.3 live（现有兄弟改动可能已使 live 漂移）；回滚后重新执行一致性检查，不把机制验证通过当成发布可用。
- 失败矩阵新增行：槽位标记损坏/未知名/缺失既有标记、删除定制槽、TOML 槽体破坏载体、ownership 非法/缺失/逆向接管、seeded live 漂移 → unsupported/conflict，零写入目标工作树和收据。Git 元数据诊断文件允许写入。
