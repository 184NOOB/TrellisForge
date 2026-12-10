# TrellisForge 1.4 发布收尾

## Workflow Settings

- Review level: reinforced
- 主会话负责全部实施与复核。

## Goal

将六个已归档的功能子任务纳入正式 1.4，支持全新 Git 工程一次安装和既有 Forge 工程安全升级。本任务是升级父任务的第七个子任务。

## Requirements

- R1　生成 VERSION、1.4 manifest、新增 canonical 对象与 1.3 到 1.4 的相邻迁移，保留 1.0 至 1.3 历史资产。
- R2　支持无收据 1.0 显式入场、有效 1.1 至 1.3 收据、1.4 重复升级，保留用户槽位和 seeded 文件，验证冲突预检、备份和回滚。
- R3　README 和接入指南标明 Forge 1.4 与上游开发基线 Trellis 0.6.10。说明首装、项目本地 CLI、三平台入口与宿主依赖。
- R4　说明下游自检修复、种子文件与项目规则槽、PRD 优先规划、建任务前同意、直接修改的审查授权及完整工作流首装。保留三份历史评审记录并标注已修项。
- R5　使用正式包验收并修正旧版测试预期，保留历史夹具、完整性检查和错误路径。

## Acceptance Criteria

- [x] 正式版本事实与文档一致，逐项核对历史资产及新对象摘要。
- [x] 实测新项目首装、本地 CLI、上下文、任务、首次会话与三平台入口。
- [x] 实测四个历史来源的升级、重复升级、冲突与失败恢复。
- [x] 根工具、根工作流、模板及安装工程适用测试通过，核对原有 29 个失败及静态检查。
- [x] 主会话复核文档命令与交付证据，记录实际环境及限制。

## Out Of Scope

本轮限于本地发布资产、安装升级工具验证、文档和任务记录。上游基线升级、根自用工作流改造、增加功能子任务、提交、打标签、推送与对外发布不在本轮范围。

## Spec References

- `.trellis/spec/main/tooling/templates-and-docs.md`：确认发布收尾对模板、版本事实、history、README、接入指南的写入边界。
- `.trellis/spec/main/tooling/overlay-upgrade.md`：确认覆盖层安装/升级合同与结构迁移约定。
- `.trellis/spec/main/tooling/powershell.md`：安装器/升级器 PowerShell 兼容与解析要求。
- `.trellis/spec/main/tooling/python.md`：Python 脚本与单测约定。
- `.trellis/spec/shared/validation.md`：静态检查、单测与 `git diff --check` 验证边界。
- `.trellis/spec/shared/repository-layout.md`：仓库目录与交付物布局。
- `.trellis/spec/guides/index.md`：父/子任务树与收尾排序约定。
- `.trellis/spec/guides/cross-layer-thinking-guide.md`：跨层数据流一致性思考。
- `.trellis/spec/guides/code-reuse-thinking-guide.md`：复用既有工具与资产的思考。
- `.trellis/spec/main/tooling/index.md`：工具仓库的验证入口。

## Planning Convergence

- Status: ready
- Blocking user decisions: 0
- Blocking technical decisions: 0
- Final summary ready: yes
