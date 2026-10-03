# 修复覆盖层自检在下游的两项必红断言

## Workflow Settings

- Review level: standard

## Goal

1.3 发布模板把两条只在 Forge 源树成立的断言交付到了下游，导致任何下游项目在
`docs/接入指南.md` 第 9 步的验证命令下必然出现两项红；同时模板核心模块
`execution_plan.py` 的 `format_status` 带一个会静默算错键的默认参数。本任务在模板侧修掉
这三处，并清除同文件内同类的本机路径硬编码，使 1.4 交付到下游的自检真绿、显示不再可能撒谎。

用户价值：下游项目（含在下游工作的 AI）跑验证命令时不再收到无法解释、也无法通过合法手段
消除的红项，不会误判为自己装错、更不会为「修绿」去破坏受管文件或依赖清单；`plan.py status`
与三平台 `<execution-plan>` 面包屑不会再对已登记的最终报告输出假的「未注册」警告。

## Background And Confirmed Facts

### 缺陷一：`TEMPLATE-CONTENTS.md` 登记断言在下游必然崩溃

`templates/embedded-c-overlay/.trellis/scripts/tests/test_codex_native_wait_contract.py:306-309`
的 `test_template_contents_registers_new_tests` 直接 `TEMPLATE_CONTENTS.read_text()`，无存在性判断。
`TEMPLATE_CONTENTS = REPO_ROOT / "TEMPLATE-CONTENTS.md"`（`:35`），
`REPO_ROOT = Path(__file__).resolve().parents[3]`（`:25`）。在模板副本里 `parents[3]` =
`templates/embedded-c-overlay/`，文件存在故绿；装到下游后 `parents[3]` = 下游仓库根，而
`TEMPLATE-CONTENTS.md` 永不交付（该文件 `:61` 自述「仅供 Forge 维护者阅读，不会安装到目标仓库」，
生成器 `EXCLUDED_NAMES` 亦排除之），必然 `FileNotFoundError`。

### 缺陷二：`.opencode/package.json` 存在性断言与接入指南对撞

`templates/embedded-c-overlay/.trellis/scripts/tests/test_opencode_platform_contract.py:186-196`
的 `test_local_package_json_is_gitignored_not_delivered`：`:190-192` 的 gitignore 断言在下游成立；
`:193-196` 的 `assertFalse((OPENCODE / "package.json").exists())` 是 Forge 源树断言，而
`TEMPLATE_ROOT = SCRIPTS_DIR.parents[1]`（`:47`）在下游就是仓库根，正是
`docs/接入指南.md:105-111` 要求本机创建 `package.json` 并 `npm install @opencode-ai/plugin`
的位置——指南与该断言直接对撞。

### 缺陷三：`format_status` 的 `repo_root` 默认参数陷阱

- 签名 `execution_plan.py:2123`：
  `def format_status(task_dir: Path, repo_root: Path | None = None, *, verbose: bool = True) -> str:`；
  消费点 `:2193-2195`：`_artifact_requirement_key(repo_root or live_dir, live_dir, REPORT_FILE)`。
- 机制：`_artifact_requirement_key`（`:1749-1754`）返回 `rel_posix(repo_root, resolved)`，即
  **相对仓库根**的键。登记侧 `cmd_done:1930` 用真实 `repo_root`，`record --artifact` 经
  `_resolve_artifact_path`（`:1744-1746`）写入事件的也是仓库相对键，故 `registered`
  （`:2189-2192`）里存的是 `.trellis/tasks/<task>/final-report.md`。而 `repo_root` 为 `None` 时
  `:2194` 把基准根换成 `live_dir`，键退化为 `final-report.md`，两者永不相等 →
  `:2198-2199` 输出假的 `final-report.md not registered via record --artifact`。
