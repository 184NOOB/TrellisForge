# 执行计划：覆盖层去定制化

前置：`prd.md`（AC1-AC7）、`design.md`（§1-§9）、`research/01-conflict-anatomy.md`。
纪律：只改 `templates/embedded-c-overlay/`、`tools/`、根 `tests/`、`templates/language-adaptation/`，允许更新本任务规划/研究/交接记录以及 C2 明列的根 Spec 合同；根目录自用工作流、Skill、Hook、Agent、脚本和测试零改动；不产出真实 VERSION/versions/1.4/结构步骤文件/README/接入指南。当前仍在 planning，本轮只修订计划；后续实施须获得用户对最新方案的批准，按 task.py/plan.py 正式启动与推进，不手填执行状态。

## Phase A 机制（先行，合成机制测试必须全绿）

- [ ] A0 建立本任务变更归属/基线记录（research/task-change-manifest.md），排除其他未跟踪任务目录；确认当前真实 live==1.3 manifest 和根 tests 基线。已有兄弟任务模板改动可能使真实套件已红，逐项记录，不承诺本阶段必绿，也不把新增机制失败归入红窗。

- [ ] A1 模块：ownership 枚举 + 校验扩展（managed|adoption-baseline|seeded，TrellisForgeOverlay.psm1:416）；`Assert-OverlayLiveTemplateMatchesManifest` 覆盖 seeded（:567-568）。
- [ ] A2 模块：UTF-8 原始字节槽位解析/骨架合并/字节回填（design §5），补充事务的字节 payload 写入能力；managed canonical 未变和同版本路径也先校验。覆盖三输入、标记载体、首次增槽、删槽与冲突诊断附件，不用全文件 LF 转换破坏用户槽体。
- [ ] A3 模块：逐相邻 manifest 校验 ownership 动作（design §4），验证漏声明、重复、逆向接管、组合 rename 拒绝；来源独有路径只接受相应 remove，不让 ownership 泛化成退出集合许可。
- [ ] A4 升级器：seeded 状态矩阵 + 交接 C 语义（design §2.4/§3）；显式写入状态白名单，seeded-kept 不进入 writes；允许审计读取，后续删除不重建且不进收据。成功预览显示分类，阻断报告保留现有合同并支持槽位诊断附件。
- [ ] A5 安装器：确认 seeded 走既有写入路径无回归（预期零代码改动或仅分类文案；如有改动保持 -Force 备份/回滚语义）。
- [ ] A6 根测试：完整临时 Forge 发布树 9.0→9.1→9.2 + 独立 1.0 无收据夹具（design §8.1）；全矩阵覆盖首次引入/交接/后续删除、多跳/非法 ownership、槽位原始字节、快捷分支损坏、诊断附件、首装默认拒绝/Force 备份和异常回滚。
- [ ] A7 验证门：运行根 tests 全套，合成机制测试必须全绿；历史用例在匹配历史 live 的临时副本验证零回归，真实 live 基线失败单列。PowerShell Parser::ParseFile 检查模块与两入口；git diff --check。
- [ ] 回滚点 R1：Phase A 为独立变更批次；若后续获提交授权可独立提交。回退需另有授权，不能删除其他任务的已有改动。

## Phase B 内容（集中落地，开红窗）

- [ ] B1 消费者检索（Pre-Modification Rule）：用 rg 对领域词检索，锁定镜像/parity/测试消费者清单；本轮已确认 Hook 角色指令不在共享 parity 文本中，实施时核对新快照并记录变化。
- [ ] B2 通用化改写（design §6.1 映射表 + 指向句）：check/implement 代理 ×8 副本、review SKILL ×2 镜像、trellis-check SKILL、workflow.md、inject-subagent-context ×3 镜像、task_context.py；协议句逐字保留；镜像对以哈希核对一致。
- [ ] B3 槽位落点：8 份代理主体提示词末尾加 project-rules 槽（design §5.3）；Codex 槽在 developer_instructions 字符串内，tomllib 解析并检查提示词内容，不能仅在配置注释中出现。
- [ ] B4 seeded 化：spec/shared 4 件加归属说明头（embedded 预填保留）；`.opencode/.gitignore` 内容不变（所有权变更由收尾任务写入 1.4 manifest，本步只保证正文可作种子）。
- [ ] B5 按 B1 实际消费者清单更新模板契约锚点，不固定 3 文件；保留协议/parity 断言，不通过删弱断言使测试变绿；保留已归档兄弟任务的自检主语守卫。
- [ ] B6 验证门：模板单测全绿；改动 Python 的 py_compile、JS 的 node --check、Codex TOML 的 tomllib 解析通过；AC1 语义范围扫描，逐条解释允许命中（design §6.4）。
- [ ] B7 文档：TEMPLATE-CONTENTS.md 与 language-adaptation 说明 seeded 所有权、共享/本机忽略项区别、槽位载体、作用范围、首次迁移人工安置旧定制。10-02-0235 已完成归档，无需等待。
- [ ] B8 根仓库级检查：`python -B -m unittest discover -s .trellis/scripts/tests -p "test_*.py"`（根实例零改动应零影响）；`git diff --check`；记录根 tests/ 因 live 断言变红的用例清单。
- [ ] 回滚点 R2：Phase B 独立变更批次；如获提交授权再提交。回退只恢复本任务实施前基线，不声称必然恢复发布可用的 1.3 live。

## Phase C 交接与收尾

- [ ] C1 handoff-to-release.md：1.4 seeded 路径集、相邻 ownership 动作、VERSION/对象/manifest 生成事项；TARGET_VERSION/DESC_ANCHOR 更新点；真实工具入口及失败用例名称、命令、退出码、根因、负责人及闭合条件；README/指南条目、首次旧定制迁移说明。发布后需真实入口全套、历史直达及安装/升级冒烟全绿才闭合红窗。
- [ ] C2 Spec 更新（仅此处明确允许更新根权威 Spec，不反改自用运行时）：overlay-upgrade.md（seeded、相邻转权校验、删除/收据、槽体字节、失败矩阵）、templates-and-docs.md（适配指引）、powershell.md（事务字节 payload 与备份回滚）。Forge 工具合同不复制到下游领域事实种子。
- [ ] C3 复核 AC1-AC7 逐项证据；真实 red-window 用例如实 fail (accepted, handoff)，不得掩盖新机制失败；这表示子任务机制交付通过，不表示 1.4 已可发布或真实入口可用。
- [ ] C4 按 standard 派发一次独立 trellis-check 实施后审查，范围 affected-scope；主会话复核 finding 定级并修复，按需重跑受影响检查。已明确接受的发布资产红窗作为交接限制单列，其他安全/正确性/验收失败不得豁免。未获授权不提交、推送、合并或归档任务。

## 验证命令汇总

```powershell
python -B -m unittest discover -s tests -p "test_*.py"
python -B -m unittest discover -s templates/embedded-c-overlay/.trellis/scripts/tests -p "test_*.py"
python -B -m unittest discover -s .trellis/scripts/tests -p "test_*.py"
git diff --check
```

构建/硬件验证：not applicable（本仓库无固件与硬件目标）。

## 评审与排序说明

- Review level: standard（prd Workflow Settings）。
- A→B→C 严格排序：A 区分既有 live 漂移与机制回归；B 集中完成内容面，User Decisions #7 认可红窗但不放松安全预检；C 完成交接和 standard 审查，红窗由发布收尾任务实际验证后闭合。
- 兄弟任务 10-02-0235 已完成，实施时基于其已修复版本继续修改。
