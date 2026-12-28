# 00_Dashboard — 全局规则

> 这是 ResearchOS 的“宪法”。换会话、压缩上下文、隔几周回来，先读这里。  
> 原则：如无必要，勿增实体。

## 1. 系统边界

- **Idea**：尚未立项的研究机会。可以很多，允许长期 Candidate。
- **Project**：已立项、有明确研究问题与边界的论文级单元。
- **EXP-ID**：实验编号，只用于把 `plan.md`、`protocol.md`、`reports.MD` 对齐；不是独立目录或对象。
- **`protocol.md`**：即将进行/待执行实验的协议；替代原“Experiment”实体。
- **`reports.MD`**：已完成实验的结论与路线判决；合并原 decisions 职能。
- **原始 run**：在外部项目代码目录执行和保存，OS 不保存 `runs/`。

不允许把“想法”“项目”“实验编号”“一次跑数”写成同一层级。

## 2. 唯一真相源

| 内容 | 真相源 |
|---|---|
| Idea ID / 状态 / 关联 | `03_Research_Ideas/Idea_Registry.yaml` |
| Idea 分析与排名 | `03_Research_Ideas/PAPER_IDEAS_Versions/` 中文件名日期最新者 |
| 论文对项目的启发 | `04_Projects/<project>/Paper_insight/YYYY.MM.DD.MD` |
| Project 完整计划与状态 | `04_Projects/<project>/plan.md` |
| 待执行实验协议 | `04_Projects/<project>/protocol.md` |
| 已完成实验结论/判决 | `04_Projects/<project>/reports.MD` |
| 原始 run 证据 | 外部项目目录；OS 不保存 |

Markdown 负责“为什么”，YAML 负责“是什么/关联谁”。两者冲突时，以 Registry 为准，并修 Markdown。

**项目文档只在 OS 的 `04_Projects/<project>/` 维护一份，不在项目代码目录复制第二份。**  
项目代码目录只放 `RESEARCH.md` 指针或 README 链接；如果项目 agent 必须在本地读写，用 symlink，不做内容复制。

## 3. 更新规则

- Daily / Weekly 只更新 `01_Literature_Intelligence/` 与当前批次 `PAPER_CANDIDATE_LEDGER.md`。
- **角色分工：**
  1. `PAPER_ANALYST`：写 `04_Projects/<project>/Paper_insight/YYYY.MM.DD.MD`、跨项目候选预记录 `03_Research_Ideas/drafts/[DRAFT_DIR]/PAPER_CANDIDATE_LEDGER.md`、`SOURCE_MD_DIR/cache/` 与 `text/`；
  2. `IDEA_SYNTHESIZER`：写 `03_Research_Ideas/` 的 method 草稿与 `_INDEX.md`；
  3. `MATH_ANALYST`：按价值门槛写 Math Note。
- 每个阶段的读取范围以 `06_AI_Workflows/PAPER_PIPELINE.md` 的 `0.6` 白名单为准。
- 不因读一篇论文自动写 `02_Knowledge_Base/`；只有 `MATH_ANALYST` 通过价值门槛后才写 Math Note。
- `plan.md` / `protocol.md` / `reports.MD` 由项目 agent 在用户指示下更新；读论文 AI 不直接改。
- Plan 只能由用户指示或 `reports.MD` 的路线判决触发修改。
- `protocol.md` 只写待执行实验；一旦执行，原协议不覆盖，重跑写新协议或注明修改原因。
- `reports.MD` 只写已完成实验，结论与路线判决必须能追溯到 `EXP-ID`。

## 4. ID 与状态

- Idea：`<DOMAIN>-IDEA-NNN`，如 `DEMO1-IDEA-001`。
- Project：`PRJ-<DOMAIN>-NNN`。
- Paper Insight：`<DOMAIN>-PI-NNNN`。
- Experiment ID：`<DOMAIN>-EXP-NNNN`；只由项目 agent 在 `plan.md` 唯一分配，PI 只引用已注册 ID 或写未分配候选。
- Report：`<DOMAIN>-REP-NNNN`。
- Run（外部）：`<DOMAIN>-RUN-<EXP>-NN`。
- ID 一经分配不复用；排名变化不改 ID。
- `EXP-ID` 不是对象，只是跨文件关联键；来源记录在 `plan.md` 的 `Source` 字段（PI-ID / paper-direct / user），不写进 ID。

