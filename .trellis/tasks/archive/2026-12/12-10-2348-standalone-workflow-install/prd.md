# TrellisForge 自行发布完整工作流并直接安装到新工程

## Workflow Settings

- Review level: standard

## Goal

开发者在从未安装 Trellis 的 Git 工程中运行一次 Forge 安装器，即可使用 Forge 发布包内的完整工作流。安装和日常运行均无需全局 Trellis CLI，安装器不得直接或间接执行上游 `trellis init`。

## Requirements

- R1　Forge 负责发布初始化所需的基础脚本、内置 Skills、Forge 工作流、平台配置与 Hook，以及工作流实际调用的命令和运行依赖。支持既有 Claude Code、Codex、OpenCode 三个平台。
- R2　沿用目标 Git 根目录校验、路径检查、冲突预检、备份、安装收据和失败回滚。区分全新工程、已有原版 Trellis 的工程与已有 Forge 收据的工程。保护项目已有的规则、任务、会话及平台配置。
- R3　新工程在目标目录生成自己的初始状态。发布包不携带开发仓库的身份、任务、会话、缓存或运行记录。
- R4　README 分别展示 Forge 版本与上游开发基线。当前 Trellis 基线为 0.6.10。由固定发布收尾子任务更新正式 README、中文接入指南、1.4 版本清单及升级资产。

## Acceptance Criteria

- [x] AC1　在 PATH 中没有全局 trellis、没有 .trellis 的临时 Git 仓库，一次运行真实 Forge 安装入口成功。安装期间验证 node、npm 和 npx 均未调用。
- [x] AC2　安装后实际获取上下文、创建及查询任务、记录首次会话。加载三平台 Hook 或插件，用本地 CLI 执行 channel 和 mem 只读操作。客户端账号和模型服务的测试范围见最终报告。
- [x] AC3　验证已有 AGENTS.md、平台配置、旧 Trellis 和 Forge 收据的处理，注入失败后核对回滚、重试和历史升级路径。
- [x] AC4　候选包已核对清单、依赖与上游来源，包内 README 标明基线与首装命令。正式版本 README 和接入指南的发布验收归固定收尾任务 10-02-0135-readme-integration-guide-upgrade-patch。

## Spec References

- `.trellis/spec/guides/index.md` — 跨层核对安装器、模板与平台工作流。
- `.trellis/spec/main/tooling/index.md` — 工具仓库边界与检查入口。
- `.trellis/spec/main/tooling/powershell.md` — 目标根、冲突、备份和事务恢复合同。
- `.trellis/spec/main/tooling/overlay-upgrade.md` — 来源版本、文件归属及历史升级兼容。
- `.trellis/spec/main/tooling/templates-and-docs.md` — 区分运行状态、发布模板和收尾交付。
- `.trellis/spec/shared/validation.md` — 安装、升级和失败验证的报告口径。

## Planning Convergence

- Status: ready
- Blocking user decisions: 0
- Blocking technical decisions: 0
- Final summary ready: yes
