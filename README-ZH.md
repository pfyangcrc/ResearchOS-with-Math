<p align="center"> <a href="README.md">EN</a> | <b>ZH</b></p>

<div align="center">
  <a href="https://blog.csdn.net/qq_44681809/article/details/173197514?spm=1011.2415.3001.5331">CSDN</a> |
  <a href="https://mp.weixin.qq.com/s/UE54OmN3jKgV23vLLa2aGg">微信公众号</a> |
  <a href="https://zhuanlan.zhihu.com/p/2120906030741833331">知乎</a> |
  <a href="https://www.xiaohongshu.com/discovery/item/6b3212a90000000004025d8c?source=webshare&xhsshare=pc_web&xsec_token=YB-aszyduJMJbiUboozmWj9lkX6VJAaXJQBCcilYDq5NQ=&xsec_source=pc_share">小红书</a>
</div></p>

<p align="center"> <a>QQ 交流群：922230617</a>

# ResearchOS 中文使用指南

> ResearchOS 是一套基于文件与 AI Agent 协作的科研工作流系统。  
> 它用 **PORTFOLIO → 论文发现 → PAPER_DOWNLOAD → PAPER_PIPELINE → Paper Insight → Plan / Protocol → Reports → PORTFOLIO** 的闭环，管理多个研究项目，并通过“文件即状态、脚本管确定性操作、LLM 只做理解与判断”的方式减少上下文遗忘和 token 消耗。

本文以 `DEMO1` 为例说明完整使用流程；实际使用时将 `DEMO1` 换成你的项目目录名即可。

---

## 0. 核心特性

### 多项目管理

- 每个项目在 `04_Projects/<project>/` 下拥有独立文档：`README.md`、`RESEARCH.md`、`plan.md`、`protocol.md`、`reports.MD`、`Paper_insight/`；
- 项目之间通过 `PORTFOLIO.md` 汇总目标和当前困境，通过 `Idea_Registry.yaml` 管理跨项目 Idea 与关联；
- 各项目运行在独立会话中，AI 上下文天然隔离；OS 在文档层面规定不同项目的协议、数据、指标和结论不混用；
- `EXP-ID` 只由项目 agent 在 `plan.md` 中分配，并通过 `PI → Plan/EXP → Protocol → Reports` 的 ID 链路追溯。

### Token 节省

- **文件即状态**：长期信息沉淀在结构化文档中，而不是聊天历史里；
- **按需查找**：通过 `PORTFOLIO`、`plan.md`、`protocol.md`、`reports.MD`、`Paper_insight` 的索引关系只读相关部分，不整目录加载；
- **脚本优先**：下载、解析、去重、文本抽取、校验、统计等确定性操作由脚本完成，不消耗 LLM token；
- **去重与复用**：同一论文不重复下载、不复制，历史版本只读，最新版按文件名日期判断；
- **读取白名单与 Lean Mode**：每个阶段只读允许路径，汇报只输出路径、数量和缺失项。

### 论文 Pipeline

- 下载与精读分离：`PAPER_DOWNLOAD` 负责把论文下载到 MD 所在目录并登记 `PAPER_INDEX.md`；
- `PAPER_PIPELINE` 负责项目级 Paper Agent、Idea Synthesizer、全局 Ledger Triage、Math Analyst、全局 PAPER_IDEAS 与审计；
- 输出包括项目 `Paper_insight`、method drafts、Math Notes、候选 Ledger、覆盖表与全局研究机会更新；
- 多项目共享论文与方法会被显式标记，避免重复建文件。

### 数学工具流

- 论文中的数学方法先进入项目 `Paper_insight`，再由 `MATH_ANALYST` 做价值判断；
- 通过价值门槛的工具沉淀为 `MATH-NNNN_*.md` Math Note，记录定义、假设、推导、适用边界、可证伪命题与实验设计；
- 长期工具在 `02_Knowledge_Base/Mathematical_Tools/INDEX.md` 与 `AGENDA.md` 中维护，并可继续深化、关联新 Idea 和新实验。

---

## 1. 目录与核心概念

