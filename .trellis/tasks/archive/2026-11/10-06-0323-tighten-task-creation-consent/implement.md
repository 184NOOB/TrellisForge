# 执行计划：任务同意与直接修改出口

## 实施前门禁

2026-10-11 F1-F4 已在修正版规划中关闭：通用优先级、普通代理独立审查、19 文件闭包和 V0/V1/V2 验收已确定。当前 planning_ready=true、plan_approved=false；本轮授权仅修正规划，尚不能实施模板。

本轮仅补全规划。后续明确批准本版摘要，才设置 plan_approved=true 并按门禁激活；“请你补全”不是实施批准。读取 prd/design/research、相关 Spec 和 context JSONL，核对 19 文件白名单。本模板功能任务默认 standard；用户最新明确局部覆盖仍优先，下游 direct 行为单独验收。

本轮 task.py validate 通过，但既有 `.trellis/spec/main/tooling/python.md` 为 33064 字节，超过 context_injection.max_file_bytes=32768。实施者与审查者必须从磁盘完整读取该 Spec，不能把注入截断内容当作完整规范；本任务不改注入上限配置。

## 批次 0：冻结基线与范围

- 记录 git status --short、git diff --name-only、白名单当前内容，保留已有改动；生成 research/task-change-manifest.md，包含基线、归属、未跟踪文件和预期差异。
- 重取三套件基线，分别保存 baseline-template/root/installer.txt，不以历史计数判断通过。

```powershell
python -B -m unittest discover -s templates/embedded-c-overlay/.trellis/scripts/tests -p "test_*.py"
python -B -m unittest discover -s .trellis/scripts/tests -p "test_*.py"
python -B -m unittest discover -s tests -p "test_*.py"
```

- 列出既有失败及漂移文件/原因；建立 research/direct-edit-scenarios.md，按 AC9-AC17 初始化场景及 not run 栏。

## 批次 1：用户方式协议（AC1/AC8/AC9）

- workflow Request Triage 前先写“用户最新明确指令 > Trellis 流程约束”，区分整体 direct/局部覆盖；随后写 direct 的触发意图、职责、边界、持续偏好与恢复。
- 不派代理/跳过单个确认等局部覆盖作用于真正 required/dispatch 条款，不只在远处写总声明；未覆盖步骤仍按原规则。恢复时核对范围/合同/基线造成的批准或审查失效。
- 更新 no_task/planning/planning-inline/in_progress/in_progress-inline/completed 的适用前提；阶段规则、Active Task Routing、Spec update/Finish 和 Customizing 同步。
- 消除拒绝任务后禁止大范围 inline 的绝对禁令；R1 仅约束 Trellis，保留原 11 锚点的完整句/语义对应。
- AGENTS.md.template TRELLIS 块加入 direct 优先，保留项目事实、占位符和受管边界。

## 批次 2：平台入口与提示（AC8/AC10/AC11）

- 三平台 SessionStart/getTaskStatus 在所有状态路由前先服从用户方式，NO ACTIVE TASK 加 R1。
- OpenCode start 的 Step 4 先判方式再分任务状态；brainstorm 入口限定 Trellis 并加 R1。
- 两份 Python inject-workflow-state 的 banner 和 _plan_context 载体加入用户优先前提，只附文字、不改状态计算/解析。
- session-utils.js 的 planBreadcrumb 附同口径前提；保留原 execution-plan 块及格式。OpenCode 插件仍只读，但其 workflow 与 plan 两条提示来源均做 V1 回归。

## 批次 3：技能与收尾（AC11/AC12/AC14）

