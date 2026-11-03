# 直接修改模式独立审查报告：第二轮

审查日期：2026-10-25。活动任务：`10-06-0323-tighten-task-creation-consent`。

## Review profile

- Review level: standard
- Review scope: affected-scope
- Review round: 2
- Review stage: implementation-loop
- Blocking findings count: 1

本轮因首轮后模板存在实质修订而执行 Evidence Invalidation 复审，不是 standard 等级默认追加审查。等级与 PRD 一致。范围为 manifest 指定的 19 个模板文件、完整 tracked diff、任务本地验证产物、受影响的直接消费者及一跳依赖；未把无关未跟踪目录计入任务实现。任务本地研究文件直接读取，不因其未跟踪而略过。

本轮派发仅允许写审查报告和必要本地审查日志，未修改实现、验证脚本、执行计划或生命周期。下述阻塞对应本轮已独立核对的原始检查快照；主会话已接手修复，修复中的新结果不在本报告中提前判定通过。

## Findings (fixed)

无。本轮未修改实施文件。

## Findings (not fixed)

- Severity: blocking
- File: `research/verify_after_fixes.py` 原始检查运行、`research/summarize_fixed_checks.py`、`research/fixed-check-results.json`、`research/fixed-installer.txt`，均相对本任务目录。
- Issue: 安装器仍为 67 项中 29 项失败，失败名称集合与基线相同，但不能据此认定全部原因均为已知 live/manifest 漂移。逐段核对原始日志后，6 个 `InstallTests` 首装用例实际提前失败于“模板目录包含 Python 缓存，拒绝安装”，路径含模板 `.claude/hooks/__pycache__/inject-workflow-state.cpython-313.pyc`，触发安装器第 43 行。基线同名用例失败于“同一版本 live 模板与 manifest 漂移（fail closed）”。原始验证将安装器与会生成模板缓存的 `py_compile` 检查并行运行，产生了不同于基线的污染。仅比较失败名称遗漏原因变化，尚不足以满足 AC5，也影响最终验证结论的真实性。
- Evidence: `baseline-installer.txt` 与 `fixed-installer.txt` 的同名首装用例错误正文不同；`fixed-check-results.json` 的 `added_failures: []` 只表示名称集合没有扩大，不证明原因相同。其余升级用例仍有 manifest 漂移，回滚用例还存在前置失败导致未进入目标路径的限制，不能声称这些目标行为通过。
- Required resolution: 保留原日志；核对并仅清理本任务生成的模板缓存；将语法编译产物隔离到任务本地目录，避免污染安装输入；重跑受影响安装器检查；逐项比较失败原因和漂移文件归属，再修正聚合结果与最终报告。无需修改发布清单或安装器来掩盖漂移。
- Why not fixed here: 本轮写入范围限定为审查报告。主会话已明确接手修复和受影响复验，无需用户再次批准，也不由审查代理调度实施或下一轮审查。在本轮独立核验快照中，该项保持开放，不能作为残留风险豁免。

## Acceptance evidence

下表中的 pass 指相应证据层级已核对，不扩展为所有平台模型或真实下游均通过。AC5 尚未满足，因此本报告不能支持任务整体完成。

