# `format_status` 的 `repo_root` 默认参数陷阱（R8 证据）

两份 `execution_plan.py`（根 `.trellis/scripts/common/` 与
`templates/embedded-c-overlay/.trellis/scripts/common/`）**字节完全相同**，均 2505 行；
`git diff --no-index --stat` 对两者无输出。以下行号对两份同时成立。

## 1. 缺陷机制

### 键的产生方（登记侧，正确）

```
:1749  def _artifact_requirement_key(repo_root: Path, task_dir: Path, raw: str) -> str:
:1753      resolved = _task_local_artifact_path(task_dir, raw, must_exist=False)
:1754      return rel_posix(repo_root, resolved)      # 相对「仓库根」的键

:1930  report_key = _artifact_requirement_key(repo_root, live_dir, REPORT_FILE)   # cmd_done
```

`cmd_done`（`:1870`）的 `repo_root` 由 CLI 入口传入，恒为真实仓库根，故登记侧键形如
`.trellis/tasks/<task>/final-report.md`。`record --artifact` 写入事件的 `artifact` 字段
经 `_resolve_artifact_path(repo_root, live_dir, raw)`（`:1744-1746`）→ 同一个
`rel_posix(repo_root, ...)`，所以事件里存的也是仓库相对键。

### 键的消费方（显示侧，退化）

```
:2123  def format_status(task_dir: Path, repo_root: Path | None = None, *, verbose: bool = True) -> str:
:2188      if verification.get("level") == "report":
:2189          registered = {
:2190              str(entry.get("artifact")) for entry in results.values()
:2191              if isinstance(entry, dict) and entry.get("artifact")
:2192          }
:2193          report_key = _artifact_requirement_key(
:2194              repo_root or live_dir, live_dir, REPORT_FILE
:2195          )
:2196          if not (live_dir / REPORT_FILE).is_file():
:2197              marks.append(f"missing {REPORT_FILE} file")
:2198          elif report_key not in registered:
:2199              marks.append(f"{REPORT_FILE} not registered via record --artifact")
```

`repo_root` 为 `None` 时，`:2194` 的 `repo_root or live_dir` 把基准根换成任务目录，
算出的键退化为 `final-report.md`，与 `registered` 里的仓库相对键永不相等 →
`:2199` 输出假的「未注册」。

## 2. 影响面

- **只影响显示，不影响门禁**：真正的 `done` 判定在 `cmd_done:1906-1931`，用的是真实
  `repo_root`，键一致、判定正确。
- **当前全部调用点都传了 `repo_root`**，故正常工作流永不触发：

| 调用点 | 位置 | 是否传 repo_root |
|---|---|---|
| `plan.py status` CLI | `.trellis/scripts/plan.py:148` | 是 |
| `plan_breadcrumb` | `execution_plan.py:2284` | 是（`verbose=False`） |
| `plan_protocol_block` 分支 A | `execution_plan.py:2388` | 是（`verbose=True`） |
| `plan_protocol_block` 分支 B | `execution_plan.py:2424` | 是（`verbose=True`） |
| `test_execution_plan.py` | `:805` `:813` `:944` `:989` `:1225` | 是（`self.root`） |
| `test_dispatch_chain_contract.py` | `:484` `:501` `:509` `:528` `:561` | 是（`REPO_ROOT`） |

合计 10 个调用点，全部传参。JS 侧桥（`.opencode/lib/`）走 `plan.py status` CLI，
不直接调用该 Python 函数，故不在表内。

- 结论：属**埋雷**而非现行故障。风险在于将来新增调用方忘传参时，会看到无法解释的假警告。

## 3. 仓库内既有的三处独立记录

同一缺陷已被三份低风险发现文档记录，均建议「补无参调用测试或调整 API 默认值」：

| 文件 | 编号 | 原文要点 |
|---|---|---|
| `.trellis/codex-review-low-risk-findings-round2.md:13` | R2-1 | 不传 `repo_root` 时会以任务目录计算 artifact key，可能把已登记报告显示为「未注册」；当前 CLI 与 Hook 均传入，正常工作流不受影响 |
| `.trellis/codex-review-low-risk-findings-next.md:7` | L5 | 同上，建议补无参调用的根目录解析或专门测试 |
| `.trellis/two-level-verification-low-risk-findings.md:58` | R3-2 | 同上（模板内亦有同名副本 `templates/embedded-c-overlay/.trellis/two-level-verification-low-risk-findings.md:58`） |

## 4. 为什么取「去掉默认值」而非「自动推导仓库根」

### 依据一：自动推导会把显示 bug 升级成崩溃

```
:186  def rel_posix(repo_root: Path, path: Path) -> str:
:187      return path.resolve().relative_to(repo_root.resolve()).as_posix()
```

`Path.relative_to` 在路径不属于该根时抛 `ValueError`。若改为「不传时自动推导」，
推导一旦不成立（归档布局、sequel 历史目录、`resolve_task_dir` 的
`repo_root/<name>` 回退分支等），`format_status` 会从「显示错一行」变成「直接抛异常」，
而 `format_status` 位于 `plan.py status` 与三平台 `<execution-plan>` 面包屑的主路径上。

结构推导 `task_dir.parents[2]` 在正常布局下成立（`_is_real_task_dir` 保证
`task_dir.parent == tasks_dir`），但它把正确性寄托在目录深度这一隐含假设上——
与本次要修的错误属同一类「隐含主语」。

### 依据二：`python.md` 已发布的签名就是「必传」

`.trellis/spec/main/tooling/python.md:245`：

```
- `format_status(task_dir, repo_root, *, verbose=...)` 增 `dispatch chain: a -> b -> report` 行。
```

spec 文本里 `repo_root` 无默认值。现行代码的 `= None` 反而与已发布 spec 不符。
去掉默认值是**让代码回到 spec**，不是新造合同，也不需要改 spec。

### 依据三：零行为变化

10 个调用点全部已传参（见 §2 表），故收紧签名不改变任何现有输出。
收益是把「静默算错键」变成调用点立即 `TypeError`——失败模式从隐性变显性。

## 5. 回归断言落点

`templates/embedded-c-overlay/.trellis/scripts/tests/test_dispatch_chain_contract.py`
已是 `format_status` 相关断言的集中地（`:470-561` 五个 `test_format_status_*` 用例，
覆盖链行、全完成隐藏、畸形计划、审计损坏、sequel 布局），且已持有 `REPO_ROOT` 与
构造 live plan 的现成夹具。在该文件内新增用例即可，**不新建测试文件**，
因此 `TEMPLATE-CONTENTS.md` 无需新增登记行（该文件按「测试文件」粒度登记，
`:17` 已登记 `test_dispatch_chain_contract.py`）。

建议断言三条：

1. `inspect.signature(ep.format_status).parameters["repo_root"].default is inspect.Parameter.empty`
   —— 锁死 API 形态，防止默认值被重新加回。
2. 构造一个 `level: "report"` 的 phase，先用 `record --artifact final-report.md` 登记并落盘
   该文件，再断言 `format_status(task_dir, REPO_ROOT)` 输出**不含**
   `not registered via record --artifact` —— 锁死登记侧与显示侧的键一致性。
3. 同一夹具下断言输出**含** `missing final-report.md file` 的反向情形（文件不存在时），
   确认 `:2196-2197` 分支未被本次改动破坏。
