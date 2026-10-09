# 模板与文档

## 发布边界

- `templates/embedded-c-overlay/` 是面向下游嵌入式 C 项目的发布模板；其中的硬件术语仅属于模板示例，不代表本仓库拥有硬件目标。
- `templates/language-adaptation/` 描述新归属模型下的项目适配：修改根 AGENTS
  仓库事实、seeded Spec 和单代理 project-rules 槽，不再逐文件替换通用受管正文。
  领域实例保留在种子中；新归属由发布 manifest 与结构链生效，不能仅靠文件头。
- `.trellis/tasks/`、`.trellis/workspace/`、`.trellis/.runtime/` 和 `.trellis/.template-hashes.json` 是运行状态，禁止加入发布模板。
- `.git/trellisforge-backup/` 是安装器的 Git 元数据备份，不属于工作树或模板。
- `history/embedded-c-overlay/`（对象库 + 版本 manifest）与
  `migrations/embedded-c-overlay/structural/` 是升级交付物，不属于发布模板本身。

## 下游功能修改的默认归属

- 除非用户或任务 PRD 明确要求修改 TrellisForge 仓库自身的工作流实例，面向下游项目的新功能、行为调整和缺陷修复只修改 `templates/embedded-c-overlay/` 内的对应文件。
- 根目录 `.trellis/`、`.agents/skills/`、`.claude/` 和 `.codex/` 是 TrellisForge 自身正在使用的项目级工作流实现。实施者可以读取、比较或运行它们来确认现有行为，但不得仅因模板存在对应路径就反向修改这些文件。
- “修改根目录自用 Trellis 时必须同步相关模板”是单向约束，不表示“修改模板时必须同步根目录”。任务规划必须分别列出模板写入范围和根目录禁改范围，避免把参考实现误判为交付目标。
- 模板功能的实现和契约测试优先落在 `templates/embedded-c-overlay/` 内；允许只读运行仓库级检查，但除非任务明确授权，不修改根目录自用 Trellis 的测试或运行时实现。
- 版本号、历史对象、版本 manifest、结构迁移链、README 和接入指南只由明确拥有发布收尾职责的任务更新，普通模板功能子任务不得提前扩展到这些交付物。

错误做法：为实现一个下游审查等级，先修改根目录 `.trellis/workflow.md`，再复制到模板。

正确做法：只修改 `templates/embedded-c-overlay/.trellis/workflow.md` 及模板内相关 Skill、Agent、门禁和测试；根目录对应文件仅作为只读参考。

## 模板契约测试的主语约定

模板内的契约测试会被安装器交付到下游执行，`Path(__file__).resolve().parents[N]` 在 Forge 源树与下游仓库根解析到不同目录。每条断言必须显式声明自己的主语，不得把「Forge 源树」当默认前提。

- 只在 Forge 源树成立的断言（读取 `TEMPLATE-CONTENTS.md`、断言源树不含某个由下游本机生成的文件等）必须用 `@unittest.skipUnless(...)` 守卫，让下游得到 `skipped` 而不是 `fail`。`skipped` 保留「此处未验证」的真实信号，符合 `.trellis/spec/shared/validation.md` 的 `pass`/`fail`/`not run` 区分口径。
- 同一合同若在 Forge 侧已有正确断言（例如 `tests/test_overlay_tools.py` 的「不安装官方 `.opencode/package.json`」），模板内不得再放一份主语不同的重复版本；重复即会在下游产生无法通过合法手段消除的假红。
- 依赖本机布局的常量（全局 npm 前缀、绝对盘符路径）必须换成分级解析：环境变量覆盖 → 标准查询命令 → 本地解析，全部失败则 `skipTest`。不得硬编码作者本机路径，也不得把解析失败记成 `pass`。
- 可选参数带静默兜底（如 `repo_root or task_dir`）会在调用方忘传参时悄悄改变键的基准根，把显示层变成假告警源；此类参数应设为必传，让错位从静默变成调用点立即 `TypeError`。已发布签名以 [Python 工作流脚本](python.md) 为准，代码与 spec 不一致时改代码而非改 spec。
- 新增测试方法优先落在既有测试文件内并复用其夹具；新建测试文件会触发 `TEMPLATE-CONTENTS.md` 登记要求，扩大发布收尾面。

错误做法：在模板测试里写 `(REPO_ROOT / "TEMPLATE-CONTENTS.md").read_text()`，在 Forge 仓库内全绿、装到下游必然 `FileNotFoundError`。

正确做法：先 `skipUnless` 守卫文件存在性再断言内容；Forge 内守卫恒真照常生效，下游明确跳过并如实报告未验证。

## 模板审查循环退出主语

- Check Agent 的 severity 标签与 `Blocking findings count` 是信号，不是最终事实。
- 主会话先核实 finding 真实且属于本任务，再按安全/正确性/验收绝对门槛复核定级（可升级命中项，也可把未命中的 Agent blocking 降为 residual risk）。
- 循环 IF/until 与 “zero blocking” 退出判定的主语是主会话复核后的 adjudicated count。必须改写真正驱动循环的句子（Skill 循环正文、`workflow.md` 的 `[workflow-state:in_progress]` / `in_progress-inline` 注入块、权威 profile 区），不得只在远处加声明。
- `standard` 不因升级自动再派独立审查；`reinforced` / `comprehensive` / `strict` 走该 profile 既有 blocking-fix 循环。
- 契约测试：`templates/embedded-c-overlay/.trellis/scripts/tests/test_review_severity_adjudication_contract.py`。Ownership 节不得写入派发/加轮次短语（`test_review_fix_ownership_contract.py`）。

## 文档契约

README 负责说明定位、最短安装命令和覆盖层边界；`docs/接入指南.md` 负责逐步接入、合并规则、验证命令和升级维护。新增或改变模板目录时同步更新这两处目录说明。

## 内容要求

- 模板正文中的项目占位符必须由安装器替换，发布前扫描尖括号标记和初始化模板提示语等残留。
- 文档命令使用 Windows PowerShell 语法，并区分 `pass`、`fail`、`not run`、`not applicable`。
- 不把下游项目的构建、硬件验证或产品事实写成 TrellisForge 自身已经验证的事实。
