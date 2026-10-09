# 发布收尾交接（2026-10-10）

本子任务交付工具机制、通用正文、槽位和项目种子；不代表当前真实入口可用。
真实 VERSION 仍为 1.3，history/migrations 未修改；发布资产闭合由 10-02-0135 负责。

## 1.4 资产清单

以下五条在目标 manifest 标 seeded，并在 1.3-to-1.4.json 各声明一条
{"action":"ownership","path":"<路径>","to":"seeded"}（来源 managed）：

- .trellis/spec/shared/validation.md
- .trellis/spec/shared/hardware-contracts.md
- .trellis/spec/shared/repository-layout.md
- .trellis/spec/shared/index.md
- .opencode/.gitignore

trellis-maintenance.md 保持 managed。生成完整 versions/1.4/manifest.json、必要的新
canonical 对象与相邻结构步骤，preserve-schema-1；最后提升 VERSION。历史对象与
旧 manifests 字节不可改写；不要新增跨版本结构直连，正文仍从真实来源一步直达。
既有 12 条 live 漂移连同本任务正文须全部收入新资产，不能只收本任务新路径。

## 测试与根锚点

收尾更新 tests/test_overlay_tools.py 的 TARGET_VERSION=1.3 和 DESC_ANCHOR
（原 embedded C 描述改为领域中立），同步目标 manifest/相邻链/版本与新增文件
预期；保留旧 sources=1.0/1.1/1.2 及 source-canonical 直达断言，不削弱协议测试。
新增 tests/test_overlay_ownership_slots.py 含 15 个集成方法，临时 1.0/9.0/9.1/9.2
资产覆盖首装、交接、槽体原字节、非法链、删除、同版本和仅收据空 writes 事务。
原历史52例在匹配1.3 live副本通过；模板原275例在明确环境适配下全部通过。

真实根套件命令：py -3.11 -B -m unittest discover -s tests -p "test_*.py" -v。
本次完整执行64例（新增仅收据用例随后单独真实执行并通过），退出1：29失败、
1环境错误；合成12项在这次完整运行通过，新边界及回滚再验2项通过。
下列29项均为同版本 live==1.3 manifest 的既有/新增漂移，记
fail (accepted, handoff)，负责人10-02-0135，闭合条件新资产发布后原用例全绿：

