# 个人安装预览 · 未执行

2026-12-30 按本机默认用户目录运行 `python -B devflow.py preview --scope user`。结果为 `PREVIEW`，已管理文件 0，检测到同名冲突 0，替换 0，删除 0。**本次没有安装到个人目录。**

## 将新增哪些内容

| 位置 | 内容 | 影响 |
|---|---|---|
| `~/.agents/skills/dev-*/` | 13 个技能目录，含 13 份入口、22 个模板、4 份参考资料和 4 个脚本 | 新增 43 个文件 |
| `~/.codex/agents/` | product-manager、architect、designer、developer、reviewer、qa-engineer、devops | 新增 7 个 TOML 文件 |
| `~/.codex/devflow-state/` | 安装清单与快照 | 首次安装另写 1 份清单、1 份空安装前快照清单。写入时临时使用锁和中断日志 |
| `~/.codex/AGENTS.md` | 当前为空 | 保留原文件，差异为 0 行 |
| `~/.codex/config.toml` | 当前文件可解析，未发现同名角色配置 | 保留原文件，差异为 0 行 |

50 个载荷文件的相对路径和目标 SHA-256 列在[逐文件差异](install-files.json)，不含用户目录、私有配置值或可直接复用的确认参数。状态与快照目录独立于这 50 个文件。

## 与已有配置的关系

检查了个人 `.agents/skills` 与 `.codex/skills` 下的现有入口和新名称，未发现同名技能，目标角色目录尚未创建。保留已有访谈、设计、TDD、故障排查与代码审查等技能。存在用途相近的入口时，优先显式指定 `$dev-flow` 或相应专用技能，具体分工见[现有技能衔接](../skills/dev-flow/references/compatibility.md)。

保留模型、账号、凭据、权限及所有第三方设置。默认方案无需合并全局指令。[可选规则草案](../config/AGENTS.md.template)单独提供。若未来要合并，先比较当时内容，展示差异、获得针对该项的批准并备份原件。工具包管理器不会自行写入这两个全局配置文件。

## 备份与回退

安装在用户明确批准后才执行。届时须用同一版本和目标重新预览。管理器先检查同名冲突和受管文件摘要，再保存本次操作前的受管快照。发生中断用 `preview --operation recover --scope user` 查看差异。需要恢复到某次快照时用 `preview --operation rollback --snapshot 编号 --scope user`。卸载保留用户改动、未受管内容和恢复记录。详见[安装与恢复](../docs/installation.md)。

当前环境仅完成个人级预览。隔离项目通过了安装、验证、卸载及回退，不保证所有个人环境的自动触发行为。
