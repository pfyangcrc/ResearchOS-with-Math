# 06_AI_Workflows

> AI 是研究管理助手，不是自动决策者。每个角色都有输入、输出、允许写入范围和禁止事项。  
> **角色分工：`PAPER_ANALYST` 写 `Paper_insight`、当前批次 `PAPER_CANDIDATE_LEDGER.md` 与 `cache/`/`text/`；`IDEA_SYNTHESIZER` 写 `03_Research_Ideas/` 的 method 草稿与 `_INDEX.md`。**  
> 数学是优先能力；`MATH_ANALYST` 默认写 `paper_insight`，通过价值门槛后写 `02_Knowledge_Base/Mathematical_Tools/`；数学驱动的 Idea 只标记，交 `IDEA_SYNTHESIZER`。  
> §8 数学与 §9/§10 未来方向同等重要：分别由 `MATH_ANALYST`（Stage 4）和 `IDEA_SYNTHESIZER`（Stage 5）全局处理；§9 先判归属——完全无关方向进 PAPER_IDEAS §5，现有方向的延伸合并进 §2；二者都写入 `_INDEX.md` 的「数学覆盖」「方向覆盖」表。

| 角色 | 输入 | 输出 | 允许写 |
|---|---|---|---|
| `PAPER_DOWNLOAD`（脚本，无 LLM） | 推荐 MD、现有 PDF、`PAPER_INDEX.md` | 本批次 PDF、`PAPER_INDEX.md` 新行 | `SOURCE_MD_DIR` 下的 PDF、`PAPER_INDEX.md`（经下载脚本） |
| `DAILY_MANAGER` | Batch Ledger、Ledger 指向的 PI 节 | Ledger Triage/Reason | 当前批次 `PAPER_CANDIDATE_LEDGER.md` 的 `Triage`/`Reason` |
| `WEEKLY_PAPER_DISCOVERY` | Discovery Config、论文源 | Weekly 报告 | `01.../Weekly`、Queue 草稿 |
| `PAPER_ANALYST` | cache、项目上下文 | paper_insight（项目判断/可迁移点）、候选预记录、IDEA-CANDIDATE 标记 | `04.../Paper_insight/YYYY.MM.DD.MD`、`03.../drafts/[DRAFT_DIR]/PAPER_CANDIDATE_LEDGER.md`、`SOURCE_MD_DIR/cache/`、`SOURCE_MD_DIR/text/` |
| `MATH_ANALYST` | cache 数学节、推荐 MD §8、项目上下文 | paper_insight 的数学工具、Math Note、MATH-IDEA-CANDIDATE、数学覆盖表 | `04.../Paper_insight/YYYY.MM.DD.MD`、`02.../Mathematical_Tools/`、`_INDEX.md` 的「数学覆盖」表 |
| `IDEA_SYNTHESIZER` | paper_insight、reports、method §0/§2、推荐 MD §9/§10 | method 草稿、PAPER_IDEAS 建议、方向覆盖表 | `03_Research_Ideas/` 草稿、`_INDEX.md` 的「方向覆盖」表 |
| `EXPERIMENT_ANALYST` | plan/protocol/reports、外部 runs | REP 草稿、plan 状态建议 | `reports.MD`、`plan.md` 草稿 |
| `PROJECT_MANAGER` | Portfolio、plan、reports | 任务/风险/进度摘要 | `plan/protocol/reports` 建议、Portfolio 本项目部分 |

## 统一规则

- 读取范围以 `PAPER_PIPELINE.md` 的 `0.6` 阶段白名单为准；不得把整个 Dashboard 或整个项目目录作为默认输入。
- **不得假装读过文件**：输入不存在/不可读时，列出缺失路径，不能凭文件名或摘要编造内容。
- **跨项目隔离**：不同项目的代码、数据、协议、指标、seed 和实验结论不得混用；跨项目只能引用论文、数学工具或明确标注的假设。
- 任何结论必须能追溯到 PI / REP / EXP ID；没有证据就写 `incomplete` 或 `unknown`。
- **读论文 AI 不写 `02_Knowledge_Base/`**；`MATH_ANALYST` 通过价值门槛后写 `02_Knowledge_Base/Mathematical_Tools/`。
- 不改原始 Daily / Weekly / Conference MD。
- 不创建 `runs/`、`experiments/`、`decisions/`、`reports/` 目录。
- `PAPER_IDEAS_Versions/` 中最新日期文件按版本规则更新，无需单独发布审批；不建 LATEST 副本。
- 元数据抽取、下载、去重、链接检查优先用脚本，不用 LLM。
- 任何结论必须能追溯到 Paper Insight / Report / Experiment ID。

## Lean Mode

用户只阅读 `Paper_insight`、Idea/method draft、Math Note。其他文档只作为内部状态，不展开汇报。Chat 只报写入路径、数量和缺失项。

## 论文流程：下载与处理分离

论文相关流程拆成两个独立流程，由用户分别启动，互不隐含：

1. **下载与归档**（`06_AI_Workflows/PAPER_DOWNLOAD.md`）：给定推荐 MD，把论文下载到 MD 所在目录，并登记到 `PAPER_INDEX.md`；完成后停止，不做筛选、精读、PI、draft 或全局汇总。
2. **论文处理**（`06_AI_Workflows/PAPER_PIPELINE.md`）：从 `SOURCE_MD_DIR` 中已就绪的 PDF 开始，不下载 PDF。用户只提供推荐文档（文件或目录）与 `PAPER_PIPELINE.md`。

单篇 PDF 用自包含的 `06_AI_Workflows/SINGLE_PAPER_PIPELINE.md`：把 PDF 与该文档一起给 agent 即可。

`PAPER_PIPELINE` 流水线自动：

1. Stage 0：从 `04_Projects/PORTFOLIO.md` 总览读取项目列表
2. 每个项目：Paper Agent 进程执行 Stage 1–2；Idea Synthesizer 进程执行 Stage 3
3. 全部项目完成后执行 Stage 3.5 Ledger Triage → Stage 4 数学汇总 → Stage 5 全局 PAPER_IDEAS → Stage 6 审计

不需要用户逐项目输入提示词。执行模型、脚本调用和阶段读取白名单见 `PAPER_PIPELINE.md` 的 `0.4` / `0.5` / `0.6`。
