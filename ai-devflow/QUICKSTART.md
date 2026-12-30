# 快速入门

解压完整文件夹，双击 `START.html`。按 `/` 搜索，例如输入 `Q37` 查看依赖审批，输入 `P22` 复制恢复提示词。手册不需要联网。若已在源码目录，可直接打开。

## 第一步　只读试用

在含 `devflow.py` 的目录打开 PowerShell，逐条运行。

```powershell
python -B devflow.py doctor
python -B devflow.py route "继续上次开发"
python -B devflow.py validate-skills
```

第一条显示 Python 和工具是否可找到。第二条应显示 `resume` 和 `executed: false`。第三条应报告 13 个技能与 7 个角色。PowerShell 7 也可用 `./DevFlow.ps1 doctor`。若当前脚本策略限制 PowerShell，直接用 Python 入口，保留原策略。

## 第二步　用自己的项目做只读分析

在目标项目中打开 Codex，把下文里的方括号替换成解压目录的绝对路径。这一步不用安装技能。

```text
请先读「[工具包根目录]/skills/dev-flow/SKILL.md」，按 analyze 模式只读接管当前项目。
列出入口、测试、现有修改和最小验证步骤。不要运行项目脚本，不生成文件、不改 Git、不安装依赖。
```

若项目已启用技能，可以直接用 `$dev-flow analyze`。想看完整示例时阅读[提示词库](docs/prompts.md)。

## 第三步　在临时目录练习交接

下面的命令仅对新建的空白练习目录写入。可在同一 PowerShell 窗口逐条运行。

```powershell
$demo = New-Item -ItemType Directory -Path (Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString()))
$path = $demo.FullName
python -B devflow.py --project $path init --level lite --name "我的练习"
python -B devflow.py --project $path add T01 "保留失败草稿" --scope editor --requirement REQ-1 --accept "保存失败时输入仍在"
python -B devflow.py --project $path ready
python -B devflow.py --project $path checkpoint --next "检查编辑器的测试入口"
python -B devflow.py --project $path resume-check
$path
```

`ready` 应列出 T01，`resume-check` 应返回 `MATCH`。在练习目录里手工新建一份非空的 `note.txt`，再运行最后的恢复检查，应出现 `DRIFT` 和文件名。检查不会回写或抹去该文件。练习目录保留供查看。

## 下一步

- 想看实际界面，可在工具包根目录运行 `python -B examples/notes/app.py --port 0`，打开终端打印的本机地址，使用合成数据。按 Ctrl+C 停止。详见[笔记示例](examples/notes/README.md)。
- 想对任务进行审查、测试和验收，先读[任务命令](skills/dev-flow/references/tools.md)。验收前请核对实际报告，不能为推进状态直接填通过。
- 想让 Codex 自动发现技能，先查看[本机变更预览](reports/install-preview.md)和[安装说明](docs/installation.md)。当前交付尚未改动个人配置。
