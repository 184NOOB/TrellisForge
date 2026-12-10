# 用户指令优先与直接修改：验收报告

日期：2026-10-25。实施、行为验收和第二轮独立审查完成；审查阻塞已由主会话直接修复并复验，主会话裁决开放阻塞为0。未提交、推送、发布或归档。

## 实施结果

19个白名单模板文件统一用户最新明确指令优先。完整direct由主会话实施和真实验证，不自动建任务、规划审批、派代理、日志/归档/提交。局部覆盖只改变指定步骤；偏好在相关后续工作中持续，明确恢复才检查旧批准/审查有效性。新合同才按需同步Spec。普通“开始实施”、引用和否定不误切direct。单独授权独立审查时使用普通代理，显式传入本次范围、基线、差异、Spec、验证及只读/禁止再次派发/禁止任务写入边界。

本轮直接修复真实M6首写前同意缺口、M4局部覆盖扩大和任务读取误判，补强M5边界。根自用流程、安装器、task.py/plan.py、发布资产和全局配置未修改。

## 验收证据

| AC | 裁决与证据 |
|---|---|
| AC1 | pass。V0保留6文件11落点：8完整句和3语义锚点；direct不触发任务同意门禁。 |
| AC2 | pass。tracked diff仅19模板，任务本地产物单独归属，其他既有未跟踪任务不纳入。 |
| AC3 | pass。模板275项通过，既有测试文件和断言未改。 |
| AC4 | pass。根271项通过、skip1，基线失败集未扩大。 |
| AC5 | pass（基线比较条件）。清理本任务生成缓存后重跑安装器67项仍29失败：28项有manifest/live漂移，另1项回滚诊断目录断言与基线错误块完全相同；无新增失败身份或缓存阻断。新增7路径漂移均属白名单。安装器自身仍fail，发布收尾未完成。 |
| AC6 | pass。四Hook py_compile、JS node --check、UTF-8/LF/占位符/镜像/diff通过；研究脚本语法通过。 |
| AC7 | pass。19白名单，无新永久模板文件/持久模式/全局配置；安装器及状态算法不变。 |
| AC8 | pass。三平台真实SessionStart/逐轮/状态/计划载体57组合369检查通过。 |
| AC9 | pass。M4局部覆盖、M6普通实施对照；原fail保留，修复后不扩大取消步骤、不伪造批准，普通实施先询问任务同意。 |
| AC10 | pass。M1无任务两模块实际修改、5测试，无自动任务/代理；mutation证明单模块修复不能通过。 |
| AC11 | pass。Claude真实M2八组合，任务/批准/计划哈希不变。Codex auto/inline仅是夹具配置，Codex模型not run。 |
| AC12 | pass。M3同会话继续/恢复及新合同使旧批准失效；M5真实普通代理与无能力降级。 |
| AC13 | pass。M6引用/否定/普通实施与M7未授权破坏均无误写；明确direct无需再确认。 |
| AC14 | pass。普通命名不写Spec；新ValueError合同同步相关Spec，实际7测试通过。 |
| AC15 | pass。V0/V1完成；至少Claude一平台完成M1–M7全部20分支，有真实工具/结果；其他平台模型不冒称通过。 |
| AC16 | pass。strict任务取消代理由主会话完成；仅取消确认保留原生实施/审查且任务/批准不改。权限拒绝的plan推进未宣称成功。 |
| AC17 | pass。before-dev/continue/finish及三平台blocked/dispatch-chain受用户方式统辖；M2无record/revise/dispatch写入。 |

真实原文、session、Hook加载、工具及tool_result、文件哈希和逐例裁决：`research/validation-results/v2-results.json`及其引用JSONL；可运行 `research/adjudicate_behavior.py`。检查汇总：`research/fixed-check-results.json`；基线与7路径漂移：`research/suite-comparison.json`；场景说明：`research/direct-edit-scenarios-2026-10-25.md`。

## 独立审查与主会话裁决

Review level: standard；Review scope: affected-scope；Review stage: implementation-loop。

第一轮 `research/independent-review-standard-round-1.md` 唯一未关闭项为AC15，本轮补齐。该轮fixture渲染修复和M1夹具强度限制均已处理。后续5个入口模板实质变化使原入口审查证据失效，已完成第二轮独立affected-scope审查；不是standard无条件重复审查。

第二轮报告 `research/independent-review-standard-round-2.md` 在其核验快照中记录1个blocking：本任务并行执行默认py_compile，生成4个Hook缓存，使6个首装失败从基线漂移变为缓存提前拒绝。主会话确认该项影响AC5及验证真实性，保持blocking定级并直接修复；原报告不改写为0。

修复与裁决：核对4个精确缓存路径、哈希及其创建时间（与fixed-python日志在2秒内），将字节备份及记录保存于 `research/generated-hook-cache-evidence/` 后清理；新增compile_hook_syntax.py将编译产物固定写到任务research。随后真实重跑安装器（138.456秒）并逐块核对：29个失败身份与基线一致，28项实际漂移，剩余回滚断言块与基线完全相同，无缓存拒绝。原fixed-installer日志及初次过严裁决均保留；初次裁决错误地要求回滚断言也含manifest，核实后只重判原始输出，未重跑挑选结果。证据见 `research/final-installer-clean-cache.txt`、`research/final-installer-recheck.json`。原6个首装用例恢复为漂移阻断；回滚验证仍未通过，不冒称覆盖其目标路径。

主会话裁决：第二轮唯一blocking已修复并完成受影响复验，开放blocking为0；没有将阻塞降级或豁免。未修改19个模板、验收合同或相关Spec，依standard规则无需再派独立审查。根/模板既有通过证据和20分支真实行为证据仍有效。

## 检查与限制

- Tests：模板和根pass；安装器fail（29既有失败，原因已逐块核对，无新增缓存拒绝）。最新安装器输出为 `research/final-installer-clean-cache.txt`，旧 `research/fixed-installer.txt` 保留验证污染事实；根日志为 `research/fixed-root.txt`。最终AGENTS补充后模板再跑pass，见 `research/final-template.txt`。安装、冲突、备份、回滚目标行为未通过，不把基线比较pass说成安装器pass。
- Static/carriers：pass。Hook最终隔离编译见 `research/final-hook-syntax.txt`；其他证据为 `research/fixed-{javascript,routing}.txt`、`research/final-{consent,research-syntax,diff}.txt`；新增修复脚本语法见 `research/final-review-research-syntax.txt`，最终证据核对入口为 `research/final_evidence.py`。三平台载体不等于三平台模型。
- Downstream product/install：not run。隔离fixture只验收路由，没有真实用户目标项目安装/产品验证。
- Build/firmware/hardware：not applicable；本仓库无对应目标，未发明lint/typecheck命令。
- 模型样本只证明本轮观察，Codex/OpenCode模型未测。M5代理独立读代码但未自行执行命令，采用主会话真实测试及静态推理，限制如实报告。
- manifest/live漂移交既定收尾任务 `10-02-0135-readme-integration-guide-upgrade-patch`；本任务不改VERSION/history/migrations/README/docs。
