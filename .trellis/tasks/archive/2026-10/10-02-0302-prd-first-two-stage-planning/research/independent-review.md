# 独立审查报告（2026-10-09）

## Review profile

- Review level: standard（与 PRD 一致）
- Review scope: affected-scope
- Review round: 1
- Review stage: implementation-loop
- Blocking findings count: 0

本轮使用 trellis-check 与 trellisforge-trellis-review Skill。未收到完整 Hook 输出路径，采用 Active task fallback，读取 check.jsonl、PRD/design/implement、变更清单、执行计划和审计。受影响包为 main/tooling，已读取 Python、模板文档、覆盖层升级及共享维护/跨层指南；未扩大到无关模块。

## Findings (fixed)

- 审查代理未修改交付源文件：未发现需要局部机械修复的问题。
- Severity: low
  - File: execution-plan.json、research/root-regression.log
  - Issue: rev1 的 `root-tests` 失败后，rev2 改成 `root-regression` 通过。这属于验证口径降级，不能据此称根套件全绿；原 `baseline-root.log` 为空，也不能称实施前已验证同一基线失败。
  - Fix: 主会话补充可重放 `research/verify-root-regression.py` 与结果日志，明确根套件 FAIL、根源未变、未完成实施前基线运行。审查代理实际运行此脚本通过，并重新运行根套件确认相同唯一失败。原 root-tests fail 仍保留在 audit。PRD 末项允许无关失败单列且不扩大修复范围，因此这里接受准确的“无新增根侧回归”证据，不把失败改称通过。

## Findings (not fixed)

- Severity: low（本任务范围外的既有测试缺陷；不计本任务阻塞）
  - File: `.trellis/scripts/tests/test_codex_native_wait_contract.py:307`
  - Issue: 根测试直接读取根 `TEMPLATE-CONTENTS.md`，该文件不存在；模板对应文件存在。根测试与根源基线哈希未变，错误路径完全不依赖本任务八个提示改动，可确认非本任务引入。
  - 未修原因: R6 禁止修改根自用源；根缺文件错误交后续任务处理。当前根套件仍为 fail，不报告全绿。若把该问题纳入未来任务的正确性/验收范围，必须按该任务 blocking gate 处理。

## Acceptance evidence

- Criterion: planning 与 planning-inline 逐轮文本、三个 Hook 都同时包含红线和两类例外。
  - Evidence: 完整八文件 diff；两个 state 块实际检查；`validate-prompts.py` 重新执行成功，三平台无 PRD、仅 PRD、设计齐全共九个实际渲染输出均同时含 PRD lock、完整规划例外、已明确需求例外和后续实施批准。
- Criterion: 真实 CLI 1.1 及 workflow Index/Guardrails/1.4/1.5 一致。
  - Evidence: 模板根 cwd 的三平台真实 CLI 1.1、Phase Index 验证通过；不带 platform 的真实 1.1 另行运行成功。相关 workflow diff 都指向同一协议；1.4 原 gate 校验枚举未改。
- Criterion: SKILL 副本、start/continue 路由无矛盾，根零源变更。
  - Evidence: brainstorm 先 PRD 后设计；adapter 两副本逐字节相同，技术设计放在阶段 B；start 分支明确 pending 与最终 ready 的区别。两份 continue 仅路由至 workflow/Skills 并要求后续批准，无独立时序定义，兼容且保持零修改。基线 SHA-256 比对仅八个模板文件变化。
- Criterion: research optional，纯文本约束，不改逻辑、版本或历史资产。
  - Evidence: workflow 1.1、brainstorm、adapter 都允许 PRD 期间按需 research。Python AST 去字符串后与基线相同；JS diff 仅两个 return 模板字面量正文；gate/task/plugin 没有差异。根 VERSION/history、根 workflow/Hook/Skills 等基线不变。
- Criterion: 默认复杂任务、两类例外、PRD-only、inline、旧任务和返工场景。
  - Evidence: 默认复杂任务在显式 PRD lock 后进入阶段 B；完整规划指令仅豁免独立确认、未决 user-owned 决策仍先解决；明确需求例外须留依据。PRD-only 摘要直接作最终摘要，仅一次后续实施批准。inline 同样受时序约束。旧文件保留、不伪造历史批准；新增或实质设计修改前核对当前依据。需求实质变化后重核 PRD 并重新呈交最终摘要/取得新批准。阶段 A 保持 pending，完整技术决策及产物就绪才 ready。
- Criterion: 测试、语法、diff 检查及执行计划覆盖。
  - Evidence: 模板 273 OK；根 271 中 270 正常、一个上述错误，准确单列；提示脚本/语法/镜像成功；diff check 干净。plan.py status 显示 live 为任务根 rev2（无 sequel），edit/verify 完成，report 活跃。required_checks 覆盖提示实际输出、模板回归、根回归、diff、审查/终报告；root-tests 改名降级已明确记录，新增无回归脚本可重放，不冒称完成前基线。

## Verification

- Static checks: pass。审查代理重新运行 `validate-prompts.py`（包含两个 Python py_compile、Node --check、Python AST、九种 Hook、三平台 CLI、state 块、镜像）以及 `git diff --check`，均通过。
- Tests: 模板 pass，审查代理重新执行 `python -B -m unittest discover -s templates/embedded-c-overlay/.trellis/scripts/tests -p "test_*.py"`，273 OK，无跳过。根 fail，重新执行对应根套件，271 tests、errors=1，无跳过；不是模板新增失败。
- Installer smoke checks: not run。本任务未修改安装器或版本资产；PRD 将安装升级冒烟交 v1.4 发布收尾，漂移期安装/升级 fail closed，不得将本轮验证用于发布批准。
- Downstream validation: not run。没有用户目标仓库运行记录；纯文本提示实际服从情况未由下游会话验证。
- Checks not run: 下游安装/升级、版本资产生成/校验由发布任务负责；固件构建、部署、硬件验证 not applicable（本仓库无对应产品）。首次沙箱运行提示脚本因临时目录权限失败，随后获执行权限重跑成功；空 baseline-root.log 不作为通过证据。

## Residual risks

- 纯文本约束没有代码拦截，不能保证模型必然遵守；这是已批准 Q1=A 的取舍。
- 根套件仍有范围外缺 manifest 错误，不能称仓库检查全绿。
- 模板相对旧 manifest 的发布漂移窗口仍存在，发布任务须重建并验证资产/安装升级。
- 当前 report 阶段未完成，最终报告和发布交接由主会话落实；本审查不推进生命周期、不提交 Git。
