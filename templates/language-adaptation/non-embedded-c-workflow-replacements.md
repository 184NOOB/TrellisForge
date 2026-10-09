# 新归属模型下的项目适配

通用受管工作流与代理不再要求手工替换 C/固件术语。规划、批准、执行链、审查
等级和真实验证报告协议由官方正文维护；不要为了换语言改写这些协议。
新归属须由下一版 manifest 与相邻 ownership 动作发布后才生效；在当前真实
发布资产尚未更新时，安装与升级入口因 live 漂移阻断，这是发布交接红窗。

项目适配分三处：

1. 填写根 AGENTS.md 的仓库事实、真实命令与约束；安装器只生成
   AGENTS.md.trellisforge-template，不覆盖根文件，TRELLIS 官方块人工合并。
2. 编辑 .trellis/spec/shared/ 中的 validation.md、hardware-contracts.md、
   repository-layout.md、index.md。这些 seeded 文件保留嵌入式 C 初始示例；
   非嵌入式项目用真实语言、并发、部署、工具链事实替换示例及占位符。
   无硬件目标时报告 not applicable，不编造硬件验证或构建命令。
3. 针对单个 check/implement 代理的增量规则写进该代理 project-rules 槽。
   Markdown 和 Codex TOML 提示词内都使用配对 HTML START/END 标记。
   保留标记；Codex literal 多行槽体不得含连续三个单引号或非法控制字符。
   八份代理槽不自动同步，共用规则应写 AGENTS.md 或 seeded Spec。

首次 managed→seeded 交接以磁盘实测为准：未定制刷新新种子，已定制原样保留。
首次新增 seeded 已有文件也保留；之后升级不覆盖、不合并，用户删除不复活。
.opencode/.gitignore 可维护项目共享项，本机私有项用 .git/info/exclude。
trellis-maintenance.md 继续受管，不作为项目事实适配入口。

历史规则写在槽外时，首次迁移仍可能出现三方冲突。审查 Git 元数据运行目录
的候选和 originals 原文附件，把持续规则搬进项目 Spec 或槽后重新预检。
不要用 -Force 安装器替代升级：Force 会备份后整文件覆盖种子与槽。
