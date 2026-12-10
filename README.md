# TrellisForge

**TrellisForge 1.4** · **上游 Trellis 开发基线 0.6.10**

TrellisForge 为 Git 工程安装完整的项目级 AI 开发工作流，提供 Claude Code、Codex 和 OpenCode 的项目入口。包内含 Trellis CLI、依赖、脚本和 Skills。默认模板以嵌入式 C 为例，项目的构建命令、验证条件和硬件边界由项目维护者填写。

## 快速安装

准备 Windows PowerShell、Git、Python 和 Node.js。下面的命令从 Forge 包根目录运行，目标路径应指向已有的 Git 工作树根目录。

```powershell
$project = 'C:\work\example-firmware'
.\tools\install-embedded-c-overlay.ps1 -TargetRoot $project -ProjectPrefix example -ProjectName 'Example Firmware'
```

新工程一次安装即可。已有原版 Trellis 或同名平台配置时，安装器会列出冲突。核对后可用 `-Force` 备份并覆盖清单内的文件。已有根 `AGENTS.md` 保留，通过生成的 `AGENTS.md.trellisforge-template` 人工合并项目规则。安装后在目标工程验证：

```powershell
Set-Location $project
python .trellis/bin/trellis --version
python .trellis/scripts/get_context.py
```

第一条命令应输出上游版本 `0.6.10`。Forge 版本记录于安装收据 `.trellis/trellisforge.json`。

## 从旧版升级

从 **1.1、1.2、1.3** 升级时，工具从收据读取原版本和项目参数。在 Forge 包根目录先预检，核对结果后再应用：

```powershell
.\tools\update-embedded-c-overlay.ps1 -TargetRoot $project
.\tools\update-embedded-c-overlay.ps1 -TargetRoot $project -Apply
```

**1.0 无收据项目**在两条命令中均追加 `-FromVersion 1.0 -ProjectPrefix example -ProjectName 'Example Firmware'`，使用原安装参数。已安装 1.4 的工程再次预检会报告 `already-current`。各来源的冲突处理、备份、项目适配和平台验证见[中文接入指南](docs/接入指南.md)。

## 1.4 的变化

- Forge 安装器直接完成首装。项目本地 CLI 支持 `channel` 和 `mem`，首次运行从包内解压依赖。
- 四份共享 Spec 与 OpenCode 的 `.gitignore` 转交项目维护。八份代理定义提供 `project-rules` 槽，升级时保留槽内项目规则。
- 工作流在建任务前征得同意，正式规划先敲定 PRD，再形成设计与实施计划。直接修改时，独立审查需要用户明确授权。
- 修复了下游自检把维护仓库文件当作必需文件的问题，以及报告状态计算使用错误目录的问题。

## 当前能力

- 规划阶段：Grill Me 与显式审批门禁（`planning_ready` / `plan_approved`），
  任务创建、规划批准和实施启动分离；
- 代理上下文：Claude Code、Codex 与 OpenCode 三个默认平台的子代理上下文
  注入（Hook / plugin），把活动任务、PRD、Spec 清单送达子代理；OpenCode
  需要 Node.js 运行时并使用原生 Task 子代理；
- 执行计划：schema 3 `execution-plan.json` 状态机、追加式审计日志
  `execution-events.jsonl`、`minimal`/`report` 两级验证与
  `plan.py` 唯一状态推进 CLI；
- 子代理效率：批量读取、合并编辑、分阶段验证、最小复验与完成即停止；
  实施派发提示按“目标/范围/非目标/验收/命令/执行策略”分区，只批量化明确
  执行策略中的碎片化工具编排；
- 审查合同：五级审查序列 `light < standard < reinforced < comprehensive <
  strict`——reinforced 在 affected-scope 内做“修复后全新独立复审直至阻塞
  清零”；comprehensive 扩到 full-scope 闭环复审但不追加 commit-ready 终审；
  strict 在 full-scope 闭环之外仍要求稳定 commit-ready 快照上的一次全新
  全范围终审；
- Channel 混合上下文模型：标准派发不再通过命令行注入任务正文；
  Implement/Check 从活动任务路径、PRD、可选 design/implement 与各自 JSONL
  manifest 在首次工作前主动批量读取，任一必需材料缺失或越界即 fail closed
  停止；
- 审查阻塞项责任分流：Check Agent 只直接修复“局部、机械、小规模、判定
  明确”的问题；设计判断与较大实现修复返回主会话路由，优先可靠续接原
  Implement Agent，其次主会话直修或派发新 Implement Agent；分流本身不
  增加审查轮次；
- **Trellis Channel 派发与唯一等待**：主会话每个 worker 工作单元只
  `spawn` 一次、只 `wait` 一次（`--kind done,error`），等待期间不轮询、
  不重建 channel，worker 结束 turn 即作为完成信号；`wait` 超时（退出码
  124）与失败走异常处理入口而不是无条件重试；worker provider 仍只支持
  `claude|codex`，`--provider opencode` 不在本次支持范围；
- **1.3 能力收口**（均在发布模板中交付；不代表本仓库根目录自用 Trellis 已同步）：
  ① 小修可走 `plan.py revise`，任务完成后默认原地修订，`sequel` / `plans/`
  仅显式兼容；② Codex 原生静默等待、编号子步骤归并、Step detail `--platform`
  送达与 `write_json` 保持 LF；③ 任务创建询问收窄为仅在用户明确要写代码或
  实施时触发；④ 任务目录前缀 `MM-DD-HHmm` 并支持同分钟错峰；⑤ 规划门禁要求
  `prd.md` 含非空 `## Spec References`，子代理派发下 JSONL 必须有真实条目；
  ⑥ 单次 `trellis-implement` 派发走完整执行计划链；⑦ 审查循环退出以主会话
  复核后的 blocking 数为准；⑧ OpenCode 依赖清单由本机创建并安装
  `@opencode-ai/plugin`（`npm install`），覆盖层只交付
  `.opencode/.gitignore`，不再官方安装 `.opencode/package.json`；
- 嵌入式 C 边界：构建、静态检查、单元测试和实体硬件验证分开报告，不虚构
  上游模板不存在的验证命令。

## 仓库目录与交付物

| 路径 | 用途 |
| --- | --- |
| `VERSION` | Forge 发布版本 |
| `tools/` | PowerShell 安装器、升级器和共享事务模块 |
| `tools/standalone-runtime/` | 组装可分发目录、依赖锁、来源和许可证说明 |
| `history/embedded-c-overlay/` | 1.0 至 1.4 的清单与按 SHA-256 索引的版本正文 |
| `migrations/embedded-c-overlay/structural/` | 相邻版本间的结构和归属变更 |
| `templates/embedded-c-overlay/` | 包含三平台入口的工作流模板 |
| `templates/language-adaptation/` | 在其他语言项目中填写项目规则和验证边界 |
| `tests/` | 真实 PowerShell 安装、升级及失败恢复测试 |

## 验证与安全边界

安装器核对 Git 根、模板与版本清单。升级沿相邻步骤处理结构变化，直接将来源版本正文、当前文件及 1.4 目标正文三方合并。冲突详情保存在 Git 元数据目录。应用前备份即将改写的文件，事务最后写入收据。工程的任务、会话和运行缓存由本项目生成。

下游用本地工作流测试及平台 Hook 验证接入。Forge 仓库的安装验收覆盖脚本和插件入口，实际客户端账号、模型调用及下游产品验证由相应环境执行。