- 影响面：**只影响显示，不影响门禁**（`cmd_done:1906-1931` 用真实 `repo_root`，判定正确）。
  当前**全部 10 个调用点都传了 `repo_root`**：`plan.py:148`、`execution_plan.py:2284`
  （`plan_breadcrumb`）、`:2388` 与 `:2424`（`plan_protocol_block`）、
  `test_execution_plan.py:805/813/944/989/1225`、`test_dispatch_chain_contract.py:484/501/509/528/561`。
  无任何调用点显式传 `repo_root=None`。JS 桥走 `plan.py status` CLI，不直接调用该函数。
  故属埋雷而非现行故障。
- 该缺陷是仓库**已登记在案的低风险发现**，三处独立记录均建议「补无参调用测试或调整 API 默认值」：
  `.trellis/codex-review-low-risk-findings-round2.md:13`（R2-1）、
  `.trellis/codex-review-low-risk-findings-next.md:7`（L5）、
  `.trellis/two-level-verification-low-risk-findings.md:58`（R3-2）。
- `rel_posix`（`:186-187`）实现为 `path.resolve().relative_to(repo_root.resolve()).as_posix()`，
  `relative_to` 在路径不属于该根时**抛 `ValueError`**——这决定了「自动推导仓库根」是不可取的修法。
- `.trellis/spec/main/tooling/python.md:245` 已把签名发布为
  `format_status(task_dir, repo_root, *, verbose=...)`，**无默认值**；现行代码的 `= None`
  反而与已发布 spec 不符。
- 根副本与模板副本当前**字节完全相同**（`git diff --no-index --stat` 无输出，均 2505 行）。
- 同模式的其他 `repo_root or` 兜底（`common/config.py:187` 的 `repo_root or get_repo_root()`、
  `common/trellis_config.py:122` 的 `repo_root or Path.cwd()`）有各自合法的兜底源，
  **不属本任务范围**，不得顺手改。

### 缺陷四：硬编码本机路径

`test_opencode_platform_contract.py:160` 硬编码
`pkg_entry = "D:/node/node_global/node_modules/@mindfoldhq/trellis"`，`candidates` 只含这一个元素
（`:161`）。探测失败会 `skipTest`（`:171-173`）故当前不报红，但属同一类「Forge 本机假设泄漏到
下游」。模板内 `node_global` 唯一命中即此处。

### 交付事实

上述四处所在的 5 个文件全部是 1.3 受管清单内的 `managed` 路径：
`history/embedded-c-overlay/versions/1.3/manifest.json:693`（`test_codex_native_wait_contract.py`）、
`:708`（`test_opencode_platform_contract.py`），以及
`.trellis/scripts/common/execution_plan.py`、`.trellis/scripts/tests/test_dispatch_chain_contract.py`、
三份 findings 文档。确认均交付下游。

### 为什么这样修（依据）

- 缺陷一的登记守卫**只存在于模板这份测试**：Forge 侧 `tests/test_overlay_tools.py:430` 的
  `if rel in ("AGENTS.md.template", "TEMPLATE-CONTENTS.md")` 只是清单排除逻辑，不含登记断言。
  故该守卫不可删除，只能改为「文件存在才跑」。
- 缺陷二的 Forge 侧合同已有正确的重复版本：`tests/test_overlay_tools.py:321`
  （`1.3 must not install an official .opencode/package.json`）。故删除下游那份 `assertFalse`
  不损失任何发布保护。
- 仓库内无可复用的「定位全局 npm 包目录」helper：`common/session_context.py:47` 的
  `_PACKAGE_NAME` 只服务于 `trellis --version` 探测（`:277-293`），故 `:160` 处自建解析不构成重复实现。

### 边界与约束（Spec 强制）

- 写入范围受 `.trellis/spec/main/tooling/templates-and-docs.md:14-18` 约束：面向下游的缺陷修复只改
  `templates/embedded-c-overlay/`；`VERSION`、`history/`、版本 manifest、结构迁移链、README 与
  接入指南只由拥有发布收尾职责的任务更新。
