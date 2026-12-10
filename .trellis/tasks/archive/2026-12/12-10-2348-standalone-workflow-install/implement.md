# 实施与验证

1. 按 0.6.10 列出基础运行文件、Forge 定制、三个平台入口、CLI 依赖与新项目生成项，追踪各入口的调用者。记录随包依赖及许可证。
2. 组装完整候选发布包，接入项目本地命令入口；让 Forge 安装器在全新的 Git 工程内完成初始化、配置写入和收据生成，覆盖已有工程、失败恢复和重试。
3. 在现有工具测试中使用真正没有 .trellis 的目标、受控 PATH 和独立临时目录。分别覆盖任务操作、三平台加载、channel、mem、冲突与回滚。针对候选包验证首装和已有工程接入，把运行证据交给收尾任务。
4. 执行根与模板工作流单测、工具测试、受影响的 PowerShell 语法解析、Python 语法检查及 git diff --check。按 standard 复核安装和运行依赖的实际路径，记录验证条件及未执行项。

从仓库根运行：

```powershell
python -B -m unittest discover -s tests -p "test_*.py"
python -B -m unittest discover -s .trellis/scripts/tests -p "test_*.py"
python -B -m unittest discover -s templates/embedded-c-overlay/.trellis/scripts/tests -p "test_*.py"
git diff --check
```

发布收尾任务在生成正式版本资产后重复同一套真实安装与升级验证，并同步 README 的开发基线。
