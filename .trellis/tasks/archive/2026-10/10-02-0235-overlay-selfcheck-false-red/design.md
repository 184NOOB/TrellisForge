# 技术设计：修复覆盖层自检在下游的两项必红断言

## 1. 问题重述（第一性）

去掉实现细节后，四处缺陷是**同一个病根的四种表现**：代码里有一个没有显式声明的主语
（「哪个根」「哪棵树」「哪台机器」），在作者的环境下恰好成立，交付到别处就静默错位。

| 缺陷 | 隐含主语 | 作者环境 | 下游环境 | 失败形态 |
|---|---|---|---|---|
| 一 | `parents[3]` = 模板源树根 | `templates/embedded-c-overlay/`，有 `TEMPLATE-CONTENTS.md` | 下游仓库根，清单永不交付 | `FileNotFoundError`，必红 |
| 二 | `parents[1]` = 模板源树根 | 源树内无 `.opencode/package.json` | 下游仓库根，指南第 7 步要求创建它 | 断言与指南对撞，必红 |
| 三 | `repo_root or live_dir` 的兜底根 | 调用方都传真实根，兜底永不触发 | 同样不触发（埋雷） | 一旦触发即假「未注册」 |
| 四 | `D:/node/node_global/...` = 作者本机 npm 前缀 | 探测成功 | 探测失败 → `skipTest` | 静默降级为跳过（不红但失效） |

因此统一修复原则不是「让断言在两边都通过」，而是**把每条断言的主语显式化**：

- 只在源树成立的断言 → 在非源树环境**明确跳过**（`skipped`，不是 `pass`，也不是 `fail`）。
- 主语错位的断言 → **删掉错位的那一半**，保留在两种环境下都成立的那一半。
- 可选参数带静默兜底 → **去掉兜底、强制显式传入**，让错位从静默变成立即报错。
- 依赖本机布局的常量 → **换成分级解析**，解析不到就跳过而不是假设。

## 2. 边界

### 2.1 写入面（恰为 4 个模板文件）

全部位于 `templates/embedded-c-overlay/`：

| 文件 | 承载 |
|---|---|
| `.trellis/scripts/tests/test_codex_native_wait_contract.py` | R1 |
| `.trellis/scripts/tests/test_opencode_platform_contract.py` | R2、R3 |
| `.trellis/scripts/common/execution_plan.py` | R4 |
| `.trellis/scripts/tests/test_dispatch_chain_contract.py` | R5 |

外加本任务目录内的规划与审计产物。

### 2.2 明确禁改面

| 禁改对象 | 依据 |
|---|---|
| 根目录 `.trellis/` 全部文件，含根 `common/execution_plan.py` 与根 `tests/test_dispatch_chain_contract.py` | 用户 2026-10-02 两次决定（「不修根目录」+ R4 取 D1）；`templates-and-docs.md:15-17` |
| `VERSION` / `history/` / `migrations/` | `templates-and-docs.md:18`、`overlay-upgrade.md:139-142` 归收尾任务 |
| `README.md` / `docs/接入指南.md` | 同上 |
| `tools/` 安装器与升级器代码 | 升级器逻辑版本无关，四处缺陷均与其无关 |
| `templates/embedded-c-overlay/TEMPLATE-CONTENTS.md` | R5 只在既有测试文件内加方法，不新建文件，无需登记 |
| 三份受管 findings 文档（`.trellis/codex-review-low-risk-findings-round2.md`、`-next.md`、`.trellis/two-level-verification-low-risk-findings.md`） | 修完 R4 后其 R2-1 / L5 / R3-2 条目失效，但「Forge 内部评审记录是否继续交付下游」属发布边界决策，归收尾任务（见 §5.4） |
| `common/config.py:187`、`common/trellis_config.py:122` 的 `repo_root or` 兜底 | 二者兜底源分别是 `get_repo_root()` 与 `Path.cwd()`，语义合法，非本缺陷 |
| `.claude/hooks/session-start.py:27`、`.codex/hooks/session-start.py:49` | 其中 `D:/d/Users...` 是 Git Bash 路径变形的既有合法注释，非 R3 目标 |

## 3. 四处改动的契约

