# 05_Templates

| 模板 | 用途 |
|---|---|
| `portfolio_template.md` | Portfolio 总览 + 项目展开 |
| `RESEARCH.md` | 项目 agent 只读职责说明（含 Claim/证据约束；复制到代码目录） |
| `paper_insight_template.md` | 项目论文启发（PI）：只写项目判断、数学工具与可迁移点 |
| `reports_template.md` | 已完成实验结论 + 逐 Claim 证据评估 + 路线判决 |
| `protocol_template.md` | 待执行实验协议（含 Claim 定义、对照与证据要求；替代 Experiment 实体） |
| `plan_template.md` | 完整计划 + 当前认知 + EXP 完成状态 |
| `idea_template.md` | method/Idea 草稿（§0 总览 / §1 方法 / §2 项目应用） |
| `project_template.md` | Project 章程 |
| `math_template.md` | Math Note v2.0：定义/假设/推导/命题/验证；一个工具一个文档，不限制一页 |

## 使用规则

- 新文件先复制模板，再改 ID/标题/关联。
- `EXP-ID` 只由项目 agent 在 `plan.md` 唯一分配；PI 只引用已注册的 ID，未立项实验写“候选实验（未分配 EXP-ID）”，不写占位号。
- 模板字段可以留空，但不要删除必填字段。
- 正式/确认性实验的 `protocol.md` 写清 Claim 类型、适用范围、判定与证伪条件、对照和不确定性口径；`reports.MD` 逐 Claim 写证据与结论边界。未测试维度写 `untested`/“不适用”，不要求每个实验覆盖全部维度；探索性 pilot 标 `exploratory`，不作为确认性证据。
- 读论文 AI 只写 `03_Research_Ideas/` 与项目 `Paper_insight/YYYY.MM.DD.MD`；**不写** `02_Knowledge_Base/`。
- `MATH_ANALYST` 是例外：通过价值门槛后，按 `math_template.md` 写 `02_Knowledge_Base/Mathematical_Tools/MATH-NNNN_*.md`。
- 不创建 `runs/`、`experiments/`、`decisions/`、`reports/` 目录。
