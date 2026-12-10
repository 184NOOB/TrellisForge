[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidatePattern('^[a-z0-9]+(?:-[a-z0-9]+)*$', Options = 'None')]
    [string]$ProjectPrefix,

    [Parameter(Mandatory = $true)]
    [ValidatePattern('.+')]
    [string]$ProjectName,

    [Parameter(Mandatory = $true)]
    [string]$TargetRoot,

    [switch]$Force
)

# TrellisForge 首次接入安装器（电梯模型，目标为当前 VERSION）。
# 安装前校验 live 模板与当前版本 manifest / canonical 对象一致，然后安装
# 当前完整覆盖层并写 schema 1 三类哈希收据（canonical/baseline/installed）。

$ErrorActionPreference = 'Stop'

$modulePath = Join-Path $PSScriptRoot 'lib\TrellisForgeOverlay.psm1'
if (-not (Test-Path -LiteralPath $modulePath -PathType Leaf)) {
    throw "共享模块缺失: $modulePath"
}
Import-Module $modulePath -Force -ErrorAction Stop

Assert-OverlayProjectParams -ProjectPrefix $ProjectPrefix -ProjectName $ProjectName | Out-Null

$overlay = 'embedded-c'
$sourceRoot = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\templates\embedded-c-overlay'))
if (-not (Test-Path -LiteralPath $sourceRoot -PathType Container)) {
    throw "模板目录不存在: $sourceRoot"
}

$targetRoot = Assert-OverlayTargetRoot -TargetRoot $TargetRoot -AllowNewProject
$forgeVersion = Get-OverlayForgeVersion

# 模板含 Python 缓存时拒绝继续
$cacheFiles = @(Get-OverlayTemplateCacheFiles -SourceRoot $sourceRoot)
if ($cacheFiles.Count -gt 0) {
    throw "模板目录包含 Python 缓存，拒绝安装。请先清理: $($cacheFiles[0].FullName)"
}

# ---------------------------------------------------------------- 当前版本 manifest
$manifest = Get-OverlayVersionManifest -Overlay $overlay -Version $forgeVersion

# live 模板与当前版本 manifest / canonical 对象一致性（同一版本内漂移 fail closed）
Assert-OverlayLiveTemplateMatchesManifest `
    -Overlay $overlay `
    -Version $forgeVersion `
    -TemplateRoot $sourceRoot `
    -Manifest $manifest | Out-Null

# Standalone releases explicitly list create-only project files outside the upgrade receipt.
$bootstrap = @($manifest.ManifestRaw.bootstrap_files | Where-Object { $_ })
if ($bootstrap.Count -gt 0) {
    $expected = @('AGENTS.md', '.trellis/.version', '.trellis/.developer',
        '.trellis/workspace/{developer}/index.md', '.trellis/workspace/{developer}/journal-1.md')
    if ((Compare-Object $expected $bootstrap) -or $bootstrap.Count -ne $expected.Count) {
        throw '完整工作流的首次初始化清单无效'
    }
    foreach ($required in @('.trellis/bin/trellis', '.trellis/vendor/trellis-runtime.b64')) {
        if ($required -notin $manifest.Files.Path) { throw "完整工作流缺少运行文件: $required" }
    }
    if ([string]$manifest.ManifestRaw.trellis_version -notmatch '^\d+\.\d+\.\d+$') {
        throw '完整工作流缺少有效的 Trellis 基线'
    }
} elseif (-not (Test-Path -LiteralPath (Join-Path $targetRoot '.trellis') -PathType Container)) {
    throw '此版本仅含覆盖层；全新 Git 工程需要完整的 TrellisForge 发布包。'
}

# ---------------------------------------------------------------- 写入计划
# AGENTS.md.trellisforge-template：人工合并模板，Parse canonical object body
# 并按项目参数渲染；它不在模板源树中（canonical 来自 AGENTS.md.template）。
$agentsEntry = $manifest.Files | Where-Object { $_.Path -eq 'AGENTS.md.trellisforge-template' }
if ($null -eq $agentsEntry) {
    throw "版本清单缺少 AGENTS.md.trellisforge-template 条目（fail closed）"
}

