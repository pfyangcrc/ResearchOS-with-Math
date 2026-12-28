# 07_Pipeline_Script

> 可复用处理脚本目录。论文流程分为两个独立流程：`Paper_download/` 属于 `PAPER_DOWNLOAD`（下载 + 归档 `PAPER_INDEX.md`）；`pipeline/` 属于 `PAPER_PIPELINE`（从已就绪 PDF 开始的后续处理），两者互不调用。

## 目录

```text
07_Pipeline_Script/
├── Paper_download/
│   ├── download_papers.py          # PAPER_DOWNLOAD 单入口（按路径分派下载器）
│   ├── Download_daily/
│   │   ├── download_daily.py
│   │   └── legacy/
│   ├── Download_weekly/
│   │   ├── download_weekly.py
│   │   └── legacy/
│   └── Download_conference/
│       ├── AAAI/
│       │   ├── download_conference.py
│       │   └── legacy/
│       ├── ACL/
│       ├── COLM/
│       ├── COLT/
│       ├── CVPR/
│       ├── EMNLP/
│       ├── ICLR/
│       ├── ICML/
│       ├── IJCAL/
│       ├── INTERSPEECH/
│       ├── MICCAI/
│       ├── MLSYS/
│       ├── NDSS/
│       └── UAI/
├── pipeline/
│   └── README.md
└── README.md
```

## 三类脚本

### A. 按时间更新的脚本

脚本会随日期/批次调整，需要保留历史版本：

```text
07_Pipeline_Script/
└── Paper_download/
    └── [来源]/[会议或任务]/
        ├── [脚本文件]
        └── legacy/
            ├── YYYY.MM.DD_[脚本文件]
            └── ...
```

规则：

- 当前 canonical 版本放任务目录根部。
- 每次按日更新前，把当天版本复制到 `legacy/YYYY.MM.DD_[脚本文件]`。
- `legacy/` 只归档，不再修改、不默认执行。
- 适用于下载、抓取、按日解析等会随输入格式/日期变化的脚本。

### B. 不分时间、可复用的脚本

脚本逻辑与日期无关，通过参数处理不同批次，不需要 legacy：

```text
07_Pipeline_Script/
└── [脚本名]/
    └── [脚本文件]
```

规则：

- 不建 `legacy/`；版本历史交给 Git。
- 脚本必须接受路径/配置参数，不硬编码日期。
- 修改后直接覆盖 canonical 文件；Git commit 保留历史。

### C. 编排器与确定性脚本（已实现）

`pipeline/` 存放 `PAPER_PIPELINE` 的编排器和无 LLM 辅助脚本：

- `run_pipeline.py`：Pre-Stage、项目级短会话、全局阶段、校验与最终摘要。
- `pipeline_common.py`：共享路径、标题归一化、PDF 校验、PAPER_PIPELINE 标记切片。
- `list_projects.py`、`dedupe_candidates.py`、`resolve_pdf.py`、`extract_pdf_text.py`、`validate_run.py`、`summarize_run.py`。

脚本契约与用法见 `pipeline/README.md`；执行模型见 `06_AI_Workflows/PAPER_PIPELINE.md` 的 `0.4` / `0.5` / `0.6`。

## 通用规则

- 一个任务一个子目录；Conference 一个会议一个子目录。
- 脚本必须接受路径参数，不硬编码单次日期/项目。
- 默认输出到输入 MD 所在目录；可用 `--out` 覆盖。
- 重复运行应幂等：已存在 PDF/文件默认跳过。
- 原始 Daily / Weekly / Conference MD 不修改。

## 当前脚本

| 脚本 | 类型 | 用途 |
|---|---|---|
| `Paper_download/download_papers.py` | 可复用单入口 | `PAPER_DOWNLOAD` 单入口：按 MD 路径分派 Daily / Weekly / Conference 下载器 |
| `Paper_download/Download_daily/download_daily.py` | 按时间更新 | 下载 Daily MD 中引用的 arXiv 论文 |
| `Paper_download/Download_weekly/download_weekly.py` | 按时间更新 | 下载 Weekly MD 中 `###` 标题对应的 arXiv 论文 |
| `Paper_download/Download_conference/<会议>/download_conference.py` | 按会议更新 | 下载该会议 MD 中的 CVF / arXiv / 直接 PDF 链接 |

所有下载脚本都按完整标题命名；已存在有效 PDF 或跨目录命中同标题 / arXiv ID 时直接跳过，不复制；重复论文视为推荐文档未推荐。

## 使用

```bash
# PAPER_DOWNLOAD 单入口（Daily / Weekly / Conference 自动分派）
python -I 07_Pipeline_Script/Paper_download/download_papers.py \
  --md 01_Literature_Intelligence/Daily/2026.12.14/2026.12.14.MD

# Daily（独立脚本）
python -I 07_Pipeline_Script/Paper_download/Download_daily/download_daily.py \
  --md 01_Literature_Intelligence/Daily/2026.11.17/2026.11.17.MD

# Weekly
python -I 07_Pipeline_Script/Paper_download/Download_weekly/download_weekly.py \
  --md 01_Literature_Intelligence/Weekly/2026.11.16-2026.11.22/2026.11.16-2026.11.22.MD

# Conference（选择对应会议目录）
python -I 07_Pipeline_Script/Paper_download/Download_conference/CVPR/download_conference.py \
  --md 01_Literature_Intelligence/Conference/GPT-CVPR.MD
```

Daily 不传 `--md` 时，默认查找 `01_Literature_Intelligence/*/*.MD` 的最新文件。
