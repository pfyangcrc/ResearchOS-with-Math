# Daily

## 目录约定

```text
Daily/
  2026.11.16/
    2026.11.16.MD
    *.pdf
```

- `YYYY.MM.DD/YYYY.MM.DD.MD` 是当天推荐清单，原样保留。
- PDF 与 MD 同目录，文件名用完整标题。
- 下载脚本统一在 `07_Pipeline_Script/Paper_download/Download_daily/download_daily.py`；优先解析 MD 中的 arXiv 链接，并跳过已存在 PDF。

## 更新规则

1. 不改原始 MD。
2. 下载前先查现有 PDF 与 `01_Literature_Intelligence/PAPER_INDEX.md`。
3. 摘要筛选先写候选记录；精读后在当前批次 `PAPER_CANDIDATE_LEDGER.md` 写 `Triage` / `Reason`；不直接改 PAPER_IDEAS。
