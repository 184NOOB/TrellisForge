# 直接修改独立审查授权验收

2026-12-10，按用户指令，主会话完成实施及 standard 受影响范围复核。轮次 1，阶段 implementation-loop，本任务范围内未关闭的阻断项为 0。发布安装验证仍失败，详见下表。

| 验收项 | 实施及证据 |
| --- | --- |
| AC1 | 根模板说明、工作流及三个审查 Skill 入口均要求用户明确指定本次独立审查。六种工作流状态片段及三个平台导出的 2.2 步骤均覆盖派发条件。 |
| AC2 | 合同覆盖质量和测试要求、旧指针与旧等级、配置及加载 Skill。取消后继续、打补丁和收尾均由主会话检查。 |
| AC3 | 明确授权的范围仅限本次只读审查。工作流与 Skill 保留普通平台代理、禁止递归派发及借用旧任务记录的约束。 |
| AC4 | 正式任务的五级审查矩阵、inline 规则与显式无代理覆盖由现有回归套件验证。 |
| AC5 | 产品改动限于六个下游模板文件，OpenCode 项目审查 Skill 镜像同步。基线清单见 research/task-change-manifest.md。 |

| 验证 | 结果 |
| --- | --- |
| 模板完整单测 | pass，278 项通过。含新增的三个测试方法，覆盖各平台实际阶段导出。 |
| 根仓库完整单测 | pass，共 271 项，270 通过。1 项仅适用于含 TEMPLATE-CONTENTS.md 的发布源树，按既有条件跳过。 |
| 下游渲染合同 | pass，复用仓库测试的 render_path 与 render_content，在临时目录按 sample 项目前缀渲染，检查六个文件无 PROJECT_PREFIX 残留，40 项审查合同通过。复核已将下游测试读取路径改为安装器生成的 AGENTS.md.trellisforge-template。 |
| Python 语法与差异 | pass，根与模板的脚本及 Hook 共 108 个 Python 文件通过 py_compile，git diff --check 通过。 |
| 真实安装冒烟 | fail，test_force_backup_and_placeholder_replacement 在写入前因 1.3 manifest 与开发模板存在差异而退出。相同的发布问题已在 10-03-1723-overlay-seeded-ownership 的验收报告登记，1.4 发布清单归收尾任务 10-02-0135。真实安装后的备份与占位符检查未执行。 |
| 实际模型派发 | 未执行。合同测试检验指令及导出内容，模型遵循情况未经运行时验证。 |
| 固件构建、部署及硬件 | not applicable，仓库无固件产品或硬件目标。 |

2026-12-10，用户确认归档并提交。实施提交为 3dbd347。
