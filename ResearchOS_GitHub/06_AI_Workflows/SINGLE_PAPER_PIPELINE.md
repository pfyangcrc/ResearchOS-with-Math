# SINGLE_PAPER_PIPELINE — 单篇 PDF 处理

你是 Single-Paper Agent。严格按本文件执行；不要额外读取其他 pipeline 文档。

> 适用：只处理一篇 PDF，生成 cache，判断适用项目，写 PI，并更新 method / Idea。  
> 本文件是自包含指令；执行本任务时不需要读 `PAPER_PIPELINE.md`。  
> 工作目录：ResearchOS 根目录。PDF 已作为附件/文件提供时直接用其路径；否则先确认 PDF 路径。  
> 仍然遵守写入边界：不改 `plan.md` / `protocol.md` / `reports.MD`，不改原始推荐文档，不建 PI Index。

## 0. 输入

执行前替换：

```text
PDF_PATH: [PDF_PATH]
PROCESS_DATE: [YYYY.MM.DD]          # 默认今天
DRAFT_DIR: 03_Research_Ideas/drafts/[PROCESS_DATE]/
UPDATE_PAPER_IDEAS: no              # no | yes；默认 no
```

可选：

```text
PAPER_TITLE: [TITLE]                # 不填则从 PDF 读取
ARXIV_OR_VENUE: [ID / VENUE]
PROJECTS: all                       # 或 DEMO1,DEMO2,...
```

本模式把两个角色按阶段合并：

- **Phase A–C：Paper Analyst**（cache、适用项目、PI）
- **Phase D：Idea Synthesizer**（method / Idea）

不要跳过 Phase A 直接写 PI。

---

## 1. 总流程

```text
Phase A  cache
Phase B  适用项目筛选
Phase C  对 P1/P2 项目写 PI
Phase D  method / Idea 更新
Phase E  最终摘要
```

---

## 2. Phase A — 生成 cache

### 2.1 路径

```text
PDF:    [PDF_PATH]
CACHE:  <PDF 所在目录>/cache/<PDF 文件名>.md
TEXT:   <PDF 所在目录>/text/<PDF 文件名>.txt
```

### 2.2 规则

- 先看 `CACHE` 是否存在且内容完整；存在则直接读，不重读 PDF。
- 不存在时：

```bash
python -I 07_Pipeline_Script/pipeline/extract_pdf_text.py --pdf "[PDF_PATH]"
```

- 然后只读：摘要、引言、核心方法、主要实验、局限对应页。
- 不整本通读；不把全文粘进 cache。
- cache 只写论文事实，不写项目判断、不写 Idea。

### 2.3 cache 结构

```markdown
# <完整标题> — Cache

> PDF: `<PDF_PATH>`
> 生成日期: [YYYY.MM.DD]
> 本次实读页码: p[X]–p[Y]

## 0. 元数据
- 完整标题：
- 作者：
- arXiv / venue：
- 年份 / 状态：
- 代码 / 数据：

## 1. 问题与贡献
- 研究问题：
- 核心假设：
- 主要贡献：
- 与 prior work 的差异：

## 2. 方法与关键公式
- 输入 / 表示：
- 关键模块与流程：
- 关键公式与符号：
- 训练 / 推理成本：

## 3. 实验与证据
- 数据集：
- 指标 / 基线：
- 主要结果（论文报告值，未复现）：
- 消融 / 失败案例：

## 4. 局限与未核验
- 作者承认的局限：
- 未核验 / 不确定：
- 不能直接迁移的点：

## 5. 页码索引
- 摘要：p[X]
- 方法：p[X]–p[Y]
- 实验：p[X]–p[Y]
- 局限：p[X]
```

---

## 3. Phase B — 判断适用项目

只读 `04_Projects/PORTFOLIO.md` 的 `## 总览` 表格，不读各项目全文。

对每个 active 项目给出：

| Project | Priority | 理由 |
|---|---|---|
| [PROJECT] | P1 / P2 / P3 / Archive | 一句话 |

定义：

- **P1**：直接相关，可能改变路线、实验设计或关键假设。
- **P2**：提供可迁移方法、数学工具或评价机制。
- **P3**：重要 prior work / 强基线 / 背景；不写 PI。
- **Archive**：弱相关或当前不投入；不写 PI。

只有 **P1 / P2** 进入 Phase C。同一论文可以同时适用多个项目。

---

## 4. Phase C — 写 PI

### 4.1 对每个 P1 / P2 项目

1. 读该项目 `README.md`、`RESEARCH.md`、`plan.md` 的相关节。
2. 只读该项目 `Paper_insight/` 中 PI 的标题/ID，用于查重；不读历史 PI 正文。
3. 若同一论文已有 PI：更新该条目，不新建。
4. 若无：按该项目现有 PI 前缀和最大编号 +1 分配 `[DOM]-PI-NNNN`。

### 4.2 写入位置

```text
04_Projects/<PROJECT>/Paper_insight/[PROCESS_DATE].MD
```

- 文件存在：追加 PI 条目，不覆盖。
- 文件不存在：用下面的结构新建。

### 4.3 PI 结构

