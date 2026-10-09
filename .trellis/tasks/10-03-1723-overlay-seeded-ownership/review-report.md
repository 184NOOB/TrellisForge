# 独立实施审查（2026-10-10）

## Review profile

- Review level: standard（已与 PRD 核对）
- Review scope: affected-scope
- Review round: 1
- Review stage: implementation-loop
- Blocking findings count: 2

已检查完整 28 个 tracked 变更、列明的新 tests/test_overlay_ownership_slots.py、任务规划/交接/研究证据，以及安装器、模块、升级器直接调用链。其他未跟踪任务目录未纳入；根实例与发布资产未修改。未获得完整 Hook 保存路径，按 active-task fallback 加载 check.jsonl、PRD、设计和实施计划。已执行 packages discovery，读取 tooling 及相关 shared/guides Spec。

## Findings (fixed)

- Severity: blocking
- File: templates/embedded-c-overlay/.agents/skills/__PROJECT_PREFIX__-trellis-review/SKILL.md:35、:88；.opencode 下对应镜像；本任务 research/content_checks.py；模板 test_review_profile_contract.py。
- Issue: 两份 review Skill 各有两处 `public` 与 `headers` 被换行拆开，未按 AC1/design §6.1 改为接口。原扫描仅匹配单个空格的 public headers，错误地给出了零残留结论。
- Fix: 四处 headers 改为 interfaces，保持镜像逐字节一致；领域词组扫描改用可跨行空白；相关模板契约新增 public\s+headers 负断言。
- Verification: 修改后 content_checks.py 通过（4 Python py_compile、JS node --check、两份 TOML/runtime-slot、镜像、领域扫描）；review profile 17 项通过；git diff --check 通过。新镜像 SHA256 为 2f16995e1b76e4d16316eacf6f7b62500ae47b51644d61f5f6c5f5de81c3cff1。

## Findings (not fixed)

### B1：中间版本移出路径可绕过所有权安全校验

- Severity: blocking（新机制正确性、AC2/R2/R5）
- File: tools/lib/TrellisForgeOverlay.psm1:560（left-only 路径直接 continue）；tools/update-embedded-c-overlay.ps1:144（仅整次端点 srcOnly 退出检查）、:294（非 seeded 目标进入 managed 分支）。
- Evidence: research/review_probes.py 驱动本任务合成发布夹具，research/review-probes.txt 保存实际两次入口结果：
  1. 9.0 seeded → 9.1 无此路径且没有 remove → 9.2 seeded。非法相邻退出未拒绝，-Apply exit=0，收据与其他文件被写入。期望缺少相邻 remove 时 unsupported，工作树与收据零写入。
  2. 9.0 seeded → 9.1 显式 remove → 9.2 managed。相邻比较因中间缺失绕开 seeded 反向接管检查，-Apply exit=0，将种子从 seed 9.0 改为 retaken 9.2。期望禁止该来源 seeded 的重新接管，unsupported 且零写入。
- Root cause: 链校验只比较同时存在于 left/right 的路径；升级器仅用整次来源/目标端点判断来源独有路径，无法发现中间移出再引入。既有测试覆盖直接 seeded→managed，未覆盖带缺席版本的链。
- Why not fixed: 涉及结构链状态/路径生命周期和执行预检，不属于机械小修；返主会话实施者。
- Minimal repair boundary: 在共享结构链校验与升级预检内补相邻 seeded 退出动作校验及曾为 seeded/实际来源 seeded 路径的重新接管守卫；不要禁止合法首次新增 seeded 或削弱历史 managed/remove 行为。用现有合成夹具新增两条零写入回归，明确中间缺席路径的状态；无需改真实 history/VERSION 或根实例。

### B2：AC6 全绿未满足，live plan 的 root-runtime 语义已降为取证

- Severity: blocking（验收/规划矛盾与验证降级）
- File: prd.md AC6；execution-plan.json revision 11 acceptance；execution-events.jsonl revision 9→10/11；final-report.md。
- Evidence: AC6 明确要求根运行时单测通过。准确副本原 271 项为 270 pass、1 FileNotFoundError；真实根单例同样找不到 TEMPLATE-CONTENTS.md（root-runtime-final-tests.txt、root-known-false-red.txt）。根实例无本任务改动，属于已有范围外问题。
- Live plan: 正确执行 `py -3.13 -B .trellis/scripts/plan.py --task .trellis/tasks/10-03-1723-overlay-seeded-ownership status`，revision=11、5/5 completed、audit OK（76 events）。required_checks 名称仍为 root-runtime/acceptance/diff，但 revision 10 改 acceptance objective，最终 root-runtime pass 对应 root-baseline-no-new-regression/取证，而不是 AC6 原套件通过；acceptance pass 对应证据聚合。报告文字诚实注明 suite 未绿，仍不能让这个计划 pass 证明 AC6 已通过。
- Why not fixed: 禁止擅改根自用测试/运行时；不得擅自修改用户批准的 PRD 或任务生命周期。主会话须处理验收/范围冲突；已接受的发布资产红窗不覆盖此项，不能以残余风险豁免。