- 根目录 `.trellis/`、`.agents/`、`.claude/`、`.codex/`、`.opencode/` 是 Forge 自用实现，
  按 `templates-and-docs.md:15-17` 属只读参考，不得仅因模板存在对应路径就反向修改。
- 改模板正文必然造成同版本 live/manifest 漂移：`tools/lib/TrellisForgeOverlay.psm1:556-591` 的
  `Assert-OverlayLiveTemplateMatchesManifest` 会 fail closed，`tests/test_overlay_tools.py` 转红。
  按 `.trellis/spec/main/tooling/overlay-upgrade.md:139-142`，收口由收尾任务生成 1.4 manifest 完成。
  1.3 开发期有同类先例（归档 `09-24-template-platform-hint-and-step-text/prd.md` 记录结构性红基线
  并明令禁止触碰 manifest / history / VERSION）。

### 实测基线

三套件基线、54 个遗留 `.pyc` 的分布与分支事实见 `research/01-baselines.md`；
缺陷三的行号锚点、调用点证据表与修法依据见 `research/02-format-status-repo-root.md`。要点：

- 模板套件 `Ran 271 tests — OK`（全绿）。
- 根套件 `Ran 271 tests — FAILED (errors=1)`，唯一错误即根副本的缺陷一；该套件同时是
  `AGENTS.md` 声明的标准检查，故 Forge 仓库标准检查当前为红。
- 安装器套件 `Ran 52 tests — FAILED (failures=7)`，根因是模板内 54 个 2026-10-01 遗留 `.pyc`
  触发 `tools/install-embedded-c-overlay.ps1:43` 的 fail-closed，与本任务无关；
  清理后预期真基线为 52 例全绿。

### 任务树位置

- 父任务 `10-02-0134-trellisforge-1-4-upgrade`；固定收尾子任务
  `10-02-0135-readme-integration-guide-upgrade-patch` 必须保持 `children` 末位
  （`child_order_policy: terminal-child-last`）。`task.py create --parent` 会追加到末尾，
  已手工把本任务移到收尾子任务之前并核实 `children[-1] == terminal_child`。
- 并行会话另有 `10-02-0302-prd-first-two-stage-planning`，非本任务产物，列入禁触快照。
- 跨任务交接（不属本任务写入范围，见 Out Of Scope 与 `implement.md` 批次 6）：收尾任务需
  ① 带上 `master` 的 `74c3a74`（接入指南「已知缺陷（1.3）」文档提交，`v1.4-development`
  目前缺该提交），把「修复排在 1.4」改为 1.4 事实描述，并同步 README `## 验证与安全边界`；
  ② 生成 1.4 manifest 收口本任务造成的漂移；
  ③ 处置三份受管 findings 文档中已失效的 R2-1 / L5 / R3-2 条目（标注 1.4 已修，
  或重新评估 Forge 内部评审记录是否应当继续交付下游）。

## Spec References

- `.trellis/spec/main/tooling/index.md`：main 包规范索引、开发前检查与质量检查命令集。
- `.trellis/spec/main/tooling/templates-and-docs.md`：发布边界、下游缺陷修复的默认归属（只改模板）、
  根目录自用实现的只读地位、版本资产与 README/接入指南专属收尾任务的写入禁令。
- `.trellis/spec/main/tooling/overlay-upgrade.md`：电梯模型、live 模板与 manifest 一致性的
  fail-closed 失败矩阵、模板正文变化必须由收尾任务提升 VERSION 并生成新 manifest 的维护契约。
- `.trellis/spec/main/tooling/python.md`：Python 脚本与单测约定；`:245` 已发布
  `format_status(task_dir, repo_root, *, verbose=...)` 签名，是 R8 取「必传」的权威依据。
- `.trellis/spec/shared/index.md`：共享 Spec 范围，确认模板内硬件合同不是本仓库运行时事实。
- `.trellis/spec/shared/validation.md`：本仓库侧静态检查、单测、`git diff --check` 与
  `pass`/`fail`/`not run`/`not applicable` 报告口径。
