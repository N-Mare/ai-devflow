# AI DevFlow 软件开发工具包

**v1.0.0-rc.1　Windows 候选版**　把一句软件需求逐步落实为能核对的任务、代码、验收记录和交接材料。由 Codex 等宿主理解需求、编写和审查代码，本地脚本负责状态、依赖、校验和安装。打开 [START.html](START.html) 即可离线浏览，另有[快速入门](QUICKSTART.md)。

## 按需要开始

| 现在要做什么 | 从哪里开始 |
|---|---|
| 了解一个已有项目，先不改代码 | [工作流 W02](docs/workflows.md#w02) 和 [提示词 01](docs/prompts.md) |
| 从想法做新工具 | [工作流 W01](docs/workflows.md#w01) 和 [操作规程](docs/engineering-sop.md) |
| 验收保存、撤销或异常行为 | [工程入门](docs/handbook.md)、[澄笺笔记](examples/notes/README.md)、[归档与撤销](examples/organizer/README.md) |
| 查找某条设计决定 | [Q1 至 Q223](docs/decisions-matrix.md) |
| 启用、升级、回退或卸载 | [安装与恢复](docs/installation.md)、[安装预览](reports/install-preview.md) |
| 判断当前版本的适用范围 | [验收报告](reports/validation.md)、[故障排查](docs/troubleshooting.md)、[版本记录](CHANGELOG.md) |

## 工程地图

- [统一入口](skills/dev-flow/SKILL.md)和同级 12 个专用技能负责需求、初始化、架构、计划、开发、审查、QA、Git、发布、维护、交接和进度。八种模式与四种工作流等级可组合。
- [角色目录](agents/)定义产品、架构、设计、开发、审查、QA 与运维职责。角色是职责说明，实际并发和权限由当前宿主控制。
- [共享规则](skills/dev-flow/references/)和[22 份模板](skills/dev-flow/assets/templates/)随主技能一起安装。项目规则由 `init` 按需生成。[全局规则草案](config/AGENTS.md.template)仅供比对，不自动合并。
- [Python 入口](devflow.py)与 [PowerShell 入口](DevFlow.ps1)共用[核心脚本](skills/dev-flow/scripts/)。核心使用 Python 3.9+ 标准库。`route` 返回建议，`gate` 返回审批分类，二者都不执行请求。
- [命令说明](skills/dev-flow/references/tools.md)列出如何登记、领取、审查、验收、暂停和检查现场。项目状态保存在 `docs/plans/state/tasks.json`，本地交接保存在 `.ai/`。
- `reports/` 保存本次验证摘要、脱敏日志和逐文件安装差异。交付物不含「拾页」源码、账号或真实运行数据。

## 本地复验与维护

在包含 `devflow.py` 的目录运行。下列测试创建临时工作区，笔记测试使用本机环回 HTTP 服务。最后一条在两个临时目录中试装随包技能并验证任务依赖和暂停恢复。

```powershell
python -B devflow.py validate-skills
python -B -m unittest discover -s tests -v
python -B -m unittest discover -s examples/organizer -v
python -B -m unittest discover -s examples/notes -v
python -B tools/exercise.py
```

技能和角色源码在 `skills/`、`agents/`，共享资源只有一份。变更后运行上述检查，另用已有 YAML/TOML 解析器和技能验证器复核。脚本结构检查不能替代宿主发现和实际任务测试。

离线手册由 `tools/manual/build.py` 合并文档与静态界面生成。重建需要已有 Mistune 0.8.4，阅读、运行核心、打包均不需要。可选的浏览器用例需要已有 Node、Playwright 与 Edge。不要为复验隐式下载依赖。

`python -B tools/package.py` 按受控目录清单创建带 `ai-devflow/` 根目录的 ZIP 和 SHA-256 校验文件，输出到上一级目录。只对已复核的干净交付树打包。修改内容后重新生成验证记录并复验。
