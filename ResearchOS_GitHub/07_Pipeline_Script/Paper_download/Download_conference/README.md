# Download_conference

Conference 报告下载脚本。按会议拆分，每个会议目录内部与 Daily 一致：

```text
Download_conference/
├── AAAI/
│   ├── download_conference.py
│   └── legacy/
├── CVPR/
│   ├── download_conference.py
│   └── legacy/
└── ...
```

使用对应会议目录下的脚本：

```bash
python -I 07_Pipeline_Script/Paper_download/Download_conference/CVPR/download_conference.py \
  --md 01_Literature_Intelligence/Conference/GPT-CVPR.MD
```

支持的链接形式：

- CVF OpenAccess 的 `..._paper.html`：自动转换为对应 `..._paper.pdf`。
- CVF OpenAccess 的 `..._paper.pdf`：直接下载。
- arXiv `abs` / `pdf`：转换为 arXiv PDF 下载。

按完整标题命名；在 `01_Literature_Intelligence/` 内按标题去重；已存在 PDF 跳过。无法直接识别的链接输出 `MANUAL`，保留 URL 供手工下载。
