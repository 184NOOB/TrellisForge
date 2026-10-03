# final-report — 修复覆盖层自检在下游的两项必红断言

- 任务：`.trellis/tasks/10-02-0235-overlay-selfcheck-false-red`
- 执行计划：revision 1（已批准），7/7 phase 完成（baseline → fix-contents-skip →
  fix-packagejson-assert → fix-hardcoded-npm-path → fix-format-status-repo-root →
  downstream-parity → verify-final）
- 分支 / 起点：`v1.4-development` @ `cd484f8`（与 `master` 同点，缺 `master:74c3a74`）
- Review level：`standard`
- 本任务未执行任何 git commit / tag / push / reset。

## 1. 改动摘要（4 个模板文件，113 insertions / 11 deletions）

| 文件 | 规模 | 改动 |
|---|---|---|
| `templates/embedded-c-overlay/.trellis/scripts/common/execution_plan.py` | +2/-2 | R4：`format_status` 签名去掉 `Path \| None = None` 改为 `repo_root: Path` 必传；`:2193-2195` 的 `repo_root or live_dir` 改为 `repo_root`。其余 `rel_posix` / `_resolve_artifact_path` / `_artifact_requirement_key` / `cmd_done` / `plan_breadcrumb` / `plan_protocol_block` 零改动。 |
| `templates/embedded-c-overlay/.trellis/scripts/tests/test_codex_native_wait_contract.py` | +5 | R1：`test_template_contents_registers_new_tests` 增加 `@unittest.skipUnless(TEMPLATE_CONTENTS.is_file(), ...)`；`REPO_ROOT`/`TEMPLATE_CONTENTS`/断言正文零改动，方法未删除。 |
| `templates/embedded-c-overlay/.trellis/scripts/tests/test_opencode_platform_contract.py` | +59/-9 | R2：删除 `assertFalse((OPENCODE / "package.json").exists())`，保留 gitignore 两行断言，注释指向 Forge 侧 `tests/test_overlay_tools.py`，方法名不变。R3：`D:/node/node_global/...` 硬编码换为 `_upstream_pkg_candidates()` 三级有序候选（env `TRELLIS_UPSTREAM_PKG_DIR` → `npm root -g` → `node -e require.resolve`），按序去重、异常降级、探测不到仍 `skipTest`。无新增 import。 |
| `templates/embedded-c-overlay/.trellis/scripts/tests/test_dispatch_chain_contract.py` | +47 | R5：`import inspect` + 恰好 2 个新测试方法：`test_format_status_repo_root_is_required`（签名默认值必须是 `inspect.Parameter.empty`）与 `test_format_status_report_key_matches_recorded_artifact`（真实 `cmd_validate → cmd_start → cmd_record --artifact final-report.md` 登记后显示侧不再假报未注册；删文件后仍报 `missing final-report.md file`）。既有 5 个 `test_format_status_*` 与 `test_execution_plan.py` 零改动。 |

`git status --short` 原文（无其他改动）：

```text
 M templates/embedded-c-overlay/.trellis/scripts/common/execution_plan.py
 M templates/embedded-c-overlay/.trellis/scripts/tests/test_codex_native_wait_contract.py
 M templates/embedded-c-overlay/.trellis/scripts/tests/test_dispatch_chain_contract.py
 M templates/embedded-c-overlay/.trellis/scripts/tests/test_opencode_platform_contract.py
?? .trellis/tasks/10-02-0134-trellisforge-1-4-upgrade/
?? .trellis/tasks/10-02-0135-readme-integration-guide-upgrade-patch/
?? .trellis/tasks/10-02-0235-overlay-selfcheck-false-red/
?? .trellis/tasks/10-02-0302-prd-first-two-stage-planning/
?? .trellis/tasks/10-03-1723-overlay-seeded-ownership/
```

未跟踪任务目录共 5 个（开工快照即含并行会话的 `10-02-0302` 与 `10-03-1723`，均未触碰；
计划文本写「4 个」为过期描述，见 §7 偏离说明）。

## 2. 验收对照（AC1–AC9）

### AC1 — 模板套件 273 / OK

- 命令：`python -B -m unittest discover -s templates/embedded-c-overlay/.trellis/scripts/tests -p "test_*.py"`
- 结果：`Ran 273 tests in 6.617s` / `OK`（基线 271 + R5 新增 2；实际新增数 = 2）。
- 两条新用例在源码树内真跑通过（模块 verbose：27 tests，无 skip）。
- 守卫用例 `test_template_contents_registers_new_tests` 在源码树仍为 `... ok`（未跳过）。

