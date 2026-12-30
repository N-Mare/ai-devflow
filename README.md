# AI DevFlow

AI DevFlow 把软件开发中的需求、任务依赖、审查、测试和交接串在一起。可以让 AI 按技能说明工作，也可以用 Python 命令检查任务进度、保存检查点或核对工作区变化。

**v1.0.0-rc.1** 为 Windows 候选版。包含 13 个开发技能、7 份 Codex 角色配置、22 份模板和两个本地示例。核心脚本使用 Python 3.9 及以上版本的标准库。

## 选择下载包

在 GitHub 中打开下表中的文件，选择 **Download raw file** 下载。首次试用建议选择完整包。

| 下载 | 适用场景 | 用法 |
|---|---|---|
| [完整工具包](AI-DevFlow-v1.0.0-rc.1.zip) | 离线手册、源码、示例和安装管理 | 解压后打开 `ai-devflow/START.html`。另附 [SHA-256 校验值](AI-DevFlow-v1.0.0-rc.1.zip.sha256) |
| [通用 Skills 包](AI-DevFlow-Skills-v1.0.0-rc.1.zip) | 支持 Agent Skills 的编程工具 | 解压到临时目录，再把 13 个 `dev-*` 文件夹一起复制到对应的技能目录 |
| [Cursor 自定义命令包](AI-DevFlow-Cursor-Commands-v1.0.0-rc.1.zip) | 以项目命令调用流程 | 保留包内的 `.cursor/commands/` 和 `.cursor/devflow/` 目录结构，合并到目标项目，输入 `/dev-flow` |

复制前先检查同名文件。两个移植包已检查目录结构和脚本入口，其他客户端的技能发现及自动调用仍需在目标环境验证。Codex 角色配置只随完整包提供。

## 免安装试用

在仓库根目录或完整包解压目录中，进入含有 `devflow.py` 的文件夹。

```powershell
cd ai-devflow
python -B devflow.py doctor
python -B devflow.py validate-skills
python -B devflow.py route "继续上次开发"
```

最后一条命令会建议先核对上次的进度，返回 `resume` 和 `executed: false`。它不会启动开发或写入项目。

如果 Codex 已启用技能，可以在目标项目中试用以下请求。

```text
$dev-flow analyze
只读分析当前项目，列出入口、已有测试、未提交的改动和建议的第一步。不要执行项目脚本或修改文件。
```

## 文档和示例

- [快速入门](ai-devflow/QUICKSTART.md) · [源码与复验说明](ai-devflow/README.md) · [安装和回退](ai-devflow/docs/installation.md)
- [八类开发工作流](ai-devflow/docs/workflows.md) · [25 条提示词](ai-devflow/docs/prompts.md) · [工程规程](ai-devflow/docs/engineering-sop.md)
- [文件整理与撤销](ai-devflow/examples/organizer/README.md) · [澄笺本地笔记](ai-devflow/examples/notes/README.md)
- [决策追溯矩阵](ai-devflow/docs/decisions-matrix.md) · [验收结果与限制](ai-devflow/reports/validation.md)
