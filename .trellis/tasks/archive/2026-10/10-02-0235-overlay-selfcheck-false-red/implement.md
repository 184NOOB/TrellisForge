# 执行计划：修复覆盖层自检在下游的两项必红断言

Review level: `standard`。派发 `trellis-implement` 实施，主会话按
`trellisforge-trellis-review` 的 `standard` profile 复核（`standard` 不因升级自动再派独立审查）。

所有命令在仓库根 `C:\Users\10671\Desktop\Study\TrellisForge`、分支 `v1.4-development` 执行，
统一带 `$env:PYTHONIOENCODING="utf-8"`，Python 一律加 `-B`。

需求编号以 `prd.md` 为准：R1 缺陷一 skip 守卫 / R2 缺陷二删断言 / R3 缺陷四候选解析 /
R4 `format_status` 必传 / R5 回归锁 / R6 写入边界 / R7 根副本不修 / R8 漂移窗口交接 /
R9 下游等价性证明。

## 批次 0：清理环境污染并建立真基线（只读 + 工作区卫生，不改产品代码）

- [ ] 0.1 记录开工前脏文件快照：`git status --short`。预期为 4 个未跟踪任务目录
      （`10-02-0134`、`10-02-0135`、`10-02-0235`、并行会话的 `10-02-0302`）。
      快照内的既有脏项一律不得触碰或回滚。
- [ ] 0.2 删除 `templates/embedded-c-overlay/` 下全部 `__pycache__` 目录（54 个 `.pyc`，
      2026-10-01 遗留，已被 `templates/embedded-c-overlay/.claude/.gitignore:2` 等覆盖）。
      **只删模板目录内的，不删根目录的。**
- [ ] 0.3 确认 `git status --short -- templates` 仍无输出（证明 `.pyc` 确实被忽略、清理未产生 diff）。
- [ ] 0.4 跑安装器套件取真基线：`python -B -m unittest discover -s tests -p "test_*.py"`。
      **超时须放大到 ≥ 600000 ms**（实测 124s），输出重定向到临时文件再解析
      （PowerShell `*>` 产出 UTF-16LE，解析须按 `utf-16` 解码）。
      预期 `Ran 52 tests` 且 `OK`。**若清理后仍非全绿，立即停止并报告，不得继续批次 1。**
- [ ] 0.5 记录另两条基线（应与 `research/01-baselines.md` 完全一致）：
      - 模板套件：`python -B -m unittest discover -s templates/embedded-c-overlay/.trellis/scripts/tests -p "test_*.py"` → `Ran 271 tests` / `OK`
      - 根套件：`python -B -m unittest discover -s .trellis/scripts/tests -p "test_*.py"` → `Ran 271 tests` / `FAILED (errors=1)`，唯一错误为 `test_template_contents_registers_new_tests`
- [ ] 0.6 记录 R4 的零行为变化对照物：把
      `python -B .trellis/scripts/plan.py --task .trellis/tasks/10-02-0235-overlay-selfcheck-false-red status`
      的完整输出存到本任务 `research/03-status-before.txt`（此时尚无 execution-plan.json，
      输出为无计划提示语亦可，关键是留一份改前原文供批次 4 逐字对照）。

**回滚点 0**：本批次不改任何跟踪文件，无需回滚。

## 批次 1：R1 —— 缺陷一加 skip 守卫

文件：`templates/embedded-c-overlay/.trellis/scripts/tests/test_codex_native_wait_contract.py`

- [ ] 1.1 在 `test_template_contents_registers_new_tests`（`:306`）上方加
      `@unittest.skipUnless(TEMPLATE_CONTENTS.is_file(), <理由串>)`，理由串须说明
      「`TEMPLATE-CONTENTS.md` 是 Forge 侧发布清单、永不安装到下游，故登记只在源树内可断言」。
- [ ] 1.2 不得改动 `:25` 的 `REPO_ROOT`、`:35` 的 `TEMPLATE_CONTENTS`、`:307-309` 的断言正文。
- [ ] 1.3 不得删除该测试方法，不得改其所在 `TestNativeWaitContractText` 类的其他用例。
- [ ] 1.4 验证：`python -m py_compile` 该文件；重跑模板套件仍 `Ran 271 tests` / `OK`
      （源树内 `TEMPLATE-CONTENTS.md` 存在，守卫恒真，用例照跑，计数与跳过数均不变）。

**回滚点 1**：`git checkout -- templates/embedded-c-overlay/.trellis/scripts/tests/test_codex_native_wait_contract.py`

## 批次 2：R2 —— 缺陷二删主语错位的断言

