# Conference

> 会议/期刊检索原始记录。文件形如 `GPT-CVPR.MD`、`GPT-COLT.MD`。

## 规则

- 不修改原始会议 MD。
- 会议论文进入 ResearchOS 前，先核验正式 proceedings / DOI / 首次公开时间。
- 与 Weekly 重复的论文按 arXiv ID + 标题去重。
- 只把与当前研究方向相关的论文送入当前批次 `PAPER_CANDIDATE_LEDGER.md` 候选记录。

## 下载

每个会议使用独立脚本，位于 `07_Pipeline_Script/Paper_download/Download_conference/<会议>/download_conference.py`：

```bash
python -I 07_Pipeline_Script/Paper_download/Download_conference/CVPR/download_conference.py \
  --md 01_Literature_Intelligence/Conference/GPT-CVPR.MD
```

支持 CVF OpenAccess 的 `paper.html` / `paper.pdf` 与 arXiv 链接；其他来源输出 `MANUAL` 供手工下载。