## 5. 实验状态与证据等级

**EXP 状态：** `planned` → `running` → `completed` / `paused` / `abandoned`。

**证据等级：**
`E0` 只有文献/直觉；`E1` 单数据集单 seed pilot；`E2` 多 seed + 强 baseline；`E3` 跨数据集/跨 backbone；`E4` 预注册 + 统计检验 + 完整消融 + 可复现。

**S 级 Idea 可以长期 E0/Candidate；这不等于失败。**

## 6. AI 权限

| 权限 | 允许操作 |
|---|---|
| Read | 按 `PAPER_PIPELINE.md` 的 `0.6` 阶段白名单读取；不得读整个目录、其他项目或历史 PI 全文 |
| Paper reading | `PAPER_ANALYST` 写 `04_Projects/*/Paper_insight/*.MD`、`03_Research_Ideas/drafts/[DRAFT_DIR]/PAPER_CANDIDATE_LEDGER.md`、`SOURCE_MD_DIR/cache/`/`text/`；`IDEA_SYNTHESIZER` 写 `03_Research_Ideas/` 的 method 草稿与 `_INDEX.md` |
| Project agent | 只改 `plan.md` / `protocol.md` / `reports.MD`，以及 `PORTFOLIO.md` 中本项目对应的行/节；其中“项目描述”只读 |
| Forbidden | 改 `RESEARCH.md`、`Paper_insight/YYYY.MM.DD.MD`（项目 agent 只读）、`README.md`、其他项目、原始 Daily/Weekly/Conference；项目 agent 不写 `02_Knowledge_Base/`（Math Note 由 `MATH_ANALYST` 按价值门槛维护）；创建 `runs/`/`experiments/`/`decisions/`/`reports/` 目录 |

**Math Note 由 `MATH_ANALYST` 通过价值门槛后写入 `02_Knowledge_Base/Mathematical_Tools/`，一个工具一个文档。**

**`PAPER_IDEAS` 只维护 `PAPER_IDEAS_Versions/YYYY.MM.DD.md`；最新版按文件名日期判断，不建 `LATEST` 副本。**

## 7. 文献规则

- 原始 Daily / Weekly / Conference MD 不修改。
- 下载与归档（`06_AI_Workflows/PAPER_DOWNLOAD.md`）与论文处理（`PAPER_PIPELINE.md`）是两个独立流程：下载只把 PDF 放入 MD 所在目录并登记 `PAPER_INDEX.md`，不进入筛选/精读。
- PDF 不重复下载；先查现有库与索引。
- Triage Ledger 用论文全名，不用缩写。
- 每篇 Queue 条目写 1–2 句理由 + 关联 Project/Idea，或说明为何只作参考/归档。
- Weekly 负责覆盖与缺口检查；Daily 负责当天推荐清单 triage，不重复发现。
- 读论文后的沉淀：Paper Analyst 写项目 `Paper_insight/YYYY.MM.DD.MD` 与候选预记录 Ledger；Idea 草稿由 Idea Synthesizer 单独写；数学 Note 由 Math Analyst 按价值门槛写。

## 8. 项目组合与同步

- 本 OS 不参与项目运行，不设 Active Project 上限；项目组合由各项目 agent 管理。
- 新项目立项前必须回答：它会让哪个现有项目暂停？
- 没有 `protocol.md` 条目的 EXP 不启动正式实验。
- 没有 `reports.MD` 的 EXP 不改变 Plan。
- OS 项目文档是唯一副本；每日新论文输入前只检查/同步状态，不做双向内容复制。

## 9. 节奏

- **Daily**：论文 triage + 项目状态检查；不要求改 PAPER_IDEAS。
- **Weekly**：论文综合 + Idea Review + 项目进度检查。
- **Milestone**：判断继续 / 修改 / 暂停 / 结束；更新 Portfolio 与 PAPER_IDEAS。

不单独建 `05_Reviews/`；Review 结论写入 `reports.MD`、`plan.md` 或 `03_Research_Ideas/CHANGELOG.md`。

## 10. 禁止事项

- 不把多个方向混进同一个实验协议。
- 不用单次指标变化宣布结论。
- 不把相关性写成因果。
- 不为填满 schema 编造 ID、版本、数据或结论。
- 不在 OS 内复制项目文档或保存原始 run。
- 不在没有 Validator 的情况下让 AI 批量改 Registry。
