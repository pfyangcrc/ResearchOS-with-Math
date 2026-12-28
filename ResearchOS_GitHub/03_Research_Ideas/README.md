# 03_Research_Ideas

> 全局研究机会管理中心。PAPER_IDEAS 不属于任何单个项目。  
> `IDEA_SYNTHESIZER` 写本目录草稿/建议，并按版本规则更新 `PAPER_IDEAS_Versions/YYYY.MM.DD.md`；`PAPER_ANALYST` 只写项目 `Paper_insight/YYYY.MM.DD.MD`、当前批次 `PAPER_CANDIDATE_LEDGER.md` 与 `cache/`/`text/`，不写 Idea 草稿。

## 文件

- `PAPER_IDEAS_Versions/` — **唯一正式版本目录**，按 `YYYY.MM.DD.md` 保存全量快照。
- **最新版本 = 文件名日期最大的 `YYYY.MM.DD.md`**；按文件名字典序排序即可，不建 `PAPER_IDEAS_LATEST.md`。
- `Idea_Registry.yaml` — 正式 ID、状态、关联关系的唯一真相源。
- `Draft_Registry.yaml` — 本批草案的临时 `candidate_id`、方法与 Math Note 关联；不替代正式 Registry。
- `CHANGELOG.md` — 规则/系统变更与版本索引；Idea 级进出见当前版本 §6.6（2026.11.23 起）。
- PAPER_IDEAS §4 只保留数学储备摘要；完整工具清单、方向映射与可证伪命题在 `02_Knowledge_Base/Mathematical_Tools/AGENDA.md`。

## Draft 目录与命名规则

Draft 按日期/论文集归类：

| 来源 | 目录 |
|---|---|
| Daily 推荐清单 | `drafts/YYYY.MM.DD/` |
| Weekly 论文集 | `drafts/YYYY.MM.DD_<paper_set>/` |
| Conference 论文集 | `drafts/YYYY.MM.DD_<paper_set>/` |

Draft 文件名按“方法/主题”命名，**一个方法一个文件，不要用正式 Idea ID 作为文件名**。

| 类型 | 文件名 | 用途 |
|---|---|---|
| 方法/主题草稿 | `<method_slug>.md` | §1 写方法本身；§2 写各项目应用 |

文件结构：

- `## 0. 总览`：方法一句话、项目索引表、状态、关联 PI/MATH、章节
- `## 1. 方法详情`：研究问题、假设、机制、差异化、证据、风险、开放问题；必须显式包含 `### 1.8 最接近的 prior work`（3–5 行表 + 扫描状态）与 `### 1.9 最小可证伪 Pilot`（编号步骤 + 预注册判据 + kill criteria）
- `## 2. 项目应用`：每个实际评估的项目一个子节

示例：

```text
drafts/2026.11.17/tool_dependency_q_graph.md
drafts/2026.11.17/block_structured_basis.md
```

规则：

- `<method_slug>` 使用小写 snake_case，描述方法而不是项目。
- 禁止 `[PROJECT]_[method].md`；项目名只出现在 §2 标题和 frontmatter 的 `related_projects`。
- 同一方法被多个项目使用：只建一个 `<method_slug>.md`，各项目写 §2 子节。
- 一个文件一个 `candidate_id`；只有项目应用出现实质分叉时，才在 §0 写拆分条件。
- 不允许用 `DEMO1-IDEA-005_xxx.md` 这类正式 ID 命名 draft。
- 正式 `<DOMAIN>-IDEA-NNN` 只在 Stage 5 审核通过、进入 Registry 时分配。
- 查重键：`method_slug`；同一方法不重复建文件。
- 不再生成 per-project synthesis；项目级跨方法判断写入当前批次 `_INDEX.md` 的“项目判断”表。确有需要时只保留一个批次级 `_SYNTHESIS.md`。
- 2026-11-23 之前的 `<PROJECT>_<method>.md` 视为 legacy，不删除、不改造；新批次按新规则。

## 更新流程

1. **收集证据**：Weekly/Daily、Paper Notes、Math Notes、Experiment/Run、竞争工作。
2. **查重**：先看 Registry 是否已有相同/高度重叠 Idea；不要重复创建。
3. **评估影响**：创新性、差异化、理论空间、可行性、竞争压力、资产复用。
4. **形成调整建议**：新增/升级/降级/保持/合并/暂停/淘汰。
5. **更新 Top 10 榜单**：新条目按评分插入；超出 10 条时最低者挤出，进出写入当前版本 `§6.6 榜单进出记录`。不再维护无限长榜单与各级储备表。
6. **记录版本**：Idea 级排名/进出写入当前版本 §6.6；CHANGELOG 只记规则/系统变更与版本索引；新批次或实质变化按版本规则生成新日期快照。
7. **按版本规则发布**：当天小修直接改当天 version；新论文集复制最新 version 到新日期文件，在新文件上调整。无需单独的“发布确认”，也不建 `LATEST`。

## 版本规则

`PAPER_IDEAS_Versions/` 是唯一正式版本目录；**不建 `PAPER_IDEAS_LATEST.md`，也不建 symlink 副本**。

### 最新版本判定

```text
latest = PAPER_IDEAS_Versions/ 下文件名 YYYY.MM.DD.md 的最大者
```