### 3.1 R1：把「源树才有」变成显式跳过

在 `test_template_contents_registers_new_tests`（`:306`）上加装饰器：

```python
@unittest.skipUnless(
    TEMPLATE_CONTENTS.is_file(),
    "TEMPLATE-CONTENTS.md is a Forge-side release manifest and is never "
    "installed downstream; registration is only assertable in the source tree",
)
def test_template_contents_registers_new_tests(self) -> None:
```

契约要点：

- `TEMPLATE_CONTENTS`（`:35`）与 `REPO_ROOT`（`:25`）定义不动——它们在源树内解析正确。
- 断言正文（`:307-309`）不动，Forge 内守卫恒真、照跑。
- 下游结果是 `skipped`，**不是** `pass`。这保留了「此处未验证」的真实信号，
  符合 `.trellis/spec/shared/validation.md` 的 `pass`/`fail`/`not run` 区分要求。
- 不删除该测试：登记守卫仅此一份，Forge 侧 `tests/test_overlay_tools.py:430`
  只是清单排除逻辑，删了就永久失去守卫。

### 3.2 R2：拆掉主语错位的那一半

删除 `:193-196`：

```python
self.assertFalse(
    (OPENCODE / "package.json").exists(),
    "the OpenCode dependency manifest must not ship as a template file",
)
```

保留 `:190-192` 的 gitignore 断言（`package.json` 与 `package-lock.json` 两行），
并把 `:187-189` 的注释改写为：本机依赖清单由使用者生成，**「不作为模板文件交付」这一半
由 Forge 侧 `tests/test_overlay_tools.py` 保证**，本文件只负责下游侧成立的那一半
（gitignore 覆盖）。

契约要点：

- 方法名 `test_local_package_json_is_gitignored_not_delivered` 不改：改名会牵动归档任务
  日志与历史 `execution-plan.json` 里的 `-k` 选择器引用，且 `not_delivered` 作为 Forge 侧
  事实仍为真。
- 不损失保护：`tests/test_overlay_tools.py:321` 已断言
  `1.3 must not install an official .opencode/package.json`。
- `REQUIRED_ROOTS`（`:101-114`）与 `LOCAL_ONLY_UPSTREAM_PATHS`（`:130`）不动，
  `test_collector_path_parity` 的跳过分支（`:179-182`）继续依赖后者。

### 3.3 R3：把本机路径换成有序候选解析

在模块级（`LOCAL_ONLY_UPSTREAM_PATHS` 之后）新增私有 helper，`test_collector_path_parity`
的 `:160-161` 改为调用它：

```python
_UPSTREAM_PKG_SUBPATH = ("dist", "configurators", "opencode.js")
_UPSTREAM_RESOLVE_TIMEOUT = 30


def _upstream_pkg_candidates() -> list[str]:
    """Ordered candidate dirs for an installed upstream @mindfoldhq/trellis.

    Never raises and never invents a path: an unresolvable upstream simply
    yields fewer candidates, and the caller skips instead of faking a pass.
    """
    out: list[str] = []

    def _push(p: str) -> None:
        if p and p not in out:
            out.append(p)

    _push(os.environ.get("TRELLIS_UPSTREAM_PKG_DIR", "").strip())

    npm = shutil.which("npm")
    if npm:
        try:
            r = subprocess.run(
                [npm, "root", "-g"], capture_output=True, text=True,
                encoding="utf-8", errors="replace",
                timeout=_UPSTREAM_RESOLVE_TIMEOUT,
            )
        except (OSError, subprocess.SubprocessError, TimeoutError):
            r = None
        if r is not None and r.returncode == 0 and r.stdout.strip():
            _push(str(Path(r.stdout.strip()) / "@mindfoldhq" / "trellis"))

    if _NODE is not None:
        try:
            r = subprocess.run(
                [_NODE, "-e",
                 "process.stdout.write("
                 "require.resolve('@mindfoldhq/trellis/package.json'))"],
                capture_output=True, text=True, encoding="utf-8",
                errors="replace", timeout=_UPSTREAM_RESOLVE_TIMEOUT,
                cwd=str(TEMPLATE_ROOT),
            )
        except (OSError, subprocess.SubprocessError, TimeoutError):
            r = None
        if r is not None and r.returncode == 0 and r.stdout.strip():
            _push(str(Path(r.stdout.strip()).parent))

    return out
```

