# 实施前变更归属

基线：`git status --short` 无 tracked 改动，仅四个已有未跟踪任务目录；其他任务目录不属于本任务。未更改任何发布资产或根自用运行时。

真实 live 已有 12 条 canonical 漂移，路径见 `02-plan-review.md`；真实根测试输出见 `baseline-root-tests.txt`。安装与升级用例已经在 live 一致性预检失败，不能宣称机制改动引入这些失败。

环境：Python 3.13 在受限 Windows token 下以 mode=0700 创建临时目录导致子目录拒绝访问，两个基线尝试未进入产品逻辑。自动审批服务返回 502，沙箱外动作未执行。改用现有 Python 3.11，普通临时目录创建成功，未经修改的根套件开始运行。

本任务所有权：tools/、tests/、templates/embedded-c-overlay/、templates/language-adaptation/；仅更新明确列出的三个根 tooling Spec。根自用脚本、Hook、Agent、Skill、测试及真实 VERSION/history/migrations/README/指南禁止修改。
