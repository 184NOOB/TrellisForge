# TrellisForge 1.4 候选包

上游 Trellis 开发基线为 **0.6.10**。完整工作流包含项目本地 CLI、Python 工作流脚本，以及 Claude Code、Codex 和 OpenCode 的配置。下列命令在 Windows PowerShell 中运行，验收环境使用 Git、Python 3.13 和 Node.js 22。

## 安装到目标工程

从候选包根目录运行下面的命令，将路径、项目前缀和名称替换为目标工程的值。目标目录应当是 Git 工作树根目录。

```powershell
.\tools\install-embedded-c-overlay.ps1 -TargetRoot 'C:\work\my-project' -ProjectPrefix 'my-project' -ProjectName '我的项目'
Set-Location 'C:\work\my-project'
python .trellis/bin/trellis --version
python .trellis/scripts/get_context.py
```

新工程一次运行安装器即可。已有项目如遇冲突，先核对列出的文件，再按需使用 `-Force`。目标根已有的 `AGENTS.md` 由项目维护者与 `AGENTS.md.trellisforge-template` 人工合并。有旧版 Forge 收据的工程在包根运行 `.\tools\update-embedded-c-overlay.ps1 -TargetRoot 'C:\work\my-project'` 预检，通过后加 `-Apply` 应用升级。

## 从 Forge 源码组装

在 TrellisForge 源码根运行下面的命令。输出目录必须是新目录，整个目录可复制到另一台机器。

```powershell
python -B tools/standalone-runtime/assemble.py ..\TrellisForge-1.4-candidate
```

`additional-files.txt` 登记相对 1.3 新增的交付路径。组装器将模板、历史对象、清单、升级步骤和工具写入候选包。正式 1.4 的版本资产、根 README 和接入指南由发布收尾任务生成。

## 维护者复现运行时

`package-lock.json` 记录 CLI、core 及其传递依赖的版本、npm 来源和完整性摘要。CLI 与 core 来自 Mindfold 的 Trellis 0.6.10，采用 AGPL-3.0-only。随包的 `.trellis/vendor/LICENSE-Trellis` 来自上游 npm 包，归档中保留各依赖自带的许可证。上游源码仓库为 `https://github.com/mindfold-ai/trellis`。

```powershell
$runtimeBuild = Join-Path $env:TEMP ([guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $runtimeBuild | Out-Null
Copy-Item tools/standalone-runtime/package*.json $runtimeBuild
npm.cmd ci --prefix $runtimeBuild --ignore-scripts
if ($LASTEXITCODE -ne 0) { throw 'npm ci 失败' }
python -B tools/standalone-runtime/pack.py $runtimeBuild (Join-Path $runtimeBuild 'rebuilt.b64')
Get-FileHash (Join-Path $runtimeBuild 'rebuilt.b64'), 'templates/embedded-c-overlay/.trellis/vendor/trellis-runtime.b64'
```

比较两个文件的 SHA-256 即可核对同一构建环境下的产物。安装器使用发布包中的文件。首次启动本地 CLI 时，启动器校验归档摘要并解包到目标工程的 `.trellis/.runtime/cli/`。
