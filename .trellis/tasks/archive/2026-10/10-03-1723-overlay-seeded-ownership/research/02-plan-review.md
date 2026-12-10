# 计划审查与修订记录（2026-10-10）

授权范围：审查并直接修订已有计划。仅修改本任务的 PRD、design、implement 和上下文清单；未实施产品代码，未启动任务、提交或发布。Review level 保持 standard（实施后一次独立审查），本轮是主会话规划审查。

## 结论

三层归属方向成立；原计划的技术边界不完整。保留已有用户决策及已接受的发布红窗，修复以下问题后可作为新的实施规划摘要。task.json 保持 planning / plan_approved=false。

## 已修订问题及证据

1. **逐字节承诺与 LF 转换矛盾**：模块 Invoke-OverlayThreeWayMerge 和 ConvertTo-OverlayLineEndings 都按文本规范化。改为槽体原始 UTF-8 字节切片，合并槽外骨架，换行转换后回填；事务增加原始字节 payload，备份/回滚覆盖此路径。
2. **seeded 仍被偷偷重写**：原 design 先处理磁盘缺失，会把用户后续删除补回来；现分首次交接/首次引入与后续 seeded。后续缺失保留，收据省略缺失文件行，版本 manifest 仍决定所有权。
3. **不写状态会落入覆盖分支**：tools/update-embedded-c-overlay.ps1 应用段仅把 already-current 排除写入，其余状态都加入 writes。显式添加写状态白名单，seeded-kept 只审计不写。
4. **首次新增 seeded 的已有文件未定义**：没有来源 canonical 时无法判定未定制；保守保留已有文件，不走 managed add-conflict，也不虚构 old。
5. **多跳所有权校验主语不明**：Get-OverlayStructuralChain 按相邻 left/right 组合。ownership 在所属相邻 manifest 校验；漏动作、逆向接管、重复和 rename 转权组合均拒绝；正文仍从实际来源一步直达。
6. **槽位生命周期漏项**：明确首次增槽默认、提前新增合法槽、缺失既有标记、删除默认非空槽及用户定制槽、损坏解析快捷分支。冲突候选无法可靠回填时保存完整原始 current 诊断附件，避免交给用户的候选失去规则。
7. **同版本早退绕过校验**：updater 收据分支当前在加载 manifest/live 之前直接 exit 0。新方案先校验再幂等退出，且不调用 from=to 的结构链、不写收据或文件。
8. **槽位可能只存在于 TOML 配置注释**：Codex 角色指令位于 developer_instructions 多行字符串；槽必须在字符串内部。选 literal multiline 载体，禁止闭合串/非法控制字符，验证解码前后提示词语义与 tomllib 结果。8 个实际代理落点已枚举，规则不自动跨代理同步。
9. **扫描验收自身矛盾**：AGENTS.md.template 包含必须保留的 embedded 项目示例，hardware-contracts.md 是有效路径。改为通用行为指令零残留，示例/种子/路径/测试夹具逐项允许命中；官方 workflow 块仍检查。
10. **重复安装不是幂等**：installer 收集已存在路径为 conflicts，未 Force 时 throw；Force 备份后覆盖。修正 AC4，增加升级内容幂等、安装默认拒绝/Force 备份、异常回滚测试。
11. **镜像去重不等于平台正文相同**：各平台角色含不同工具/frontmatter/生命周期说明。只对本来相等的镜像检查字节一致，对不同平台核对共享合同。Hook 的 target builds/hardware validation 是角色文本，不在 execution_contract() parity 字符串里。
12. **规划事实已过时**：10-02-0235 自检任务于 2026-10-03 completed 并归档；不用再等。父 children 列表收尾任务尚非最后一项，本任务只提醒父任务，不改其他任务。
13. **变更范围自相矛盾**：原文根 .trellis 零改动，却 C2 要更新根 Spec。明确允许权威 Spec 和任务记录，禁止反改自用工作流/脚本/代理；未获授权不提交或回退。

## 当前发布基线

只读比对 1.3 manifest 的 managed 文件（排除安装生成的 AGENTS.md.trellisforge-template），去 BOM、CRLF→LF 后 SHA-256 对比发现 12 个 live 漂移路径：

- .agents/skills/__PROJECT_PREFIX__-trellis-grill-adapter/SKILL.md
- .claude/hooks/session-start.py
- .codex/hooks/session-start.py
- .opencode/commands/trellis/start.md
- .opencode/lib/session-utils.js
- .opencode/skills/__PROJECT_PREFIX__-trellis-grill-adapter/SKILL.md
- .opencode/skills/trellis-brainstorm/SKILL.md
- .trellis/scripts/common/execution_plan.py
- .trellis/scripts/tests/test_codex_native_wait_contract.py
- .trellis/scripts/tests/test_dispatch_chain_contract.py
- .trellis/scripts/tests/test_opencode_platform_contract.py
- .trellis/workflow.md

这证明 Phase A 不能预先承诺真实 live 回归套件全绿；不是本轮代码回归证据。本轮未执行安装器或根测试，不能将哈希比对报告当完整入口验证。实施阶段运行真实套件并记录失败，机制用合成发布树独立验证，历史路径用匹配历史 live 的临时副本验证。真实入口闭合由发布收尾任务生成资产后实际验证。

## 验证边界

本轮仅规划文件变更，检查 UTF-8、JSON/JSONL、上下文路径存在性与空白格式；产品单测、语法解析、安装/升级冒烟为 not run（无产品实现变更）。构建/硬件验证 not applicable（本仓库无对应目标）。实施阶段验证清单已补齐，不能提前记为 pass。