- `.trellis/spec/shared/repository-layout.md`：仓库目录与交付物布局，界定模板与 Forge 侧资产。
- `.trellis/spec/guides/index.md`：思考触发点、「修改前先搜索全部消费者」前置规则、
  AI 交叉审查假阳性核验规则。
- `.trellis/spec/guides/cross-layer-thinking-guide.md`：模板断言 → 下游验证 → 接入指南文档，
  以及代码 → 受管 findings 文档的跨层一致性；据此发现三份 findings 文档会带过时描述交付下游。
- `.trellis/spec/guides/code-reuse-thinking-guide.md`：避免与 Forge 侧既有断言重复；确认无可复用
  包定位 helper 后才自建；R8 回归断言复用 `test_dispatch_chain_contract.py` 既有夹具而非新建文件。

## Requirements

- **R1（缺陷一）**：`test_codex_native_wait_contract.py` 的 `test_template_contents_registers_new_tests`
  必须加 `@unittest.skipUnless(TEMPLATE_CONTENTS.is_file(), <说明下游不交付该清单>)` 守卫。
  断言正文、`TEMPLATE_CONTENTS`（`:35`）与 `REPO_ROOT`（`:25`）定义不得改动；不得删除该测试。
- **R2（缺陷二）**：`test_opencode_platform_contract.py` 的
  `test_local_package_json_is_gitignored_not_delivered` 必须删除 `:193-196` 的
  `assertFalse((OPENCODE / "package.json").exists(), ...)`，保留 `:190-192` 的 gitignore 两行断言；
  行内注释改为指明「不交付这一半由 Forge 侧 `tests/test_overlay_tools.py:321` 保证」。
  方法名保持不变（避免无收益的历史引用漂移）。
- **R3（缺陷四）**：同文件 `:160-161` 必须替换为有序候选解析：① 环境变量
  `TRELLIS_UPSTREAM_PKG_DIR` 显式覆盖；② `npm root -g`（经 `shutil.which("npm")` 守卫）拼接
  `@mindfoldhq/trellis`；③ `node -e require.resolve('@mindfoldhq/trellis/package.json')`
  （`cwd=TEMPLATE_ROOT`，覆盖本地安装）。候选按序去重后逐个探测
  `dist/configurators/opencode.js`，首个可用者胜出；全不可用则沿用既有 `skipTest`。
  `:151` 的 `skipIf(_NODE is None)`、`:176` 的 `>= 50` 完整性断言、`:179-182` 的
  `LOCAL_ONLY_UPSTREAM_PATHS` 跳过均不得改动；不得新增 import（`os`/`shutil`/`subprocess`/`Path`
  已在 `:34-43` 就位）；不得以任何形式引入假 pass。
- **R4（缺陷三）**：模板 `execution_plan.py` 的 `format_status` 签名必须改为
  `def format_status(task_dir: Path, repo_root: Path, *, verbose: bool = True) -> str:`
  （移除 `Path | None` 与 `= None`），并把 `:2193-2195` 的
  `_artifact_requirement_key(repo_root or live_dir, live_dir, REPORT_FILE)` 改为
  `_artifact_requirement_key(repo_root, live_dir, REPORT_FILE)`，使显示侧与 `cmd_done:1930`
  登记侧的基准根恒为同一个。既有 10 个调用点全部已传参，故为纯 API 收紧、零行为变化。
  不得改动 `common/config.py:187` 与 `common/trellis_config.py:122` 的其他 `repo_root or` 兜底。