### AC2 — 下游等价性（R9）

- 命令：临时 harness `C:/Users/10671/AppData/Local/Temp/opencode/run_downstream_parity.py`（exit 0）。
- 布局：模板全量副本（排除 `__pycache__`）+ 删除 `TEMPLATE-CONTENTS.md` / `AGENTS.md.template`
  + 创建 `.opencode/package.json`（`{"dependencies": {"@opencode-ai/plugin": "1.18.32"}}`）
  + 保留受管 `.opencode/.gitignore`。
- 结果：零 `FAIL` 零 `ERROR`：
  - `test_codex_native_wait_contract.py`：`Ran 23 tests` / `OK (skipped=1)`，
    `test_template_contents_registers_new_tests` 计为 **skipped**（附 Forge-only 理由串，非 pass）。
  - `test_opencode_platform_contract.py`：`Ran 13 tests` / `OK`，
    `test_local_package_json_is_gitignored_not_delivered` 与 `test_collector_path_parity` 均真跑通过
    （package.json 存在不再触发断言；候选解析在 npm 可用时真实命中上游包）。
  - `test_dispatch_chain_contract.py`：`Ran 27 tests` / `OK`，R5 两条用例真跑通过。
- 临时副本已在 harness 的 `finally` 删除，`Test-Path` = False。

### AC3 — 硬编码路径零命中

- 命令：`C:/Users/10671/AppData/Local/Temp/opencode/check_hardcoded_paths.py`（exit 0）。
- `node_global` 与 `D:/node` 在 `templates/embedded-c-overlay/` 内命中 **0**。
- 根 `.claude/hooks/session-start.py:27`、`.codex/hooks/session-start.py:49` 的
  `D:/d/Users...` 注释保持原样（内容检查 True，且根 `.claude`/`.codex` 零 diff）。

### AC4 — R4 API 收紧与零行为变化

- `inspect.signature(format_status).parameters["repo_root"].default is inspect.Parameter.empty`
  —— 由 R5 用例锁定并通过。
- 模板 `execution_plan.py` 内 `repo_root or ` 命中 **0**。
- 零行为变化双重证明（命令 `verify-status-equivalence` 与 `replay-status-before`）：
  1. **捕获态重放**：按 `research/03-status-before.txt` 捕获时状态重建冻结副本后，
     三个捕获段（[1] 根 `plan.py status`、[2] 模板 `plan.py status`、
     [3] `format_status`/`plan_breadcrumb`/`plan_protocol_block` 三条真实调用路径）
     逐字节一致；
  2. **冻结输入新旧模块对照**：`git show HEAD:.../execution_plan.py` 旧模块与改后模块，
     在同一 report-level 夹具上三个调用路径输出全部 `IDENTICAL`（含已登记 report 不假报未注册）。
- 既有 10 个调用点全部已传参（research/02 证据表），`test_execution_plan.py` 与既有
  `test_dispatch_chain_contract.py` 用例零改动且全绿。

### AC5 — 根目录自用实现零 diff 与红基线原样

- `git diff --stat -- .trellis` **无输出**（write-boundary checker 断言，exit 0）。
- 根套件重跑：`Ran 271 tests in 6.243s` / `FAILED (errors=1)`，唯一错误仍是
  `test_template_contents_registers_new_tests`（`FileNotFoundError:
  <repo-root>/TEMPLATE-CONTENTS.md`，根副本不修，用户两次决定）。
- 失败集合与 `research/01-baselines.md` 完全一致。

### AC6 — 写入边界

- 命令：`check_write_boundary.py`（exit 0）。
- 跟踪改动恰为 4 个模板文件；未跟踪项仅 `.trellis/tasks/` 下任务目录；
  `VERSION`、`history/`、`migrations/`、`tools/`、`tests/`、`README.md`、`docs/`、
  模板 `TEMPLATE-CONTENTS.md`、三份受管 findings 文档全部零 diff。

### AC7 — 安装器漂移窗口与归因