![ResearchOS 总体架构](assets/diagrams/architecture_zh.svg)

*图 1：ResearchOS 总体架构*

```text
ResearchOS/
├── 00_Dashboard/               全局规则与配置
├── 01_Literature_Intelligence/ 论文 Daily / Weekly / Conference 与 PAPER_INDEX
├── 02_Knowledge_Base/          Math Notes（长期数学工具）
├── 03_Research_Ideas/          PAPER_IDEAS、Idea Registry、method drafts
├── 04_Projects/                PORTFOLIO 与各项目文档
├── 05_Templates/               计划、协议、报告、Paper Insight 等模板
├── 06_AI_Workflows/            AI 角色与 PAPER_DOWNLOAD / PAPER_PIPELINE 流程
└── 07_Pipeline_Script/         下载脚本与流水线确定性脚本
```

几个关键对象：

| 对象                    | 作用                                                   |
| ----------------------- | ------------------------------------------------------ |
| `PORTFOLIO.md`          | 项目组合视图，只写“项目描述”和“当前困境”，不是实验记录 |
| `plan.md`               | 项目完整计划与 EXP 登记                                |
| `protocol.md`           | 待执行实验的协议                                       |
| `reports.MD`            | 已完成实验的结果与路线判决                             |
| `Paper_insight/`        | 论文对项目的启发与可迁移点                             |
| `PAPER_IDEAS_Versions/` | 全局研究机会排行榜，最新版按文件名日期最大者判断       |
| `Math Notes`            | 可复用数学工具、定理与可证伪命题                       |

详细规则见 `00_Dashboard/README.MD` 与 `06_AI_Workflows/README.md`。

---

## 2. 角色与模块说明

| 角色 / 模块              | 主要职责                                     | 主要输入                                          | 允许写入                                                     |
| ------------------------ | -------------------------------------------- | ------------------------------------------------- | ------------------------------------------------------------ |
| `PAPER_DOWNLOAD`         | 论文下载与归档，不调用 LLM                   | 推荐 MD、现有 PDF、`PAPER_INDEX.md`               | 推荐 MD 所在目录 PDF、`PAPER_INDEX.md`                       |
| `PAPER_ANALYST`          | 阅读论文，输出项目启发与候选记录             | `cache/`、`text/`、项目上下文                     | `04_Projects/<project>/Paper_insight/*.MD`、当前批次 `PAPER_CANDIDATE_LEDGER.md` |
| `MATH_ANALYST`           | 识别数学工具，评估价值门槛，写 Math Note     | 论文数学节、Paper Insight、项目上下文             | Math Note、`Paper_insight` 数学部分、`_INDEX.md` 数学覆盖表  |
| `IDEA_SYNTHESIZER`       | 把论文启发整理为 method 草稿与全局 Idea 建议 | Paper Insight、reports、method drafts、未来方向节 | `03_Research_Ideas/` 草稿、`PAPER_IDEAS_Versions/` 当前版本、方向覆盖表 |
| `DAILY_MANAGER`          | Daily 论文 triage 与项目状态检查             | 当前批次 Ledger、PI 节                            | 当前批次 Ledger 的 `Triage` / `Reason`                       |
| `WEEKLY_PAPER_DISCOVERY` | 每周论文检索、覆盖检查与周报生成             | `Discovery_Config.yaml`、论文源                   | `01_Literature_Intelligence/Weekly/`、Queue 草稿             |
| `EXPERIMENT_ANALYST`     | 分析实验协议、结果与 Claim 证据              | `plan.md`、`protocol.md`、`reports.MD`、外部 runs | `reports.MD`、`plan.md` 建议草稿                             |
| `PROJECT_MANAGER`        | 汇总 Portfolio、计划、风险与进度             | `PORTFOLIO.md`、`plan.md`、`reports.MD`           | Portfolio 本项目部分及项目文档建议                           |
| Project Agent            | 维护单个项目的研究路线、协议和报告           | `RESEARCH.md`、Paper Insight、项目状态            | 本项目 `plan.md`、`protocol.md`、`reports.MD`、`PORTFOLIO.md` 对应行/节 |

