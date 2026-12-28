# Download_weekly

下载 Weekly 报告中的论文到周报目录。

```bash
python -I 07_Pipeline_Script/Paper_download/Download_weekly/download_weekly.py \
  --md 01_Literature_Intelligence/Weekly/2026.11.16-2026.11.22/2026.11.16-2026.11.22.MD
```

- 解析 `### 标题` / `### **标题**` 下的论文块，提取 arXiv 或期刊 PDF 链接。
- 标题无链接时，用 arXiv API 按标题反查。
- 已在 `01_Literature_Intelligence/` 内按标题 / arXiv ID 去重；重复论文直接跳过，不复制、不重新下载，并视为推荐文档未推荐。
- 已存在同名 PDF 跳过。
- 下载后向 `PAPER_INDEX.md` 追加 arXiv ID / 标题。