文件：`templates/embedded-c-overlay/.trellis/scripts/tests/test_opencode_platform_contract.py`

- [ ] 2.1 删除 `:193-196` 的 `self.assertFalse((OPENCODE / "package.json").exists(), ...)` 整块。
- [ ] 2.2 保留 `:190-192` 的 gitignore 两行断言（`package.json`、`package-lock.json`）。
- [ ] 2.3 改写 `:187-189` 行内注释：说明本机依赖清单由使用者生成，「不作为模板文件交付」
      这一半由 Forge 侧 `tests/test_overlay_tools.py` 保证，本文件只断言下游侧成立的 gitignore 合同。
- [ ] 2.4 方法名 `test_local_package_json_is_gitignored_not_delivered` **保持不变**。
- [ ] 2.5 不得改动 `:101-114` 的 `REQUIRED_ROOTS`、`:130` 的 `LOCAL_ONLY_UPSTREAM_PATHS`、
      `:179-182` 的跳过分支、`:198` 之后的 Node harness 用例。
- [ ] 2.6 验证：`python -m py_compile` 该文件；重跑模板套件仍 `Ran 271 tests` / `OK`。

**回滚点 2**：`git checkout -- templates/embedded-c-overlay/.trellis/scripts/tests/test_opencode_platform_contract.py`
（注意：批次 3 也改此文件，回滚点 2 会一并撤掉批次 3；若只想退批次 2，用 `git diff` 手工挑块还原。）

## 批次 3：R3 —— 消除硬编码本机路径

文件：同批次 2

- [ ] 3.1 在 `LOCAL_ONLY_UPSTREAM_PATHS`（`:130`）之后新增模块级常量
      `_UPSTREAM_PKG_SUBPATH = ("dist", "configurators", "opencode.js")` 与
      `_UPSTREAM_RESOLVE_TIMEOUT = 30`。
- [ ] 3.2 新增 `_upstream_pkg_candidates() -> list[str]`，严格按 `design.md` §3.3 的实现：
      ① `TRELLIS_UPSTREAM_PKG_DIR` 环境变量；② `shutil.which("npm")` 守卫下的 `npm root -g`
      拼接 `@mindfoldhq/trellis`；③ `_NODE` 存在时 `node -e require.resolve(...)`
      （`cwd=str(TEMPLATE_ROOT)`）取其父目录。按序去重，捕获
      `OSError`/`SubprocessError`/`TimeoutError` 并降级，**永不抛异常、永不虚构路径**。
- [ ] 3.3 把 `:160-161` 的 `pkg_entry = "D:/node/..."` 与 `candidates = [pkg_entry]`
      替换为 `candidates = _upstream_pkg_candidates()`；探测循环体改用
      `Path(base).joinpath(*_UPSTREAM_PKG_SUBPATH).as_posix()`。
- [ ] 3.4 保留 `:151` 的 `@unittest.skipIf(_NODE is None, ...)`、`timeout=60`、
      `:171-174` 的 `skipTest` 分支与 `:176` 的 `>= 50` 断言。skip 文案可改为
      「未能在本机定位上游 `@mindfoldhq/trellis`」，但**不得**改成 pass 或静默返回。
- [ ] 3.5 不得新增任何 import（`os`/`shutil`/`subprocess`/`Path` 已在 `:34-43` 就位）。
- [ ] 3.6 验证：`python -m py_compile`；重跑模板套件仍 `Ran 271 tests` / `OK`；
      扫描确认 `node_global` 与 `D:/node` 在 `templates/embedded-c-overlay/` 内零命中（AC3），
      且 `.claude/hooks/session-start.py:27`、`.codex/hooks/session-start.py:49` 的
      `D:/d/Users...` 注释未被误改。

**回滚点 3**：同回滚点 2（同文件）。

## 批次 4：R4 + R5 —— `format_status` 强制传参与回归锁

文件：`templates/embedded-c-overlay/.trellis/scripts/common/execution_plan.py`、
`templates/embedded-c-overlay/.trellis/scripts/tests/test_dispatch_chain_contract.py`

R5 的断言依赖 R4 的签名，故两者同批、不可拆开提交验证。

- [ ] 4.1 `execution_plan.py:2123` 签名改为
      `def format_status(task_dir: Path, repo_root: Path, *, verbose: bool = True) -> str:`
      （移除 `Path | None` 与 `= None`）。若该行有 docstring 描述 `repo_root` 可选，同步改为必传语义。
- [ ] 4.2 `execution_plan.py:2193-2195` 改为
      `report_key = _artifact_requirement_key(repo_root, live_dir, REPORT_FILE)`，
      删除 `or live_dir` 兜底。