- 文件名固定四位数日期，字典序最大即最新。
- 读取/更新前先列出目录，取最大日期文件。
- 不靠 mtime、不靠内容里的 `updated_at`。

### 当天微小调整

- 直接编辑当天的 `PAPER_IDEAS_Versions/YYYY.MM.DD.md`。
- 不新建日期副本，不修改旧日期版本。
- 不另写一份“最新”副本。

### 榜单规模

- 主榜单固定 **Top 10 左右**，不随版本追加变长。
- 新条目按评分插入；超过 10 条时，最低者被挤出。
- 顶替流程：新条目进入第 k 名 → 原第 k 名及以下整体后移一位 → 第 10 名移出主表；每条详情随条目移动，不重写、不清空。
- 每次进出写入当前版本 `§6.6 榜单进出记录`：日期、进入、挤出、原因/去向。
- 被挤出的条目不在主表保留；完整细节在旧版本文件中，按 §6.6 的指向查阅。

### 新论文集 / 新 Daily 批次

- 找到当前最大日期文件，复制到新的 `PAPER_IDEAS_Versions/YYYY.MM.DD.md`。
- **旧版本保持不变**。
- 在新日期文件上做增删、升降级、合并，并维护 Top 10 与 §6.6。
- `CHANGELOG.md` 只加版本索引与规则/系统变更，不重复逐条 Idea 变化。

### 当天第一次 touch

- 如果当天 version 不存在：复制当前最大日期文件到当天的 `YYYY.MM.DD.md`，再在当天文件上修改。
- 如果当天 version 已存在：直接在当天文件上修改。

### 其他

- `CHANGELOG.md` 只记规则/系统变更、版本索引与跨版本摘要；Idea 级排名/进出记录写当前版本 §6.6，不重复。没有实质变化写 `No material ranking change`。
- 历史日期版本只读，不回溯修改。
- `Idea_Registry.yaml` 的 `source` 指向 `PAPER_IDEAS_Versions/` 中当前最大日期文件；规则写在 `source_rule`。
- `§6.5` 只保留最近 2 个批次、最多 12 条决策；更早条目移至 `DECISIONS_ARCHIVE.md`。批次内执行细节留在 `_INDEX.md` / method draft。

### 未来方向与总体判断（推荐文档的九 / 本期总体判断）

先做归属判定，再决定写哪里：

1. **完全或几乎完全无关**：现有项目线都无法承接、也不是任何现有方向的延伸/组合 → 写入 PAPER_IDEAS §5「未来研究方向」，顺序沿用推荐 MD §9。
2. **现有方向的延伸、组合、跨线迁移**：合并进 §2 动态候选榜单（Top 10，按评分插入、重新编号）：
   - `所属线` 写承接项目线；
   - 跨线且无单一承接方时写 `未来`；
   - `当前状态/动作` 注明“§9.x 延伸，待验证”。
3. §5 条目**不评分、不进 Top 3–5**；只有升级为具体 Idea 时才移入 §2 并分配正式 ID。
4. `3.11 最有潜力的新研究机会` 只记有具体机制/验证路径的机会；`3.12 暂不值得投入的方向` 只记排除项；Top 10 排名与逐条判断统一在 §2 / §3.1–3.10。
5. **§10.n → 逐条对应到方向 / 方法 / 项目**；无对应则记“仅背景”，结果写入当前批次 `_INDEX.md` 的「方向覆盖」表。
6. 每条方向标证据等级：`paper-backed`（P1/P2 PI 或 cache）、`math-backed`（Math Note）、`direction-only`（仅推荐 MD 论述）。`direction-only` 留在 §2 或 §5 时都必须标为未验证，不得直接进入 Top 3–5 或 `3.11`。
7. 无实质变化写 `No material direction change`；逐条结果写入当前批次 `_INDEX.md` 的「方向覆盖」表。

## ID 规则

- `<DOMAIN>-IDEA-NNN`，如 `DEMO1-IDEA-001`。
- ID 与排名解耦；排名变化不改 ID。
- `kind` 区分：`program` / `method` / `component` / `benchmark` / `theory`。
- 新 Idea 先查重，再分配新 ID；不复用已删除 ID。
- Draft 文件名不使用正式 ID；正式 ID 只在审核通过后分配。

## 当前迁移状态

- 示例保留 `DEMO1-IDEA-001` 与 `DEMO2-IDEA-001` 两条演示 Idea；实际项目可按相同结构扩展。
- 未分配 ID 的方向不得在 Paper/Experiment 中引用；先完成 domain review 再分配。

## 当前 ID 映射（示例）

| ID | Legacy rank | Title | Tier |
|---|---:|---|---|
| DEMO1-IDEA-001 | 1 | Example Idea: Projection-Error Audit | B |
| DEMO2-IDEA-001 | 2 | Example Idea: Calibration-Error Audit | B |

## Draft 迁移说明

- 2026-11-23 之前生成的 flat drafts 已迁移到 `drafts/2026.11.17/`；早期正式 ID 命名的文件视为 legacy。
- 不直接删除；`<PROJECT>_<method>.md` 视为 legacy，不再新建、不自动改造。
- 新批次按“一个方法一个文件”写入；新 draft 不再使用正式 Idea ID 作为文件名。
