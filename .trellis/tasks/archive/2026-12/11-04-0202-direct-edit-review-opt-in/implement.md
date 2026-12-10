# 实施计划

## 前置门禁

- [x] 最终规划摘要展示后，取得用户后续明确批准，再记录 plan_approved 并执行 task.py start。
- [x] 读取 trellis-before-dev，保存相关模板既有改动快照及任务差异归属；按本任务使用的根目录运行时合同创建并批准执行计划。

## 实施顺序

1. 强化 design.md 指定的模板入口和审查 Skill：直接修改默认主会话检查，本次明确独立审查要求是唯一代理例外；不重复已有通用执行方式说明。
2. 同步 OpenCode 镜像，核对 profile 默认入口、每轮注入片段和 Phase 2 审查导出，保留正式 Trellis 五级 profile 与 inline 行为。
3. 在已有 test_review_profile_contract.py 中补充授权边界、继续/取消、旧 profile 与质量要求负例、普通代理正例、阶段送达和镜像合同，避免新建测试文件扩大登记范围。
4. 运行验证并修复本次引入的问题。默认 standard：实施后执行一次独立 affected-scope 审查；此次为正式 Trellis 任务，因此按现有 profile 执行，用户后续显式覆盖则遵循其最新要求。
5. 更新本任务验收证据与结果报告；保留任务状态等待用户后续安排，不自动提交、推送或更新发布资产。

## 验证命令

从仓库根目录执行：

```powershell
python -B -m unittest discover -s templates/embedded-c-overlay/.trellis/scripts/tests -p "test_review*contract.py"
python -B -m unittest discover -s templates/embedded-c-overlay/.trellis/scripts/tests -p "test_*.py"
python -B -m unittest discover -s .trellis/scripts/tests -p "test_*.py"
git diff --check
```

Python 语法检查：枚举根目录及模板的 `.trellis/scripts/`、`.claude/hooks/`、`.codex/hooks/` Python 文件，逐一使用 `py_compile`；将编译缓存定向到任务研究目录，避免污染发布内容。按模板 cwd 使用 `get_context.py --mode phase --step 2.2 --platform claude|codex|opencode` 核对平台导出，平台参数遵循现有 CLI 的实际签名。

安装器未修改，不新增安装器实现检查；按现有工具测试需要执行受影响安装结果/占位符验证。固件构建、部署及硬件验证为 not applicable，本仓库没有对应产品或目标。未执行项必须如实记录 not run，不计为通过。

## 风险与回滚点

- 起始工作区含其他任务的模板改动，审查必须使用本任务前后差异和文件范围，不能以 HEAD 差异替代本任务全部归属。
- 文本合同无法机械限制模型的全部决策；报告只陈述实际文本/导出/测试证据。
- 回滚仅恢复本任务叠加的段落与测试；既有执行方式覆盖改动、旧任务和会话记录保留。
