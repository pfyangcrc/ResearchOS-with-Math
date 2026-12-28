# PAPER_DOWNLOAD — 论文下载与归档

> 适用：给定一份 Daily / Weekly / Conference 推荐 MD，把其中引用的论文下载到 MD 所在目录，并登记到 `PAPER_INDEX.md`。  
> **本流程与 `PAPER_PIPELINE.md` 是两个独立流程。** 本流程只做“下载 + 归档”，在论文就绪后停止；去重筛选、精读、Ledger、PI、draft 与全局汇总属于 `PAPER_PIPELINE.md`，由用户另行启动。

## 0. 执行顺序

```text
PAPER_DOWNLOAD（本流程）
  1. 解析推荐 MD 中的论文标题 / arXiv ID
  2. 检查已有 PDF 与 PAPER_INDEX（重复直接跳过，不复制）
  3. 下载缺失 PDF 到 MD 所在目录
  4. 将新 PDF 登记到 PAPER_INDEX.md（归档）
  5. 输出一次下载摘要后停止
```

不调用 LLM 做筛选或判断；下载、去重、索引全部由脚本完成。

## 1. 单入口

```text
推荐文档（文件或目录）：[RECOMMENDATION_INPUT]
流程：06_AI_Workflows/PAPER_DOWNLOAD.md
```

执行：

```bash
python -I 07_Pipeline_Script/Paper_download/download_papers.py \
  --md <MD_FILE>
```

- 可选 `--dry-run`：只解析、去重并列出计划，不下载、不写 `PAPER_INDEX.md`。
- 脚本按 MD 路径自动分派到对应下载器：

| 来源 | 下载器 |
|---|---|
| `01_Literature_Intelligence/Daily/` | `07_Pipeline_Script/Paper_download/Download_daily/download_daily.py` |
| `01_Literature_Intelligence/Weekly/` | `07_Pipeline_Script/Paper_download/Download_weekly/download_weekly.py` |
| `01_Literature_Intelligence/Conference/GPT-<VENUE>.MD` | `07_Pipeline_Script/Paper_download/Download_conference/<VENUE>/download_conference.py` |

各下载器的独立用法见 `07_Pipeline_Script/Paper_download/README.md`。

## 2. 规则

- 解析范围覆盖 MD 中所有论文引用：各项目 `推荐论文`、数学方法表「所属论文」列、以及显式参考链接（如 §9 未来方向节）；`拓展研究` 属研究方向而非论文，不下载。链接给出的 arXiv ID 需与标题一致，否则按标题重新解析。
- 默认输出到推荐 MD 所在目录；可用 `--out` 覆盖。
- 原始 Daily / Weekly / Conference MD 不修改。
- PDF 文件名使用完整论文标题，可保留空格；标题中的 `:`、`/` 等字符替换为 `_` 或空格。
- 已存在有效 PDF（本批次目录内，或 `01_Literature_Intelligence/` 其他批次同归一化标题）直接跳过：**不复制、不重新下载、不重新建档**。
- 新下载或已手动放入但尚未登记的 PDF，写入 `01_Literature_Intelligence/PAPER_INDEX.md`（arXiv ID / 标题 / 相对 PDF 路径）——即本流程的“归档”。
- 无法识别链接或解析不到 arXiv ID 的论文输出 `MISS` / `MANUAL` 并记入缺失清单，不阻塞其余论文。
- 幂等：重复执行同一 MD 只输出 SKIP，不产生新下载或新索引行。
- 不创建 `cache/`、`text/`、`draft/`、Ledger、PI 或任何 `03_Research_Ideas/` 产物；这些属于 `PAPER_PIPELINE.md`。

## 3. 输出

终端只报一次摘要（中文）：

```text
已完成：
- PDF 目录：...
- 新下载：N；跳过：M；重复：K
- PAPER_INDEX 新增：R 行

缺失 / 失败：
- ...
```

报告后停止，不自动启动 `PAPER_PIPELINE`。