- [ ] 4.3 **严禁**改动：`:1744-1754`（`_resolve_artifact_path` / `_artifact_requirement_key`）、
      `:186-187`（`rel_posix`）、`:1906-1931`（`cmd_done` 门禁）、`:2284`（`plan_breadcrumb`）、
      `:2388` 与 `:2424`（`plan_protocol_block`）；以及 `common/config.py:187`、
      `common/trellis_config.py:122` 的 `repo_root or` 兜底。
- [ ] 4.4 在 `test_dispatch_chain_contract.py` 补 `import inspect`（若尚未导入），
      并**新增恰好 2 个测试方法**，按 `design.md` §3.5：
      `test_format_status_repo_root_is_required`（`inspect.signature` 断言
      `default is inspect.Parameter.empty`）与
      `test_format_status_report_key_matches_recorded_artifact`
      （经**真实 `record --artifact final-report.md`** 登记 + 落盘后断言输出不含
      `not registered via record --artifact`；删文件后断言含 `missing final-report.md file`）。
      **不得手写 `execution-events.jsonl` 伪造 `artifact` 字段**——那会构成同义反复测试。
- [ ] 4.5 既有 `test_format_status_*` 五个用例（`:470-561`）与 `test_execution_plan.py` 全部零改动。
- [ ] 4.6 验证：`python -m py_compile` 两个文件；重跑模板套件应为 `Ran 273 tests` / `OK`
      （271 + 2）。
- [ ] 4.7 零行为变化证明（AC4）：模板 `execution_plan.py` 内 `repo_root or ` 零命中；
      重跑 0.6 的 `plan.py status` 命令，输出与 `research/03-status-before.txt` **逐字一致**。

**回滚点 4**：同时还原两个文件——
`git checkout -- templates/embedded-c-overlay/.trellis/scripts/common/execution_plan.py templates/embedded-c-overlay/.trellis/scripts/tests/test_dispatch_chain_contract.py`
（只还原其一会因签名与断言不匹配而红）。

## 批次 5：R9 —— 下游等价性证明

- [ ] 5.1 在 `C:\Users\10671\AppData\Local\Temp\opencode` 下建临时目录，全量复制
      `templates/embedded-c-overlay/` 到该目录（复制时排除 `__pycache__`）。
- [ ] 5.2 在临时副本里模拟安装器的排除行为与下游第 7 步：
      删除 `TEMPLATE-CONTENTS.md` 与 `AGENTS.md.template`；创建
      `.opencode/package.json`（内容形如
      `{"dependencies": {"@opencode-ai/plugin": "1.18.32"}}`）。
      `.opencode/.gitignore` 保留（它是受管交付物）。
- [ ] 5.3 以临时目录为 cwd 跑受影响模块：
      `python -B -m unittest discover -s .trellis/scripts/tests -p "test_codex_native_wait_contract.py"`、
      `-p "test_opencode_platform_contract.py"`、`-p "test_dispatch_chain_contract.py"`。
      **验收（AC2）**：零 `FAIL`、零 `ERROR`；`test_template_contents_registers_new_tests`
      必须计为 `skipped`；`test_collector_path_parity` 允许 `skipped`；
      R5 新增 2 例必须真跑且通过（它们不依赖源树专有文件）。
- [ ] 5.4 若 5.3 出现任何其他失败，**不得**通过放宽断言来「修绿」：先判断是否属
      临时副本缺少下游未交付文件所致，把结论写进 `final-report.md`；无法归因则停止并报告。
- [ ] 5.5 删除临时目录，确认工作树内无残留（`git status --short` 与批次 0.1 快照对比）。

**回滚点 5**：本批次不改仓库文件，无需回滚。

## 批次 6：边界审计、全量验证与交接（AC1/AC3/AC5/AC6/AC7/AC8/AC9）

- [ ] 6.1 `git diff --stat -- .trellis` → **必须无输出**（AC5：根目录自用实现零 diff）。
- [ ] 6.2 `git status --short` → 改动只落在 `templates/embedded-c-overlay/` 的 4 个文件
      与本任务目录；`VERSION`、`history/`、`migrations/`、`tools/`、`tests/`、`README.md`、
      `docs/`、模板 `TEMPLATE-CONTENTS.md`、三份 findings 文档全部零 diff（AC6）。
- [ ] 6.3 重跑根套件，确认仍为 `Ran 271 tests` / `FAILED (errors=1)`，唯一错误仍是
      `test_template_contents_registers_new_tests`，失败集合与批次 0.5 完全一致（AC5）。
