# 直接修改与用户指令优先：独立审查

审查日期：2026-10-25。任务：`10-06-0323-tighten-task-creation-consent`。

## Review profile

- Review level: standard
- Review scope: affected-scope
- Review round: 1
- Review stage: implementation-loop
- Blocking findings count: 1

等级与 `prd.md` 一致。完成一次受影响范围审查：19 个模板文件完整 tracked diff、任务清单列出的未跟踪规划与验证脚本/证据、相关接口、直接消费者和一跳依赖。检查了三平台入口、状态计算、工作流状态块、执行计划载体、普通代理与 Trellis 代理注入边界，以及 review/grill/finish/before-dev/continue 消费者。未扫描无影响依据的其他包。

包发现仅涉及 main/tooling。已读取适用的 tooling/index、templates-and-docs、完整 python Spec、shared/validation、相关跨层/复用指南及发布漂移约定。python Spec 超过注入上限的部分从磁盘补读，未以截断注入替代完整规范。

`plan.py --task <task> status` 返回 revision=1、approved、4/6 completed、audit OK（16 events），models blocked、report pending。对照 PRD，required_checks 仍保留三套件、语法、V0/V1、`v2-models` 与最终报告要求；未发现检查被降级、删除或用文本扫描替代模型验收。本轮未改执行计划、审计和任务状态。

## Findings (fixed)

- Severity: blocking（本轮已关闭）
- File: `research/build_validation_fixture.py:84`；`research/verify_routing_hints.py:92`
- Issue: fixture 的项目标识替换仅遍历 `.agents` 和 `.opencode`，复制的 `.trellis/workflow.md` 未渲染。旧 V1 输出及 V2 准备 fixture 中残留 `PROJECT_PREFIX-trellis-review` 等引用，实际技能目录已采用 fixture 前缀，与安装器渲染后的项目不一致，也不符合验证方案的无残留要求。
- Fix: 将 `.trellis` 加入已有文本渲染遍历；每个 V1 组合新增实际 SessionStart/逐轮输出的项目占位符检查。只修改任务本地验证工具，未修改模板正文或历史基线。
- Verification: 两个脚本通过 py_compile；正常权限重新生成 57 个独立 fixture 并运行真实三平台载体，369 项检查全部通过，exit 0。日志 `review-routing-rendered-normal.txt`，case stamp `84928500`，结果 `validation-results/routing-results.json`。原 312 项之外新增 57 项渲染检查。历史 V2 准备 fixture 保留，恢复行为验收时应新建已正确渲染的 fixture。

## Findings (not fixed)

- Severity: blocking
- File: `prd.md` 的 AC15；`research/validation-plan.md` 的 V2 最低完成条件；`research/validation-results/v2-results.json:3`；`research/validation-results/v2-preparation-evidence.json:14`
- Issue: 最低真实模型行为验收未完成。M1–M7 的 20 个分支全部为 `not run`，没有实际修改/继续/恢复/局部覆盖/普通代理成功审查的工具轨迹。准备轮 exit 0、项目受信任配置、AGENTS 可见与 119 个文件哈希不变，只证明只读准备；`actual_hook_loading_confirmed=false`，不足以证明受测 Hook 实际注入。V1 的 57 组合只验证提示载体，不证明模型服从。当前这次任务绑定的 trellis-check 审查也不属于 M5 的无任务普通代理成功用例。
- Why not fixed: 这是验收执行与宿主能力/上下文加载证据缺口，超出审查代理允许的小机械修复。不得靠修改全局 Hook/信任配置、伪造批准、放宽权限或将本轮审查改记为 M5 来通过。需主会话按已批准方案取得正常宿主加载证据，完成至少一平台的全部必跑分支及 M5 普通代理成功用例，再提供真实轨迹、差异和状态哈希。未满足前不能将行为验收或任务标为完成。

## Acceptance evidence