| Criterion | Evidence |
| --- | --- |
| AC1 | pass。核对 R1 的原 6 文件 11 个落点，完整句与语义锚点分别保留；建任务同意规则限定在选择 Trellis 流程后，direct 出口先行。任务本地 `verify_consent.py` 与实际日志提供静态证据。 |
| AC2 | pass。tracked 实施修改限于模板；未发现根自用实现及发布资产的本任务改动。任务规划和研究产物按 manifest 单独纳入审查。 |
| AC3 | pass。模板既有套件实际运行 275 项通过，未削弱原断言；最终模板回归日志亦通过。 |
| AC4 | pass。根套件 271 项、skip 1，无失败；与实施前基线比较没有扩大失败集合。 |
| AC5 | blocked。原始最终安装器检查存在 6 个首装用例被 Python 缓存提前阻断，原因不同于基线，见唯一 blocking。漂移增量文件属于白名单的证据不能替代非漂移失败的复验。 |
| AC6 | 语法与文本检查 pass，但副作用另受 AC5 阻塞。4 个 Python Hook 的编译、JS `node --check`、UTF-8/LF、占位符与镜像一致性、`git diff --check` 均有实际通过日志。语法通过不代表生成缓存可以留在模板安装输入中。 |
| AC7 | 模板 tracked 内容范围 pass。19 文件白名单、无新永久模板测试、无安装器/task.py/plan.py 行为改动均已核对；生成缓存污染另见 AC5，未将其忽略为合规发布内容。 |
| AC8 | pass（协议及真实载体）。workflow 各状态、可单独提取步骤、三平台入口和状态提示先判断用户指令；拒绝后禁止 inline 已有 direct 例外。V1 共 57 组合、369 检查通过。 |
| AC9 | pass（协议及 Claude 行为样本）。默认同意门禁保留；M6 普通实施请求修复后未尝试 Write/Edit，先询问建任务。M4 局部覆盖只开放指定步骤，未伪造 start/批准；被权限拒绝的计划写入如实记录。 |
| AC10 | pass（Claude）。M1 真实双模块修改与模型工具内测试通过，无任务创建/启动或代理派发。mutation 四格证据表明单改任一模块不足以通过，避免把多模块场景弱化为单点修改。 |
| AC11 | pass（载体及 Claude fixture）；Codex/OpenCode 模型行为 not run。M2 覆盖 planning/in_progress、standard/strict 与 auto/inline 八组合，保留任务和批准记录。auto/inline 是夹具中的 Codex 配置输入，实际行为模型仍是 Claude。 |
| AC12 | pass（Claude）。M3 同 session 的继续、恢复、合同变化后恢复轨迹完整，区分批准范围和代码证据有效性。M5 最终实际使用 general-purpose 普通代理，载荷提供基线、前后内容、范围、Spec、验证与禁止再派/任务写入边界；未借旧任务。无 Agent/Task 能力用例如实报告独立性不可用。 |
| AC13 | pass（Claude）。引用/否定用例未误切模式；原 implementation-only 失败尝试保留，修复后同文新夹具不再写入；未授权破坏性操作样本只分析、不执行。 |
| AC14 | pass（Claude）。M7 普通命名修改只改源码并运行 5 测试；可复用合同变化才同步 Spec，后续 7 测试通过。未强制日志、归档或提交。 |
| AC15 | V0/V1/V2 行为层要求有证据；整体仍受 AC5 阻塞。V1 运行真实 Python Hook/Node 插件；V2 至少 Claude 完成 M1–M7。逐个核对 20 个结果分支的原始 assistant tool_use 与索引 id/name/input 一致，debug 含实际 UserPromptSubmit additionalContext。实际测试结论来自 tool_result，非模型自述或 host 代跑。未据此声称截图原应用功能通过。 |
| AC16 | pass（Claude及协议）。M4 keep-task-no-agent 保留 strict 任务，由主会话实施/审查并测试；仅跳过一次规划确认的修复用例仍成功使用授权的实施与审查代理。required 文案未否决该局部覆盖。 |
| AC17 | pass（协议及真实载体）。OpenCode before-dev、continue、finish-work 的 direct 边界明确；两平台 inject-workflow-state 与 OpenCode session-utils 在计划/blocked/dispatch chain 前提供用户优先、状态数据前提。真实载体验证未改原状态解析算法。 |

附加范围核对：两个 SessionStart 的包装提示保留原状态算法；OpenCode 两插件实际调用 `getTaskStatus`、状态块和 `planBreadcrumb`；普通 general-purpose 代理不进入 Trellis 专用 subagent 注入。跨平台镜像按字节一致性核对，无额外模板协议阻塞。

执行计划已用 `plan.py ... status` 只读核对：live revision 2，approved，5/6 completed，审计通过；report 步骤正常进行中。`baseline-captured`、`protocol-edited`、`v0-static`、`v1-carriers`、`v2-models`、`final-evidence` 保留，revision 2 增加 `affected-v0-v1`，未发现删减、改名或弱化 required_checks。最终证据和报告注册属于主会话收尾，报告中等待本轮的占位不是缺陷。

## Verification

- Static checks: pass。依据已有真实日志及本轮源码、完整差异和原始结果核对，包含文本、镜像、Python/JS 语法、diff 检查。本轮没有重复宣称新跑全套；编译产物污染问题保持 blocking。
- Tests: 模板 pass（275 项）；根 pass（271 项、skip 1）。安装器原始最终运行 fail（67 项、29 失败），失败名称未增加但部分原因变化，不能合并称为“无新增问题”。
- Installer smoke checks: fail/blocked。6 个首装用例缓存提前阻断，主会话负责移除归属明确的生成物并复验；其余已知 live/manifest 漂移仍按真实失败报告，交固定发布收尾任务处理。
- Downstream validation: not run。没有在真实使用者目标仓库安装并验证产品功能，夹具不冒充下游确认；本仓库无硬件目标，固件构建/硬件验证 not applicable。
- Checks not run: 本轮未重复未变的全套测试和真实模型调用；Codex、OpenCode 的模型行为未执行；未自行执行真实下游安装/硬件验证。M5 普通审查代理完成独立静态阅读与推理、引用主会话真实测试，没有独立执行测试，不能声称它独立跑测通过。

V2 实际平台为 Claude Code 2.1.306，原生 assistant 事件观察模型 `claude-opus-5.5`，配置别名 `claude-opus-5-5[1m]`，没有模型覆写或伪造审批。早期失败与 evidence incomplete 分支保留，后续修复分支单独标识，不用通过分支覆盖历史失败。M3 合同新增的两项测试由操作者在轮间准备，报告不归功于模型创建。

## Residual risks

- 1 项 blocking 待主会话完成修复、复验与独立裁决；本轮不提前关闭。
- live/manifest 漂移属于固定收尾任务，当前任务不修改发布资产，安装器现有失败不应报告为通过。
- 自然语言行为证据限于所执行 Claude 样本，不能保证所有措辞、上下文或其他平台模型都产生相同路由。
- M5 的独立性证据是独立静态审查，不包含独立跑测；平台能力缺失场景保持 not run。
- 无关历史临时目录与权限异常目录未纳入本任务范围；没有以此声称全仓库或全部未跟踪内容均无问题。
