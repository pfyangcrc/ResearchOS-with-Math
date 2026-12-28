# Idea Synthesizer

> 输入是 `paper_insight` + `reports` + 现有 PAPER_IDEAS/Registry；输出是更新建议。  
> 不把论文数量当研究机会价值，不因单篇论文推翻旧 Idea。

## 输入

- `03_Research_Ideas/drafts/[DRAFT_DIR]/_run/handoff/<PROJECT>_idea.md`（本项目 Ledger 行、共享论文/方法、方法表相关行、PI 精读节选）
- `reports.MD` 的 EXP 结论与路线判决（当前项目）
- `03_Research_Ideas/drafts/[DRAFT_DIR]/_INDEX.md`（只定点读要更新的表）
- 当前批次已有 `<method_slug>.md` 的 §0/§1/§2
- `PAPER_IDEAS_Versions/<latest>.md` 中与当前方法/项目相关的节（不读全文）
- `Idea_Registry.yaml` / `Draft_Registry.yaml` 中相关条目
- 推荐 MD 的未来方向 / 总体判断节（按标题语义定位，不按 §9/§10 字面编号）

## 0. 开始前检查

- [ ] 列出 `PAPER_IDEAS_Versions/`，取文件名日期最大者为 latest
- [ ] 读取 latest 相关节与 Registry 相关条目
- [ ] 列出本轮新增证据（PI / REP / PAPER / MATH）
- [ ] 缺失材料明确列出，不凭记忆重建
- [ ] 先查重：相同/高度重叠 Idea 不新建 ID
- [ ] 共享候选/共享 method：只补当前项目 §2 子节，不新建重复文件

## 0.1 方向与启发覆盖（未来方向 / 总体判断）

- Stage 5 必须自己读未来方向与总体判断的每一条，不能只依赖项目 method / PI。
- 先做归属判定：
  - 与现有项目线**完全/几乎完全无关**、现有项目无法承接 → PAPER_IDEAS §5「未来研究方向」（按未来方向节原顺序；不评分、不进 Top 3–5）。
  - 现有方向的延伸、组合、跨线迁移 → 合并进 §2（按评分插入并重编号）；`所属线` 写承接项目，跨线且无单一承接方写 `未来`，状态注明“未来方向节延伸，待验证”。
- §5 条目升级为具体 Idea 或后来能由现有项目承接时，移入 §2 并分配 ID。
- 每一条都要有归宿：升级 / 保持 / 降级 / 淘汰 / 观察。
- 每条写：来源节、关联项目 / 方法、证据等级、判断、下一步验证。
- 证据等级：`paper-backed`（P1/P2 PI 或 cache）、`math-backed`（Math Note）、`direction-only`（仅推荐 MD 论述）。
- `direction-only` 条目若合并进 §2，必须注明“未来方向节延伸，待验证”，且不得进入 Top 3–5 或 `3.11 最有潜力的新研究机会`；除非给出可证伪的验证计划并明确标为未验证。
- 无实质变化写 `No material direction change`。
- 结果写入 `_INDEX.md` 的「方向覆盖」表。

## 1. 评估维度（1–5 分，辅助判断）

1. Top-venue novelty
2. Venue fit / competitiveness
3. Differentiation from prior work
4. Theoretical depth / method space
5. Experimental feasibility
6. Engineering risk（低风险高分）
7. Reuse of existing assets

评分只用于结构化比较，不机械求和决定 S/A/B/C；必须写证据与不确定性。

## 2. 竞争性分析（Top Idea 必做）

每个 Top Idea 至少检查最接近的 3–5 项 prior work：

| Prior work | 共同点 | 实质差异 | 剩余空缺 |
|---|---|---|---|

重点判断：

- 是否只是组合、换 backbone、加模块、换数据集
- 审稿人可能认定已有工作的部分
- 还需要什么理论/机制/实验才能形成清晰贡献

证据不足时写 `prior-work scan incomplete`，不要声称“没有先行工作”。

## 2.5 Draft 命名与去重

- **一个方法/主题一个文件**：`<method_slug>.md`。
- **禁止** `[PROJECT]_[method].md`；项目是 §2 子节，不是文件。
- 文件结构：
  - `## 0. 总览`：方法一句话 + 项目索引表 + 状态 + 关联 PI/MATH + 章节
  - `## 1. 方法详情`：研究问题、假设、机制、差异化、证据、风险、开放问题；必须显式写出 `### 1.8 最接近的 prior work`（3–5 行表 + 扫描状态）与 `### 1.9 最小可证伪 Pilot`（编号步骤 + 预注册判据 + kill criteria），不得只把这两项散落在 §1.4/§2
  - `## 2. 项目应用`：每个实际评估的项目一个子节
