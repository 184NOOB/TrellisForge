# 三套件实测基线（2026-10-02，v1.4-development @ cd484f8）

规划期实测，供实施前后对照。所有命令在仓库根 `C:\Users\10671\Desktop\Study\TrellisForge` 执行，
均带 `PYTHONIOENCODING=utf-8`。

## 1. 模板套件（本任务的绿灯目标）

```
python -B -m unittest discover -s templates/embedded-c-overlay/.trellis/scripts/tests -p "test_*.py"
Ran 271 tests in 5.205s
OK
```

全绿。原因：`TEMPLATE_CONTENTS = REPO_ROOT / "TEMPLATE-CONTENTS.md"` 中
`REPO_ROOT = parents[3]` 解析为 `templates/embedded-c-overlay/`，该文件存在；
且 `.opencode/package.json` 已从模板源树删除（1.3），`assertFalse` 成立。

## 2. 根目录自用套件（结构性红基线，用户决定不修）

```
python -B -m unittest discover -s .trellis/scripts/tests -p "test_*.py"
Ran 271 tests in 6.342s
FAILED (errors=1)

ERROR: test_template_contents_registers_new_tests
  (test_codex_native_wait_contract.TestNativeWaitContractText.test_template_contents_registers_new_tests)
FileNotFoundError: [Errno 2] No such file or directory:
  'C:\Users\10671\Desktop\Study\TrellisForge\TEMPLATE-CONTENTS.md'
```

唯一错误来自根副本 `.trellis/scripts/tests/test_codex_native_wait_contract.py:306`：
`parents[3]` 在根副本解析为仓库根，而 `TEMPLATE-CONTENTS.md` 只存在于
`templates/embedded-c-overlay/`。

该套件同时是 `AGENTS.md` 声明的标准检查，故 Forge 仓库标准检查当前为红。
用户 2026-10-02 决定本任务不修根副本，故此红为**接受的残留风险**，
失败集合必须在实施前后完全一致。

根副本 `test_opencode_platform_contract.py` 的 `assertFalse`（`:193-196`）当前不报红，
只因根 `.opencode/package.json` 恰好不存在（`Test-Path` = False）。一旦在仓库根执行
`npm install @opencode-ai/plugin`，该套件会新增第二个红——属已知雷，不在本任务范围。

## 3. Forge 侧安装/升级套件（环境污染基线）

```
python -B -m unittest discover -s tests -p "test_*.py"
Ran 52 tests in 123.673s
FAILED (failures=7)
```

失败项（全部同一根因）：

- `InstallTests.test_blank_target_install_without_force`
- `InstallTests.test_conflict_preview_blocks_without_force`
- `InstallTests.test_force_backup_and_placeholder_replacement`
- `InstallTests.test_fresh_install_full_13_writes_receipt`
- `InstallTests.test_install_does_not_touch_trellis_state_or_user_files`
- `InstallTests.test_receipt_baseline_eq_installed_on_clean_install`
- `StructuralAndSafetyTests.test_write_failure_rolls_back`

根因不是代码缺陷，而是 `tools/install-embedded-c-overlay.ps1:43` 对模板目录内的
Python 缓存 fail-closed：

```
模板目录存在 Python 缓存，拒绝安装/升级:
  templates\embedded-c-overlay\.claude\hooks\__pycache__\inject-subagent-context.cpython-313.pyc
```

实测清点：`templates/embedded-c-overlay/` 下共 **54 个 `.pyc`**，mtime 全部为
**2026-10-01**（本会话之前遗留），且全部被 gitignore 覆盖，例如
`templates/embedded-c-overlay/.claude/.gitignore:2` 的 `__pycache__/`。
分布：`.claude/hooks` 4、`.codex/hooks` 3、`.trellis/scripts/common` 24、
`.trellis/scripts/hooks` 1、`.trellis/scripts/tests` 15、`.trellis/scripts` 7。

`git status --short -- templates tools tests history migrations VERSION` 无输出，
证明这 7 个失败与工作树改动无关。

**结论**：开工前必须先清理模板内全部 `__pycache__`，再重跑本套件取得真基线。
预期真基线为 52 例全绿（当前 live 模板与 1.3 manifest 一致，
`Assert-OverlayLiveTemplateMatchesManifest` 应通过）。若清理后仍非全绿，
实施者必须停下来报告，不得继续。

本套件耗时约 124s，超过默认 120s 工具超时；执行时必须显式放大超时，
并把输出重定向到文件后再解析（PowerShell `*>` 重定向产出 UTF-16LE，
解析时须按 `utf-16` 解码）。

## 4. 分支与提交事实

- `v1.4-development` HEAD = `cd484f8`，与 `master` 同点，但**缺少** `master` 上的
  `74c3a74`（接入指南「已知缺陷（1.3）」文档提交）。
  `git diff --stat master..v1.4-development` 仅显示 `docs/接入指南.md` 1 insertion / 42 deletions。
- 交接给收尾任务 `10-02-0135`：合并时需带上 `74c3a74`，并把其中
  「修复排在 1.4」的措辞改为 1.4 事实描述，同步 README `## 验证与安全边界`。

## 5. 硬编码路径扫描基线

`node_global` 在模板内唯一命中：
`templates/embedded-c-overlay/.trellis/scripts/tests/test_opencode_platform_contract.py:160`。

模板内另有两处 `D:/` 文本属既有合法注释，**不得**当作本任务目标：
`.claude/hooks/session-start.py:27` 与 `.codex/hooks/session-start.py:49`
（说明 Git Bash 把盘符路径渲染成 `D:/d/Users...` 的变形问题）。