```markdown
# Paper Insight — <PROJECT>

## 精读笔记

### <DOM>-PI-NNNN — <完整标题>

- **为什么与本项目相关**：
- **数学工具/定理**：
- **可借鉴到本项目的点**：
- **Prior-work 对比**：
- **局限/不能直接迁移的点**：
- **未核验/不确定**：
- **MATH-CANDIDATE**：yes / no
  - 候选数学主题：
  - 为什么可能跨项目复用：
- **IDEA-CANDIDATE**：yes / no
  - 候选研究问题：
- **关联已有实验**：`<DOM>-EXP-NNNN`（只填已在 `plan.md` / `protocol.md` 注册的 EXP-ID；没有写“无”）
- **候选实验（未分配 EXP-ID）**：（只描述候选；不写 `EXP-NNNN` 占位号；来源由本 PI-ID 追溯）
- **关联 Idea**：

### 4.4 硬规则

- **不写论文细节**：作者、venue、链接、PDF/cache 路径、核心方法/机制、实验数字都只在 cache；PI 需要时写 `见 cache §…`。
- 不建 PI Index；不写维护规则。
- 不写 `plan.md` / `protocol.md` / `reports.MD`。
- 不分配新 `EXP-ID`，不写未注册的 `<DOM>-EXP-NNNN` 占位号；`EXP-ID` 只由项目 agent 在 `plan.md` 分配。
- 不读其他项目 PI 正文、历史 PI 全文、整本 PDF。
- 若没有 P1/P2：不写 PI，只在最终摘要说明。

---

## 5. Phase D — 更新 method / Idea

只有存在 `IDEA-CANDIDATE: yes`，或论文确实提出可复用方法/机制时才执行。否则跳到 Phase E。

### 5.1 读取

- 刚写的 PI 与 cache。
- `03_Research_Ideas/drafts/[PROCESS_DATE]/_INDEX.md`（没有则新建最小索引）。
- 相关既有 `<method_slug>.md` 的 §0 和 §2。
- `03_Research_Ideas/Idea_Registry.yaml` 中相关条目。
- `03_Research_Ideas/PAPER_IDEAS_Versions/` 中文件名日期最大的 version，只读相关节。
- 适用项目 `reports.MD` 中相关实验结论节。

### 5.2 查重

- 相同或高度重叠的 method：更新现有文件，不新建。
- 只是现有方法的补充：只更新对应 `<method_slug>.md` 的 §2 项目节。
- 证据不足：不建 method，只在 PI 保留 `IDEA-CANDIDATE`。

### 5.3 method 文件

位置：

```text
03_Research_Ideas/drafts/[PROCESS_DATE]/<method_slug>.md
```

若不想混入当天批次，可用 `03_Research_Ideas/drafts/[PROCESS_DATE]_single_<method_slug>/`。

结构：

```markdown
---
id: DRAFT
type: research_idea_draft
title: "<方法名>"
kind: method          # program | method | component | benchmark | theory
method_slug: "<slug>"
related_projects: [PROJECT_A, PROJECT_B]
source_cache: ["<CACHE_PATH>"]
tier: B
lifecycle: candidate
evidence_level: E1
created_at: [YYYY.MM.DD]
updated_at: [YYYY.MM.DD]
---

# <方法名>

## 0. 总览

一句话：

| Project | 相关性 | 状态 | 最佳切入点 | 证据 | 关联 PI | 章节 |
|---|---|---|---|---|---|---|
| [PROJECT] | 高/中/低 | idea_only |  |  |  | §2.1 |

## 1. 方法详情

### 1.1 研究问题
### 1.2 核心假设
### 1.3 机制 / 方法构想
### 1.4 与现有工作的实质差异
### 1.5 证据与反证
### 1.6 风险与失败模式
### 1.7 开放问题

## 2. 项目应用

### 2.1 [PROJECT]

- 项目缺口：
- 适配方式：
- 需要改动：
- 验证方式：
- 关联 PI：
```

### 5.4 更新 `_INDEX.md`

```markdown
# Draft Index — [PROCESS_DATE]

| File | Type | Project | Method / Topic |
|---|---|---|---|
| `<method_slug>.md` | method | [PROJECT] | [一句话] |

## 项目判断

| Project | Adopted | Rejected | Key reason | Next |
|---|---|---|---|---|
```

已有 `_INDEX.md`：追加/更新本行，不覆盖其他行。

### 5.5 可选更新 PAPER_IDEAS

默认 **不更新**。只有 `UPDATE_PAPER_IDEAS: yes` 时：

- 当天 `PAPER_IDEAS_Versions/[PROCESS_DATE].md` 存在：直接改相关节。
- 不存在：复制文件名日期最大的 version 到当天文件，再改相关节。
- 不建 `PAPER_IDEAS_LATEST.md`；不改历史日期文件。
- 无实质变化写 `No material ranking change`。

---

## 6. Phase E — 最终摘要

只输出一次：

```text
cache:
- <CACHE_PATH>

适用项目:
| Project | Priority | Reason |
...

写入:
- PI: <path>（<PI-ID>）
- method: <path>（新建 / 更新）
- _INDEX.md: <path>
- PAPER_IDEAS: <path>  # 未更新则写 “未更新”

可移植方法:
- <X> → <Y>（来源 PI/候选）；是否应用？

缺失 / 冲突:
- ...
```

---

## 7. 硬规则（所有阶段）

- 不整本读 PDF；先 cache，再定点补读。
- 不把论文摘要、方法细节、实验数字重抄进 PI；这些只在 cache。
- 不读所有历史 PI、所有 PAPER_IDEAS 全文、其他项目无关文档。
- 不修改 `plan.md` / `protocol.md` / `reports.MD`。
- 不创建 `_run/candidates.yaml`、PI Index、Paper Note / Concept / Prior Work 目录。
- 不覆盖已有 PI / method；只追加或更新。
- 同一论文适用多个项目时：**cache 只写一次；每个适用项目各写一条 PI**。
- 越界时停止并输出 `READ_OUT_OF_SCOPE: <path>`，不要擅自读取。
