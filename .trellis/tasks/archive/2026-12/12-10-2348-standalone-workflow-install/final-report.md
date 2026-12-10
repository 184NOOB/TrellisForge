# TrellisForge 完整工作流安装验收

升级父任务为 `10-02-0134-trellisforge-1-4-upgrade`。主会话完成实施及 standard 范围复核。验收对象为使用正式 PowerShell 安装入口的独立 1.4 候选包，宿主为 Windows PowerShell 5.1、Git、Python 3.13.1 和 Node.js 22.16.0。

## 使用

在 Forge 源码根运行第一行即可生成可复制的候选目录。下游从包根运行安装器，目标为已有 Git 根。完整命令及运行时复现说明随包置于 README.md。

```powershell
python -B tools/standalone-runtime/assemble.py ..\TrellisForge-1.4-candidate
Set-Location ..\TrellisForge-1.4-candidate
.\tools\install-embedded-c-overlay.ps1 -TargetRoot 'C:\work\my-project' -ProjectPrefix 'my-project' -ProjectName '我的项目'
```

## 验收记录

| 项目 | 结果 | 证据 |
|---|---|---|
| 首装与运行 | 通过 | 新 Git 仓库、隔离用户目录、PATH 无全局 trellis。安装期间用哨兵拦截 node、npm、npx，均无调用。安装后本地 CLI 返回 0.6.10，成功执行 channel list、mem projects，创建及查询任务、读取上下文、写入并索引首次会话。|
| 平台入口 | 通过 | 实际运行 Claude SessionStart、Codex UserPromptSubmit，加载并初始化三个 OpenCode 插件。三款客户端的账号登录和远程模型调用均未测试。0.6.10 提示 OpenCode 历史读取暂不可用。|
| 冲突与恢复 | 通过 | 保护已有 AGENTS、身份、日志与任务。平台配置冲突经 Force 备份。拒绝通往工程外的目录联接。收据写入失败后核对回滚与重试。从带有效 1.3 收据的项目预检及实际升级至候选 1.4。四个端到端用例见 `research/standalone-stable.log`。|
| 发布清单及依赖 | 通过 | 候选 242 个路径逐一核对 canonical 对象，另有 5 个仅初始化的路径模式。重新打包与随包传输文件的 SHA-256 相同，为 `e4dbb7275d1b0177623012f52be944bcd82c6657a94c562c71347af4f133eb1f`。依赖锁、来源及许可见 `tools/standalone-runtime/` 和模板的 `.trellis/vendor/`。|
| 工作流测试 | 通过 | 根 271 项含 1 项跳过，模板 278 项全部通过，实际安装工程 278 项含 1 项跳过。跳过项只检查 Forge 源树特有的模板登记文件。分别见 `research/workflow-final.log`、`research/template-final.log`、`research/installed-final.log`。|
| 仓库工具全套 | 42 项通过，29 项失败 | 旧版本断言与 1.3 正式清单和开发模板间的差异有关。独立解出改动前的 HEAD da33664，执行 67 项也有 29 项失败。逐项比较失败名称完全相同。见 `research/tools-head.log` 与 `research/tools-stable.log`。|
| 静态检查 | 通过 | Python 工作流、Hooks、打包脚本、启动器和工具测试共 112 个文件通过语法编译。安装器、升级器、共享模块通过 PowerShell 解析。`git diff --check` 通过。|

## 交给发布收尾任务

正式仓库 VERSION 当前为 1.3。固定收尾任务 `10-02-0135-readme-integration-guide-upgrade-patch` 负责生成正式 1.4 清单和结构迁移、同步工具套件中的版本断言，并以最终包复跑验收。根 README 与接入指南应使用直接安装命令，同时明确 Forge 版本以及上游 Trellis 开发基线 0.6.10。
