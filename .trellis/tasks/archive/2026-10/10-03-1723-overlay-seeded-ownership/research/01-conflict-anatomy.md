# 冲突解剖与实证基线（2026-10-03 会话）

本文件固化规划期的实证结论，供实施与检查子代理引用，避免重复考古。

## 1. 实证对象

- 升级运行目录：`.git/trellisforge-upgrade/20261001-225315-1a354bfc46374bf293bdb0bb4cca8ba2/`（report.json/report.txt/candidates 三件套）。
- 本仓库收据：`.trellis/trellisforge.json`（version=1.3, prefix=trellisforge）。
- 成功 Apply 备份：`.git/trellisforge-backup/20261001-230404-*`；手工升级提交 `2ef9349`。
- 三方合并模拟工具链：模块函数导出 1.2/1.3 渲染基线 + `git merge-file` 复现（exit=2，两处冲突块 × 2 文件）。

## 2. 四类冲突根因（全部实测复现）

1. **同行双改**：项目改词汇（public headers→public interfaces、hardware→tooling/downstream、target builds→installer smoke checks），1.3 改同一行语义（adjudicated count）。`git merge-file` 对同行不同结果必冲突。
   - 位置：`.codex/agents/trellis-check.toml` standard/reinforced/strict bullets；`.trellis/agents/check.md` L106。
2. **相邻融合**：官方在用户修改行的紧邻行插入/修改（之间无未变行），diff 区域融合仍冲突——即使双方插入内容完全相同。
   - 实证：toml "Fix only issues..." 段（1.3 未改该行，只在其上方插入 "Any failure..." 段，仓库已吸收同款插入仍炸）；check.md 第 7 行（仓库改词汇）与第 8 行（1.3 加 adjudicated 句，双方最终文本一致）仍炸。
3. **add 严格一致**：1.3 新纳管 `.opencode/.gitignore`，add 分支要求磁盘与模板逐字节一致（update-embedded-c-overlay.ps1:216-227），无 user-merged 通道；本仓库多一行自我忽略即永久冲突。
4. **收据漂移合法存在**：Apply 后再定制（本仓库 4 个 spec/shared 文件 + 2 个代理文件 installed≠磁盘实测哈希）是正常状态；任何"信任收据 installed 哈希"的判定必须辅以磁盘实测。

## 3. 领域词分布（模板 grep 实测，1.3 时点）

| 命中数 | 文件（templates/embedded-c-overlay/ 相对路径） |
|---|---|
| 12×2 | `.agents|.opencode/skills/__PROJECT_PREFIX__-trellis-review/SKILL.md`（镜像） |
| 10 | `.codex/hooks/inject-subagent-context.py`（注入文本 L662-762） |
| 9 | `.codex/agents/trellis-check.toml` |
| 8 | `.opencode/skills/trellis-check/SKILL.md` |
| 7×2 | `.trellis/agents/check.md`、`.trellis/agents/implement.md` |
| 5 | `.trellis/workflow.md` |
| 5×4 | `.claude|.opencode/agents/trellis-check.md`、`trellis-implement.md` |
| 4/3/1 | `.trellis/spec/shared/validation.md`、`index.md`、`hardware-contracts.md`（将转 seeded，属种子内容） |
| 2×3 | inject-subagent-context 镜像（.opencode 插件 js、.claude hook py） |
| 1×3 | 模板契约测试（review_profile / review_fix_ownership / opencode_platform）领域锚点 |
| 1 | `.trellis/scripts/common/task_context.py` |

匹配模式：`embedded C|firmware|hardware|Hardware|public headers|target builds|Target builds|Web lint|\.h\b`。

## 4. spec/shared 所有权与定制现状（1.3 manifest + 本仓库收据）

- 1.3 manifest 中 5 个 spec 文件全部 `managed`（无 adoption-baseline/seeded）。
- 1.2→1.3 五个文件 canonical 全部 UNCHANGED（本轮未触发合并纯属官方没改，非规则豁免）。
- 本仓库定制状态：hardware-contracts / index / repository-layout / validation 定制过（installed≠baseline），trellis-maintenance 未定制。

## 5. 升级架构关键锚点（tools/lib/TrellisForgeOverlay.psm1）

- ownership 校验：`:416`（枚举 managed|adoption-baseline）。
- 结构链白名单：`:507-508`（actions=rename|remove|receipt；transitions=bootstrap-schema-1|preserve-schema-1）。
- live 模板断言仅查 managed：`:567-568`（AGENTS.md.trellisforge-template 特例跳过 `:570-575`）。
- add 分支严格一致判定：update-embedded-c-overlay.ps1 `:216-227`；merge 分支 `:245-275`；应用事务 `:385-447`。
- 三方合并封装：`Invoke-OverlayThreeWayMerge`（LF 规范化、git merge-file、冲突数=exit code、>127 截断）。

## 6. 发布流程约束（实证）

- VERSION 只在发布提交变更（869d7ab=1.3、315e586=1.2、4dd3f00=1.1）；`tests/test_overlay_tools.py` 同步于发布提交（TARGET_VERSION、DESC_ANCHOR 硬编码）。
- gen_migration.py / verify_assets.py 先例位于 archive 三个发布收尾任务目录；v1.4 收尾 = `10-02-0135-readme-integration-guide-upgrade-patch`。
- 模板正文一旦改动，根套件 live==1.3manifest 断言即红，直到收尾任务生成 1.4 资产（1.3 周期同现象，红窗当天闭合）。