调用侧只替换候选来源，循环体、探测方式、`timeout=60`、`skipTest` 语义全部保留：

```python
candidates = _upstream_pkg_candidates()
...
probe = subprocess.run(
    [_NODE, "-e", script,
     str(Path(base).joinpath(*_UPSTREAM_PKG_SUBPATH).as_posix())],
    capture_output=True, text=True, encoding="utf-8", timeout=60,
)
```

契约要点：

- 优先级：显式环境变量 > 全局 npm 前缀 > 本地 `require.resolve`。三级覆盖
  Forge 本机、任意下游机器、CI 三种情形，且不写死任何盘符或前缀。
- 全部异常（`OSError` / `SubprocessError` / `TimeoutError`）吞掉并降级为「少一个候选」，
  最终无候选则走既有 `skipTest`——**绝不假 pass**。
- 不新增 import：`os`（`:36`）、`shutil`（`:38`）、`subprocess`（`:39`）、`Path`（`:43`）已就位。
- `:151` 的 `@unittest.skipIf(_NODE is None, ...)` 保留：无 Node 时整个用例仍先跳过，
  helper 不会被调用。
- `:176` 的 `len(collector_paths) >= 50` 完整性断言保留，防止解析到残缺包后误判通过。

### 3.4 R4：去掉 `format_status` 的 `repo_root` 默认值

签名（`:2123`）：

```python
# before
def format_status(task_dir: Path, repo_root: Path | None = None, *, verbose: bool = True) -> str:
# after
def format_status(task_dir: Path, repo_root: Path, *, verbose: bool = True) -> str:
```

消费点（`:2193-2195`）：

```python
# before
report_key = _artifact_requirement_key(
    repo_root or live_dir, live_dir, REPORT_FILE
)
# after
report_key = _artifact_requirement_key(
    repo_root, live_dir, REPORT_FILE
)
```

契约要点：

- **键的产生方与消费方必须同根**。登记侧 `cmd_done:1930` 与事件写入侧
  `_resolve_artifact_path:1744-1746` 都经 `rel_posix(repo_root, ...)` 产出仓库相对键；
  改后显示侧 `_artifact_requirement_key:1749-1754` 用同一个 `repo_root`，
  `report_key in registered` 才可能为真。
- 与 `cmd_done:1930` 的调用形态完全一致（同为
  `_artifact_requirement_key(repo_root, live_dir, REPORT_FILE)`），消除两处调用不对称。
- `:2196-2199` 的两个分支语义不变：文件缺失仍报 `missing final-report.md file`，
  真未登记仍报 `not registered via record --artifact`；只是不再产生假阳性。
- **不取「自动推导仓库根」**：`rel_posix:186-187` 用 `relative_to`，推导错根会抛 `ValueError`，
  把显示 bug 升级成崩溃，而 `format_status` 位于 `plan.py status` 与三平台
  `<execution-plan>` 面包屑主路径。结构推导 `task_dir.parents[2]` 虽在正常布局成立
  （`_is_real_task_dir` 保证 `task_dir.parent == tasks_dir`），但把正确性寄托在目录深度这一
  隐含假设上，与本次要修的错误同类，故不取。
- **不取「保留默认值 + 加测试」**：那只能证明当前调用方正确，无法阻止将来新增调用方
  重新踩雷；去掉默认值把失败模式从「静默算错键」变成「调用点立即 `TypeError`」。
- 与已发布 spec 对齐：`python.md:245` 记的就是 `format_status(task_dir, repo_root, *, verbose=...)`
  （无默认值），故本改动使代码回到 spec，**无需修改 spec**。
- 零行为变化：全部 10 个调用点已传参（`research/02-format-status-repo-root.md` §2 证据表），
  且无任何调用点显式传 `repo_root=None`。

### 3.5 R5：回归锁

在模板 `.trellis/scripts/tests/test_dispatch_chain_contract.py` 内**新增恰好 2 个测试方法**
（该文件已是 `format_status` 断言集中地 `:470-561`，并持有 `REPO_ROOT` 与 live plan 夹具）：