各模块的完整流程和读取范围见：

- `06_AI_Workflows/README.md`
- `06_AI_Workflows/PAPER_DOWNLOAD.md`
- `06_AI_Workflows/PAPER_PIPELINE.md`
- `06_AI_Workflows/SINGLE_PAPER_PIPELINE.md`

---

## 3. 环境准备

建议准备：

- Python 3.10+
- 常用 Python 依赖：`pyyaml`、`requests`
- 一个可用的 AI Agent 工具，例如 Claude Code + API，或你自己的 Agent 会话
- 论文下载所需的 `wget`（或可根据需要手动下载）

首次使用前，建议先查看：

```text
00_Dashboard/SYSTEM_CONFIG.yaml
04_Projects/PORTFOLIO.md
06_AI_Workflows/PAPER_DOWNLOAD.md
06_AI_Workflows/PAPER_PIPELINE.md
```

---

## 4. 快速开始

### Step 1：下载并解压

从 [GitHub Release](https://github.com/pfyangcrc/ResearchOS-with-Math/releases/tag/v1.0.1) 下载压缩包，解压到目标目录，例如：

```text
/path/to/ResearchOS
```

### Step 2：配置项目路径

以 `DEMO1` 为例，打开：

```text
/path/to/ResearchOS/04_Projects/DEMO1/RESEARCH.md
```

将里面的路径占位符替换为你的实际路径，例如：

```text
/path/to/ResearchOS/04_Projects/DEMO1
/path/to/code/DEMO1
```

将其中的 `/path/to/...` 改成你本机的真实路径。

### Step 3：复制 `RESEARCH.md` 到代码目录

将项目职责说明复制到项目代码目录：

```text
/path/to/ResearchOS/04_Projects/DEMO1/RESEARCH.md
        ↓ 复制
/path/to/code/DEMO1/RESEARCH.md
```

`RESEARCH.md` 是项目 agent 的只读职责说明；如果后续有多个项目，每个项目都按同样方式配置一份。

### Step 4：初始化项目 Portfolio

进入项目 agent 会话（例如 Claude Code + API），发送：

```text
/path/to/code/DEMO1/RESEARCH.md
更新 portfolio。
注意，portfolio 是研究脉络，不是实验记录，不需要过多细节。
```

对所有项目重复上述配置与初始化。全部项目完成后，再进入下一步。

### Step 5：让模型记住项目脉络

将 `04_Projects/PORTFOLIO.md` 的展开部分所有内容复制给大模型（例如 GPT），先发送：

```text
只记忆“项目描述”和“当前困境”，其他的无视
```

这样后续做论文筛选时，模型只需要关注各项目的目标和瓶颈。

---

## 5. 论文发现与推荐

在同一个大模型会话中，发送下面的提示词。将 `[URL]` 替换为你的论文合集地址，将 `DEMO1`、`DEMO2` 替换为你的实际项目名：

```text
论文集 [URL]

根据这里的论文，帮我挑选可能有帮助的算法、启发性思考、理论、数学方法，以及未来可能有很大研究价值的方向。

全局要求：
- 以该链接内论文合集为准（论文未必是当日提交的）。
- 全文用论文完整名称指代论文，不使用论文缩写。
- 推荐论文只来自 [URL]；拓展研究如引用外部论文，标明来源。
- 每条推荐写 1–2 句具体理由：关联哪条线的哪个瓶颈、可迁移的方法/定理/实验设计是什么；不要写泛泛的“相关工作”。
- 不编造论文、结论或链接；不确定处标“未核验”。
- 控制篇幅：推荐论文只列标题 + 理由；拓展研究每条 2–4 句。
- 筛选原则不是关键词相似度，而是看论文能否为现有研究带来新的机制、可验证假设、数学工具或实验设计。
- 忽略项目中“已终止/暂停”等类似语句，依然可推荐相关内容。
- 最终额外输出 “本文档总计包含论文数：XX 篇 | 去重后论文数：XX 篇”。总论文数并非输入链接页面论文数，而是本文档内各条目论文数之和（包含重复）。

一、DEMO1

推荐论文
- 论文完整名称 — 挑选原因（与本线瓶颈的关系、可用的方法/证据）
（推荐论文未必与“项目描述”直接相关或直接解决“当前困境”，而是有启发的、可借鉴的、可迁移的同领域或不同领域论文）

拓展研究
（未来 Promising 研究方向）
- 方向名：关联论文 + 论文内方法如何迁移；若没有直接对应论文，用几句话说明应从什么问题、什么最小实验/数据/指标开始。

二、DEMO2

（同上）
.
.
.

五、数学方法与理论工具
- 具体工具/定理/算法；关联到哪条线（DEMO1/DEMO2/...）；可迁移到什么问题；成立条件或风险。
（未必是直接相关或解决问题，而是有启发的、可借鉴的、可迁移的）
- 也可挑选无关联但对未来研究可能有用的具体工具/定理/算法。
- 工具/定理/算法写明其所属论文。
- 使用论文完整名称指代论文，不使用论文缩写。若要使用缩写以便于制作表格，则在表格下方写出工具/定理/算法与其所属论文的对应。

六、未来 Promising 研究方向
- 挑选要结合当前 AI 行业现状（可来自研究社区或新闻）。
- 与我这几个项目相关的方向（2–4 个）。
- 与我这几个项目完全无关的方向（2–4 个）。
- 方向名：为什么现在值得做、核心缺口、与现有工作的差异、第一步如何验证；参考链接用 [标题](URL) 显式显示。
（本节显式给链接；其他章节只写论文名。）
```

将输出内容保存到对应论文集目录，例如：

```text
/path/to/ResearchOS/01_Literature_Intelligence/Conference/ICLR/ICLR_2026/ICLR_2026.MD
```

> 如果目录不存在，请先创建。

---

## 6. 下载论文：PAPER_DOWNLOAD

新建并进入 ResearchOS Agent 会话，发送：

```text
/path/to/ResearchOS/06_AI_Workflows/PAPER_DOWNLOAD.md
/path/to/ResearchOS/01_Literature_Intelligence/Conference/ICLR/ICLR_2026/ICLR_2026.MD
下载论文到
/path/to/ResearchOS/01_Literature_Intelligence/Conference/ICLR/ICLR_2026
```

也可以自行手动筛选和下载。

也可以在命令行使用单入口脚本（适用于 Daily / Weekly，以及按约定命名的 Conference MD）：

```bash
python -I 07_Pipeline_Script/Paper_download/download_papers.py \
  --md 01_Literature_Intelligence/Daily/2026.01.01/2026.01.01.MD
```

下载内容：

- 论文 PDF 保存到推荐 MD 所在目录；
- 论文索引追加到 `01_Literature_Intelligence/PAPER_INDEX.md`；
- 已存在有效 PDF 或重复论文自动跳过，不复制。

### 为什么下载与精读拆成两个流程？

- 论文下载主要是确定性操作，适合用脚本完成，不需要消耗 LLM token；
- 解析失败时，可以根据 `去重后论文数` 与下载结果，手动补全缺失论文；
- 精读需要理解和判断，由 `PAPER_PIPELINE` 在论文就绪后单独处理。

---

## 7. 批量精读：PAPER_PIPELINE

下载完成后，在 ResearchOS Agent 会话中输入：

```text
/path/to/ResearchOS/01_Literature_Intelligence/Conference/ICLR/ICLR_2026
/path/to/ResearchOS/06_AI_Workflows/PAPER_PIPELINE.md
```

让 ResearchOS Agent 处理已下载的论文。

### 流水线会输出什么

处理完成后，通常会在项目与全局目录看到：

- 各项目 `04_Projects/<project>/Paper_insight/ICLR_2026.MD`
- `03_Research_Ideas/drafts/ICLR_2026/` 下的 method drafts
- `02_Knowledge_Base/Mathematical_Tools/` 下新增或更新的 Math Notes
- 当前批次 `_INDEX.md`、`PAPER_CANDIDATE_LEDGER.md`
- `03_Research_Ideas/PAPER_IDEAS_Versions/` 的全局更新建议

核心角色与阶段：

![PAPER_PIPELINE 流程](assets/diagrams/pipeline_zh.svg)

*图 2：PAPER_PIPELINE 流程*

---

## 8. 项目 agent 更新 Plan / Protocol

论文分析完成后，在项目 agent 中输入：

```text
/path/to/code/DEMO1/RESEARCH.md
/path/to/ResearchOS/04_Projects/DEMO1/Paper_insight/ICLR_2026.MD
已更新，分析一下。
并重点看
/path/to/ResearchOS/01_Literature_Intelligence/Conference/ICLR/ICLR_2026/ICLR_2026.MD
内本项目内容和“未来 Promising 研究方向”与本项目相关的方向（论文在同目录，作为 insight 的补充，按需看）
然后，按规则更新 plan 和 protocol
```

项目 agent 会按职责更新：

- `04_Projects/DEMO1/plan.md`
- `04_Projects/DEMO1/protocol.md`
- 必要时更新 `reports.MD` 与 `PORTFOLIO.md` 中本项目部分

注意：

- `EXP-ID` 只由项目 agent 在 `plan.md` 中分配；
- Paper Insight 只引用已注册的 `EXP-ID` 或写未分配候选；
- 实验执行在外部项目代码目录，OS 内不保存原始 run。

---

## 9. 执行实验与更新 Portfolio

项目 agent 根据 `plan.md` 与 `protocol.md` 进行实验，并将结果写入 `reports.MD`。

实验完成后，用如下提示词更新 Portfolio：

```text
按现在的主线更新 portfolio
注意，portfolio 不是实验以及结果记录，而是我这个项目的脉络。
```

不要写实验指标表、进度日志或逐实验结论。

---

## 10. 完整闭环回顾

![多项目科研闭环](assets/diagrams/loop_zh.svg)

*图 3：多项目科研闭环*

---

## 11. 适用边界与限制

### 适合的场景

- 同时推进多个研究项目，需要长期维护“论文 → 想法 → 实验 → 结论”链路；
- 希望使用 Claude Code、GPT 或其他 LLM 工具，但不想让上下文和 token 失控；
- 重视可追溯性、审计和证据边界，而不是追求全自动科研；
- 需要把论文阅读、数学工具沉淀和项目计划更新串成可复用流程。

### 当前限制

- **人机协作而非全自动**：系统辅助整理与判断，研究决策和研究结论仍需要人确认；
- **不能替代实验与验证**：OS 不执行实验、不保存原始 run，实验协议和结论必须来自真实执行；
- **LLM 存在幻觉与越界风险**：所有结论需能追溯到 Paper Insight、Report、EXP-ID 或 Math Note；
- **跨项目信息隔离**：不同项目的协议、数据、指标和未发表结论不得混用；
- **下载流程仍需检查**：推荐文档格式异常或链接解析失败时，需要人工补全论文；
- **质量依赖输入与人工审查**：Portfolio、Plan、Protocol 和论文推荐的质量取决于使用者的持续维护；
- **不是多用户权限系统**：更适合个人或小团队研究工作流，而非企业级权限管理平台。

### 使用边界

- 不修改原始 Daily / Weekly / Conference MD；
- 不重复下载或复制同一论文；
- 不编造论文、实验编号、结果或结论；
- 不把模板示例（`DEMO1` / `DEMO2`）当作真实研究结论；
- 不把相关性结论写成因果结论，不把单次实验或单数据集结果外推为普遍结论。

---

## 12. 注意事项

- 不要修改原始 Daily / Weekly / Conference MD；
- 不要重复下载 PDF，也不要复制已有 PDF；
- 论文标题使用完整论文名称；
- `PAPER_DOWNLOAD` 与 `PAPER_PIPELINE` 是两个独立流程，按需分别启动；
- 日常汇报采用 Lean Mode：只报路径、数量和缺失项；
- 公共示例使用 `DEMO1` / `DEMO2`，实际项目请替换成自己的项目名与路径。






