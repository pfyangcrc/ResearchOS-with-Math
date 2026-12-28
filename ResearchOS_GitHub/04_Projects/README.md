# 04_Projects

> **Lean Mode**：项目 README / plan / protocol / reports 主要供项目 agent 使用；用户主要看 `Paper_insight` 与 drafts，不要求逐份汇报。

> 只管理**已立项**的论文级 Project。尚在观察的 Idea 留在 `03_Research_Ideas/`。  
> 本文件是项目 agent 的长期工作约定；换会话/压缩上下文后先读这里。

## 当前项目

| Project | Type | Status | Related Idea |
|---|---|---|---|
| `DEMO1/` | method | active | DEMO1-IDEA-001 |
| `DEMO2/` | method | active | DEMO2-IDEA-001 |
| `Other_Projects/` | watchlist | — | 未立项探索方向 |

组合视图见 `04_Projects/PORTFOLIO.md`。Portfolio 是项目脉络（目标 → 当前困境 → 可能的方法），不是实验/结果记录；项目细节以各项目文件为准。

## 项目最小文件

```text
README.md          # 研究问题、边界、资产（只读）
RESEARCH.md        # 项目 agent 职责说明（只读；复制到代码目录）
Paper_insight/YYYY.MM.DD.MD   # 论文启发（PI；只写项目判断与可迁移点；细节在 cache；Paperset 用 [PROCESS_DATE]_[PAPER_SET].MD）
plan.md            # 完整计划；每个 EXP 的 ID、完成状态、关联 PI/REP
protocol.md        # 即将进行/待执行实验的详细协议（不写结果）
reports.MD         # 已完成实验的结论 + 路线判决（合并 decisions）
```

**不再创建** `experiments/`、`decisions/`、`reports/`、`runs/` 目录。  
**实验执行不在 OS 内**，而在各自项目代码目录（如 `/path/to/code/DEMO1`）。OS 只保留文档。

`EXP-ID` 只是关联键，不是独立对象；协议在 `protocol.md`，结果在 `reports.MD`。

- **冻结规则**：EXP 进入 `running` 后协议冻结；任何会改变已有臂输出的修改（指标定义、数据划分、阈值、seed 集、结果目录）必须新建 `EXP-ID`，不原地改。
- **输出隔离**：新 EXP-ID 使用独立结果目录（如 `results_<exp_id>_v1/`），不得复用旧 CSV、`selected_img_list`、缓存或 seed 集。

## 项目 agent 可写范围

项目 agent **只允许修改**：

1. `04_Projects/<project>/plan.md`
2. `04_Projects/<project>/protocol.md`
3. `04_Projects/<project>/reports.MD`
4. `04_Projects/PORTFOLIO.md` 中**仅本项目对应的总览行和展开节**，但不得修改其中的“项目描述”

“项目描述”指总览表的 `项目描述` 列和展开节的 `### 项目描述`；只有用户明确指示时才修改。

其余文件全部只读，包括 `RESEARCH.md`、`Paper_insight/YYYY.MM.DD.MD`、`README.md`、其他项目及全局目录。  
`RESEARCH.md` 是复制到项目代码目录的只读职责说明，agent 不得修改。

## 单一真相源与复制策略

本项目采用 **OS 为唯一真相源**：

- `plan.md`、`protocol.md`、`reports.MD` 只在 `04_Projects/<project>/` 维护一份。
- **不在项目代码目录复制第二份**；代码目录只放 `RESEARCH.md` 指针或 README 链接。
- 项目 agent 直接更新 OS 文件；如果必须在代码目录读写，用 symlink 指向 OS 文件，不做内容复制。
- 每日新论文输入前只做 freshness check（`git status` / mtime），不做双向同步或复制。
- 如果某个项目 agent 无法写 OS，才可反向：代码目录为 canonical，OS 存单向快照；两种模式只能选一种，不能两边都维护 live copy。

## Agent 工作流

完整流程以 `06_AI_Workflows/PAPER_PIPELINE.md` 为准，本节只保留文件职责。

- **Paper Agent**：Stage 1 筛选 → Stage 1.5 候选预记录 → Stage 2 写 `Paper_insight/[DATE].MD`；到此停止。
- **Idea Synthesizer**：Stage 3 读取 `paper_insight` / Ledger，写 `03_Research_Ideas/drafts/` 草稿。
- **Project Agent**：在用户指示下维护 `plan.md` / `protocol.md` / `reports.MD`，并只改 `PORTFOLIO.md` 中本项目部分；其中“项目描述”只读。PORTFOLIO 只写目标、当前困境与可能方法的大方向，不写实验/结果记录。
- **Math Analyst**：Stage 4 做数学汇总，通过价值门槛写 `02_Knowledge_Base/Mathematical_Tools/`。

`EXP-ID` 只是关联键；协议在 `protocol.md`，结果在 `reports.MD`。

## 文件关系

```text
Daily / Weekly / Conference
        │
        ▼
Paper_insight/YYYY.MM.DD.MD  ── PI-ID ──┐
                             ▼
                          plan.md  ── EXP-ID ──► protocol.md
                             │                      │
                             │                      ▼
                             │              外部项目目录执行
                             │                      │
                             ▼                      ▼
                       reports.MD  ◄──────── 结果/统计
                         │  REP-ID
                         ▼
                  plan.md 标记 [x] + 路线判决
```

## ID 规则

| 对象 | 格式 | 示例 |
|---|---|---|
| Paper Insight | `<DOMAIN>-PI-NNNN` | `DEMO1-PI-0001` |
| Experiment ID（非对象） | `<DOMAIN>-EXP-NNNN` | `DEMO1-EXP-0001` |
| Report | `<DOMAIN>-REP-NNNN` | `DEMO1-REP-0001` |
| Run（外部） | `<DOMAIN>-RUN-<EXP>-NN` | `DEMO1-RUN-0001-01` |

- ID 一经分配不复用。
- `EXP` 的编号在项目内单调递增；不要因为路线调整而重编号。
- `PI` 可以跨项目引用，但归属项目拥有其主文件。

## 状态与判决

**EXP 状态：**
`planned` → `running` → `completed` / `paused` / `abandoned`

**Report 路线判决：**
`continue` / `modify` / `pause` / `reject` / `merge` / `split`

- `continue`：按当前 plan 继续。
- `modify`：改方法/协议，需在 plan 新建或修改 EXP。
- `pause`：暂缓，保留重启条件。
- `reject`：该路线不成立，plan 标记 `[!] abandoned`。
- `merge` / `split`：路线合并/拆分，需重写 plan 的 EXP 关系。

## 规则

- 本 OS 不设 Active Project 上限；项目运行由各项目 agent 管理。
- 没有 `protocol.md` 条目不启动正式实验。
- 没有 `reports.MD` 报告不修改 `plan.md` 的路线判断。
- 不同项目的实验协议、数据、核心指标不得混用。
- Portfolio 的“困境/需要的方法”由项目 agent 维护；不要在这里复制整份 plan。
