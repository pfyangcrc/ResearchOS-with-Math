# 01_Literature_Intelligence

> **Lean Mode**：用户主要阅读 `Paper_insight`、Idea/method draft、Math Note；本目录的索引/Ledger 只作内部核对，不展开汇报。

> 信息入口，不是研究判断层。Daily / Weekly / Conference 是原始输入；全局 triage 由当前批次的 `PAPER_CANDIDATE_LEDGER.md` 承担。

## 目录

```text
Weekly/      每周论文周报 + 已下载 PDF（原名保留）
Daily/       每日推荐 MD + 已下载 PDF（按日期）
Conference/  会议/期刊检索 MD
PAPER_INDEX.md           论文索引（arXiv ID / arXiv 标题 / PDF 路径）
```

## PDF cache / text

每个推荐 MD 所在目录（`SOURCE_MD_DIR`）下：

```text
cache/
├── _CACHE_INDEX.yaml
└── <PDF 同名>.md
text/
└── <PDF 同名>.txt
```

- `text/`：`pdftotext` 一次性抽取的全文，只用于定位/grep，不整篇送入模型。
- `cache/`：首次精读时写入的摘要、引言、核心方法、主要实验、局限，带页码。
- 后续项目优先读 `cache/`；缺细节时只读 `text/` 或 PDF 对应页，不重读整篇。
- 只对 P1/P2 精读论文建 cache；P3 按需，Archive 不建。

## 不可违反的规则

1. **原始 Daily / Weekly / Conference MD 不修改。** 推荐理由、链接、日期都保留。
2. **不重复下载、不复制。** 先查 `01_Literature_Intelligence/PAPER_INDEX.md` 和现有 PDF 库；按 arXiv ID + 归一化标题去重；已存在有效 PDF 直接跳过，视为推荐文档未推荐。
3. **PDF 文件名用完整标题**，不用 `2601.xxxxx.pdf`。
4. **Triage 用论文全名**，不用缩写。
5. **推荐 MD 只作为参考，不是筛选结论。** 推荐理由可以摘录，但不能替代自己的判断。
6. **当前批次 `PAPER_CANDIDATE_LEDGER.md` 必须写 `Triage` 与 `Reason`：**
   - Triage：Deep / Fast / Ref / Archive
   - Reason：我的筛选理由
   - Deep / Fast：说明它与 Project/Idea/瓶颈的具体关系，或可迁移机制/数学工具
   - Ref：说明为什么只作竞争/背景
   - Archive：说明为什么不处理
   - 推荐理由只放在“参考”位置，不放在“Reason”位置
7. **Daily 不直接改 PAPER_IDEAS。** 只有经过综合判断的论文才进入 L3。
8. **Weekly 负责覆盖与缺口检查**，不是把 Daily 再抄一遍。

## Triage 排序

- Ledger 按批次日期/论文集归档。
- 同一批次内按：Deep > Fast > Ref > Archive。
- 每条至少包含：完整标题、Triage、Reason、涉及项目。

## 每日流程

1. 读当天 Daily MD，理解推荐理由；推荐理由只作参考。
2. 检查 PDF 是否已存在；缺失才下载。
3. 摘要筛选阶段只生成项目候选记录；**不要据此定稿 Triage**。
4. 项目精读完成后，执行 Stage 3.5：基于当前批次 Ledger 与其指向的 PI 条目，在 `PAPER_CANDIDATE_LEDGER.md` 写 `Triage` 与 `Reason`。
5. 不直接改 Idea 排名。

## 每周流程

1. 运行 Weekly Discovery（见 `Discovery_Config.yaml`）。
2. 检查本周主题覆盖：至少 2 个主主题 + 1 个轮换主题。
3. 合并 Daily 中遗漏的高价值论文。
4. 生成 `Weekly/YYYY-WXX.md`；无高价值论文也要记录检索范围与结论。
5. 把本周新论文送入 Idea Review 的候选池，但不强制改排名。

## 下载脚本

下载与归档是独立流程 `06_AI_Workflows/PAPER_DOWNLOAD.md`；后续处理由 `06_AI_Workflows/PAPER_PIPELINE.md` 单独启动。单入口：

```bash
python -I 07_Pipeline_Script/Paper_download/download_papers.py \
  --md 01_Literature_Intelligence/Daily/2026.12.14/2026.12.14.MD
```

按 MD 路径自动分派到 Daily / Weekly / Conference 下载器；脚本会优先解析 MD 中的 arXiv 链接，检查目标文件是否已存在，并把新 PDF 登记到 `PAPER_INDEX.md`。

## 处理脚本

- 下载脚本放 `07_Pipeline_Script/Paper_download/`；编排/确定性脚本放 `07_Pipeline_Script/pipeline/`；不要放在 Daily/Weekly 子目录。
- 按时间更新的脚本：`<task>/[脚本文件]` + `<task>/legacy/YYYY.MM.DD_[脚本文件]`。
- 不分时间、可复用的脚本：`<task>/[脚本文件]`，不建 `legacy/`，历史交给 Git。
- 脚本接受路径参数，不硬编码单次日期/项目。
- 不覆盖原始 Daily / Weekly / Conference MD。

## 候选预记录

- 单项目筛选后，可能进入数学汇总或 PAPER_IDEAS 的论文记录到当前批次的 `03_Research_Ideas/drafts/YYYY.MM.DD/PAPER_CANDIDATE_LEDGER.md`。
- 按 arXiv ID / 归一化标题去重；已存在只补项目相关性、数学候选、Idea 候选，不重复建行。
- 该文件不是正式 Idea，也不替代 `Paper_insight/YYYY.MM.DD.MD`；本表同时承担全局 triage（`Triage` / `Reason`）。