- 两份 review 先判方式/局部覆盖再读 PRD/默认 standard；显式取消代理时主会话审查，没有覆盖时才沿用 Trellis inline 原矩阵。
- 写入普通代理独立审查路线：冻结本次白名单/前后差异，不传 Active task/旧任务上下文；只在用户授权后派普通角色。无能力时说明独立性未验证，不能建任务/channel 兜底或假通过。
- 两份 grill-adapter 限定规划门禁，旧 planning 指针不能让 direct 进入 Grill。
- 两份 finish-work 与 OpenCode check：主会话必要检查不触发自动日志/归档/提交/独立审查。
- OpenCode before-dev 增加 direct 分支，只读相关 Spec；continue/finish-work 命令先检查用户方式与本轮明确授权，只开放指定部分。
- 通读改动后的 required/must/dispatch/default standard/Spec update 消费者，消除无条件强制句；单独代理授权仅开放指定部分。

## 批次 4：验证与行为证据（AC1-AC17）

- 新建任务本地 research/verify_consent.py，读取真实模板和相对基线差异，核对 19 文件、8 完整句/3 语义锚点、入口/状态前提、旧禁令消除、编码/行尾/占位符。脚本只证明协议一致性，不保证 AI 行为。

```powershell
python -B .trellis/tasks/10-06-0323-tighten-task-creation-consent/research/verify_consent.py
python -m py_compile templates/embedded-c-overlay/.claude/hooks/session-start.py templates/embedded-c-overlay/.codex/hooks/session-start.py templates/embedded-c-overlay/.claude/hooks/inject-workflow-state.py templates/embedded-c-overlay/.codex/hooks/inject-workflow-state.py
node --check templates/embedded-c-overlay/.opencode/lib/session-utils.js
git diff --check
```

- 重跑批次 0 三套件并保存失败集对照：模板应绿、根失败不扩大，安装器新增失败须逐项证明为白名单内漂移，其他新增失败修复。
- 场景：无任务单/多文件 direct、截图命名要求、planning/in_progress + standard/strict + Codex auto/inline、Claude/OpenCode、后续继续/明确恢复、单独审查授权、引用/否定、权限边界、普通修改不更新 Spec/新合同才更新。
- 严格按 research/validation-plan.md 运行 V0/V1/V2：实施时创建任务本地 fixture/载体回归脚本，调用真实三平台 Hook/lib；至少一个平台完成 M1-M7，保存真实工具轨迹和前后文件/任务状态哈希。入口与命令已核对本机 CLI help，模型/权限沿用配置，不强制选模型或放宽权限。
- 首选可用 Codex CLI 隔离用例；需普通代理能力的 M5 使用实际支持普通代理的宿主，不能将 CLI 自调用当作原生代理成功。其余平台现场不可用可记 not run，不勾选其行为通过；最低必跑项缺失则任务仍未完成，不归档或声称全验收通过。
- 核对 runtime、task.py/plan.py、安装器、根实现和发布资产无变更；证据关联 R/AC 编号。

## 批次 5：standard 审查与交接

- 获批实施后且无用户局部覆盖时，按默认 standard 做一次独立 affected-scope 审查，提示以 Active task: <本任务路径> 开头，使用 task-change-manifest 排除用户其他改动。用户明确取消代理时改主会话审查并如实报告独立性。此处是真正 Trellis 任务审查，与无任务 direct 中普通代理的单独授权路线区分。
- 主会话裁决/修复真实阻塞，复跑失败或受影响检查；证据未失效不重复完整审查。
- final-report.md 逐 AC 给证据，区分静态/模型验证，报告套件对照、not run、漂移和回滚。不自行 commit/push/publish。
- 向固定收尾任务交付实际模板差异和 AGENTS 受管块合并要求，由其完成 1.4 manifest/升级补丁/文档；本任务不提前改发布资产。

## 回滚与禁止事项

保存每批次原内容与任务差异，只撤销本批新增差异，不整文件 checkout/reset 覆盖用户改动。不扩白名单、不新增永久模板文件、不削弱测试、不写假批准、不靠改配置代替协议修复。构建/部署/硬件验证为 not applicable，本仓库无产品目标；下游与仓库验证分开报告。