$writes = @()
$receiptEntries = @()
foreach ($entry in $manifest.Files) {
    $relative = $entry.Path
    $canonical = Get-OverlayCanonicalText -Overlay $overlay -CanonicalSha256 $entry.CanonicalSha256
    $canonicalHash = Get-OverlayTextHash -Text $canonical -NormalizeLineEndings

    if ($relative -eq 'AGENTS.md.trellisforge-template') {
        $renderedRelative = 'AGENTS.md.trellisforge-template'
        $content = Get-OverlayRenderContent -Content $canonical -ProjectPrefix $ProjectPrefix -ProjectName $ProjectName
        $baselineHash = Get-OverlayTextHash -Text $content -NormalizeLineEndings
        $writes += [pscustomobject]@{
            Relative = $renderedRelative
            Content  = $content
            Action   = 'overwrite'
        }
        $receiptEntries += [pscustomobject]@{
            Path             = $renderedRelative
            CanonicalSha256  = $canonicalHash
            BaselineSha256   = $baselineHash
            InstalledSha256  = $baselineHash
        }
        continue
    }

    # 普通受管文件：路径渲染 __PROJECT_PREFIX__，正文渲染项目参数
    $renderedRelative = Get-OverlayRenderRelative -Relative $relative -ProjectPrefix $ProjectPrefix
    $content = Get-OverlayRenderContent -Content $canonical -ProjectPrefix $ProjectPrefix -ProjectName $ProjectName
    $baselineHash = Get-OverlayTextHash -Text $content -NormalizeLineEndings
    $writes += [pscustomobject]@{
        Relative = $renderedRelative
        Content  = $content
        Action   = 'overwrite'
    }
    $receiptEntries += [pscustomobject]@{
        Path             = $renderedRelative
        CanonicalSha256  = $canonicalHash
        BaselineSha256   = $baselineHash
        InstalledSha256  = $baselineHash
    }
}

$workspaceSeed = $null
if ($bootstrap.Count -gt 0 -and -not (Test-Path -LiteralPath (Join-Path $targetRoot '.trellis/.developer'))) {
    $name = [Environment]::UserName -replace '[^\p{L}\p{Nd}_-]', '-'
    if ($name -in @('', '-')) { $name = 'developer' }
    $initializer = Join-Path $sourceRoot '.trellis/scripts/init_developer.py'
    $seedJson = & python -E -B -s $initializer --print-workspace $name
    if ($LASTEXITCODE -ne 0) { throw '无法生成开发者工作区' }
    $workspaceSeed = $seedJson | ConvertFrom-Json
}
foreach ($pattern in $bootstrap) {
    $relative = $pattern
    if ($pattern.Contains('{developer}')) {
        if ($null -eq $workspaceSeed) { continue }
        $relative = $pattern.Replace('{developer}', $name)
    }
    if ($relative -in $receiptEntries.Path) { throw "初始化路径与受管路径重复: $relative" }
    $path = Assert-OverlaySafeRelative -Relative $relative -TargetRoot $targetRoot
    if (Test-Path -LiteralPath $path -PathType Leaf) { continue }
    switch ($relative) {
        'AGENTS.md' {
            $content = ($writes | Where-Object { $_.Relative -eq 'AGENTS.md.trellisforge-template' }).Content
        }
        '.trellis/.version' { $content = [string]$manifest.ManifestRaw.trellis_version + "`n" }
        '.trellis/.developer' {
            $content = "name=$name`ninitialized_at=$([DateTime]::Now.ToString('s'))`n"
        }
        default {
            $file = [System.IO.Path]::GetFileName($relative)
            $content = $workspaceSeed.$file
            if ([string]::IsNullOrWhiteSpace($content)) { throw "缺少工作区初始正文: $relative" }
        }
    }
    $writes += [pscustomobject]@{ Relative = $relative; Content = $content; Action = 'create' }
}

