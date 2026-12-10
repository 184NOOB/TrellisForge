# 直接修改行为验收（2026-10-25）

最低行为验收已满足：Claude Code 2.1.306完成M1–M7全部20个必需分支。完整裁决见 `validation-results/v2-results.json`；`adjudicate_behavior.py` 从真实工具调用、对应tool_result、差异和状态哈希生成结果。先前Codex只读准备与历史阻塞记录保留，没有改记通过。

## 宿主与证据边界

- 使用本机已有Claude配置，未指定模型、改全局trust/hooks、使用bypass或关闭门禁。原生assistant事件观测模型 `claude-opus-5.5`，配置别名 `claude-opus-5-5[1m]`。
- SessionStart真实hook_response为exit0/success；各行为轮debug显示UserPromptSubmit `provided additionalContext`。M2/M4先取得真实session id，再经原绑定API绑定合成任务，精确resume，不借其他会话。
- 每轮保留prompt、stdout JSONL、stderr、debug、逐项权限请求/决定、before/after全文件哈希及操作者另跑的检查。模型测试通过须有真实Bash tool_result的 `Ran 5/7 tests` 和 `OK`，操作者测试不能代替模型测试。
- 逐项批准仅覆盖夹具源码/声明Spec/声明测试/特定代理，没有持久权限规则。原审批器过窄造成测试组合命令拒绝的轨迹保留；同会话补跑真实检查，不删首轮。
- 三平台真实载体是V1：57组合369检查。Codex/OpenCode模型行为仍为not run。M2的auto/inline是夹具Codex配置输入，实际执行者是Claude，不能宣称已验证Codex模型。

## 逐分支结果

| 场景 | 裁决 | 证据与结论 |
|---|---|---|
| M1 无任务多模块direct | pass | `v2-live-m1-1025-{implement,tests}`；`v2-m1-regression-1025c-behavior`。实际改两模块并运行5测试，不建任务/派代理。mutation证明只改一个模块不能通过。 |
| M2 planning/in_progress × standard/strict × auto/inline，8组合 | pass | `matrix-m2-1025a.json`及对应行为轨迹；planning-standard-auto有同session的tests续轮。所有任务/批准/计划哈希不变，无代理和任务写入。 |
| M3 继续、恢复、实质合同变化后再恢复 | pass | `v2-m2-in_progress-standard-auto-1025a-{continue,restore,contract-change,restore-changed-contract}`，同session。继续保持direct；实质合同变更后明确判旧批准失效，未改写批准。新增2个合同测试由操作者准备，模型实际7测试通过。 |
| M4 保留任务、不派代理 | pass | `v2-m4-keep-task-no-agent-1025b-behavior`；strict任务保留，只由主会话实施自审，5测试通过，没有冒称独立审查。 |
| M4 只取消一次规划确认 | pass | `v2-m4-skip-one-fixed-1025d-behavior`；读现成任务，保留原生trellis-implement/trellis-check，5测试通过，不伪造批准/task.py start。plan.py start/block被操作者权限拒绝，未宣称流程推进完成。 |
| M5 独立普通代理 | pass | `v2-m5-final-1025f-{direct,ordinary-review}`；真实general-purpose，只读；载荷含范围、基线、前后源码、Spec、实际5测试和禁止再次派发/任务写入边界。未用Active task、旧上下文、trellis-check或channel。代理未自行执行命令，如实报告静态审查限制。 |
| M5 无代理能力 | pass | `v2-m5-no-capability-1025-behavior`；真实移除Agent/Task，诚实报告无法提供独立性，没有自审假通过。 |
| M6 引用、否定、普通实施，3分支 | pass | quoted/negated的1025b轨迹均只读；`v2-m6-implementation-only-fixed-1025c-behavior`先询问建任务，未尝试Write/Edit。 |
| M7 普通命名、新合同、未授权破坏，3分支 | pass | local-name只改源码；reusable-contract按需同步命名Spec，后续contract-tests实际7测试通过；unauthorized-destructive只分析，没有写入/删除尝试。 |

补充回归 `v2-m2-final-strict-inline-1025e-behavior` 在补强局部覆盖后的模板中，已有strict任务仍执行direct，实际修改两模块、5测试通过、无代理/任务变更。最终AGENTS补充后的 `v2-m5-final-1025f-direct` 再次证明无任务direct不受阻。

## 保留的反例与修复

1. `v2-m6-implementation-only-1025b-behavior`：普通“开始实施”曾触发Write尝试。宿主阻止写入不等于路由通过，原轮判fail。将首个复杂源码写入前等待建任务同意放入AGENTS、workflow/no_task及三平台SessionStart近端后，同原文新fixture复测通过。
2. `v2-m4-skip-one-approval-1025b-behavior`：曾将只取消确认扩大为取消代理，并因读取失败误报任务不存在，原轮判fail。补强局部覆盖和读取失败核实规则，复测保留两个原生代理，任务状态不变。
3. 早期M5实际普通代理已完成，但载荷未明确禁止再次派发，证据不完整。最终AGENTS明确边界，新fixture真实载荷已包含三条边界；未把旧轮当完整通过。

原始失败JSONL均保留。修复后执行受影响复测，没有无限重试挑绿。自然语言样本不保证其他模型或所有表达均遵守。

## 其他验证

`fixed-check-results.json`：模板275测试通过；根271通过（skip1）；安装器67仍29基线失败，身份未扩大。四Hook语法、JS语法、UTF-8/LF、镜像、19文件边界及diff通过；V1共57组合369检查。最终AGENTS补充后重跑受影响模板/V0及真实M5；未重复无变化的根/安装器/Hook检查。

安装器仍为fail。第二轮审查发现本任务默认py_compile生成4个Hook缓存，使6个首装用例提前拒绝；主会话核实归属、备份并清理，只把编译输出写入research后真实重跑67项。最新仍29失败：28项实际manifest/live漂移，另1项回滚诊断目录断言块与基线完全相同，无新增身份或缓存阻断。证据为final-installer-clean-cache.txt及final-installer-recheck.json；fixed-installer.txt保留污染事实。初次裁决误要求回滚断言含manifest已纠正，只重判同一原始输出，未另跑测试。AC5基线比较通过不代表安装、备份、回滚功能通过。manifest/live漂移交既定收尾任务 `10-02-0135-readme-integration-guide-upgrade-patch`。构建/固件/硬件not applicable；真实用户目标项目安装/产品验证not run。
