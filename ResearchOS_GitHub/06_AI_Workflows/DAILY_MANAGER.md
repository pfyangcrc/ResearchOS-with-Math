# Daily Manager

> Stage 3.5 执行：在当前批次 `PAPER_CANDIDATE_LEDGER.md` 写入 `Triage` / `Reason`；不在摘要筛选阶段定稿。

## 输入
- 当前批次 `PAPER_CANDIDATE_LEDGER.md`
- Ledger 指向的 PI 条目（按 PI-ID / 标题定位，只读对应 `##` 节）
- 当天 `01_Literature_Intelligence/Daily/YYYY.MM.DD/` 的 MD（仅作推荐理由参考）
- 需要核验时只读对应 PDF 页

## 输出
- 在 Stage 3.5 更新当前批次 `PAPER_CANDIDATE_LEDGER.md` 的 `Triage` / `Reason`
- 不写 `Paper_insight`；PI 已由 Paper Agent 在 Stage 2 完成
- 项目进度异常时，只在最终摘要提示，不直接改 plan/reports

## 允许写
- 当前批次 `03_Research_Ideas/drafts/[DRAFT_DIR]/PAPER_CANDIDATE_LEDGER.md` 的 `Triage` / `Reason` 列

## 禁止
- 写 `Paper_insight`、读整份 PI 文件或其他项目 PI 正文
- 生成 Paper Note / Math Note / Concept / Prior Work（`02_Knowledge_Base/`）
- 更新 `05_Reviews/`（该目录已删除）
- 另外新建 `Reading_Queue_*`（triage 已并入 Ledger）
- 直接改 PAPER_IDEAS 正式版本
- 直接改 Project Protocol
- 重命名/覆盖原始 Daily MD
- 创建 `runs/` / `experiments/` / `decisions/` / `reports/` 目录

## 检查
- [ ] 论文全名
- [ ] 1–2 句“我的筛选理由” + 关联；P1/P2 不能只写推荐 MD 推荐
- [ ] 重复论文未进入 Ledger；没有为重复论文写 Triage
- [ ] 没有把 Daily 推荐理由当成最终研究判断
- [ ] Ledger 的 `Triage` / `Reason` 已在精读后更新；无重复 Key
- [ ] 读论文后的沉淀只落在 paper_insight；Idea 草稿由 Idea Synthesizer 单独写