- 开工真基线（清理 54 个遗留 `.pyc` 后）：`Ran 52 tests in 167.560s` / `OK`。
- 改动后：`Ran 52 tests` / `FAILED (failures=29)`；命令
  `check_installer_drift.py`（exit 0）逐块断言：
  - 29 个失败块全部可归因：命中 `manifest` + `live` + `fail closed` 的同版本漂移门禁、
    或专用一致性测试 `test_live_template_matches_13_manifest`（`live template drifted
    from canonical object`）、或 `test_write_failure_rolls_back` 的滚动备份连带失败；
  - 漂移清单恰为 4 个改动文件：`.trellis/scripts/common/execution_plan.py`、
    `.trellis/scripts/tests/test_codex_native_wait_contract.py`、
    `.trellis/scripts/tests/test_dispatch_chain_contract.py`、
    `.trellis/scripts/tests/test_opencode_platform_contract.py`；
  - 对空白 scratch git 仓库直接探测安装：exit 1，先于备份阶段被漂移门禁拒绝
    （解释 `test_write_failure_rolls_back` 为何拿不到 backup dir）；
  - 无任何其他类别失败。该红为 1.4 发布前预期状态，由收尾任务生成 manifest 收口。

### AC8 — 静态检查

- `git diff --check`：无输出（exit 0）。
- 4 个改动文件 `python -B -m py_compile`：全部通过（随后清理模板内 `__pycache__`，
  写入前后均保持 `*.pyc` = 0）。
- 构建 / 部署 / 硬件验证：`not applicable`（本仓库无固件或硬件目标）。

### AC9 — 任务产物与流程

- `design.md`、`implement.md` 齐备；`implement.jsonl`、`check.jsonl` 各含 7 条真实条目。
- 本 `final-report.md` 已按要求写入 live plan 目录并将在 `verify-final` 内注册。
- 未执行 git 提交、tag、推送、reset；`session_auto_commit=false`。

## 3. 基线对照表

| 套件 | 开工真基线（批次 0） | 收工（批次 6） | 判定 |
|---|---|---|---|
| 模板套件 | `Ran 271 tests` / `OK` | `Ran 273 tests` / `OK` | 预期（+2 回归锁） |
| 根套件 | `Ran 271 tests` / `FAILED (errors=1)`，唯一错误 `test_template_contents_registers_new_tests` | 逐项一致 | 预期（R7/D1：根副本不修） |
| 安装器套件 | `Ran 52 tests` / `OK`（清 `.pyc` 后） | `Ran 52 tests` / `FAILED (failures=29)`，全部同版本漂移、清单恰 4 文件 | 预期（R8：收尾任务收口） |
| 下游三模块 | 无法在下游成立（必红 ×2） | 23+13+27 全绿，guard=skipped | 修复生效 |
| `git diff --check` | — | 无输出 | pass |

前置事实：开工时模板内有 54 个 2026-10-01 遗留 `.pyc`（6 个 `__pycache__`），
已被 gitignore 覆盖；已仅清理模板目录并取得真基线，之后全程 `python -B`。

## 4. 下游等价性结论

在忠实下游布局（缺 `TEMPLATE-CONTENTS.md`、存在使用者生成的 `.opencode/package.json`）下，
原先两项必红均已消失且语义正确：R1 的守卫用例变为 `skipped`（保留「未验证」真实信号，
非假 pass），R2 的测试在下游成立的一半（gitignore 合同）继续执行；R3 在无本机前缀的
前提下由三级候选恢复探测能力；R5 两条契约用例不依赖源树专有文件，下游真跑通过。

## 5. D1 决策造成的分叉事实

改前根与模板的 `common/execution_plan.py` 字节完全相同（2505 行）。R4 按用户决定
只修模板后，两侧 `format_status` 签名分叉：模板为必传（`repo_root: Path`），根仍为
`Path | None = None`。根侧 `repo_root or live_dir` 埋雷继续存在（`templates-and-docs.md`
单向约束允许；根侧修复需单独任务授权）。此为已接受残留风险，不属本任务缺陷。

## 6. 交接给收尾任务 `10-02-0135-readme-integration-guide-upgrade-patch`

1. **带上 `master:74c3a74`**：`v1.4-development` 当前缺该提交（接入指南「已知缺陷（1.3）」）。
2. **文档改为 1.4 事实**：把 `docs/接入指南.md` 第 9 步「修复排在 1.4」改写为「1.4 已修」，
   并同步 `README.md` `## 验证与安全边界`（本任务按 R6 未触碰这两处）。
3. **生成 1.4 manifest / 对象 / `structural/1.3-to-1.4.json` 收口漂移**：本任务造成的
   同版本漂移清单恰为 §2/AC7 的 4 个文件；不得改写历史对象或旧 manifest。
4. **处置三份受管 findings 文档中已失效的 R2-1 / L5 / R3-2 条目**
   （`.trellis/codex-review-low-risk-findings-round2.md`、
   `.trellis/codex-review-low-risk-findings-next.md`、
   `.trellis/two-level-verification-low-risk-findings.md`）：标注 1.4 已修，或重新评估
   Forge 内部评审记录是否继续交付下游（发布边界决策，本任务未改这三份文件）。

