# 禁止直接修改默认派发独立审查

## Workflow Settings

- Review level: standard

## Goal

解决用户选择直接修改、不走 Trellis 时，AI 因缺省审查等级或代码质量要求擅自派发独立审查代理的问题：只有用户明确要求对本次改动做独立审查，才允许派发。

## Background

用户提供的对话中，AI 在算法修改完成后自行宣布独立审查，用户随后要求取消。用户提出的分层、简洁、可靠、易维护与易扩展要求属于质量要求，不构成独立审查授权。本任务只修复工作流行为，不修改该示例所属项目的算法。

当前模板工作区已有未提交的执行方式覆盖规则，包含直接修改不自动派代理及单独授权审查的例外；本任务在其基础上明确授权边界，并补充此前缺失的回归合同。原有改动归属和证据见 research/planning-evidence.md。

## Spec References

- `.trellis/spec/guides/index.md`：按变更影响发现需要读取的指南。
- `.trellis/spec/guides/cross-layer-thinking-guide.md`：检查工作流正文、注入片段和平台 Skill 的送达一致性。
- `.trellis/spec/main/tooling/index.md`：工具仓库开发与真实验证入口。
- `.trellis/spec/main/tooling/templates-and-docs.md`：下游功能默认仅修改模板，保留既有改动，回归测试优先扩展现有文件。
- `.trellis/spec/main/tooling/python.md`：Python 编码、薄入口、模板与根目录运行时差异约束。
- `.trellis/spec/shared/index.md`：发现共享维护与验证合同。
- `.trellis/spec/shared/trellis-maintenance.md`：保护已有工作流定制和平台语义。
- `.trellis/spec/shared/validation.md`：如实区分测试、语法、安装验证和不适用类别。

## Requirements

- R1：直接修改时，未取得用户针对本次改动的明确独立审查要求，禁止派发任何独立审查 agent，包括普通平台代理、trellis-check 和 channel worker；不得主动用“是否需要独立审查”作为新增收尾关卡。
- R2：质量要求（分层、解耦、可靠、易维护、易扩展）、泛化的“检查/测试”、既有 PRD 的 review level、auto/inline 配置、旧任务指针或加载 Skill 均不能替代本次明确要求。
- R3：默认由主会话检查实际改动、执行受影响的真实验证并报告结果；后续相关“继续”、补丁和收尾保持该执行方式。用户明确取消独立审查后，不得在后续步骤重新派发。
- R4：用户明确要求本次独立审查时，沿用已有普通平台代理的只读、有范围审查路径；该授权只开启审查，不恢复任务流程，不借用旧任务上下文，也不再次派发。授权在同一范围内已有效时不重复询问；范围实质变化时不得擅自扩展。
- R5：正式 Trellis 任务保留已有五级审查合同；Trellis inline 与直接修改保持区别。本任务自身是用户明确新建的 Trellis 任务，默认 review level 为 standard。
- R6：交付范围是下游覆盖层模板，保留当前工作区已有改动。本仓库根目录自用工作流/Skill/Hook/测试、安装器、版本和升级发布资产不在修改范围内；任务规划记录允许写入本任务目录。

## Acceptance Criteria

- [x] AC1（R1、R2）：根模板说明、工作流与实际加载的审查 Skill 明确写出先判断执行方式、无本次明确要求则禁止独立审查派发；缺省 standard 不能绕过此判断。
- [x] AC2（R2、R3）：合同覆盖“直接改 + 质量要求”“直接改 + 旧 standard/strict 任务”“后续继续/收尾”“取消后继续”等负例，均由主会话完成检查。
- [x] AC3（R4）：明确本次独立审查要求的正例仍可进入普通只读代理路径；不得恢复 Trellis、借任务上下文或改用 channel worker。
- [x] AC4（R5）：既有五级 profile、Trellis inline 的独立审查和显式无代理覆盖的测试保持通过。
- [x] AC5（R6）：只在模板范围内实施，OpenCode 镜像同步；受影响合同测试、Python 单测、语法检查和 diff 检查有实际结果，不能把文本测试声称为真实模型绝不会误派发的证明。

## Planning Convergence

- Status: ready
- Blocking user decisions: 0
- Blocking technical decisions: 0
- Final summary ready: yes

## Notes

- 用户本轮只授权新建任务和规划；实施等待最终方案展示后的后续明确批准。
- 决策盘点已完成：用户已明确行为边界；模板默认归属与工程实现由现有 Spec 决定，无需制造澄清问题。