- **R5（R4 的回归锁）**：在模板 `.trellis/scripts/tests/test_dispatch_chain_contract.py`
  （既有文件，已持有 `REPO_ROOT` 与 live plan 夹具）内**新增恰好 2 个测试方法**：
  ① `inspect.signature` 断言 `repo_root` 的 `default is inspect.Parameter.empty`，
  防止默认值被重新加回；② 键一致性断言——构造 `level: "report"` 的 phase，
  用 `record --artifact final-report.md` 登记并落盘该文件后，`format_status` 输出**不含**
  `not registered via record --artifact`；同一夹具下删除该文件后输出**含**
  `missing final-report.md file`，确认 `:2196-2197` 分支未被破坏。
  既有 `test_format_status_*` 五个用例（`:470-561`）与 `test_execution_plan.py` 全部零改动。
  不新建测试文件，故 `TEMPLATE-CONTENTS.md` 无需新增登记行（该文件按测试文件粒度登记，
  `:17` 已登记 `test_dispatch_chain_contract.py`）。
- **R6（写入边界）**：允许写入的模板文件恰为 4 个——R1 的
  `test_codex_native_wait_contract.py`、R2/R3 的 `test_opencode_platform_contract.py`、
  R4 的 `common/execution_plan.py`、R5 的 `tests/test_dispatch_chain_contract.py`，
  外加本任务目录。根目录 `.trellis/` 全部文件（含 `common/execution_plan.py` 与
  `tests/test_dispatch_chain_contract.py`）、`.agents/`、`.claude/`、`.codex/`、`.opencode/`、
  `VERSION`、`history/`、`migrations/`、`tools/`、`tests/`、`README.md`、`docs/`、
  模板 `TEMPLATE-CONTENTS.md` 与三份 findings 文档，一律零 diff。
- **R7（根副本明确不修）**：根目录 `.trellis/scripts/tests/` 下两个同名测试文件与
  `.trellis/scripts/common/execution_plan.py` 必须零 diff。由此保留的既有红基线
  （根套件 271 例 / 1 error）必须原样不动，不得为修绿触碰。
- **R8（漂移窗口交接）**：本任务完成后模板相对 1.3 manifest 必然漂移、
  `tests/test_overlay_tools.py` 转红属预期，由收尾任务 `10-02-0135` 生成 1.4 manifest 时收口。
  本任务不得触碰 manifest / history / VERSION 来「修绿」，也不得代替收尾任务提升版本号。
- **R9（下游等价性必须被证明）**：必须构造忠实的下游布局（模板全量副本 + 删除
  `TEMPLATE-CONTENTS.md` + 创建 `.opencode/package.json`）并跑通受影响的测试模块，
  以证明修复对下游真的生效，而不只是「在 Forge 仓库里仍然绿」。

## Acceptance Criteria

- [ ] **AC1（R1/R2/R3/R4/R5）**：模板套件
      `python -B -m unittest discover -s templates/embedded-c-overlay/.trellis/scripts/tests -p "test_*.py"`
      结果为 `Ran 273 tests` 且 `OK`（基线 271 + R5 新增 2 例）；若实际新增数与 2 不符，
      必须在 `final-report.md` 说明原因，且结果仍须 `OK`、跳过数变化可逐项解释。
- [ ] **AC2（R9）**：在临时目录构造下游布局后跑
      `test_codex_native_wait_contract.py` 与 `test_opencode_platform_contract.py` 两个模块，
      结果零 `FAIL` 零 `ERROR`，且 `test_template_contents_registers_new_tests` 计为 `skipped`
      （而非 `pass`）；`test_collector_path_parity` 允许 `skipped`。临时目录用完即删，
      不留在工作树内。
- [ ] **AC3（R3）**：`node_global` 与 `D:/node` 在 `templates/embedded-c-overlay/` 内零命中；
      `.claude/hooks/session-start.py:27` 与 `.codex/hooks/session-start.py:49` 关于
      `D:/d/Users...` 的既有注释保持原样、未被误改。
- [ ] **AC4（R4/R5）**：`inspect.signature(format_status).parameters["repo_root"].default`
      为 `inspect.Parameter.empty`；模板 `execution_plan.py` 内 `repo_root or ` 零命中；
      `common/config.py` 与 `common/trellis_config.py` 的同类兜底零 diff；
      `plan.py status`、`plan_breadcrumb`、`plan_protocol_block` 三条真实调用路径的输出
      与改动前逐字一致（零行为变化证明）；`test_execution_plan.py` 与
      `test_dispatch_chain_contract.py` 既有用例全绿且未被修改。