1. `test_format_status_repo_root_is_required`
   —— `inspect.signature(ep.format_status).parameters["repo_root"].default is inspect.Parameter.empty`。
   锁死 API 形态，防止默认值被重新加回。需在该文件补 `import inspect`。
2. `test_format_status_report_key_matches_recorded_artifact`
   —— 构造 `verification.level == "report"` 的 phase，经真实 `record --artifact final-report.md`
   登记并落盘该文件后，断言 `format_status(task_dir, REPO_ROOT)` 输出**不含**
   `not registered via record --artifact`；随后删除该文件，断言输出**含**
   `missing final-report.md file`，确认 `:2196-2197` 分支未被破坏。
   必须走真实 `record` 路径产生事件，不得手写 `execution-events.jsonl` 伪造 `artifact` 字段
   ——否则测的是自己造的键，属同义反复测试。

不新建测试文件，故 `TEMPLATE-CONTENTS.md` 无需新增登记行（该文件按测试文件粒度登记，
`:17` 已登记 `test_dispatch_chain_contract.py`）。既有用例零改动，只作回归防线。

## 4. 数据流与跨层影响

```
模板文件（本任务改 4 个）
   └─(1.4 收尾任务生成 manifest + canonical 对象)→ history/versions/1.4/
        └─(安装器/升级器读 manifest)→ 下游对应路径
             ├─(接入指南第 9 步命令)→ 下游开发者 / 下游 AI 看到的验证结果
             └─(plan.py status / 面包屑)→ 下游主会话看到的执行计划状态
```

本任务只动链条最上游一格。下游拿到修复的唯一路径是收尾任务发布 1.4 后走升级器三方合并。

一致性要求：本任务不得改 `docs/接入指南.md`，但收尾任务必须把 `master` 提交 `74c3a74`
写入的第 9 步「已知缺陷（1.3）… 修复排在 1.4」改为 1.4 事实描述，否则 1.4 发布后
文档会继续宣称一个已修好的缺陷仍然存在。该交接项已写入 `prd.md` 与 `implement.md` 批次 6。

## 5. 兼容性

### 5.1 对 1.3 下游
无影响。它们已安装的副本不含本修复，两项红继续存在，处置口径见
`master:docs/接入指南.md` 第 9 步（提交 `74c3a74`）。

### 5.2 对 1.4 下游
两项红消失；`test_template_contents_registers_new_tests` 变为 `skipped`；
`format_status` 不再可能对已登记报告输出假「未注册」。

### 5.3 对 Forge 仓库
- 模板套件：271 → 273 例（R5 新增 2 例），全绿。
- 根套件：保持 271 例 / 1 error 不变（D1 决定不修根）。
- 安装器套件：本任务后转红（同版本漂移），由收尾任务收口。
- **新增分叉**：根与模板的 `execution_plan.py` 改前字节完全相同，改后分叉
  （模板 `format_status` 必传、根仍带 `= None`）。这是 D1 的已知代价，
  属仓库既有的「合同只存在于模板、根侧尚未同步」模式（`python.md:19/70/129` 有同类表述，
  归档 `09-26-dispatch-chain-contract/prd.md` AC8 曾要求保持该表述）。

### 5.4 对三份受管 findings 文档
它们均为 1.3 manifest 的 `managed` 路径，会随 1.4 交付下游。R4 修完后其
R2-1（`codex-review-low-risk-findings-round2.md:13`）、L5（`-next.md:7`）、
R3-2（`two-level-verification-low-risk-findings.md:58`）描述即过时。本任务不改，
移交收尾任务二选一：标注「1.4 已修」，或重新评估 Forge 内部评审记录是否应继续
出现在发布模板里（与 `TEMPLATE-CONTENTS.md` 同类问题）。

### 5.5 对已手工改过这些文件的下游
升级到 1.4 时会命中三方合并冲突，按 `docs/接入指南.md` `## 冲突处理` 走候选文件手工解决
——升级器既有行为，无需新增逻辑。