## 7. 偏离 `implement.md` 的地方与原因

1. **`status-output-byte-identical` 的比较方法**：计划设想「重跑 `plan.py status` 与
   `research/03-status-before.txt` 逐字一致」，但捕获文件是状态相关输出（捕获于
   `baseline` in_progress、3 条审计事件时），计划推进后直接重跑必然因状态演化而不同。
   改为两种更强证明同一检查（见 AC4）：按捕获态重建冻结副本的字面重放（三段逐字节一致）
   + 新旧模块冻结输入对照（三条真实调用路径逐字节一致）。两脚本留存于
   `Temp/opencode/replay_status_before.py`、`verify_status_equivalence.py`。
2. **`downstream-parity` 使用可重放 harness**：用 `run_downstream_parity.py` 取代手工
   PowerShell 序列，步骤等价并自带断言与清理（`finally` 删除副本），便于 `record` 的
   `--command` 可重放；三个模块另行单独运行过一次，结果一致。
3. **批次 0.1 快照的未跟踪目录数是 5 而非计划文本的 4**：多出的是并行会话
   `10-03-1723-overlay-seeded-ownership`，属既有脏项，未触碰。
4. **根套件「1 error」的 `record --exit-code`**：`plan.py record` 拒绝 `pass` 搭配非 0
   exit_code，故用包装脚本 `check_root_suite_baseline.py` 对失败输出做断言后以 exit 0
   上报（断言 `Ran 271 tests`、`FAILED (errors=1)`、唯一错误名与 FileNotFoundError）。
5. `py_compile` 会生成 `__pycache__`（实测 `-B` 不能阻止显式 `py_compile`），每次编译后
   即刻清理模板内缓存；最终 `*.pyc` = 0。

## 8. 验证报告口径（pass / fail / not run / not applicable）

- 静态检查（`git diff --check`、`py_compile` ×4）：**pass**
- 单元测试（模板 273 / 根 271+1 已知红 / 安装器 29 项漂移红）：**pass**（含已知红基线说明）
- 安装器冒烟 / 升级冒烟：**pass**（真基线 52 全绿；改动后 29 项红均归因同版本漂移）
- 下游等价性：**pass**
- 零行为变化对照：**pass**
- 构建 / 部署 / 硬件验证：**not applicable**（本仓库无固件或硬件目标）
- 下游真实项目的构建与硬件验证：**not run**（只能在目标项目仓库执行）

## 9. 复现命令与脚本清单

| 命令标识 | 实际命令 / 脚本 |
|---|---|
| `powershell-remove-pycache` | `Get-ChildItem templates/embedded-c-overlay -Recurse -Directory -Filter __pycache__ \| Remove-Item -Recurse -Force` |
| `unittest-installer-baseline` | `python -B -m unittest discover -s tests -p "test_*.py"` |
| `unittest-template-suite` | `python -B -m unittest discover -s templates/embedded-c-overlay/.trellis/scripts/tests -p "test_*.py"` |
| `check-root-suite-baseline` | `python -B Temp/opencode/check_root_suite_baseline.py` |
| `capture-status-before` | `python -B Temp/opencode/assemble_status_before.py` → `research/03-status-before.txt` |
| `verify-status-equivalence` | `python -B Temp/opencode/replay_status_before.py` + `verify_status_equivalence.py` |
| `run-downstream-parity` | `python -B Temp/opencode/run_downstream_parity.py` |
| `check-write-boundary` | `python -B Temp/opencode/check_write_boundary.py` |
| `check-installer-drift` | `python -B Temp/opencode/check_installer_drift.py` |
| `check-hardcoded-paths` | `python -B Temp/opencode/check_hardcoded_paths.py` |
| `git-diff-check` | `git diff --check` |
| `py-compile-all` | `python -B -m py_compile <4 个改动文件>` |

（`Temp/opencode` = `C:/Users/10671/AppData/Local/Temp/opencode`，位于工作树之外。）

## 10. 已知风险与残留

- 1.4 发布前安装器套件保持 29 项同版本漂移红，由收尾任务生成 1.4 manifest 后消失；
  若收尾任务遗漏，下游升级会因 live/manifest 漂移被 fail-closed 拒绝。
- 根侧 `format_status` 默认参数埋雷与根副本两处源树断言红基线保留（用户决定）。
- 三份 findings 文档在 1.4 交付时仍含过时描述，待收尾任务处置。