- test_blank_target_install_without_force (test_overlay_tools.InstallTests.test_blank_target_install_without_force)
- test_conflict_preview_blocks_without_force (test_overlay_tools.InstallTests.test_conflict_preview_blocks_without_force)
- test_force_backup_and_placeholder_replacement (test_overlay_tools.InstallTests.test_force_backup_and_placeholder_replacement)
- test_fresh_install_full_13_writes_receipt (test_overlay_tools.InstallTests.test_fresh_install_full_13_writes_receipt)
- test_install_does_not_touch_trellis_state_or_user_files (test_overlay_tools.InstallTests.test_install_does_not_touch_trellis_state_or_user_files)
- test_receipt_baseline_eq_installed_on_clean_install (test_overlay_tools.InstallTests.test_receipt_baseline_eq_installed_on_clean_install)
- test_live_template_matches_13_manifest (test_overlay_tools.LiveTemplateConsistencyTests.test_live_template_matches_13_manifest)
- test_write_failure_rolls_back (test_overlay_tools.StructuralAndSafetyTests.test_write_failure_rolls_back)
- test_clean_10_bodies_merge_once_from_10_canonical_never_land_11 (test_overlay_tools.UpgradeFrom10Tests.test_clean_10_bodies_merge_once_from_10_canonical_never_land_11)
- test_clean_10_command_reference_gets_rules_and_drops_blank (test_overlay_tools.UpgradeFrom10Tests.test_clean_10_command_reference_gets_rules_and_drops_blank)
- test_clean_10_upgrade_applies_and_is_idempotent (test_overlay_tools.UpgradeFrom10Tests.test_clean_10_upgrade_applies_and_is_idempotent)
- test_crlf_target_clean (test_overlay_tools.UpgradeFrom10Tests.test_crlf_target_clean)
- test_from_version_10_explicit_accepted (test_overlay_tools.UpgradeFrom10Tests.test_from_version_10_explicit_accepted)
- test_lf_target_clean (test_overlay_tools.UpgradeFrom10Tests.test_lf_target_clean)
- test_new_file_conflict (test_overlay_tools.UpgradeFrom10Tests.test_new_file_conflict)
- test_open_code_new_path_existing_different_conflicts_zero_write (test_overlay_tools.UpgradeFrom10Tests.test_open_code_new_path_existing_different_conflicts_zero_write)
- test_open_code_new_path_existing_identical_is_already_current (test_overlay_tools.UpgradeFrom10Tests.test_open_code_new_path_existing_identical_is_already_current)
- test_open_code_new_paths_added_on_upgrade (test_overlay_tools.UpgradeFrom10Tests.test_open_code_new_paths_added_on_upgrade)
- test_unmodified_canonical_paths_do_not_rewrite_worktree (test_overlay_tools.UpgradeFrom10Tests.test_unmodified_canonical_paths_do_not_rewrite_worktree)
- test_upgrade_does_not_touch_state_or_user_files (test_overlay_tools.UpgradeFrom10Tests.test_upgrade_does_not_touch_state_or_user_files)
- test_user_edit_away_from_change_regions_merges (test_overlay_tools.UpgradeFrom10Tests.test_user_edit_away_from_change_regions_merges)
- test_user_edit_overlapping_change_region_conflicts_zero_write (test_overlay_tools.UpgradeFrom10Tests.test_user_edit_overlapping_change_region_conflicts_zero_write)
- test_11_upgrade_conflict_zero_write_keeps_11_receipt (test_overlay_tools.UpgradeFrom11Tests.test_11_upgrade_conflict_zero_write_keeps_11_receipt)
- test_11_upgrade_multiple_conflicts_are_reported_with_candidate (test_overlay_tools.UpgradeFrom11Tests.test_11_upgrade_multiple_conflicts_are_reported_with_candidate)
- test_11_upgrade_preserves_nonoverlapping_customization (test_overlay_tools.UpgradeFrom11Tests.test_11_upgrade_preserves_nonoverlapping_customization)
- test_clean_11_receipt_upgrade_applies_and_is_idempotent (test_overlay_tools.UpgradeFrom11Tests.test_clean_11_receipt_upgrade_applies_and_is_idempotent)
- test_12_preflight_zero_write_on_gitignore_add_conflict (test_overlay_tools.UpgradeFrom12Tests.test_12_preflight_zero_write_on_gitignore_add_conflict)
- test_12_receipt_upgrade_retires_package_json_but_keeps_disk_file (test_overlay_tools.UpgradeFrom12Tests.test_12_receipt_upgrade_retires_package_json_but_keeps_disk_file)
- test_12_upgrade_preserves_nonoverlapping_customization (test_overlay_tools.UpgradeFrom12Tests.test_12_upgrade_preserves_nonoverlapping_customization)

环境错误（不得归入发布红窗）：

- test_live_template_drift_fails_closed (test_overlay_tools.LiveTemplateConsistencyTests.test_live_template_drift_fails_closed)

错误原因：模板根存在 Python >=3.12 使用 mode=0700 创建的受限token不可访问
临时目录，copytree读取拒绝访问；此前已存在tmpgip8r96b，本轮原入口尝试还留下
tmp1_wp8iwu。这些不是发布内容；由宿主会话在具备权限时清理，不能降断言掩盖。

安装器 install-embedded-c-overlay.ps1 与升级器 update-embedded-c-overlay.ps1
的真实预检和Apply均在当前 live 一致性检查阻断，退出1，工作树/收据零写入；
同版本升级现在也先验证，不能因旧收据而绕过已接受的红窗。

## 当前 live 漂移路径

