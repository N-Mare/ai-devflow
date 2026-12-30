# 安装、升级与恢复

命令以工具包根目录为工作目录。运行时需要 Python 3.9+，不需要访问外网。请保留完整工具包，用其根目录的 `devflow.py` 管理安装。安装后单个技能目录中的脚本只用于工程流程。

## 先选择范围

| 范围 | 如何指定 | 目标与记录 |
|---|---|---|
| 免安装 | 直接读取技能文件和调用根目录脚本 | 不写入个人技能库 |
| 项目级 | `--project` 放在子命令前，默认范围为 project | 目标项目的 `.agents/skills/`、`.codex/agents/` 和 `.devflow-managed/` |
| 个人级 | 子命令后加 `--scope user` | 用户主目录的 `.agents/skills/`、`.codex/agents/` 和 `.codex/devflow-state/` |

安装只管理指定的技能、角色、清单和备份。不会自动执行项目 `init`，也不修改 `AGENTS.md`、`config.toml` 或 Git 设置。项目安装会在项目内产生文件，提交前逐项检查，保留本地快照在版本控制之外。避免在两个范围同时启用同一份技能。

## 预览项目安装

把路径换成现有、可写、已核实的项目目录。默认当前目录可能是工具包本身，请显式传入目标。

```powershell
$project = 'D:\path\to\project'
python -B devflow.py --project $project preview
```

检查 `target`、`state_dir`、`changes`、`conflicts` 和 `config_edits`。遇到 `CONFLICT` 保留原件，先确认重复技能、同名角色或受管文件的手改。`fingerprint` 绑定本次操作、目标与内容，用于发现预览后发生的变化。指纹不代表人已批准。

在明确同意本次实际变更后，才使用刚才输出的完整指纹。下面两行仅示范项目级操作。

```powershell
python -B devflow.py --project $project install --confirm <本次预览的指纹>
python -B devflow.py --project $project verify
```

把带尖括号的整段替换为指纹。`VERIFIED` 表示受管文件与当前工具包相符。再在目标项目新会话中检查 `$dev-flow` 是否可见，试用只读分析。记录安装返回的 `snapshot` 编号。文件校验与宿主实际发现需分别核实。

## 个人安装的明确边界

`python -B devflow.py preview --scope user` 仅做预览。检查个人级目标、已有技能、角色别名、配置指令和备份目录。自定义 `CODEX_HOME` 指向其他目录时，本版会停止操作。本次只预览。若未来单独批准个人安装，在同一包内重新预览，按上面的流程把范围参数放在每个子命令后，例如 `install --scope user --confirm <本次预览的指纹>`，核查用 `verify --scope user`。不用项目指纹执行个人安装。

## 后续管理

始终先执行同范围的 `preview --operation 动作`。核对清单和本次授权后执行相同动作，并在最后加 `--confirm` 和刚得到的完整指纹。

| 动作 | 影响与检查 |
|---|---|
| `backup` | 给受管且未改动的文件生成快照，保存输出的编号。自定义文件需另行保管 |
| `update` | 使用新版工具包运行，检查新增、替换、移除明细。应用前保留旧版本快照 |
| `rollback` | 预览和执行均加 `--snapshot 编号`。恢复到该快照内容，使用对应版本工具包复核 |
| `uninstall` | 移除受管且未改动的内容，保留独立文件、空目录、清单和快照供回退。不会移除初始化生成的工程资料 |
| `recover` | 仅用于存在 `pending.json` 的未完成操作，对照中断前快照和当前文件，回到该次操作之前 |

每次实际变更保留操作前快照。首次安装前没有受管内容，因此回到首个安装快照会移除新安装的内容。卸载后 `verify` 返回未安装属于预期。要恢复刚卸载的版本，选择**卸载操作返回的**快照。若文件已有用户修改，先保留差异，不能强制覆盖。

## 发生中断时

检查是否仍有写入进程。若进程被强制终止并留下 `writer.lock`，先核实其中的 PID、实际命令与当前写入活动。确认无人占用且经授权后，把残留锁另存到受管目录之外，保留日志和快照。不要盲目删除锁。若存在 `pending.json`，先预览 `recover` 并核实差异。若没有中断日志，先用 `verify` 和快照判断现状。详见[排查方法](troubleshooting.md)。