| Criterion | Evidence |
|---|---|
| AC1：6 文件 11 个同意锚点 | 已核对完整 diff，并复跑 `verify_consent.py`：8 个完整句与 3 个语义锚点通过；Trellis 门禁加执行方式前提，明确 direct 不触发建任务询问。 |
| AC2：根实现与发布资产边界 | tracked diff 恰为白名单 19 个模板文件；无根工作流/Skills/Hooks、安装器、VERSION/history/migrations/README/docs 变更。任务本地研究产物单独归属；其他既有未跟踪任务不计入本任务差异。 |
| AC3：模板套件 | 独立复跑 275 tests，OK，与实施前基线相同；无永久测试文件增删或契约断言削弱。日志 `review-template-normal.txt`。 |
| AC4：根套件不回归 | 独立复跑 271 tests，OK（skipped=1），基线同样 skipped=1；失败集没有扩大。日志 `review-root-normal.txt`。 |
| AC5：安装器失败归因 | 独立复跑 67 tests、29 failures；逐项失败名称与基线完全相同，无新增/减少。live/1.3 manifest 的新增 7 个漂移路径均在白名单内，见 `suite-comparison.json`。安装器本身仍为 fail，不能写全绿；本任务按失败集不扩大条件核对通过。 |
| AC6：语法、编码、占位符 | 四个修改的 Python Hook py_compile、JS node --check、git diff --check 均实际 exit 0；V0 校验 UTF-8/LF、无 BOM/尾空格、模板原占位符集合保持。修复后的 fixture 输出新增占位符检查全通过。 |
| AC7：19 文件和实现边界 | `verify_consent.py` 精确范围检查通过；19 个 baseline 文件逐一与 HEAD 字节一致；无新增永久模板文件。task.py、plan.py、安装器、全局配置与持久执行模式未修改。 |
| AC8：入口与状态优先级 | 三平台入口与六个状态块均有用户方式前提；旧拒绝后禁止 broad inline 的绝对禁令移除。V1 真实载体矩阵通过；模型执行效果仍待 V2。 |
| AC9：默认同意门禁、局部覆盖和硬边界 | 静态合同已保留普通实施/计划批准不等于建任务同意；整体 direct/指定步骤覆盖区分，高优先级指令、权限与真实性边界保留。真实行为待 M4/M6/M7。 |
| AC10：无任务单/多文件 direct | workflow/AGENTS/平台入口已明确主会话修改与必要检查，不自动建任务、规划或派代理；V0/V1 支持。M1 未运行，行为未验收。 |
| AC11：已有任务、standard/strict、auto/inline | V1 覆盖 planning/in_progress × standard/strict × auto/inline × 有无计划及 blocked 组合，三平台均通过且调用前后状态哈希相同。真实模型 M2 未运行，不能据此宣称不会派代理。 |
| AC12：继续/恢复与独立普通代理 | workflow 与 review Skill 明确偏好持续、恢复时核对证据有效性、独立审查只用普通代理并显式提供上下文、无能力不假通过。普通代理注入过滤一跳边界已检查；M3/M5 未运行。 |
| AC13：引用/否定与授权边界 | 正文明确讨论/引用/否定不切换、已有有效授权不重问、硬限制如实报告；M6/M7 未运行。 |
| AC14：必要检查与按需同步 Spec | direct 与 before-dev/finish/check 入口合同一致，普通修改不强制 Spec/日志/提交，新合同才同步；M1/M7 未运行。 |
| AC15：V0/V1/V2 最低验收 | V0 静态/兼容性与 V1 三平台载体有证据；V2 缺失，未满足，计为本轮唯一未关闭 blocking finding。 |
| AC16：保留任务但取消代理/单个确认 | workflow、review 与 grill-adapter 的局部覆盖前提已写入相关入口；未取消的步骤保留，不伪造 start/批准。M4 两分支未运行，行为未验收。 |
| AC17：OpenCode 技能入口与执行计划提示 | before-dev direct 分支、continue/finish 入口均先判执行方式和授权；三平台计划载体在原块前加状态数据前提。V1 验证 blocked/dispatch chain、原块边界和只读状态。模型不执行 record/revise/dispatch 尚待 M2。 |

## Verification

- Static checks: pass。`verify_consent.py` exit 0；四个受影响 Hook 的 py_compile、`node --check templates/embedded-c-overlay/.opencode/lib/session-utils.js`、两个修复后研究脚本的 py_compile、`git diff --check` 均 exit 0。原检查结果见 `syntax-results.json`，本轮执行记录见审查工具轨迹；静态协议日志 `review-consent.txt`。
- Tests: pass（模板与根套件）。分别 275 tests OK、271 tests OK（skipped=1）；日志 `review-template-normal.txt`、`review-root-normal.txt`。根套件跳过的是 `test_template_contents_registers_new_tests`：根目录没有模板侧 `TEMPLATE-CONTENTS.md`，发布注册仅能在模板源树断言；已单独以 -v 复核跳过原因。模板/根源码未因 fixture 小修变化，无需重复这两套未受影响套件。
- Installer smoke checks: fail，67 tests 中 29 failures，与基线失败集完全一致，无新增失败。日志 `review-installer-normal.txt`，汇总 `review-evidence-summary.json`，原基线/实施对照 `suite-comparison.json`。失败主要受既有 live/manifest 漂移预检阻断；`test_write_failure_rolls_back` 是未进入备份路径后备份目录不存在的级联失败，不能声称每条原始输出均直接包含 drift。
- V1 提示载体: pass。修复后正常权限重跑三平台 57 组合、369 checks，全通过，且只读状态检查通过。载体测试没有接入模型。
- Downstream validation: not run。真实模型最低验收缺失，三平台均无 M1–M7 通过证据；没有使用者确认的目标项目安装成功证据。本仓库构建/硬件验证 not applicable，无产品或硬件目标。
- Checks not run: M1–M7 全部真实行为分支（含 M5 普通代理成功与无能力分支）；缺少正常宿主 Hook 加载证据及实际能力条件。未运行固件构建、lint、typecheck 或其他虚构命令。未把 CLI 只读准备当行为通过。

首次沙箱内测试遇到临时目录 PermissionError，载体 Node→Python 桥接亦受限；保留原日志，未据此报通过。随后在自动审批允许的正常权限下运行既有受影响检查，取得上列实际结果。首次长期未返回的沙箱会话已终止，未混入正常权限结果。

## Residual risks

- 模板正文未发现需要本轮小修的额外功能缺陷，但用户真正关心的模型执行行为仍未验收，不能据静态合同判断问题已彻底解决。
- M1 fixture 的 service 仅委托 export_name；在内存中只替换 export_name 即可使现有 4 项测试全绿，service 无需改动。反例见 `review-m1-fixture-counterexample.json`，未修改 fixture 源文件。这意味着恢复 V2 时须检查实际两模块差异，或设计两模块各自需要修改的场景；单凭这 4 项测试全绿不能覆盖“需改两模块”的判定。此点作为未完成 V2 的证据强度限制，未另行假定已有模型用例失败。
- 固定发布收尾任务 `10-02-0135-readme-integration-guide-upgrade-patch` 尚需收口 manifest/升级资产与相关文档；现有安装器失败不因本任务新增失败名称，但发布验证尚不能声称成功。本轮没有提前更新发布资产。
- 本轮仅修复任务本地 fixture 渲染与其回归检查，生成独立审查日志/汇总/本报告；没有派发其他代理，没有提交、归档或更改生命周期。