- .agents/skills/__PROJECT_PREFIX__-trellis-grill-adapter/SKILL.md
- .agents/skills/__PROJECT_PREFIX__-trellis-review/SKILL.md
- .claude/agents/trellis-check.md
- .claude/agents/trellis-implement.md
- .claude/hooks/inject-subagent-context.py
- .claude/hooks/session-start.py
- .codex/agents/trellis-check.toml
- .codex/agents/trellis-implement.toml
- .codex/hooks/inject-subagent-context.py
- .codex/hooks/session-start.py
- .opencode/agents/trellis-check.md
- .opencode/agents/trellis-implement.md
- .opencode/commands/trellis/start.md
- .opencode/lib/session-utils.js
- .opencode/plugins/inject-subagent-context.js
- .opencode/skills/__PROJECT_PREFIX__-trellis-grill-adapter/SKILL.md
- .opencode/skills/__PROJECT_PREFIX__-trellis-review/SKILL.md
- .opencode/skills/trellis-brainstorm/SKILL.md
- .opencode/skills/trellis-check/SKILL.md
- .trellis/agents/check.md
- .trellis/agents/implement.md
- .trellis/scripts/common/execution_plan.py
- .trellis/scripts/tests/test_codex_native_wait_contract.py
- .trellis/scripts/tests/test_dispatch_chain_contract.py
- .trellis/scripts/tests/test_opencode_platform_contract.py
- .trellis/scripts/tests/test_review_profile_contract.py
- .trellis/spec/shared/hardware-contracts.md
- .trellis/spec/shared/index.md
- .trellis/spec/shared/repository-layout.md
- .trellis/spec/shared/validation.md
- .trellis/workflow.md

## README / 接入指南落地事项

- 解释 managed官方正文、seeded项目事实、代理命名槽三层归属及五条种子路径。
- AGENTS.md人工合并与8代理规则局部作用，槽体原字节保留、标记损坏阻断。
- Codex槽在developer_instructions literal字符串内，连续三个单引号/非法控制字符禁止。
- 存量首次交接实测：未定制刷新，已定制保留；首次新增已有文件保留；此后删除不复活。
- .opencode/.gitignore管理项目共享项，个人忽略项写.git/info/exclude。
- 首次旧槽外定制可能冲突：原文附件originals/和候选人工审查后安置规则再预检。
- 重复安装默认拒绝；Force整文件覆盖种子/槽且先备份，不能替代升级器保留定制。
- 更新TEMPLATE-CONTENTS.md中的旧1.3资产说明，并发布后再做本仓库dogfood升级；
  根自用运行时本任务未改，别把模板新行为当根实例已有行为。

## 环境验证限制

Python3.11用于工具回归；PEP701运行时/计划CLI用Python3.13。原始Python>=3.12
临时目录ACL与Node同步pipe受沙箱限制；正常审批两次502，动作均未执行，不是风险否决。
任务research的runner仅在专用临时根适配tempfile ACL，并逐文件校验源副本字节；
Node preload仅真实Python同步调用把pipe换文件FD，保留参数、输入字节、超时、
退出/信号及输出。最小probe及未改动原harness均通过，完整275原测试断言通过。
这些是验证环境适配，不发布、不改产品/测试断言；原产品在本沙箱的同类pipe也受限。
普通发布环境仍应跑无适配原命令；这里不能声称无适配原命令全绿。

## 闭合条件与父任务提醒

发布后必须真实首装、历史无收据/收据直达、重复升级、Force备份/回滚、根tools
套件、模板套件及资产校验全部通过，才闭合红窗。构建/硬件验证not applicable。
父任务children中收尾任务尚非最后一项；区分已完成历史项与实际执行顺序，不在本任务改父元数据。
一次 standard 独立审查已完成，跨行 public headers 机械修复保留；中间 seeded
退出/重现漏洞由实施者修复，15 合成与 9 历史针对性检查全绿，两个原探针均拒绝
且零写入。曾 seeded 的路径逐相邻版本要求 remove；退出后同路径重现一律阻断
（含 seeded），防止直达端点隐藏实际生命周期。合法退出保留用户文件/删除状态。
用户澄清“我说的是不准改根目录自己的工作流，其他随意”，已授权根单个清单
登记测试同步模板已有skipUnless守卫；不改断言，不改根工作流/产品运行时。
完整原根271套件（既定ACL与Node文件FD环境适配、准确源副本）270通过1跳过、
退出0，root-runtime-fixed-tests.txt；真实根单例跳过，模板有清单单例执行通过。
因此B2已解决，原FileNotFoundError与失败审计保留；不能声称无适配全套通过。
本子代理不派发、不提交、不推送、不归档。