## Acceptance evidence

- Criterion: AC1 通用领域指令零残留与协议保留。
  Evidence: 机械修复后跨行扫描、17 项 review 契约、TOML 运行时检查通过；已核对受管正文/注入变更，允许命中见 domain-allowed.json。共享 execution_contract 与 JS 静态合同无变更，既有 275 项准确副本日志覆盖 parity；本轮未重复长全套。
- Criterion: AC2 seeded/交接、多跳、收据与写入状态。
  Evidence: 本轮原合成 13 方法全绿，包含 receipt-only、用户删除不重建及三哈希；但 B1 证明未覆盖的中间退出/重新接管链不安全，因此 AC2 不可判完整通过。
- Criterion: AC3 原字节槽、生命周期、损坏快捷分支、运行时载体。
  Evidence: 本轮 13 方法覆盖混合 LF/CRLF、中文/空白、槽增删、原文附件、损坏/未知/重复/嵌套、canonical-equal/same-version、TOML 三单引号/控制字符。检查字节切片→骨架单次 merge→回填→Bytes→事务链未再规范化槽体。两份旧 TOML 仅替换 basic/literal 载体后解码结果相等（本轮实际核对），模板新运行时可解析。
- Criterion: AC4 安装、拒绝、Force 备份、回滚与幂等。
  Evidence: 本轮合成首装/重复无 Force 零写入/Force 原文备份、Bytes 新文件及已覆盖文件失败回滚、旧收据恢复、重复升级通过；receipt-only 空 writes 合法并只备份/更新收据。
- Criterion: AC5 模板/合成/历史回归及真实工具失败分类。
  Evidence: 本轮合成 13 方法 pass；既有模板准确副本 275 pass（明确 tempfile ACL、Node pipe→FD 环境适配）与历史匹配 live 52 pass 日志核对。真实根工具原 64 项为 29 fail (accepted, handoff)、1 copytree 环境 error；第 13 个合成方法此前补测、本轮13方法全部通过，不称原完整65项全绿。交接逐项记录环境错误且不归入红窗。发布/无适配环境验证仍未完成。
- Criterion: AC6 根单测与静态检查通过。
  Evidence: 静态项通过；根套件未通过（B2）。本轮原无适配根命令产生大量 Windows 临时目录权限错误，持续无输出后中断退出1，非完整通过；既有准确副本与真实单例证据仍是已知产品基线判断依据。
- Criterion: AC7 发布交接清单。
  Evidence: handoff-to-release.md 明列五条 seeded ownership 动作、manifest/objects/VERSION、文档与根测试锚点、31 live 漂移、29 失败及环境错误、入口影响和闭合条件。真实发布资产未动。

## Verification

- Static checks: pass。本轮 content_checks.py 中4改动 Python py_compile、JS node --check、TOML 两载体；模块/安装/升级入口 Parser::ParseFile 真实 errors=0；git diff --check。
- Tests: 部分 pass、整体未通过。`py -3.11 -B -m unittest discover -s tests -p test_overlay_ownership_slots.py -v`：13/13 pass；`py -3.13 -B -m unittest discover -s templates/embedded-c-overlay/.trellis/scripts/tests -p test_review_profile_contract.py`：17/17 pass。新增独立链探针暴露 B1；原根无适配检查被环境错误阻断并中断退出1。既有长套件结果如 AC 证据所列，未伪称本轮重跑。
- Installer smoke checks: pass（合成完整合法发布夹具的实际 PowerShell 入口、Force 备份与事务回滚）；真实根发布树 fail (accepted, handoff)，不能当可用发布。
- Downstream validation: not applicable。无本轮真实下游项目部署；本仓库无产品/硬件目标，下游验证不由本仓库测试替代。
- Checks not run: 修复后模板275长全套、历史52长全套未重跑（仅机械正文修复，已跑受影响17项）；真实完整65工具套件未再跑（当前已知发布漂移/权限限制）；原根无适配套件未跑完（权限错误且停滞后中断）；未运行下游构建/硬件验证（无目标）。最初用模块路径调用合成测试触发 import error，改用项目定义 discover 后13项全绿，这不是产品缺陷。
- Environment evidence: runtime_test_runner.py 仅在任务专用临时根适配 tempfile ACL并逐文件确认副本同字节；Node adapter 为验证过程调用换 FD，不发布，原断言未替换；证据限制已保留，不宣称无适配命令通过。

## Residual risks

- 本轮不能进入零阻断终态：B1 须修复；B2 须由主会话解决验收/规划与范围冲突。
- 已批准发布红窗仍开放，真实安装/升级入口 fail closed 至收尾任务生成新资产并实际验证。
- 首次旧槽外定制仍可真实冲突；Force 是整文件备份覆盖，不能替代保留定制的升级。
- standard 不因 blocking 修复自动追加独立整轮；主会话定向复验，若公共合同/设计或证据发生实质变化则按证据失效规则处理。
