# 实施验收报告

本轮机制与模板实施及审查修复完成。一次 standard 独立审查的 B1 所有权链漏洞、B2 根清单登记假红均已解决；完整根271项270通过1合理跳过（明确环境适配）。发布资产红窗仍开放，当前真实安装/升级入口仍不能使用。未提交、推送、归档或修改任务生命周期。

## 交付行为

- 通用代理、工作流、review Skill 和注入文本移除嵌入式 C 专属指令，保留项目命令依据、检查协议与 Python/JS parity。
- 项目事实采用 seeded 所有权：首次缺失播种，已有文件保留；managed 转 seeded 时按磁盘实测，未定制刷新、已定制保留；后续不覆盖、不复活用户删除。
- 八份 check/implement 代理提供 project-rules 命名槽。槽内 UTF-8 原始字节保留，槽外三方合并。非法标记、未知槽、删除定制槽和非法转权链先阻断，冲突附原始字节证据。
- Codex TOML 槽位处于 literal multiline 提示词内，校验运行时内容。事务支持 Bytes payload、失败原字节回滚和全保留仅收据前移。
- 五条种子转权与 31 条 live 漂移交接发布收尾，真实 VERSION/history/migrations 不改。

## 改动文件

tracked 文件共 29 个（包括用户新授权的根单个测试），另外新增 tests/test_overlay_ownership_slots.py；精确列表见 research/changed-files.txt。主要分组：

- tools/lib/TrellisForgeOverlay.psm1、tools/update-embedded-c-overlay.ps1：所有权、槽位、写入白名单、预检、证据及事务。
- templates/embedded-c-overlay/ 下八代理、三平台注入、三份 review/check Skill、workflow、四份 seeded Spec、两份契约测试、TEMPLATE-CONTENTS.md。
- templates/language-adaptation/non-embedded-c-workflow-replacements.md：按三层归属改写。
- 根 .trellis/spec/main/tooling/ 下 overlay-upgrade.md、powershell.md、templates-and-docs.md：权威合同。
- tests/test_overlay_ownership_slots.py：15 个真实 PowerShell 入口集成方法及子矩阵。
- 本任务 handoff-to-release.md、research/ 验证日志与环境适配工具、final-report.md；不是发布模板。

根自用工作流、产品运行时、Hook、Agent、Skill 和 VERSION/history/migrations/README/docs 的 git diff 均为空；仅根 test_codex_native_wait_contract.py 清单登记方法新增与模板相同的5行skipUnless守卫，断言不改。未修改 .opencode/.gitignore 种子正文。

## 阶段与检查

| 阶段 | 结果与证据 |
| --- | --- |
| baseline | 实施前真实根 52 项：29 失败、1 环境错误；baseline-root-tests.txt。基线取证通过，不是测试套件通过。 |
| mechanism | synthetic-final-tests.txt 的 12 方法全绿；historical-final-tests.txt 的匹配 1.3 live 临时副本原 52 项全绿；模块/两个入口 Parser 0 错误，diff 通过。 |
| content | template-adapted-tests.txt 的原 275 项在明确环境适配下全绿；content-checks.txt/final-static.txt 语法、运行时 TOML 槽、镜像哈希、领域指令扫描通过。 |
| contracts | handoff-to-release.md 逐项列 5 转权、31 漂移、29 失败及 1 环境错误；新增仅收据边界及原字节回滚再验 2 项通过；slot-carriers.ps1 的 #、// 字节载体及混合标记拒绝检查通过。 |
| review-fix | 原13加新增2方法完整15项全绿；两个独立真实入口探针均 exit=1 且工作树/收据 unchanged；匹配1.3 live副本历史针对性9项全绿；模块/升级器Parser0错误、diff通过。 |
| root-test-fix | 根单测试同步既有模板主语守卫；实际完整原271套件270pass/1skip、exit0；根无清单单例skip、模板有清单单例执行pass；py_compile与diff通过。 |
| acceptance | 最新完整根结果与证据聚合通过；AC6在明确环境适配下通过，B2解决。旧基线失败保留，不以baseline-evidence替代验收。 |

开发中检查失败已通过 record fail → block → revise 留存审计并修复复验；证据脚本路径转义误匹配在 revision 11 修复。审查修复阶段 Python3.13 已知 ACL 环境失败改用3.11；新矩阵第一次复用已移出路径导致夹具 KeyError，修正后受影响矩阵及完整15项通过。revision 14 记录最新结果，无手写验证状态。

## AC 逐项结论

| 条件 | 结论 | 证据 |
| --- | --- | --- |
| AC1 | pass | content-checks.txt、domain-allowed.json；种子事实、AGENTS 示例、路径/识别器及测试夹具逐项允许命中；协议与 parity 保留。 |
| AC2 | 修复后机制检查 pass | 合成15项全绿；交接 C、多跳、无收据、新增已有保留、后续删除、仅收据，及中间退出/再接管零写入、合法退出保留状态。 |
| AC3 | pass | 混合换行/中文/空白原字节、槽增删、损坏/重复/嵌套/未知/删除标记、同版本 fail closed、TOML 运行时检查。 |
| AC4 | pass | 合成首装、重复无 Force 零写入、Force 备份、失败原字节和收据回滚、重复升级、删除不复活。 |
| AC5 | 有环境限制，已交接红窗 | 模板原 275、历史 52、合成 12 全绿；新增第 13 方法随后单独通过。真实根工具 64 项：29 fail (accepted, handoff)、1 environment error，逐项见交接。不能声称完整 65 项已运行。 |
| AC6 | pass（明确环境适配） | 最新完整原根271项270pass/1合理skip、exit0；根单例skip、模板单例执行pass；原失败历史保留。Python py_compile、JS node --check、PS Parser、diff通过。 |
| AC7 | pass | handoff-to-release.md 包含资产、文档、根测试锚点、入口影响与闭合条件。 |

