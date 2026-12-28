# Paper_download

`PAPER_DOWNLOAD` 流程（下载 + 归档 `PAPER_INDEX.md`）的脚本目录；与 `07_Pipeline_Script/pipeline/` 的 `PAPER_PIPELINE` 是两个独立流程。本目录只负责把论文下载到推荐 MD 所在目录并写入 `PAPER_INDEX.md`，不生成 cache / text / draft / PI。

所有来源共用同一套目录约定：当前脚本放任务目录根部，`legacy/` 保存历史版本。

```text
Paper_download/
├── download_papers.py           # 单入口：按 MD 路径分派到 Daily / Weekly / Conference
├── Download_daily/
│   ├── download_daily.py
│   └── legacy/
│       └── YYYY.MM.DD_download_daily.py
├── Download_weekly/
│   ├── download_weekly.py
│   └── legacy/
└── Download_conference/
    ├── AAAI/
    │   ├── download_conference.py
    │   └── legacy/
    ├── CVPR/
    │   ├── download_conference.py
    │   └── legacy/
    └── ...（每个会议一个独立目录）
```

## 单入口

```bash
python -I 07_Pipeline_Script/Paper_download/download_papers.py \
  --md 01_Literature_Intelligence/Daily/2026.12.14/2026.12.14.MD
```

流程说明见 `06_AI_Workflows/PAPER_DOWNLOAD.md`。

## 约定

- Daily / Weekly 各一个脚本。
- Conference 先按会议拆分；每个会议目录内部与 Daily 一致。
- 会议脚本可独立调整链接解析和 PDF 定位规则，不影响其他会议。
- 默认输出到输入 MD 所在目录；已存在有效 PDF 或跨目录命中同标题 / arXiv ID 时直接跳过，**不复制**。
- 新下载或已手动放入但未登记的 PDF 登记到 `01_Literature_Intelligence/PAPER_INDEX.md`。