- [ ] **AC5（R7）**：`git diff --stat -- .trellis` 无输出（根目录自用实现零 diff）；
      根套件重跑仍为 `Ran 271 tests` / `FAILED (errors=1)`，唯一错误仍是根副本的
      `test_template_contents_registers_new_tests`，失败集合与 `research/01-baselines.md` 完全一致。
- [ ] **AC6（R6）**：`git status --short` 显示改动只落在 `templates/embedded-c-overlay/` 的
      4 个文件与本任务目录；`VERSION`、`history/`、`migrations/`、`tools/`、`tests/`、
      `README.md`、`docs/`、模板 `TEMPLATE-CONTENTS.md` 与三份 findings 文档全部零 diff。
- [ ] **AC7（R8）**：安装器套件在清理模板 `__pycache__` 后的开工前真基线已记录
      （预期 `Ran 52 tests` 全绿；若清理后仍非全绿必须停下报告）；改动后所有新增失败项均可
      归因于 `Assert-OverlayLiveTemplateMatchesManifest` 的同版本漂移（错误串含
      「同一版本 live 模板与 manifest 漂移」），不得出现其他类别失败。
- [ ] **AC8**：`git diff --check` 无输出；改动的 4 个 Python 文件 `python -m py_compile` 通过。
      构建 / 部署 / 硬件验证报告 `not applicable`（本仓库无固件或硬件目标）。
- [ ] **AC9**：`design.md` 与 `implement.md` 齐备，`implement.jsonl` / `check.jsonl` 各含真实条目；
      `final-report.md` 含四项交接（`74c3a74`、措辞改事实、1.4 manifest 收口漂移、
      三份 findings 文档的失效条目）；未执行任何 git 提交、tag 或推送。

## Out Of Scope

- 修改根目录自用 Trellis 实现的任何文件，含根 `common/execution_plan.py` 与根
  `tests/test_dispatch_chain_contract.py`（用户 2026-10-02 两次决定：先「不修根目录」，
  后 R4 写入面取 D1「只修模板」）。
- `VERSION`、`history/`、版本 manifest、结构迁移链、`migrations/`、`README.md`、
  `docs/接入指南.md`、`tools/` 安装器与升级器代码——归收尾任务
  `10-02-0135-readme-integration-guide-upgrade-patch`。
- 模板 `TEMPLATE-CONTENTS.md`（本任务不新增测试文件，无需登记）。
- 三份受管 findings 文档（`.trellis/codex-review-low-risk-findings-round2.md`、
  `-next.md`、`.trellis/two-level-verification-low-risk-findings.md`）中已失效的
  R2-1 / L5 / R3-2 条目——作为交接项移交收尾任务，本任务不改。
- 在交付到下游的文件（模板 `.trellis/spec/shared/validation.md`、`AGENTS.md.template`）里新增
  「已知红项处置」规则——用户选定方案 A 已排除。
- 新增或删除任何模板测试文件；升级上游 Trellis 基线。
- 修改 `common/config.py:187` 与 `common/trellis_config.py:122` 的 `repo_root or` 兜底
  （有各自合法兜底源，非本缺陷）。
- 清理根目录（非模板）的 `__pycache__`；修复根副本那颗 `.opencode/package.json` 潜在雷。
- Git 提交、tag、release 或推送远端。

## Resolved Decisions

- **[用户决定 2026-10-02] 修复边界 = A**：修两条必红断言，并顺带修 `:160` 硬编码路径；
  不在交付到下游的文件里新增「已知红项处置」规则。理由：1.4 修好后下游不再出现该红项，
  而仍停在 1.3 的项目拿不到 1.4 的交付文件，规则的目标读者恰好收不到它；1.3 窗口期的处置口径
  已由 `master` 提交 `74c3a74` 写入 `docs/接入指南.md` 第 9 步。
