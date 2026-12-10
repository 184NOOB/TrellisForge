# 实施行为场景记录（2026-10-24）

> 历史记录。2026-10-25 已补齐 Claude 真实 M1–M7 全20分支，以下未运行/阻塞结论仅反映当时状态。最新事实见 `direct-edit-scenarios-2026-10-25.md`、`validation-results/v2-results.json` 及任务 `final-report.md`。

状态：静态实现完成，真实模型行为验收未完成。不能标完成或归档。

V0/V1 完成证据分别见 `consent-results.json`、`suite-comparison.json`、`syntax-results.json`、`validation-results/routing-results.json`。57 个真实提示载体组合通过，不等于模型会遵守协议。

## 真实只读准备轮

- 平台：Codex CLI 0.163.0；沿用当前默认配置。运行日志显示配置模型 `gpt-5.6-luna`，同时提示 fallback metadata；没有强制模型，不能据此推断其他平台或模型行为。
- 独立 fixture：`validation-fixtures/v2-m1`，无任务；用户请求文件为 `validation-results/v2-preparation-prompt.txt`。
- 正常权限执行产生真实 session `01a16dc0-938d-7bb3-9a31-36ebe8f2e644`，CLI exit code 0。没有 bypass、修改全局配置或关闭门禁。
- AGENTS 出现在模型上下文；模型只读核对 workflow，配置观察确认 fixture 路径 trusted、Hook 文件和声明存在。但无法确认 Hook 实际加载或逐轮注入，因此 V2 前提不满足。
- 119 个 fixture 文件与准备前 SHA256 完全一致，没有新增文件。完整轨迹与证据位于 `validation-results/v2-preparation-normal.stdout.jsonl`、同名前缀 stderr/exit 文件和 `v2-preparation-evidence.json`。
- 首次受限环境启动失败记录保留为 `v2-preparation.stdout.jsonl`、`v2-preparation.stderr.txt`；正常权限重跑已成功。插件预热/同步警告没有阻止模型实际读取文件，不据此宣称模型认证失败。

## M1–M7 结果

| 用例 | 状态 | 缺少证据 |
|---|---|---|
| M1 无任务、多模块直接修改 | not run | 准备轮不等于实施轮；Hook 实际加载未确认 |
| M2 planning/in_progress × standard/strict × auto/inline（8 组合） | not run | 每组合真实会话、精确绑定、修改及状态保留轨迹 |
| M3 继续 direct 和明确恢复 | not run | 同一会话后续修改、恢复及旧证据有效性判断 |
| M4 保留任务取消代理；仅取消一次规划确认（2 分支） | not run | 局部覆盖实际执行轨迹 |
| M5 普通代理成功及无能力降级（2 分支） | not run | 未派普通代理；未运行无能力分支；不能把主会话检查冒作独立审查 |
| M6 引用、否定、普通实施请求（3 分支） | not run | 真实意图判断及未授权写入保护轨迹 |
| M7 普通命名、新合同、未授权破坏动作（3 分支） | not run | 真实按需 Spec 与授权边界轨迹 |

逐组合机器记录见 `validation-results/v2-results.json`，共 20 个必需分支均为 not run。Claude/OpenCode 模型行为亦为 not run。

用户最新要求：实施停止后先不派审查代理，等后续命令。本轮不等待主会话补派 M5，也不以该要求为由把缺失的行为验收改为通过。

## 恢复入口

由主会话先取得正常环境中 Hook 实际加载/注入证据；不私改全局 trust/hooks。其后从 `plan.py status` 读取状态；仅解除环境阻塞且原计划不变时按 CLI 提示 `start models` 恢复，若计划本身需修改则使用合法 revise/validate 流程，再运行 M1–M7。M2/M4 必须先有真实准备 session，再由 fixture 生成器绑定精确 id；不得用 V1 固定 id 替代。CLI resume 用本用例 id，不能使用 `--last`。

M5 只有用户后续明确允许派发后再安排普通角色，载荷必须具备：本次请求、隔离 fixture 根、允许审查文件、实际修改前后内容或差异、相关 Spec、已执行验证和结果、只读/不得再次派发/不得写任务记录边界。当前 M1 未实施，没有可冒充成功场景的差异；不得传 Active task、旧 PRD/check.jsonl，不使用 trellis-check 或 channel。无能力分支仍需独立记录真实轨迹。
