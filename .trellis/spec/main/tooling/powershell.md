# PowerShell 安装器

## 适用范围

发布工具为 `tools/install-embedded-c-overlay.ps1`（首次安装）与
`tools/update-embedded-c-overlay.ps1`（升级），共享 `tools/lib/TrellisForgeOverlay.psm1`。
完整发布包可直接安装到下游 Git 根目录。清单中的 `trellis_version` 指定上游基线，
`bootstrap_files` 登记首次初始化路径。旧覆盖层发布包要求目标已初始化 Trellis。
升级器见 [覆盖层升级架构](overlay-upgrade.md)。

## 安全契约

- 先解析模板根和目标 Git 工作树根。完整发布包从本地清单、对象及配套运行时完成安装。
- 默认只预览冲突并拒绝覆盖；`-Force` 前将实际覆盖的文件复制到 `.git/trellisforge-backup/<时间戳>-<GUID>/`，同时写入带 SHA-256 的 `backup-manifest.json`。
- 完整包在根规则缺失时生成 `AGENTS.md`，已有规则通过 `AGENTS.md.trellisforge-template` 人工合并。缺失的基线版本和新开发者的身份、初始日志、索引由安装事务生成。初始化路径仅在缺失时写入，归目标工程所有，排除在升级收据之外。
- 写入失败时恢复本次已覆盖文件，并清理本次新写入且未备份的文件。
- 拒绝模板中的 Python 缓存文件，避免把运行时产物发布到下游。
- 安装前验证 live 模板与目标 manifest 一致；成功后事务内写 `.trellis/trellisforge.json`（schema 1）收据，每个受管文件记录 `canonical_sha256`/`baseline_sha256`/`installed_sha256` 三类哈希。
- live 校验同时覆盖 managed 与 seeded；重复无 Force 安装明确拒绝，不是内容幂等。
  Force 仍整文件覆盖并先备份，种子与槽位智能保留只属于升级器。
- 共享事务 writes 支持可选 `Bytes: byte[]`，存在时 WriteAllBytes，不再转换整文件
  换行。Bytes 与文本路径共享预检、备份、写入和回滚，恢复原文件/旧收据并删除
  本次新增文件；输入既支持 PSCustomObject 也支持 Hashtable，可选 Action 正确短路。
  空 writes 也是合法事务：只前移版本收据时仍备份旧收据并保持零文件写入。
- seeded-kept 永不进入 writes；用户删除的既有种子既不重建也不进入收据。
  原始槽体字节保留与 LF 规范化审计哈希是不同合同，不能用审计哈希替代字节证据。

## 占位符与兼容性

路径中的 `__PROJECT_PREFIX__`、正文中的 `PROJECT_PREFIX` 和 `PROJECT_NAME` 必须完整替换；正文引用渲染后路径时也允许使用 `__PROJECT_PREFIX__`，渲染器必须先替换该长 token，避免产生 `__<prefix>__` 残留。脚本保持 Windows PowerShell 兼容语法，使用 `-LiteralPath` 处理文件路径。

## 验证

修改安装器时，检查目标路径校验、冲突检测、备份清单、异常回滚和占位符替换，并在临时 Git 仓库运行一次无 `-Force` 冲突预览和一次带备份安装冒烟。
