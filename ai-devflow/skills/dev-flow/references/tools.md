# 找到工具并确认命令

1. 从已加载技能的实际 `SKILL.md` 路径定位目录。若所在目录为 `dev-flow`，取该目录。否则取其同级的 `dev-flow`。不要在用户项目中猜测脚本路径。
2. 以该目录下的 `scripts/devflow.py` 为工具。先核对安装来源和命令帮助，再传入目标项目的绝对路径。Windows PowerShell 示例中先给 `$flowDir` 和 `$projectRoot` 赋实际目录值。

```powershell
$cli = Join-Path $flowDir 'scripts/devflow.py'
python -B $cli --help
python -B $cli --project $projectRoot status --help
```

3. 在支持且已授权的场景下运行相应子命令。状态文件只允许指定的写入者更新。只读请求先审查工具行为，可能写文件时改用只读检查。无工具时依靠项目内的权威文档和实际文件核查，报告自动检查缺口。
4. 不把任务文本拼入待执行命令，不以执行脚本代替对用户意图和授权的判断。文件被覆盖、版本变更或运行目标变化时复核影响。

## 可复核的任务流

下表为 `python -B $cli --project $projectRoot` 之后的子命令示例。先核对目标项目实际文件、批准的计划及证据，再选择当前步骤。不要整段顺序执行。项目未接入时使用既有记录，不能因只读状态查询失败而自动初始化。

| 时机 | 子命令示例 | 解释 |
|---|---|---|
| 首次建立任务表 | `init --level standard` | 写项目文件，先核对影响路径 |
| 录入获准任务 | `add T02 "保存失败保留输入" --scope src/editor --scope tests/editor --requirement REQ-4 --accept "AC-3 失败时保留原文" --after T01` | 相对路径明确修改边界，前置项必须已登记 |
| 只读检查 | `validate-tasks`、`ready --slots 2` | 复核依赖和证据，再看并发建议。就绪建议不代表授权 |
| 领取 | `move T02 in-progress --agent developer` | 指定唯一写入者 |
| 提交待审 | `move T02 review` | 不等于 Git 提交 |
| 审查通过进入测试 | `move T02 testing --review-result PASS --note "见 reports/T02-review.md"` | 记录实际审查依据 |
| 验收通过 | `move T02 done --test-result PASS --evidence reports/T02-qa.md` | 核实报告内容和关联版本。文件存在本身不能证明验收通过 |
| 暂停相关任务 | `move T02 waiting-approval --note "需确认新增测试入口"` | 在允许的状态下执行。批准后核对范围，回到 ready 再领取 |
| 交接 | `checkpoint --next "复验编辑器重新打开后的行为"` | 写入本地状态，不能记录秘密 |
| 恢复前 | `resume-check` | 只读，出现 DRIFT 必须核对变化。MATCH 仍需要检查快照排除项与授权 |

`route` 是关键词建议，`gate` 是静态判断。两者都不运行任务，不能独立认定用户已批准。`progress` 会重建摘要，`status` 只读取状态。查询进度时不要调用写入命令。

审查结论必须是 PASS 或 PASS_WITH_NOTES 才能进入测试，验收明确 PASS 才能完成。审查退回时用 move T02 in-progress --agent developer，阻塞时用 move T02 blocked --note "说明未通过的检查"。复审需重新提供结论。工具检查枚举值、报告文件与摘要，执行者须对照实际结论，禁止用示例值代签。