- **[用户决定 2026-10-02] 不修根目录自用副本的两个同名测试文件**。接受的残留风险：
  Forge 仓库标准检查（`AGENTS.md` 声明的根套件）保持 1 个红，后续每个任务都要带这条红基线；
  且根副本 `.opencode/package.json` 雷继续埋着。
- **[用户决定 2026-10-02] R4 写入面 = D1（只修模板）**。接受的残留风险：根与模板的
  `execution_plan.py` 从此字节分叉（改前完全相同，2505 行核心模块），且根侧的
  `format_status` 默认参数陷阱继续存在——新调用方最可能出现在 Forge 自身开发中，
  故根侧踩雷概率高于下游。此决定是上一条「不修根目录」原则的延续，不构成对
  `templates-and-docs.md:16` 单向约束的违反（该约束只要求「改根必须同步模板」）。
- **[工程决定] 缺陷一用 `skipUnless(is_file())` 而非删除**：登记守卫仅存在于模板这份测试，
  删除会永久失去该守卫；加守卫后 Forge 内照常生效、下游自动跳过，且下游结果是 `skipped`
  而非 `pass`，符合 `validation.md` 的报告口径。
- **[工程决定] 缺陷二只删 `assertFalse`、保留方法名与 gitignore 断言**：Forge 侧
  `tests/test_overlay_tools.py:321` 已覆盖「不交付」合同；改名会牵动归档任务日志等历史引用，无收益。
- **[工程决定] `:160` 采用三级有序候选解析而非单一路径替换**：沿用本文件既有风格
  （`shutil.which` 守卫、`subprocess.run(capture_output/text/encoding/timeout)`、失败即 `skipTest`），
  保持「探测不到就跳过、绝不假 pass」的语义。
- **[工程决定] R4 取「去掉默认值、强制传参」而非「不传时自动推导仓库根」**，三条依据：
  ① `rel_posix`（`:186-187`）用 `relative_to`，推导错根会抛 `ValueError`，把显示小 bug 升级成
  崩溃，而 `format_status` 位于 `plan.py status` 与三平台面包屑主路径；② `python.md:245`
  已把签名发布为必传，去掉默认值是让代码回到已发布 spec，不是新造合同；
  ③ 全部 10 个调用点已传参，收紧 API 零行为变化，且把「静默算错键」变成调用点立即
  `TypeError`。结构推导 `task_dir.parents[2]` 虽在正常布局成立，但它把正确性寄托在目录深度
  这一隐含假设上，与本次要修的错误属同一类「隐含主语」，故不取。
- **[工程决定] R5 回归断言落在既有 `test_dispatch_chain_contract.py`、恰好新增 2 个方法**：
  该文件已是 `format_status` 断言集中地（`:470-561` 五个用例）并持有 `REPO_ROOT` 与
  live plan 夹具，复用可避免新建文件（新建则须改 `TEMPLATE-CONTENTS.md` 登记，
  越出 R6 写入边界）。固定为 2 个方法是为了让 AC1 的 273 计数成为可判定的验收口径。
- **[工程决定] 清理模板 `__pycache__` 作为实施第 0 步**：54 个遗留 `.pyc` 使安装器套件
  7 例假红，不清理就无法证明本任务的漂移红是可归因的。这些文件已被 gitignore 覆盖、
  可自动再生，清理属工作区卫生而非产品代码改动。
- **[工程决定] 三份 findings 文档的失效条目不在本任务修，改为交接**：它们虽是 `managed`
  且会随 1.4 交付下游（修完 R4 后其 R2-1 / L5 / R3-2 描述即过时），但「Forge 内部评审记录
  是否应继续交付下游」属发布边界决策，按 `templates-and-docs.md:18` 归收尾任务；
  本任务扩大写入面去改 3 个文档，收益与风险不成比例。

## Planning Convergence

- Status: ready
- Blocking user decisions: 0
- Blocking technical decisions: 0
- Final summary ready: yes