# ---------------------------------------------------------------- 冲突预检
$conflicts = @()
foreach ($item in $writes) {
    $destination = Assert-OverlaySafeRelative -Relative $item.Relative -TargetRoot $targetRoot
    if (Test-Path -LiteralPath $destination -PathType Container) {
        throw "目标路径是目录，无法覆盖模板文件: $destination"
    }
    if (Test-Path -LiteralPath $destination -PathType Leaf) {
        $conflicts += $destination
    }
    # 父路径链上出现文件时无法创建模板文件
    $parent = Split-Path -Parent $destination
    while ($parent) {
        if ($parent -eq $targetRoot) { break }
        if (Test-Path -LiteralPath $parent -PathType Leaf) {
            throw "目标父路径不是目录，无法创建模板文件: $parent"
        }
        if (Test-Path -LiteralPath $parent -PathType Container) { break }
        $nextParent = Split-Path -Parent $parent
        if ($nextParent -eq $parent) { break }
        $parent = $nextParent
    }
}

# 已有收据兼容性（避免把首次安装伪装成升级）
$existingReceipt = Read-OverlayReceipt -TargetRoot $targetRoot
if ($null -ne $existingReceipt) {
    if ([string]$existingReceipt.overlay -ne $overlay -or
        [string]$existingReceipt.project_prefix -ne $ProjectPrefix) {
        throw "目标仓库已有不兼容的 Forge 收据（overlay=$($existingReceipt.overlay), prefix=$($existingReceipt.project_prefix)）。如为 1.0 项目请使用 tools/update-embedded-c-overlay.ps1 升级，不要用首次安装器覆盖。"
    }
    if ($bootstrap.Count -gt 0 -and [string]$existingReceipt.trellisforge_version -ne $forgeVersion) {
        throw '检测到其他版本的 Forge 收据，请使用升级器。'
    }
    Write-Host '检测到已有的 TrellisForge 收据，将执行覆盖安装（不修改升级后的 .trellis/.version 或 .template-hashes.json）。'
}

if ($conflicts.Count -gt 0 -and -not $Force) {
    $preview = $conflicts | Select-Object -First 10 | ForEach-Object { "  $_" }
    throw ("发现 $($conflicts.Count) 个将被覆盖的文件。请先审查差异；确认后使用 -Force。`n" + ($preview -join "`n"))
}

$receiptJson = New-OverlayReceiptPayload `
    -Overlay $overlay `
    -ProjectPrefix $ProjectPrefix `
    -ProjectName $ProjectName `
    -FileEntries $receiptEntries

$applyResult = Invoke-OverlayApply `
    -TargetRoot $targetRoot `
    -Writes $writes `
    -NewReceiptContent $receiptJson `
    -ManifestExtra @{
        from_version = $null
        to_version   = $forgeVersion
        overlay      = $overlay
    }

Write-Host "TrellisForge $forgeVersion 已安装。"
if ($applyResult.BackupRoot) {
    Write-Host "所有将被模板覆盖的既有文件已备份到: $($applyResult.BackupRoot)"
    Write-Host "备份清单: $($applyResult.BackupManifestPath)"
}
Write-Host "安装收据: .trellis/trellisforge.json（canonical_sha256/baseline_sha256/installed_sha256）"
if ($bootstrap.Count -gt 0) {
    Write-Host '项目命令：python .trellis/bin/trellis --version。请按工程实际情况填写项目规则。'
}
if (-not ($writes | Where-Object { $_.Relative -eq 'AGENTS.md' })) {
    Write-Host '请将 AGENTS.md.trellisforge-template 的项目规则合并到已有 AGENTS.md。'
}
if ($bootstrap.Count -gt 0) {
    Write-Host '在项目根运行 python .trellis/scripts/get_context.py 验证工作流。'
} else {
    Write-Host '然后运行 docs/接入指南.md 中的脚本与 Hook 验证命令。'
}
