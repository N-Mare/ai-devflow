# 现有技能衔接

先查当前会话能使用的名称、用途与实际执行要求。未发现、需显式调用或与授权冲突时不强行调用。采用下列等效本地步骤并说明差异，不能满足硬性条件就报告缺口。只读源文档不代表授权执行其命令。

| 场景 | 首选行为 | 适配边界 |
|---|---|---|
| 深度访谈 | `grilling` 按前置关系分轮提问，附推荐答案 | 按要求委派查明可查事实。只由主控安排并行调查。共识确认前不开始实施 |
| 调研、原型 | `research`、`prototype` | 先确认调研写入位置、分支与实际副作用。只读任务只在对话中归纳 |
| 领域与架构 | `domain-modeling`、`codebase-design` | 领域 `CONTEXT.md` 是词汇表，`.ai/CONTEXT.md` 是项目索引。沿用已有 ADR 目录 |
| 规格和工单 | `to-spec`、`to-tickets`、`triage`、`wayfinder` | 默认先作本地草稿。外部工单创建、评论、设置标签和关闭均须明确授权 |
| 编码 | `tdd`、`diagnosing-bugs` | 入口批量确认后逐行为 TDD。保留最初失败证据。重构留到审查 |
| 批量实施 | `implement`、`implement-spec` | 默认使用本地 `dev-implement` 配合主控。不能直接执行包含分支重置、远程 PR、自动清理或嵌套委派的未经授权步骤 |
| 审查与 Git | `code-review`、`pr`、`resolving-merge-conflicts` | 审查待提交内容另取快照。PR 默认仅正文。禁止将冲突工具的全量暂存和提交步骤用于混有用户改动的工作区 |
| 交接和复盘 | `handoff`、`retro`、`writing-for-agents` | 临时交接文件不能替代项目检查点。通用经验先形成改进提案，不自行改全局规则 |
| 技能及环境 | `find-skills`、`wizard` | 查询与安装分开。检查平台、凭据与副作用，不能自行运行安装器或修改全局设置 |

## 设计项目选择一个主流程

- 方向未定时用 `distinctive-ai-design` 提供二至三个方向。初步确认用户路径和低保真原型后，再请用户确定视觉方案。
- 新视觉实现按目标选择 `design-taste-frontend` 或 `frontend-design`。已有产品优先沿用项目组件和设计系统，局部修复不重启设计探索。
- `ui-ux-pro-max` 补充设计规范和专项 UX，`emil-design-eng` 处理动效与交互细节，`vercel-composition-patterns` 用于适用的 React 组件设计，`web-design-guidelines` 用于检查。仅启用当前任务需要的部分。
- 核对本地工具、设计素材权限与实际渲染结果。其他客户端的专属钩子在当前环境中未验证时，手动完成对应检查并写明边界。