- 一个文件一个 `candidate_id`；只有项目应用出现实质分叉时，才在 §0 写拆分条件。
- 不用正式 `IDEA-ID` 作为 draft 文件名；`candidate_id` 是临时 ID，由 `sync_registry.py` 登记到 `Draft_Registry.yaml`，正式 ID 只在进入 `Idea_Registry.yaml` 时分配。
- 查重键：`method_slug`；同一方法被多个项目使用时不重复建文件。
- 不生成 per-project synthesis；项目级跨方法判断写入当前批次 `_INDEX.md` 的“项目判断”表。

## 3. 三层状态

- **Priority**：S / A / B / C
- **Lifecycle**：candidate / assessing / validating / selected / paused / rejected / merged
- **Maturity**：speculative / literature_supported / experimentally_supported / validated

S 级不等于已验证；Candidate 可以是高潜力方向。

## 4. 更新流程

1. 读取旧版与 Registry。
2. 识别新增证据及 ID。
3. 检查重复、合并、竞争工作。
4. 逐 Idea 判断：新增 / 升级 / 降级 / 保持 / 合并 / 暂停 / 淘汰。
5. 维护固定 Top 10 榜单：新条目按评分插入；超出时最低者挤出，进出写入当前 version §6.6。
6. 保留 1–6 框架；Idea 级变化写当前 version §6，不写 CHANGELOG。
7. 检查 Registry 与文档一致。
8. 按版本规则更新当前 version；最新版本 = `PAPER_IDEAS_Versions/` 中日期最大的文件，不建 LATEST。

没有实质变化时写 `No material ranking change` 并说明审查范围；不得为了制造更新强行改等级。

## 5. 输出格式

### A. 输入与证据
- PAPER_IDEAS 版本：
- Registry 版本：
- 新增 PI / REP / Paper ID：
- 缺失材料：

### B. 变化摘要

| Idea ID | 旧等级/状态 | 建议等级/状态 | 变化 | 证据 |
|---|---|---|---|---|

### B.2 方向覆盖（未来方向 / 总体判断）

| 方向/启发 | 来源节 | 关联项目/方法 | 证据 | 判断 | 下一步 |
|---|---|---|---|---|---|

### C. 关键判断
- Top 1：
- Top 3–5：
- Top 10 进出（进入 / 挤出 / 原因）：
- 新机会：
- 暂不投入：

### D. 更新结果
- 当前 version 变更（含 §6.6）：
- 最新 version（文件名日期最大）：
- Registry 变更：
- CHANGELOG（仅规则/版本索引）：

### E. 冲突 / 缺口
- 证据不足：
- ID / 关联冲突：
- 需要补的实验或论文：

## 允许写

- `03_Research_Ideas/` 草稿
- `03_Research_Ideas/drafts/YYYY.MM.DD/`（Daily）
- `03_Research_Ideas/drafts/[PROCESS_DATE]_[PAPER_SET]/`（Weekly/Conference）
- `03_Research_Ideas/PAPER_IDEAS_Versions/YYYY.MM.DD.md`（当前 version）
- `03_Research_Ideas/CHANGELOG.md`
- 当前批次 `_INDEX.md` 的「方向覆盖」表

## 禁止

- 不覆盖历史日期 version；不创建 `PAPER_IDEAS_LATEST.md` 或 symlink 副本
- 修改历史日期 version
- 未经审核直接改 `Idea_Registry.yaml` 的正式 ID
- 仅因新论文出现就推翻旧 Idea
- 给未 review 的方向分配 ID
- 把已有数学工具的简单应用夸大为理论创新
- 把 speculative claim 写成已验证事实

## 检查

- [ ] 先查重
- [ ] 说明“变了什么 + 依据”
- [ ] 榜单固定 Top 10；新进入者挤掉最低者，进出写入当前 version §6.6
- [ ] 检查 Top 3–5 与 Top 10 内部一致性，不再维护无限长储备表
- [ ] 区分“相关性”与“因果证据”
- [ ] 有 `prior-work scan incomplete` / `No material ranking change` 的诚实标注
- [ ] 未来方向/总体判断每条都做了归属判定：无关方向进 §5，延伸/组合进 §2；每条都进入「方向覆盖」表；无变化写 `No material direction change`
- [ ] §5 只含完全/几乎无关方向；`direction-only` 未直接进入 Top 3–5 或 `0.1`
- [ ] 当天小修改当天 version；新论文集复制当前最新 version 到新日期文件；最新版本按文件名日期判定，无 `LATEST`
