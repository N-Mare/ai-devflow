# 223 项设计决策追溯矩阵

本表用于查找**约定的责任归属**。每一行先指向对应的操作规程，右栏提供执行入口或配套资料。技能承担流程指导，配置定义角色，脚本只实现可确定执行的部分。此表不代表 223 项均已自动执行、全部通过，或已获外部操作授权。实际执行证据和限制请以随包验证报告为准。

- 选项栏沿用访谈编号。括号表示推荐的默认或第一版选择，组合选项保留补充条件。
- 右栏中的小写函数名指向相关脚本。比如 `gate` 只是静态分类，`ready` 只建议可并行任务，`validate` 不读取并判断业务语义。实际授权、验收与范围判断仍需要人和执行者核对。
- Q37、Q40、Q136 共同约束依赖安装。Q220 采用最后一次明确的补充选择。Q223 将实际全局安装留待单独批准。
- 若改动已确认的决定，保留原项、变更原因、替代决定和复验依据。避免用过期记录恢复旧权限。


## 01 目标与交付

| 决策 | 选项 | 采用规则 | 规程 | 对应入口或资料 |
|---|---|---|---|---|
| Q1 | E | 以 AI Agent 自动化管理软件开发 | [S01](engineering-sop.md#s01) | [dev-flow](../skills/dev-flow/SKILL.md) |
| Q2 | B | 面向能读部分代码的负责人，用中文行为示例和证据解释 | [S01](engineering-sop.md#s01) | [dev-flow](../skills/dev-flow/SKILL.md) |
| Q3 | G | 覆盖不同软件类型和生命周期 | [S01](engineering-sop.md#s01) | [dev-flow](../skills/dev-flow/SKILL.md) |
| Q4 | F | 同时交付工程知识、SOP、文档模板、提示词、Skills 与集成体系 | [S01](engineering-sop.md#s01) | [知识手册](handbook.md) |

## 02 自动化与分工

| 决策 | 选项 | 采用规则 | 规程 | 对应入口或资料 |
|---|---|---|---|---|
| Q5 | B+D | 优先支持一个人调度多个 Agent，保留团队分工 | [S02](engineering-sop.md#s02) | [dev-flow](../skills/dev-flow/SKILL.md) |
| Q6 | L4 | 已批准范围内自主执行，关键决定及最终验收交还负责人 | [S02](engineering-sop.md#s02) | [dev-flow](../skills/dev-flow/SKILL.md) |
| Q7 | C | 按任务复杂性在直接执行、技能和多 Agent 间切换 | [S02](engineering-sop.md#s02) | [dev-flow](../skills/dev-flow/SKILL.md) |
| Q8 | E(C) | 依项目调整质量强度，默认商业级 | [S02](engineering-sop.md#s02) | [dev-flow](../skills/dev-flow/SKILL.md) |
| Q9 | ABCFHI+J | 确认需求、原型、视觉、计划、验收和上线，遇重大风险或歧义追加确认 | [S02](engineering-sop.md#s02) | [dev-flow](../skills/dev-flow/SKILL.md) |
| Q10 | I | 覆盖新建、接管、功能、排错、重构、性能、审查与维护 | [S02](engineering-sop.md#s02) | [工作流](workflows.md) |
| Q11 | B | 以 Codex 为主，跨工具保留通用工程材料 | [S02](engineering-sop.md#s02) | [dev-flow](../skills/dev-flow/SKILL.md) |

## 03 需求

| 决策 | 选项 | 采用规则 | 规程 | 对应入口或资料 |
|---|---|---|---|---|
| Q12 | D | 先查已有事实，按决策依赖分轮提问 | [S03](engineering-sop.md#s03) | [dev-requirements](../skills/dev-requirements/SKILL.md) |
| Q13 | D | 从用户价值、成本、可行性等方面主动质疑并建议替代 | [S03](engineering-sop.md#s03) | [dev-requirements](../skills/dev-requirements/SKILL.md) |
| Q14 | D | 按项目风险与不确定性决定调研深度 | [S03](engineering-sop.md#s03) | [dev-requirements](../skills/dev-requirements/SKILL.md) |
| Q15 | D+C | 制定路线图，按最小可用范围分版本交付 | [S03](engineering-sop.md#s03) | [dev-requirements](../skills/dev-requirements/SKILL.md) |
| Q16 | D | 面向人和实施者分层组织需求规格 | [S03](engineering-sop.md#s03) | [dev-requirements](../skills/dev-requirements/SKILL.md) |
| Q17 | D | 从验收场景追溯到测试及任务 | [S03](engineering-sop.md#s03) | [dev-requirements](../skills/dev-requirements/SKILL.md) |
| Q18 | D | 微小变更局部验证，重大变更分析影响并重新批准 | [S03](engineering-sop.md#s03) | [dev-requirements](../skills/dev-requirements/SKILL.md) |
| Q19 | D | 先查漏审查，按复杂度增加独立复核，用户确认后转入设计 | [S03](engineering-sop.md#s03) | [dev-requirements](../skills/dev-requirements/SKILL.md) |

## 04 产品与体验

| 决策 | 选项 | 采用规则 | 规程 | 对应入口或资料 |
|---|---|---|---|---|
| Q20 | D | 按类型、场景和复杂度选择交互设计路径 | [S04](engineering-sop.md#s04) | [designer](../agents/designer.toml) |
| Q21 | D | 先分析目标、信息层级与用户路径 | [S04](engineering-sop.md#s04) | [designer](../agents/designer.toml) |
| Q22 | E | 从流程到线框再到可交互原型，按阶段选形式 | [S04](engineering-sop.md#s04) | [designer](../agents/designer.toml) |
| Q23 | E+D | 按用户、品牌和场景探索新方向，已有项目保持一致 | [S04](engineering-sop.md#s04) | [designer](../agents/designer.toml) |
| Q24 | D | 按需沉淀设计变量、组件、交互模式与规范 | [S04](engineering-sop.md#s04) | [designer](../agents/designer.toml) |
| Q25 | D | 用设计参考、适用技能和真实渲染审查视觉质量 | [S04](engineering-sop.md#s04) | [designer](../agents/designer.toml) |
| Q26 | D | 将适用界面状态关联到测试 | [S04](engineering-sop.md#s04) | [dev-qa](../skills/dev-qa/SKILL.md) |
| Q27 | D | 实际渲染、操作、可访问性与响应式检查后有限复验 | [S04](engineering-sop.md#s04) | [dev-qa](../skills/dev-qa/SKILL.md) |
| Q28 | D | 按质量决定原型复用或重建，保持设计和代码同步 | [S04](engineering-sop.md#s04) | [designer](../agents/designer.toml) |

## 05 技术架构

| 决策 | 选项 | 采用规则 | 规程 | 对应入口或资料 |
|---|---|---|---|---|
| Q29 | E+D | 从默认技术候选出发综合评估，先满足硬性约束 | [S05](engineering-sop.md#s05) | [dev-architecture](../skills/dev-architecture/SKILL.md) |
| Q30 | D | 优先成熟技术，重大新技术先做实验 | [S05](engineering-sop.md#s05) | [dev-architecture](../skills/dev-architecture/SKILL.md) |
| Q31 | E+D | 选最简单适用架构，按规模渐进演进 | [S05](engineering-sop.md#s05) | [dev-architecture](../skills/dev-architecture/SKILL.md) |
| Q32 | D | 采用适用的工程设计原则，新增抽象需要实际收益 | [S05](engineering-sop.md#s05) | [dev-architecture](../skills/dev-architecture/SKILL.md) |
| Q33 | D | 业务模块为主，记录入口、测试和依赖边界 | [S05](engineering-sop.md#s05) | [dev-architecture](../skills/dev-architecture/SKILL.md) |
| Q34 | D | 按业务复杂度决定领域建模深度 | [S05](engineering-sop.md#s05) | [dev-architecture](../skills/dev-architecture/SKILL.md) |
| Q35 | D | 核心模型与接口契约先行，受控演进 | [S05](engineering-sop.md#s05) | [dev-architecture](../skills/dev-architecture/SKILL.md) |
| Q36 | D | 按不确定性开展资料核验与隔离技术验证 | [S05](engineering-sop.md#s05) | [dev-architecture](../skills/dev-architecture/SKILL.md) |
| Q37 | D+B+C | 复用现有能力并分级评估，每次安装依赖均须明确批准 | [S05](engineering-sop.md#s05) | [dev-architecture](../skills/dev-architecture/SKILL.md) · [gate](../skills/dev-flow/scripts/devflow.py) |
| Q38 | D | ADR 记录原因、代价和替代关系，适用约束纳入自动检查 | [S05](engineering-sop.md#s05) | [dev-architecture](../skills/dev-architecture/SKILL.md) |
| Q39 | D | 架构自审、按需独立审查、自动约束与重大决策确认 | [S05](engineering-sop.md#s05) | [dev-architecture](../skills/dev-architecture/SKILL.md) |

## 06 初始化与接管

| 决策 | 选项 | 采用规则 | 规程 | 对应入口或资料 |
|---|---|---|---|---|
| Q40 | D+B | 可批量审批明确列出的本次安装，升级、重装、还原及全局工具亦需审批 | [S06](engineering-sop.md#s06) | [dev-init](../skills/dev-init/SKILL.md) · [gate](../skills/dev-flow/scripts/devflow.py) |
| Q41 | D | 模板与脚手架按需组合，初始化前检查安装副作用 | [S06](engineering-sop.md#s06) | [dev-init](../skills/dev-init/SKILL.md) · [init](../skills/dev-flow/scripts/flowstate.py) |
| Q42 | D | 先只读诊断已有项目，再按任务深度探索 | [S06](engineering-sop.md#s06) | [dev-init](../skills/dev-init/SKILL.md) · [preflight](../skills/dev-flow/scripts/flowstate.py) |
| Q43 | D | 统一工程管理职责，保留技术栈适用结构 | [S06](engineering-sop.md#s06) | [dev-init](../skills/dev-init/SKILL.md) · [init](../skills/dev-flow/scripts/flowstate.py) |
| Q44 | D | 指令按全局、项目和模块分层 | [S06](engineering-sop.md#s06) | [dev-init](../skills/dev-init/SKILL.md) |
| Q45 | D | 按运行时选择可复现的隔离环境 | [S06](engineering-sop.md#s06) | [dev-init](../skills/dev-init/SKILL.md) |
| Q46 | D | 机械规范用工具检查，判断性规范交由审查 | [S06](engineering-sop.md#s06) | [dev-init](../skills/dev-init/SKILL.md) |
| Q47 | D | 环境配置分离、启动验证，敏感值不入库 | [S06](engineering-sop.md#s06) | [dev-init](../skills/dev-init/SKILL.md) |
| Q48 | D | 统一命令用途，按项目记录具体实现 | [S06](engineering-sop.md#s06) | [dev-init](../skills/dev-init/SKILL.md) |
| Q49 | D | 先建质量基线，区分历史欠账与新问题 | [S06](engineering-sop.md#s06) | [dev-init](../skills/dev-init/SKILL.md) |
| Q50 | D | 分别检查新项目可运行性与接管项目的安全基线 | [S06](engineering-sop.md#s06) | [dev-init](../skills/dev-init/SKILL.md) |

## 07 计划与追踪

| 决策 | 选项 | 采用规则 | 规程 | 对应入口或资料 |
|---|---|---|---|---|
| Q51 | D+C | 保留全局路线图，滚动细化近期里程碑 | [S07](engineering-sop.md#s07) | [dev-plan](../skills/dev-plan/SKILL.md) |
| Q52 | D | 优先纵向功能拆分，单列跨模块技术依赖 | [S07](engineering-sop.md#s07) | [dev-plan](../skills/dev-plan/SKILL.md) |
| Q53 | D | 任务目标单一、范围明确、可单独验收和回退 | [S07](engineering-sop.md#s07) | [dev-plan](../skills/dev-plan/SKILL.md) |
| Q54 | D | 统一任务规格，关联需求、约束与证据 | [S07](engineering-sop.md#s07) | [dev-plan](../skills/dev-plan/SKILL.md) · [validate](../skills/dev-flow/scripts/flowstate.py) |
| Q55 | D | 显式建立前置关系，识别循环、可执行任务和阻塞 | [S07](engineering-sop.md#s07) | [dev-plan](../skills/dev-plan/SKILL.md) · [validate](../skills/dev-flow/scripts/flowstate.py) |
| Q56 | D | 综合价值、依赖、风险、成本和指定优先级排序 | [S07](engineering-sop.md#s07) | [dev-plan](../skills/dev-plan/SKILL.md) · [ready](../skills/dev-flow/scripts/flowstate.py) |
| Q57 | D | 按依赖、写入边界和资源动态并发 | [S07](engineering-sop.md#s07) | [dev-plan](../skills/dev-plan/SKILL.md) · [ready](../skills/dev-flow/scripts/flowstate.py) |
| Q58 | D | 持久化任务状态，分开展示任务数和工作量 | [S07](engineering-sop.md#s07) | [dev-status](../skills/dev-status/SKILL.md) · [progress](../skills/dev-flow/scripts/flowstate.py) |
| Q59 | D | 结构化状态为依据，进度摘要按需生成 | [S07](engineering-sop.md#s07) | [dev-status](../skills/dev-status/SKILL.md) · [progress](../skills/dev-flow/scripts/flowstate.py) |
| Q60 | D | 分类诊断，限制无进展重试并升级 | [S07](engineering-sop.md#s07) | [dev-flow](../skills/dev-flow/SKILL.md) |
| Q61 | D | 保存检查点，恢复前比对实际工作区 | [S07](engineering-sop.md#s07) | [dev-context](../skills/dev-context/SKILL.md) · [checkpoint](../skills/dev-flow/scripts/flowstate.py) |
| Q62 | D | 计划内调整自主，目标和重大范围变化重新审批 | [S07](engineering-sop.md#s07) | [dev-plan](../skills/dev-plan/SKILL.md) |
| Q63 | D | 使用可开始与完成标准，证据不足不得标完成 | [S07](engineering-sop.md#s07) | [dev-plan](../skills/dev-plan/SKILL.md) · [validate](../skills/dev-flow/scripts/flowstate.py) |
| Q64 | D | 连续推进授权任务，人工检查点暂停相关工作 | [S07](engineering-sop.md#s07) | [dev-flow](../skills/dev-flow/SKILL.md) |

## 08 编码与 TDD

| 决策 | 选项 | 采用规则 | 规程 | 对应入口或资料 |
|---|---|---|---|---|
| Q65 | D | 默认测试先行，按任务采用合适验证 | [S08](engineering-sop.md#s08) | [dev-implement](../skills/dev-implement/SKILL.md) |
| Q66 | D | 计划阶段批量确认测试入口，新增或实质变化再确认 | [S08](engineering-sop.md#s08) | [dev-implement](../skills/dev-implement/SKILL.md) |
| Q67 | D | 逐个行为验证失败原因、最小实现、再验证 | [S08](engineering-sop.md#s08) | [dev-implement](../skills/dev-implement/SKILL.md) |
| Q68 | D | 优先公开接口、可观察行为及独立预期 | [S08](engineering-sop.md#s08) | [dev-implement](../skills/dev-implement/SKILL.md) |
| Q69 | D | 保护有效测试，调整须有证据，禁止削弱断言掩盖失败 | [S08](engineering-sop.md#s08) | [dev-review](../skills/dev-review/SKILL.md) |
| Q70 | D | 仅在适用边界模拟外部依赖，优先真实业务逻辑 | [S08](engineering-sop.md#s08) | [dev-implement](../skills/dev-implement/SKILL.md) |
| Q71 | D | 限定修改范围，超出任务时复评 | [S08](engineering-sop.md#s08) | [dev-implement](../skills/dev-implement/SKILL.md) |
| Q72 | D | 开发保留最小修改，审查阶段按风险重构 | [S08](engineering-sop.md#s08) | [dev-review](../skills/dev-review/SKILL.md) |
| Q73 | D | 复现、缩小范围、证伪假设、验证根因并补回归 | [S08](engineering-sop.md#s08) | [dev-implement](../skills/dev-implement/SKILL.md) |
| Q74 | D | 先保护遗留行为，再渐进改进 | [S08](engineering-sop.md#s08) | [dev-implement](../skills/dev-implement/SKILL.md) |
| Q75 | D | 优先清晰接口与可维护性，按实际收益抽象 | [S08](engineering-sop.md#s08) | [dev-implement](../skills/dev-implement/SKILL.md) |
| Q76 | D | 沿用项目风格，默认英文标识与中文关键说明 | [S08](engineering-sop.md#s08) | [dev-implement](../skills/dev-implement/SKILL.md) |
| Q77 | D | 按真实证据报告修改、验证和遗留项 | [S08](engineering-sop.md#s08) | [dev-implement](../skills/dev-implement/SKILL.md) |

## 09 Git 与版本控制

| 决策 | 选项 | 采用规则 | 规程 | 对应入口或资料 |
|---|---|---|---|---|
| Q78 | D | 新项目检查后可在本地初始化，防止嵌套仓库 | [S09](engineering-sop.md#s09) | [dev-git](../skills/dev-git/SKILL.md) |
| Q79 | E | 默认使用短期功能分支，尊重已有项目策略 | [S09](engineering-sop.md#s09) | [dev-git](../skills/dev-git/SKILL.md) |
| Q80 | D | 按并发与冲突风险隔离工作树 | [S09](engineering-sop.md#s09) | [dev-git](../skills/dev-git/SKILL.md) |
| Q81 | D | 保护用户未提交和未跟踪修改，必要时隔离 | [S09](engineering-sop.md#s09) | [dev-git](../skills/dev-git/SKILL.md) · [preflight](../skills/dev-flow/scripts/flowstate.py) |
| Q82 | D | 已批准任务通过质量检查后方可在任务分支本地提交 | [S09](engineering-sop.md#s09) | [dev-git](../skills/dev-git/SKILL.md) |
| Q83 | D | 规范提交类型、中文变更意图和需求任务引用 | [S09](engineering-sop.md#s09) | [dev-git](../skills/dev-git/SKILL.md) |
| Q84 | D | 默认逐次批准远程推送，限定授权需明确范围 | [S09](engineering-sop.md#s09) | [dev-git](../skills/dev-git/SKILL.md) · [gate](../skills/dev-flow/scripts/devflow.py) |
| Q85 | D | 本地生成 PR 草案，发布与对外审查请求须授权 | [S09](engineering-sop.md#s09) | [dev-git](../skills/dev-git/SKILL.md) |
| Q86 | D | 允许授权的本地集成，主分支及受保护目标需确认 | [S09](engineering-sop.md#s09) | [dev-git](../skills/dev-git/SKILL.md) |
| Q87 | D | 依据双方意图处理技术冲突，业务冲突升级 | [S09](engineering-sop.md#s09) | [dev-git](../skills/dev-git/SKILL.md) |
| Q88 | D | 只自主撤销可隔离的自身变更，高影响操作审批 | [S09](engineering-sop.md#s09) | [dev-git](../skills/dev-git/SKILL.md) |
| Q89 | D | 版本策略随项目选择，优先语义化版本 | [S09](engineering-sop.md#s09) | [dev-release](../skills/dev-release/SKILL.md) |
| Q90 | D | 根据任务、需求和验证形成版本记录，批准后发布 | [S09](engineering-sop.md#s09) | [dev-release](../skills/dev-release/SKILL.md) |
| Q91 | D | 清理前确认归属、集成状态、未保存修改与其他使用者 | [S09](engineering-sop.md#s09) | [dev-git](../skills/dev-git/SKILL.md) |

## 10 审查与重构

| 决策 | 选项 | 采用规则 | 规程 | 对应入口或资料 |
|---|---|---|---|---|
| Q92 | D | 自检后按风险安排独立审查 | [S10](engineering-sop.md#s10) | [dev-review](../skills/dev-review/SKILL.md) |
| Q93 | D | 保留工程规范与需求双维度，增补按需专项 | [S10](engineering-sop.md#s10) | [dev-review](../skills/dev-review/SKILL.md) |
| Q94 | D | 覆盖自检、提交前、集成、里程碑及发布 | [S10](engineering-sop.md#s10) | [dev-review](../skills/dev-review/SKILL.md) |
| Q95 | D | 审查基准随计划确认，覆盖任务实际差异 | [S10](engineering-sop.md#s10) | [dev-review](../skills/dev-review/SKILL.md) · [preflight](../skills/dev-flow/scripts/flowstate.py) |
| Q96 | D | S0 至 S4 分级，直接违反验收标准即阻塞 | [S10](engineering-sop.md#s10) | [dev-review](../skills/dev-review/SKILL.md) |
| Q97 | D | 结论附位置、条件、影响、证据和复验方法 | [S10](engineering-sop.md#s10) | [dev-review](../skills/dev-review/SKILL.md) |
| Q98 | D | 审查者只读，修复与复验职责分离 | [S10](engineering-sop.md#s10) | [dev-review](../skills/dev-review/SKILL.md) |
| Q99 | D | 依据用户意图、规则、实证与成本裁决争议 | [S10](engineering-sop.md#s10) | [dev-review](../skills/dev-review/SKILL.md) |
| Q100 | D | 普通三轮、复杂五轮，同一问题两轮无进展换方法 | [S10](engineering-sop.md#s10) | [dev-review](../skills/dev-review/SKILL.md) |
| Q101 | D | 按实际影响和收益处理代码异味 | [S10](engineering-sop.md#s10) | [dev-review](../skills/dev-review/SKILL.md) |
| Q102 | D | 局部整理自主，跨模块立项，重大架构变更确认 | [S10](engineering-sop.md#s10) | [dev-review](../skills/dev-review/SKILL.md) |
| Q103 | D | 按风险和收益维护技术债务清单 | [S10](engineering-sop.md#s10) | [dev-maintain](../skills/dev-maintain/SKILL.md) |
| Q104 | D | 按严重度、验收要求与证据给出审查结论 | [S10](engineering-sop.md#s10) | [dev-review](../skills/dev-review/SKILL.md) |

## 11 测试与验收

| 决策 | 选项 | 采用规则 | 规程 | 对应入口或资料 |
|---|---|---|---|---|
| Q105 | D | 动态组合单元、契约、集成、E2E 和人工验收 | [S11](engineering-sop.md#s11) | [dev-qa](../skills/dev-qa/SKILL.md) |
| Q106 | D | 依据原始需求独立设计 QA，按风险启用独立角色 | [S11](engineering-sop.md#s11) | [qa-engineer](../agents/qa-engineer.toml) |
| Q107 | D | 涉及用户可见运行行为要做实际运行验证 | [S11](engineering-sop.md#s11) | [dev-qa](../skills/dev-qa/SKILL.md) |
| Q108 | D | 按界面类型结合脚本、浏览器或控件操作和截图 | [S11](engineering-sop.md#s11) | [dev-qa](../skills/dev-qa/SKILL.md) |
| Q109 | D | 维护已确认的关键视觉基线，差异需有依据 | [S11](engineering-sop.md#s11) | [dev-qa](../skills/dev-qa/SKILL.md) |
| Q110 | D | 覆盖率按模块风险设目标，核心验收均需证据 | [S11](engineering-sop.md#s11) | [dev-qa](../skills/dev-qa/SKILL.md) |
| Q111 | D | 从异常与边界库挑选适用场景 | [S11](engineering-sop.md#s11) | [dev-qa](../skills/dev-qa/SKILL.md) |
| Q112 | D | 使用可复现数据与隔离环境，清理仅限测试范围 | [S11](engineering-sop.md#s11) | [dev-qa](../skills/dev-qa/SKILL.md) |
| Q113 | D | 小改动按影响回归，重要节点完整适用回归 | [S11](engineering-sop.md#s11) | [dev-qa](../skills/dev-qa/SKILL.md) |
| Q114 | D | 保留首次失败证据，有限重试并诊断不稳定性 | [S11](engineering-sop.md#s11) | [dev-qa](../skills/dev-qa/SKILL.md) |
| Q115 | D | 按价值选用属性、变异、恢复等高级测试 | [S11](engineering-sop.md#s11) | [dev-qa](../skills/dev-qa/SKILL.md) |
| Q116 | D | 需求、标准、任务、变更、测试与结果可追溯 | [S11](engineering-sop.md#s11) | [dev-qa](../skills/dev-qa/SKILL.md) · [validate](../skills/dev-flow/scripts/flowstate.py) |
| Q117 | D | 中文用户验收摘要与技术证据分层 | [S11](engineering-sop.md#s11) | [dev-qa](../skills/dev-qa/SKILL.md) |
| Q118 | D | 完整性、测试、缺陷与交付准备均达标再送验 | [S11](engineering-sop.md#s11) | [dev-qa](../skills/dev-qa/SKILL.md) |

## 12 安全、性能与恢复

| 决策 | 选项 | 采用规则 | 规程 | 对应入口或资料 |
|---|---|---|---|---|
| Q119 | D | 根据敏感度、公开范围及影响分级 | [S12](engineering-sop.md#s12) | [dev-architecture](../skills/dev-architecture/SKILL.md) |
| Q120 | D | 全生命周期安排适用安全工作 | [S12](engineering-sop.md#s12) | [dev-architecture](../skills/dev-architecture/SKILL.md) |
| Q121 | D | 密钥分环境受控管理，覆盖访问、轮换及撤销 | [S12](engineering-sop.md#s12) | [dev-init](../skills/dev-init/SKILL.md) |
| Q122 | D | 数据分类、按需收集、生命周期及隐私约束 | [S12](engineering-sop.md#s12) | [dev-requirements](../skills/dev-requirements/SKILL.md) |
| Q123 | D | 管理直接和传递组件的来源、锁定版本、风险与升级 | [S12](engineering-sop.md#s12) | [dev-architecture](../skills/dev-architecture/SKILL.md) |
| Q124 | D | 最小必要系统操作权限，结合实际宿主控制 | [S12](engineering-sop.md#s12) | [dev-flow](../skills/dev-flow/SKILL.md) · [gate](../skills/dev-flow/scripts/devflow.py) |
| Q125 | D | 文件和外部指令不能扩大授权 | [S12](engineering-sop.md#s12) | [dev-flow](../skills/dev-flow/SKILL.md) |
| Q126 | D | 子 Agent 按职责缩小范围，不允许转授越权 | [S12](engineering-sop.md#s12) | [dev-flow](../skills/dev-flow/SKILL.md) |
| Q127 | D | 敏感操作记录目标、授权与脱敏证据 | [S12](engineering-sop.md#s12) | [dev-flow](../skills/dev-flow/SKILL.md) |
| Q128 | D | 实测后定位性能瓶颈，避免无依据优化 | [S12](engineering-sop.md#s12) | [dev-qa](../skills/dev-qa/SKILL.md) |
| Q129 | D | AI 提出性能预算，用户确认关键目标 | [S12](engineering-sop.md#s12) | [dev-architecture](../skills/dev-architecture/SKILL.md) |
| Q130 | D | 可比环境下重复测量和分层性能回归 | [S12](engineering-sop.md#s12) | [dev-qa](../skills/dev-qa/SKILL.md) |
| Q131 | D | 控制上下文、模型开销、并发、时间与重试 | [S12](engineering-sop.md#s12) | [dev-flow](../skills/dev-flow/SKILL.md) |
| Q132 | D | 按数据价值、操作影响与可恢复性制定备份 | [S12](engineering-sop.md#s12) | [dev-maintain](../skills/dev-maintain/SKILL.md) |
| Q133 | D | 设定 RPO 与 RTO，在隔离位置实际恢复验证 | [S12](engineering-sop.md#s12) | [dev-maintain](../skills/dev-maintain/SKILL.md) |
| Q134 | D | 安全、性能、数据恢复能力共同决定发布条件 | [S12](engineering-sop.md#s12) | [dev-release](../skills/dev-release/SKILL.md) |

## 13 持续交付

| 决策 | 选项 | 采用规则 | 规程 | 对应入口或资料 |
|---|---|---|---|---|
| Q135 | D | 自动准备交付，正式发布人工确认 | [S13](engineering-sop.md#s13) | [dev-release](../skills/dev-release/SKILL.md) |
| Q136 | D | 每次 CI 安装单列或纳入本次批量审批，变更或重跑重新批准 | [S13](engineering-sop.md#s13) | [dev-release](../skills/dev-release/SKILL.md) · [gate](../skills/dev-flow/scripts/devflow.py) |
| Q137 | D | 开发、测试、预发布和生产按规模隔离 | [S13](engineering-sop.md#s13) | [dev-init](../skills/dev-init/SKILL.md) |
| Q138 | D | 通用工程命令加平台适配 | [S13](engineering-sop.md#s13) | [dev-release](../skills/dev-release/SKILL.md) |
| Q139 | D | 按软件类型选择构建与交付产物 | [S13](engineering-sop.md#s13) | [dev-release](../skills/dev-release/SKILL.md) |
| Q140 | D | 桌面应用按需生成安装包、便携版与操作说明 | [S13](engineering-sop.md#s13) | [dev-release](../skills/dev-release/SKILL.md) |
| Q141 | D | 按需求采用容器化，遵守依赖与资源审批 | [S13](engineering-sop.md#s13) | [dev-release](../skills/dev-release/SKILL.md) |
| Q142 | D | 产物可追溯，适用场景复用同一已验版本 | [S13](engineering-sop.md#s13) | [dev-release](../skills/dev-release/SKILL.md) |
| Q143 | D | 云与服务器按环境和风险分级授权 | [S13](engineering-sop.md#s13) | [devops](../agents/devops.toml) · [gate](../skills/dev-flow/scripts/devflow.py) |
| Q144 | D | 根据可用性、架构与风险选择发布策略 | [S13](engineering-sop.md#s13) | [dev-release](../skills/dev-release/SKILL.md) |
| Q145 | D | 发布前出具含验证、费用、迁移、恢复的审批单 | [S13](engineering-sop.md#s13) | [dev-release](../skills/dev-release/SKILL.md) |
| Q146 | D | 已确认的回滚预案仅在适用条件成立时执行 | [S13](engineering-sop.md#s13) | [dev-release](../skills/dev-release/SKILL.md) |
| Q147 | D | 核对运行版本并执行健康检查、冒烟验证与观察 | [S13](engineering-sop.md#s13) | [dev-release](../skills/dev-release/SKILL.md) |
| Q148 | D | 默认额外费用为零，新费用和扩大用量须授权 | [S13](engineering-sop.md#s13) | [dev-release](../skills/dev-release/SKILL.md) · [gate](../skills/dev-flow/scripts/devflow.py) |
| Q149 | D | 依交付对象组织程序、资料、声明及验证结果 | [S13](engineering-sop.md#s13) | [dev-release](../skills/dev-release/SKILL.md) |

## 14 运维与退役

| 决策 | 选项 | 采用规则 | 规程 | 对应入口或资料 |
|---|---|---|---|---|
| Q150 | D | 按项目分级监控，本地工具默认不外发遥测 | [S14](engineering-sop.md#s14) | [dev-maintain](../skills/dev-maintain/SKILL.md) |
| Q151 | D | 按需组合日志、指标、追踪和事件记录 | [S14](engineering-sop.md#s14) | [dev-maintain](../skills/dev-maintain/SKILL.md) |
| Q152 | D | 统一日志字段、等级、保留和脱敏规则 | [S14](engineering-sop.md#s14) | [dev-maintain](../skills/dev-maintain/SKILL.md) |
| Q153 | D | 运行事件分级，重复告警聚合，外部通知需授权 | [S14](engineering-sop.md#s14) | [dev-maintain](../skills/dev-maintain/SKILL.md) |
| Q154 | D | 自主隔离诊断修复，正式变更需授权 | [S14](engineering-sop.md#s14) | [dev-maintain](../skills/dev-maintain/SKILL.md) |
| Q155 | D | 故障手册含检查、恢复、审批及验证 | [S14](engineering-sop.md#s14) | [dev-maintain](../skills/dev-maintain/SKILL.md) |
| Q156 | D | 评估影响、复盘根因和漏测项，提出改进 | [S14](engineering-sop.md#s14) | [dev-maintain](../skills/dev-maintain/SKILL.md) |
| Q157 | D | 事件触发检查与按需周期维护，定时执行需配置 | [S14](engineering-sop.md#s14) | [dev-maintain](../skills/dev-maintain/SKILL.md) |
| Q158 | D | 跟踪风险，获批后隔离升级并回归 | [S14](engineering-sop.md#s14) | [dev-maintain](../skills/dev-maintain/SKILL.md) |
| Q159 | D | 授权反馈去重、分类、评估并由用户确认范围 | [S14](engineering-sop.md#s14) | [dev-maintain](../skills/dev-maintain/SKILL.md) |
| Q160 | D | 主动提出有依据的改进并列出验证方式 | [S14](engineering-sop.md#s14) | [dev-maintain](../skills/dev-maintain/SKILL.md) |
| Q161 | D | 按风险和价值安排紧急、维护、功能和实验迭代 | [S14](engineering-sop.md#s14) | [dev-maintain](../skills/dev-maintain/SKILL.md) |
| Q162 | D | 知识、案例、决策与复盘通过索引关联 | [S14](engineering-sop.md#s14) | [dev-context](../skills/dev-context/SKILL.md) |
| Q163 | D | 退役先迁移、验证归档，再逐项批准回收 | [S14](engineering-sop.md#s14) | [dev-maintain](../skills/dev-maintain/SKILL.md) |

## 15 项目记忆

| 决策 | 选项 | 采用规则 | 规程 | 对应入口或资料 |
|---|---|---|---|---|
| Q164 | D | 项目文件和结构化状态为主，原生记忆辅助 | [S15](engineering-sop.md#s15) | [dev-context](../skills/dev-context/SKILL.md) |
| Q165 | D | 全局、偏好、项目、模块、状态、任务和会话分层 | [S15](engineering-sop.md#s15) | [dev-context](../skills/dev-context/SKILL.md) |
| Q166 | D | 分开管理规则、导航、状态、历史和经验 | [S15](engineering-sop.md#s15) | [dev-context](../skills/dev-context/SKILL.md) |
| Q167 | D | 每类信息保留一个权威来源，其余索引或生成 | [S15](engineering-sop.md#s15) | [dev-context](../skills/dev-context/SKILL.md) · [run](../skills/dev-flow/scripts/flowstate.py) |
| Q168 | D | 先入口、再状态、再相关知识、最后代码证据 | [S15](engineering-sop.md#s15) | [dev-context](../skills/dev-context/SKILL.md) |
| Q169 | D | 模块语义地图配合实际代码检索 | [S15](engineering-sop.md#s15) | [dev-context](../skills/dev-context/SKILL.md) |
| Q170 | D | 控制上下文，按用量或阶段事件保存进展 | [S15](engineering-sop.md#s15) | [dev-context](../skills/dev-context/SKILL.md) |
| Q171 | D | 按可靠性、作用域和敏感程度写入记忆 | [S15](engineering-sop.md#s15) | [dev-context](../skills/dev-context/SKILL.md) |
| Q172 | D | 核实冲突与过期信息，防止误用历史授权 | [S15](engineering-sop.md#s15) | [dev-context](../skills/dev-context/SKILL.md) |
| Q173 | D | 恢复前核对工作树、变更、检查点及验证状态 | [S15](engineering-sop.md#s15) | [dev-context](../skills/dev-context/SKILL.md) · [resume](../skills/dev-flow/scripts/flowstate.py) |
| Q174 | D | 共享知识、主控维护状态、子任务独立上下文 | [S15](engineering-sop.md#s15) | [dev-context](../skills/dev-context/SKILL.md) |
| Q175 | D | 从本地索引开始，确认必要性后再增设检索系统 | [S15](engineering-sop.md#s15) | [dev-context](../skills/dev-context/SKILL.md) |
| Q176 | D | 共享知识和本地私有执行状态区别管理 | [S15](engineering-sop.md#s15) | [dev-context](../skills/dev-context/SKILL.md) |
| Q177 | D | 定期核实、去重与归档，保留原始决策 | [S15](engineering-sop.md#s15) | [dev-context](../skills/dev-context/SKILL.md) |
| Q178 | D | 跨项目经验先形成提案，全局变更需批准 | [S15](engineering-sop.md#s15) | [dev-maintain](../skills/dev-maintain/SKILL.md) |

## 16 Agent 调度

| 决策 | 选项 | 采用规则 | 规程 | 对应入口或资料 |
|---|---|---|---|---|
| Q179 | D | 主会话统一管理目标、授权、调度与报告 | [S16](engineering-sop.md#s16) | [dev-flow](../skills/dev-flow/SKILL.md) |
| Q180 | D | 角色负责产出，技能提供方法，工作流衔接 | [S16](engineering-sop.md#s16) | [dev-flow](../skills/dev-flow/SKILL.md) |
| Q181 | D | 一名主控加七个核心子角色，按需扩展 | [S16](engineering-sop.md#s16) | [dev-flow](../skills/dev-flow/SKILL.md) · [architect](../agents/architect.toml) |
| Q182 | D | 评估复杂度、收益与独立性决定是否委派 | [S16](engineering-sop.md#s16) | [dev-flow](../skills/dev-flow/SKILL.md) |
| Q183 | D(B) | 首版仅主控委派，禁止子任务递归扩散 | [S16](engineering-sop.md#s16) | [dev-flow](../skills/dev-flow/SKILL.md) |
| Q184 | D | 按资源与风险动态并行，默认最多三个子 Agent | [S16](engineering-sop.md#s16) | [dev-flow](../skills/dev-flow/SKILL.md) |
| Q185 | D | 遵从可用配置，按任务复杂性分配推理资源 | [S16](engineering-sop.md#s16) | [dev-flow](../skills/dev-flow/SKILL.md) |
| Q186 | D | 结构化说明目标、范围、权限、验收与上下文 | [S16](engineering-sop.md#s16) | [dev-flow](../skills/dev-flow/SKILL.md) |
| Q187 | D | 返回状态、变更、证据、风险及待办 | [S16](engineering-sop.md#s16) | [dev-flow](../skills/dev-flow/SKILL.md) |
| Q188 | D | 任务认领、写入边界、隔离与集成复核 | [S16](engineering-sop.md#s16) | [dev-flow](../skills/dev-flow/SKILL.md) · [ready](../skills/dev-flow/scripts/flowstate.py) |
| Q189 | D | 受控信息交换，主控协调接口、授权和争议 | [S16](engineering-sop.md#s16) | [dev-flow](../skills/dev-flow/SKILL.md) |
| Q190 | D | 检测实际进度、有限重试、确认中断后重新分配 | [S16](engineering-sop.md#s16) | [dev-flow](../skills/dev-flow/SKILL.md) |
| Q191 | D | 综合依赖、优先级、冲突和容量选择下一任务 | [S16](engineering-sop.md#s16) | [dev-plan](../skills/dev-plan/SKILL.md) · [ready](../skills/dev-flow/scripts/flowstate.py) |
| Q192 | D | 通过任务记录、项目阶段、门禁及检查点恢复状态 | [S16](engineering-sop.md#s16) | [dev-flow](../skills/dev-flow/SKILL.md) · [run](../skills/dev-flow/scripts/flowstate.py) |
| Q193 | D | 中文统一沟通，关键决策与阶段报告分层 | [S16](engineering-sop.md#s16) | [dev-flow](../skills/dev-flow/SKILL.md) |
| Q194 | D | 提供暂停、恢复、取消、重新规划及权限收回协议 | [S16](engineering-sop.md#s16) | [dev-flow](../skills/dev-flow/SKILL.md) |
| Q195 | D | 串行降级需标明缺失的独立验证 | [S16](engineering-sop.md#s16) | [dev-review](../skills/dev-review/SKILL.md) |

## 17 技能与工具包

| 决策 | 选项 | 采用规则 | 规程 | 对应入口或资料 |
|---|---|---|---|---|
| Q196 | D | 保留已有技能，适配冲突流程 | [S17](engineering-sop.md#s17) | [dev-flow](../skills/dev-flow/SKILL.md) |
| Q197 | D | 提供 dev-flow 总入口与专业技能 | [S17](engineering-sop.md#s17) | [dev-flow](../skills/dev-flow/SKILL.md) |
| Q198 | D | 一项主控技能和十二项独立工作流技能 | [S17](engineering-sop.md#s17) | [dev-flow](../skills/dev-flow/SKILL.md) · [route](../skills/dev-flow/scripts/devflow.py) |
| Q199 | D | 结合意图与显式调用，路由需验证 | [S17](engineering-sop.md#s17) | [dev-flow](../skills/dev-flow/SKILL.md) · [route](../skills/dev-flow/scripts/devflow.py) |
| Q200 | D | 技能按需添加脚本、参考与模板 | [S17](engineering-sop.md#s17) | [dev-flow](../skills/dev-flow/SKILL.md) |
| Q201 | D | 按决策分发至流程、规则与资源，本表逐项追踪 | [S17](engineering-sop.md#s17) | 流程约定 |
| Q202 | D | 统一共享规则与模板源，按需引用或分发 | [S17](engineering-sop.md#s17) | 流程约定 |
| Q203 | D | 主观判断交给 AI，稳定重复操作优先脚本 | [S17](engineering-sop.md#s17) | 流程约定 |
| Q204 | D | 主设计流程配合专项辅助，既有设计优先 | [S17](engineering-sop.md#s17) | [designer](../agents/designer.toml) |
| Q205 | D | 检查能力与兼容性，替代方案披露损失 | [S17](engineering-sop.md#s17) | [dev-flow](../skills/dev-flow/SKILL.md) · [cli](../skills/dev-flow/scripts/devflow.py) |
| Q206 | D | 用户交互中文，技术标识英文，沿用已有约定 | [S17](engineering-sop.md#s17) | [提示词](prompts.md) |
| Q207 | D | 隔离试运行后再申请个人全局安装 | [S17](engineering-sop.md#s17) | [dev-init](../skills/dev-init/SKILL.md) · [manage](../skills/dev-flow/scripts/manage.py) |
| Q208 | D | 支持安装预览、升级、备份、校验、回退与卸载 | [S17](engineering-sop.md#s17) | 流程约定 · [manage](../skills/dev-flow/scripts/manage.py) |
| Q209 | D | 结构、触发、行为、权限及端到端五层验证 | [S17](engineering-sop.md#s17) | [dev-qa](../skills/dev-qa/SKILL.md) · [cli](../skills/dev-flow/scripts/devflow.py) |
| Q210 | D | 交付源码工程、便携包、资料及样例 | [S17](engineering-sop.md#s17) | 流程约定 · [workflows](workflows.md) |

## 18 集成与交付

| 决策 | 选项 | 采用规则 | 规程 | 对应入口或资料 |
|---|---|---|---|---|
| Q211 | C | AI DevFlow 候选版 v1.0.0-rc.1，经必要验收再正式发布 | [S18](engineering-sop.md#s18) | 流程约定 · [VERSION](../VERSION) |
| Q212 | D | Windows 优先，跨平台核心保留可移植性 | [S18](engineering-sop.md#s18) | 流程约定 · [cli](../skills/dev-flow/scripts/devflow.py) |
| Q213 | D | Python 核心配 PowerShell 入口，按需使用 Node | [S18](engineering-sop.md#s18) | 流程约定 · [stdlib](../skills/dev-flow/scripts/foundation.py) |
| Q214 | D | 核心仅用标准库，额外依赖安装需审批 | [S18](engineering-sop.md#s18) | 流程约定 · [stdlib](../skills/dev-flow/scripts/foundation.py) |
| Q215 | D | Codex 优先集成，跨工具复用通用材料 | [S18](engineering-sop.md#s18) | 流程约定 |
| Q216 | D | 既有配置先评估和预览，另行批准后才备份、应用 | [S18](engineering-sop.md#s18) | 流程约定 · [manage](../skills/dev-flow/scripts/manage.py) |
| Q217 | D | 自动、引导、规划、分析、审查、诊断、恢复、交付共八种模式 | [S18](engineering-sop.md#s18) | [dev-flow](../skills/dev-flow/SKILL.md) · [route](../skills/dev-flow/scripts/devflow.py) |
| Q218 | D | 按任务风险和规模动态选择四种等级 | [S18](engineering-sop.md#s18) | [dev-flow](../skills/dev-flow/SKILL.md) |
| Q219 | D | 分八阶段实施并持续验证 | [S18](engineering-sop.md#s18) | 流程约定 |
| Q220 | E+补充 | 两个新建示例加拾页隔离副本，补充已有项目接管与离线回归 | [S18](engineering-sop.md#s18) | [文件整理](../examples/organizer/README.md) · [笔记](../examples/notes/README.md) · [接管](workflows.md#w02) |
| Q221 | D | 十二类验收记录实测结果及验证限制 | [S18](engineering-sop.md#s18) | 流程约定 |
| Q222 | D | 交付源码、工具、模板、SOP、知识与提示词、样例、矩阵及证据 | [S18](engineering-sop.md#s18) | 流程约定 |
| Q223 | C | 本次只构建、隔离验证及全局安装预览，正式启用待另行批准 | [S18](engineering-sop.md#s18) | 流程约定 · [manage](../skills/dev-flow/scripts/manage.py) |