- [ ] 6.4 重跑安装器套件（超时 ≥ 600000 ms，输出重定向后按 `utf-16` 解析）。
      记录全部失败项，逐一确认**均可归因于** `Assert-OverlayLiveTemplateMatchesManifest`
      的同版本漂移（错误串含「同一版本 live 模板与 manifest 漂移」），且漂移清单恰为
      本任务改动的 4 个文件。出现任何其他类别失败即视为本任务引入的缺陷，必须修复（AC7）。
      该红为预期状态，由收尾任务 `10-02-0135` 生成 1.4 manifest 时收口。
- [ ] 6.5 重跑模板套件确认 `Ran 273 tests` / `OK`（AC1）；扫描确认 AC3 的两项零命中仍成立。
- [ ] 6.6 `git diff --check` → 无输出（AC8）。
- [ ] 6.7 改动的 4 个文件 `python -m py_compile` 通过（AC8）。
- [ ] 6.8 报告口径：模板套件 / 根套件 / 安装器套件 / 下游等价性 / 零行为变化对照 /
      `py_compile` / `git diff --check` 分别报 `pass`、`fail`、`not run` 或 `not applicable`
      并附实际命令；构建、部署、硬件验证一律 `not applicable`（本仓库无固件或硬件目标）。
- [ ] 6.9 写 `final-report.md`，必须含：四处改动的 diff 摘要、逐 AC 证据、
      基线对照表（批次 0 vs 批次 6，含模板 271→273、根 271/1error 不变、安装器漂移归因清单）、
      下游等价性结论、D1 造成的根/模板 `execution_plan.py` 分叉事实，
      以及**四项交接给收尾任务 `10-02-0135`**：
      ① 带上 `master:74c3a74`（`v1.4-development` 目前缺该提交）；
      ② 把接入指南第 9 步「修复排在 1.4」改为 1.4 事实描述并同步 README `## 验证与安全边界`；
      ③ 生成 1.4 manifest / 对象 / `structural/1.3-to-1.4.json` 收口本任务造成的漂移；
      ④ 处置三份受管 findings 文档中已失效的 R2-1 / L5 / R3-2 条目
      （标注 1.4 已修，或重新评估其是否应继续交付下游）。

## 禁止事项（贯穿全部批次）

- 不得为「修绿」触碰 `VERSION`、`history/`、`migrations/`、manifest、结构链、收据。
- 不得修改根目录 `.trellis/`、`.agents/`、`.claude/`、`.codex/`、`.opencode/` 下任何文件。
- 不得修改 `tools/` 下安装器与升级器代码。
- 不得修改 `README.md`、`docs/接入指南.md`、模板 `TEMPLATE-CONTENTS.md`、三份 findings 文档。
- 不得修改 `common/config.py:187`、`common/trellis_config.py:122` 的 `repo_root or` 兜底。
- 不得在仓库根或临时副本里创建 `TEMPLATE-CONTENTS.md` 来让 R1 通过。
- 不得删除 `.opencode/package.json` 或 `.opencode/.gitignore` 来让 R2 通过。
- 不得手写 `execution-events.jsonl` 伪造 `artifact` 字段来让 R5 通过。
- 不得把任何 `skip` / 探测失败记成 `pass`。
- 不得新增或删除模板测试文件（R5 只在既有文件内加 2 个方法）。
- 不得执行 git 提交、tag、推送；`session_auto_commit` 为 `false`，提交由用户决定。
- 不得触碰批次 0.1 快照内的既有脏文件与并行任务目录（含 `10-02-0302-prd-first-two-stage-planning`）。

## 风险文件

| 文件 | 风险 |
|---|---|
| `templates/embedded-c-overlay/.trellis/scripts/common/execution_plan.py` | 2505 行核心模块；改动必须严格限定在 `:2123` 签名与 `:2193-2195`，其余（`:186-187`、`:1744-1754`、`:1906-1931`、`:2284`、`:2388`、`:2424`）一律不动 |
| `templates/embedded-c-overlay/.trellis/scripts/tests/test_opencode_platform_contract.py` | 承担 R2 与 R3；`:198` 之后是 Node harness 用例，改动必须限定在 `:130` 附近新增 helper 与 `:151-196` 区间 |
| `templates/embedded-c-overlay/.trellis/scripts/tests/test_dispatch_chain_contract.py` | 新增 2 个方法必须复用既有 `REPO_ROOT` 与 live plan 夹具；既有 5 个 `test_format_status_*` 用例零改动 |
| `templates/embedded-c-overlay/.trellis/scripts/tests/test_codex_native_wait_contract.py` | 改动仅 1 个装饰器；`:37-68` 的冻结术语常量与 `:290-304` 的 `[Codex]` 作用域断言不得受影响 |