## 真实失败与环境边界

真实根工具完整命令 py -3.11 -B -m unittest discover -s tests -p "test_*.py" -v 的退出码为 1。29 个 live==1.3 manifest 漂移失败属于用户明确接受的发布红窗，不能改记 pass；发布 1.4 资产前真实首装/升级入口 fail closed。另 1 个 copytree 权限错误不是红窗，见 root-final-tests.txt 与交接。

先前根271项准确副本退出1，唯一错误是清单登记测试读取根不存在的TEMPLATE-CONTENTS.md；root-known-false-red.txt真实根单例同样复现。用户随后明确禁改根工作流、其他可修，并批准根该方法同步已有模板skipUnless守卫。最新root-runtime-fixed-tests.txt完整原271项270pass/1skip、exit0；不改断言，清单缺失主语跳过，模板清单存在主语实际执行通过。B2已解决，旧错误日志与审计不删。

受限 Windows 环境下 Python >=3.12 tempfile mode=0700 和 Node 同步 pipe 不可用。任务专用 runner 仅适配临时根 ACL、逐文件确认准确副本；Node preload 仅 Python 同步调用 pipe 换文件 FD，保留参数/input/timeout/输出/退出信号，原断言未改。node-fd-probe 与原 harness NODE-HARNESS-OK 通过。两次提权请求因服务 502 未执行，不是自动审批风险拒绝。这里不声称无适配原命令全绿。

模板根既有 tmpgip8r96b 与本轮环境尝试 tmp1_wp8iwu 权限目录由宿主具备权限后处理，不删除他人内容。任务内失败尝试目录也不是发布内容。普通发布环境仍需跑无适配检查。

## 后续与风险

- 一次 standard 独立审查已完成；主会话定向复验 B1 和用户授权的 B2 修复证据。standard 不自动追加独立整轮。
- 10-02-0135 生成 1.4 canonical/manifest/相邻转权步骤/VERSION、更新 README/接入指南及根测试锚点后，真实安装升级与根/模板套件全绿才能闭合红窗。
- 首次存量槽外定制仍可能真实冲突，需人工迁移到槽；Force 是先备份后整文件覆盖，不替代保留定制的升级。
- 构建/固件/硬件验证：not applicable，本仓库不产出此类产品。无新增发布资产、无部署。

执行计划 baseline、mechanism、content、contracts、review-fix、root-test-fix、acceptance 完整链已交付证据；终端报告登记后无剩余 runnable，独立审查两个blocking均已修复。发布红窗仍由收尾任务闭合。

## standard 审查修复证据

审查报告 review-report.md 的机械修复已保留：两份 review Skill 的四处跨行 headers 改为 interfaces，跨行扫描与契约负断言增强；审查者运行17项review契约、语法和内容扫描通过，新镜像hash为2f16995e1b76e4d16316eacf6f7b62500ae47b51644d61f5f6c5f5de81c3cff1。本次未覆盖其改动。

B1 根因是相邻 manifest left-only 路径直接跳过，整次端点又看不见中间退出。Get-OverlayStructuralChain 现记录曾seeded及退出路径；相邻退出须remove，退出后managed/adoption-baseline反向接管拒绝，退出后seeded重现也因直达生命周期有歧义保守拒绝。合法退出无重现只退出收据、不删除/复活用户文件。未扩展范围或修改真实历史资产。

可复验：`py -3.11 -B -m unittest discover -s tests -p test_overlay_ownership_slots.py -v`（15/15，review-fix-synthetic-final.txt）；`py -3.11 -B .trellis/tasks/10-03-1723-overlay-seeded-ownership/research/review_probes.py`（两非法链阻断且零写入，review-probes-fixed-final.txt）；`py -3.11 -B .trellis/tasks/10-03-1723-overlay-seeded-ownership/research/run_historical.py --targeted`（9/9，review-fix-historical-final.txt）。原13、新增非法矩阵包含用户文件存在/删除状态、合法退出与历史多跳/remove均覆盖。

本次不重复未受影响275模板/52历史全套；模板机械修复17项及最新内容扫描证据由独立审查提供。真实根完整65工具及无适配根套件未重新运行，不宣称它们通过。用户授权根测试修复后，实际完整原271项在已验证局部环境适配下通过（270pass/1skip），不是取证替代。

## 用户范围澄清与根测试收尾

最新授权“我说的是不准改根目录自己的工作流，其他随意”已持久化PRD Out Of Scope与Decision Inventory。只同步根清单登记方法已有模板守卫；root-registration-fixed.txt显示根无清单跳过，template-registration-fixed.txt显示模板有清单实际运行原两条assertIn且通过。

完整根命令沿既有环境设置：FORGE_VALIDATION_PYTHON指向Python3.13，NODE_OPTIONS加载任务node-fd-adapter.cjs，使用runtime_test_runner.py .trellis/scripts/tests --copy。271原测试及断言未替换，准确副本校验同字节；本次唯一skip是清单登记主语不适用。环境适配、旧失败与发布红窗边界仍保留。revision15新增root-test-fix、实际root-runtime required check并完成终端报告。