### 5.6 API 兼容
`format_status` 由「`repo_root` 可选」变为「必传」属**收紧型破坏性变更**。仓库内 10 个调用点
全部已传参，JS 桥走 CLI 不直接调用，故实际影响面为零。下游若存在自定义脚本以
`format_status(task_dir)` 形式调用，升级后会得到 `TypeError` 而非静默错误输出——
这是有意选择的失败模式。上游 Trellis 基线（0.6.10）不变，
`collectOpenCodeTemplates()` 的对比语义不变。

## 6. 权衡与已接受的代价

| 决策 | 代价 | 为什么接受 |
|---|---|---|
| R1 用 skip 而非把登记断言迁到 Forge 侧 | 下游多一个 `skipped` 项 | 迁移需改 `tests/test_overlay_tools.py`，越出 R6 写入边界；skip 是最小且不丢守卫的解 |
| R2 只删断言、保留方法名 | 名字里的 `not_delivered` 在本文件已无对应断言 | 改名牵动历史引用；注释已指明该合同由 Forge 侧保证 |
| R3 三级候选解析而非单一 `npm root -g` | 多约 30 行 helper | 单一来源在 CI 或本地安装场景会失效并静默跳过，等于把检查废掉；三级 + 环境变量覆盖才能真正恢复该检查的作用 |
| R4 强制传参而非自动推导 | 收紧型 API 破坏 | `rel_posix` 的 `relative_to` 会让错误推导变成崩溃；且 `python.md:245` 发布的签名本就是必传 |
| R4 只修模板（D1） | 根/模板核心模块永久分叉；根侧埋雷不动 | 用户显式决定；与「不修根目录」原则一致；`templates-and-docs.md:16` 单向约束允许 |
| R5 固定新增 2 个方法 | 灵活性受限 | 让 AC1 的 273 计数成为可判定验收口径，避免「实施时再定」 |
| 不修三份 findings 文档 | 1.4 会交付带过时描述的受管文档 | 属发布边界决策，按 `templates-and-docs.md:18` 归收尾任务；已列为强制交接项 |
| 本任务造成安装器套件转红 | 1.4 发布前 Forge 侧回归无法用作绿灯 | Spec 设计的分工如此；1.3 开发期有完全相同的先例 |

## 7. 运维与回滚

- **回滚点**：四处改动分布在 4 个文件，可单独回退，回滚单位为「文件级 `git checkout --`」。
  - 批次 1（R1）→ 回退后下游恢复 `FileNotFoundError`。
  - 批次 2（R2）→ 回退后下游恢复「指南要求建文件、断言要求没文件」的对撞。
  - 批次 3（R3）→ 回退后恢复硬编码路径，行为退回「非该机器即 skip」。
  - 批次 4（R4+R5，同批因 R5 断言依赖 R4 签名）→ 回退需同时还原
    `execution_plan.py` 与 `test_dispatch_chain_contract.py`，否则新增用例会因签名不符而失败。
- **风险文件**：
  - `test_opencode_platform_contract.py` 承担 R2 与 R3，且 `:198` 之后是 Node harness 用例；
    改动必须限定在 `:130` 附近的新增 helper 与 `:151-196` 区间。
  - `execution_plan.py` 是 2505 行核心模块；改动必须限定在 `:2123` 签名与
    `:2193-2195` 两处，`:1744-1754`、`:1930`、`:2284`、`:2388`、`:2424` 一律不动。
- **不得执行的「修复」动作**：为让安装器套件变绿而改 manifest / history / VERSION；
  为让根套件变绿而改根副本；为让 R1 通过而在下游或仓库根创建 `TEMPLATE-CONTENTS.md`；
  为让 R2 通过而删除 `.opencode/package.json` 或 `.opencode/.gitignore`；
  为让 R4 的新用例通过而手写 `execution-events.jsonl` 伪造 `artifact` 字段。
- **实施第 0 步**：清理 `templates/embedded-c-overlay/` 下全部 `__pycache__`（54 个 `.pyc`，
  2026-10-01 遗留，已被 gitignore 覆盖、可自动再生），否则安装器套件的 7 例假红
  会掩盖本任务的真实漂移红。清理后重跑取得真基线；若仍非全绿，停下报告。
- 后续所有 Python 执行统一带 `-B`，避免再次污染模板目录。
