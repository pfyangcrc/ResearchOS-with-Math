# PAPER_PIPELINE — Route 2 多项目论文处理流水线

> 适用：一次论文批次需要覆盖多个项目。用户只提供“推荐文档（文件或目录）”与 `PAPER_PIPELINE.md`；流水线自动读取项目列表、按项目串行执行，最后统一做数学与 PAPER_IDEAS 汇总。  
> **下载与归档是独立前置流程（`PAPER_DOWNLOAD.md`）**：本流水线从 `SOURCE_MD_DIR` 中已就绪的 PDF 开始，不下载、不归档；PDF 缺失时先单独执行 `PAPER_DOWNLOAD`。  
> 目标：**一个入口，自动项目循环**；项目内部按论文批次处理；数学工具与全局 Idea 最后统一判断。  
> 原则：每个项目独立读写；数学候选单独交接；全局排行榜不因单篇论文自动变化。  
> **阶段读取白名单见 `0.6`；默认拒绝，白名单外不读。**

<!-- PIPELINE:COMMON:START -->
## 0.0 角色与阶段边界

| 阶段 | 执行者 | 允许写 | 停止条件 |
|---|---|---|---|
| Stage 0 | `list_projects.py`（无 LLM） | 不写 | 输出项目清单 |
| Stage 1 | Paper Agent | 不写 | 输出筛选表 |
| Stage 1.5 | Paper Agent | `03_Research_Ideas/drafts/[DRAFT_DIR]/PAPER_CANDIDATE_LEDGER.md` | 只补候选预记录 |
| Stage 2 | Paper Agent | 项目 `Paper_insight/YYYY.MM.DD.MD`、`SOURCE_MD_DIR/cache/`、`text/` | **到此必须停止** |
| Stage 3 | Idea Synthesizer | `03_Research_Ideas/` 草稿 + 当前批次 `_INDEX.md` | 默认执行；若用户说“只精读到 paper_insight”则到 Stage 2 停 |
| Stage 3.5 Triage | Daily Manager | 当前批次 `PAPER_CANDIDATE_LEDGER.md` 的 `Triage` / `Reason` 列 | 全部项目精读后统一分档 |
| Stage 4 | Math Analyst | Math Note、`_INDEX.md`「数学覆盖」表、未认领数学节论文的 cache | 价值门槛 |
| Stage 5 | Idea Synthesizer | `03_Research_Ideas/` 草稿 + 当前 version + `CHANGELOG` + `_INDEX.md`「方向覆盖」表 | 按版本规则更新 |
| Stage 6 | 审计 | 不写 | 输出一致性报告 |

**关键：Paper Agent 不执行 Stage 3。** 单入口默认执行 Stage 0–3；Stage 3 由 Idea Synthesizer 执行。若只想做论文精读，用户明确说“只执行 Stage 0–2”。

**Stage 4 与 Stage 5 都是全局汇总阶段：Stage 4 对数学节负责，Stage 5 对未来方向与总体判断节负责；二者同等重要，不得由项目阶段替代或静默跳过（见 0.7）。**

## 0.0.1 单入口执行契约

用户只需提供：

```text
推荐文档（文件或目录）：[RECOMMENDATION_INPUT]
流水线：06_AI_Workflows/PAPER_PIPELINE.md
```

之后全自动：

1. 定位 `SOURCE_MD_DIR` / `MD_FILE` / PDF（PDF 未下载时，先单独执行 `PAPER_DOWNLOAD.md`）
2. 读取 `04_Projects/PORTFOLIO.md` 总览，自动得到项目列表
4. 每个项目：Paper Agent 进程执行 Stage 1 → 1.5 → 2；Idea Synthesizer 进程执行 Stage 3
5. 全部项目完成后，由独立进程依次执行 Stage 3.5 → 4 → 5 → 6

不需要用户逐项目输入提示词，也不需要在项目阶段之间确认。只报告最终写入文件、数量和缺失项。

## 0.0.2 输出预算（Lean Mode）

### 用户交付物

只完整写、完整保留三类：

- `04_Projects/<project>/Paper_insight/YYYY.MM.DD.MD`（只写项目判断与可迁移点）
- `03_Research_Ideas/drafts/<DRAFT_DIR>/` 下的 Idea / method draft
- `02_Knowledge_Base/Mathematical_Tools/MATH-*.md`

### 内部状态，不向用户展开

以下可以内部核对、必要时更新，但不做长篇汇报：

- `PAPER_CANDIDATE_LEDGER.md`
- `PAPER_INDEX.md`
- `04_Projects/PORTFOLIO.md`
- 项目 `README / plan / protocol / reports`
- 根 `README.md` 与各目录 README

### Chat 输出

只报：

```text
已完成：
- Paper_insight: ...
- Drafts: ...
- Math Notes: ...

缺失 / 冲突：
- ...
```

不逐篇复述、不贴文档正文、不叙述每个 stage 的过程。

## 0.0.3 静默执行（终端零输出）

`PAPER_PIPELINE` 从 Stage 0 到 Stage 6，执行过程中终端不显示任何文本：

- 不打印 stage 名称、进度、项目名、文件清单、脚本 stdout/stderr、工具输出摘要。
- 每个项目/全局阶段子进程日志：`03_Research_Ideas/drafts/[DRAFT_DIR]/_run/logs/<project>/<stage>.log`。
- 编排器状态：`03_Research_Ideas/drafts/[DRAFT_DIR]/_run/run_state.json`。
- 不 `tee`、不实时回显、不逐条解释正在做什么。
- 需要中间状态时写入文件，不在终端播报。
- 只有全部处理结束后，由编排器输出一次最终简报（格式见 0.0.2）；缺失和冲突也只在这里列出。
- 静默由编排器保证：子进程输出全部重定向到日志，不要求单个 Claude 会话本身零输出。
- 本文所有示例命令均受此约束；实际执行时必须补日志重定向，示例中省略的部分不构成例外。

## 0. 执行顺序

```text
论文就绪检查（一次，PDF 由用户预先放入）
Stage 0    准备与项目清单（一次）
For each PROJECT in PORTFOLIO 总览：
    Stage 1   当前项目筛选（Paper Agent）
    Stage 1.5 当前项目候选预记录到 PAPER_CANDIDATE_LEDGER（Paper Agent）
    Stage 2   当前项目精读 → paper_insight（Paper Agent，到此停止）
    Stage 3   当前项目 Idea 草稿（Idea Synthesizer）
After all projects:
    Stage 3.5 Triage finalization（一次，基于精读结果）
    Stage 4   跨项目数学汇总（一次）
    Stage 5   全局 PAPER_IDEAS 汇总（一次）
    Stage 6   一致性审计（一次）
```

项目外层串行；项目内部按论文批次处理。不需要用户逐项目输入提示词。

## 0.1 每步必须使用的规范

| 步骤 | 必读 | 必调脚本 | 允许写 |
|---|---|---|---|
| 论文就绪 | 推荐 MD | 无（PDF 由用户放入） | 不写 |
| Step 0 准备 | `04_Projects/PORTFOLIO.md`、`04_Projects/README.md`、`SYSTEM_CONFIG.yaml` | `list_projects.py` | 不写 |
| Step 1 筛选 | 当前项目 `README.md`、`RESEARCH.md`、`plan.md`；推荐 MD；`PAPER_ANALYST.md`；当前项目 PI 标题/ID（不读正文）；脚本输出 | `dedupe_candidates.py`、`resolve_pdf.py` | 不写 |
| Step 1.5 候选预记录 | `PAPER_CANDIDATE_LEDGER.md`；Step 1 筛选表 | 无 | 当前批次 `PAPER_CANDIDATE_LEDGER.md` |
| Step 2 精读 | `PAPER_ANALYST.md`、`paper_insight_template.md`、当前项目 `RESEARCH.md`、Ledger 本项目 P1/P2 行、`cache/<paper>.md` | `extract_pdf_text.py`（cache 缺失时） | 项目 `Paper_insight/YYYY.MM.DD.MD`、`cache/` |
| Step 3 Idea（Idea Synthesizer，非 Paper Agent） | `IDEA_SYNTHESIZER.md`、`03_Research_Ideas/README.md`、`_run/handoff/<PROJECT>_idea.md`（含本项目 Ledger 行、共享论文/方法、方法表相关行、PI 精读节选）、`_INDEX.md`（只定点读要更新的表）、当前 method §0/§1/§2、当前项目 `reports.MD` 相关节、`Idea_Registry.yaml` / `Draft_Registry.yaml` 相关条目、`PAPER_IDEAS_Versions/<latest>.md` 相关节、`idea_template.md` | 无 | `03_Research_Ideas/` 草稿、`_INDEX.md` |
| Step 3.5 Triage finalization（精读后） | `DAILY_MANAGER.md`；Ledger；Ledger 指向的 PI 条目；推荐 MD（仅参考） | 无 | 当前批次 `PAPER_CANDIDATE_LEDGER.md` 的 `Triage` / `Reason` |
| Step 4 数学 | `MATH_ANALYST.md`、`Mathematical_Tools/README.md`、`PRIORITIES.md`、`INDEX.md`、`AGENDA.md`（按需查对应工具节）、`math_template.md`；Ledger 数学候选对应 PI/cache 节 | 无（定点读页） | `02_Knowledge_Base/Mathematical_Tools/`（含 `AGENDA.md` / `INDEX.md` 同步）、`03_Research_Ideas/` 草稿 |
| Step 5 全局 Idea | `IDEA_SYNTHESIZER.md`、`03_Research_Ideas/README.md`、当前批次 Ledger、`_INDEX.md`、本轮变更 method §0/§2、新 Math Notes、`Idea_Registry.yaml` 相关条目、`CHANGELOG.md`、当前 version 相关节 | 无 | 当前 version（含 §6.6）+ `CHANGELOG.md`（仅规则/版本索引） |
| Step 6 审计 | `SYSTEM_CONFIG.yaml`、各项目 `RESEARCH.md`、本文件、Ledger、`_INDEX.md`、`run_state.json` | `validate_run.py`、`summarize_run.py` | 不写 |

## 0.2 单入口输入

用户只需要提供：

```text
推荐文档（文件或目录）：[RECOMMENDATION_INPUT]
流水线路径：`06_AI_Workflows/PAPER_PIPELINE.md`
```

自动推断：

- 若输入是 `.MD` 文件：`MD_FILE` = 该文件；`SOURCE_MD_DIR` = 其父目录
- 若输入是目录：`SOURCE_MD_DIR` = 该目录；`MD_FILE` = 目录内主 `.MD`（若不止一个，列出候选并选择与目录同名/最新者）
- `PDF_ROOT` = `SOURCE_MD_DIR`；PDF 由用户预先放入这里，流水线不下载。
- `CACHE_ROOT` = `SOURCE_MD_DIR/cache/`；`TEXT_ROOT` = `SOURCE_MD_DIR/text/`
- 只有已存在于 `01_Literature_Intelligence/` 的论文或用户放入本批次目录的 PDF 才进入候选；重复论文仍由 `dedupe_candidates.py` 排除。
- 项目列表 = `04_Projects/PORTFOLIO.md` 的 `## 总览` 表格
- 当前项目 = 项目循环中的当前行
- Domain code = 项目 `README.md` frontmatter 或 `RESEARCH.md`
- 论文索引：`01_Literature_Intelligence/PAPER_INDEX.md`；仅用于项目 agent 查找论文（经 `dedupe_candidates.py` / `resolve_pdf.py`），其他情况不读取
- Draft 批次目录：Daily 用 `YYYY.MM.DD`，Paper set 用 `YYYY.MM.DD_<paper_set>`
- 候选预记录：`03_Research_Ideas/drafts/[DRAFT_DIR]/PAPER_CANDIDATE_LEDGER.md`
- Draft 目录：Daily → `03_Research_Ideas/drafts/YYYY.MM.DD/`；Weekly/Conference → `03_Research_Ideas/drafts/[PROCESS_DATE]_[PAPER_SET]/`
- 编排/确定性脚本目录：`07_Pipeline_Script/pipeline/`

不得假设论文或路径存在；先验证，缺失则标记。

## 0.2.1 处理粒度

- **外层循环 = 项目**，不是论文。
- **内层批次 = 按需分批**，不设固定篇数；处理完一批立即写 Ledger / `paper_insight`，批次大小由论文数量和上下文决定。
- 不按“一篇论文切换一个项目”的方式处理：单个项目的筛选需要项目上下文，逐论文跨项目会导致筛选标准漂移、重复精读和上下文碎片化。
- 同一论文可服务多个项目：先完成当前项目的 Ledger/PI，再在下一项目只补 Ledger 和项目差异，不重复建条目。

## 0.2.2 Checkpoint 与续跑

- 编排器在 `03_Research_Ideas/drafts/[DRAFT_DIR]/_run/run_state.json` 记录每个项目/阶段的 `pending / running / done / failed`。
- 每个项目完成 Stage 3 后，在 `PAPER_CANDIDATE_LEDGER.md` 和对应 `Paper_insight/YYYY.MM.DD.MD` 留下状态。
- 再次运行同一推荐 MD 与 `PAPER_PIPELINE.md` 时，先做 resume audit：
  - `run_state.json` 中已完成的项目/阶段
  - 哪些项目已有本轮 PI / Ledger / method §2 更新
  - 哪些项目仍缺 Stage 1–3
- 已完成项目直接跳过，不重复精读；只补尚未完成的项目。
- 只有输出通过 `validate_run.py` 或阶段校验后才标记 `done`；LLM 自述完成不算完成。
- 项目边界是自然 checkpoint；不要在论文中间留下半条 PI。

## 0.3 论文文件规则（下载与处理分离）

流水线不下载 PDF。下载与归档由独立流程 `06_AI_Workflows/PAPER_DOWNLOAD.md`（或用户手动）在启动流水线前把本批次论文放入 `SOURCE_MD_DIR`：

- PDF 文件名使用完整论文标题，可保留空格；标题中的 `:`、`/` 等文件系统敏感字符建议替换为 `_` 或空格。匹配按归一化标题（忽略大小写、标点、空格、下划线）进行，`:` 与 `_` 视为相同。
- 不修改原始 Daily / Weekly / Conference MD；不把 PDF 复制到 `02_Knowledge_Base/`、`03_Research_Ideas/` 或项目目录。
- 缺失 PDF 不阻塞流程：Stage 1 只做摘要级筛选并记录缺失，Stage 2 不精读该篇。
- 重复论文仍由 `dedupe_candidates.py` 按 `PAPER_INDEX.md` 和已有 PDF 排除，不进入 Ledger、PI、draft、MATH、PAPER_IDEAS。

---

## 0.4 自动化执行模型：编排器 + 项目级短会话

`PAPER_PIPELINE` 不要求在一个 Claude 会话内跑完。默认执行模型：

```text
无 LLM 编排器（07_Pipeline_Script/pipeline/run_pipeline.py）
├─ Stage 0：list_projects.py
├─ for each PROJECT：
│    ├─ Process A（Paper Agent）：Stage 1 → 1.5 → 2
│    └─ Process B（Idea Synthesizer）：Stage 3
├─ Stage 3.5：独立进程
├─ Stage 4：独立进程
├─ Stage 5：独立进程
└─ Stage 6：validate_run.py + 独立进程
```

规则：

- 项目进程只读本项目白名单文件；不得读其他项目目录或历史对话。
- Stage 1–2 在同一 Paper Agent 进程内完成；Stage 3 由独立 Idea Synthesizer 进程执行，只读 PI / Ledger / method，不继承 Paper Agent 聊天历史。
- 除非单个项目 P1/P2 超过 15 篇，否则不把一个阶段拆成多个会话。
- 全局阶段只读文件交接物（Ledger、PI、method §0/§2、`_INDEX.md`、Math Notes），不读项目进程的聊天历史。
- 每个阶段进程结束后写 `run_state.json` 的 `done / failed / skipped`；Stage 6 统一运行 `validate_run.py`，校验失败才启动 `AUDIT` 进程修复并复验。
- 失败只重试该阶段；已完成项目/阶段不重跑。
- 全自动入口：`run_pipeline.py --md [MD_FILE] --auto`；需要人工检查点时用 `--gate stage2|stage3|stage5`。先 `--dry-run` 检查计划与 prompts。
- 本文件是执行模型的唯一来源；不另写 `ORCHESTRATOR.md`。脚本用法只写 `07_Pipeline_Script/pipeline/README.md`。

## 0.5 确定性脚本调用契约

| 阶段 | 脚本 | 调用者 | 输入 | 输出 | 失败处理 |
|---|---|---|---|---|---|
| Stage 0 | `pipeline/list_projects.py` | 编排器 | `04_Projects/PORTFOLIO.md` | `_run/projects.yaml` | 停止 |
| Stage 1 | `pipeline/dedupe_candidates.py` | 编排器 / Stage 1 | 推荐 MD、`PAPER_INDEX.md`、已有 PDF | stdout 新候选列表；重复项不输出 | 全部重复则跳过项目 |
| Stage 1 | `pipeline/resolve_pdf.py` | Stage 1 / Stage 4 | title / arXiv ID | JSON `pdf_path` / `status` | 标记 missing |
| Stage 2 | `pipeline/extract_pdf_text.py` | 编排器 / Stage 2 / Stage 4 | `pdf_path` | `text/<stem>.txt` | 标记 cache miss |
| Stage 5 | `pipeline/sync_registry.py` | Stage 5 / 编排器 | 当前批次 draft、`Idea_Registry.yaml`、Math Notes | `Draft_Registry.yaml`、草案 `related_math`、`registry_check.json` | 标记缺口，不静默跳过 |
| Stage 6 | `pipeline/validate_run.py` | 编排器 | run 目录 | 校验报告 | 停止并列出问题 |
| Stage 6 | `pipeline/summarize_run.py` | 编排器 | `run_state.json` | 最终简报 | 停止 |

规则：

- **脚本是唯一实现**；LLM 不得在 prompt 里手工重做脚本职责。
- 脚本必须幂等、非交互、有明确退出码；输出 JSON/YAML 或固定格式。
- 优先由编排器调用；只有交互运行时才让 LLM 调用。
- 脚本失败就停止或标记，不让 LLM 猜路径、猜状态。
- 脚本不存在时先补脚本，不得在 pipeline 中用自然语言替代。
- **不生成 `_run/candidates.yaml`**。重复论文由 `dedupe_candidates.py` 直接排除，视为推荐文档未推荐。

## 0.6 阶段读取白名单（硬约束）

默认拒绝：**只读本阶段白名单列出的文件；白名单外一律不读。**

- 禁止读整个目录、禁止用 `@file` 注入大文件。
- 禁止读 `ResearchOS.MD`、`Token_saving.MD`、`Scaffolding.MD`、`PAPER_IDEAS_Versions/*` 历史版本（Stage 5 当前 version 相关节除外）、`07_Pipeline_Script/**/legacy/*`、其他项目目录、历史 PI 全文、整本 PDF。
- 大文件先 `grep '^## '`/索引，再 `Read offset/limit`。
- 需要越界时停止并报告 `READ_OUT_OF_SCOPE: <path>`，不得擅自读取。
- 脚本可以访问文件系统做路径解析/校验，但只向 LLM 输出路径、状态和必要摘要，不输出全文。

| 阶段 | 允许读 | 禁止读 |
|---|---|---|
| Stage 0 | `04_Projects/PORTFOLIO.md`、`04_Projects/README.md`、`00_Dashboard/SYSTEM_CONFIG.yaml`、`_run/projects.yaml` | 各项目 README/RESEARCH、PI、PDF、draft |
| Stage 1 | 当前项目 `README.md` / `RESEARCH.md` / `plan.md`、`PAPER_ANALYST.md`、推荐 MD（项目节：§1–§7 / 一–七；数学节仅标记候选；未来方向/总体判断仅背景，不产出方向判断）、当前项目 PI 标题/ID（不读正文）、`dedupe_candidates.py`/`resolve_pdf.py` 输出 | PDF、其他项目、完整 PI 历史、draft、PAPER_IDEAS、`PAPER_INDEX.md`（由脚本读） |
| Stage 1.5 | Stage 1 筛选表、当前批次 Ledger | PDF、PI 正文、draft、`PAPER_INDEX.md`（由脚本读） |
| Stage 2 | `PAPER_ANALYST.md`、`paper_insight_template.md`、当前项目 `RESEARCH.md`、Ledger 中本项目 P1/P2 行、`cache/<paper>.md`、按需 `text/<paper>.txt` 或 PDF 对应页 | 推荐 MD 正文、`PAPER_INDEX.md`、其他项目、完整 PI 历史、draft |
| Stage 3 | `IDEA_SYNTHESIZER.md`、`03_Research_Ideas/README.md`、`_run/handoff/<PROJECT>_idea.md`、`_INDEX.md`（定点读要更新的表）、当前 method 文件 §0/§1/§2、当前项目 `reports.MD` 相关节、`Idea_Registry.yaml` / `Draft_Registry.yaml` 相关条目、`PAPER_IDEAS_Versions/<latest>.md` 相关节 | 最新 version 全文、其他 method 文件全文、其他项目 PI、整份 Ledger、PDF |
| Stage 3.5 | 当前批次 Ledger、Ledger 指向的 PI 条目（按 PI-ID/标题定位）、推荐 MD（仅参考）、`DAILY_MANAGER.md` | 整份 PI 文件、draft、PDF、其他批次 |
| Stage 4 | Ledger 中数学候选对应 PI 节、推荐 MD 的数学节（§8 / 八、数学方法与理论工具）、`MATH_ANALYST.md`、`Mathematical_Tools/README.md` / `AGENDA.md`（按需查对应工具节）/ `PRIORITIES.md` / `INDEX.md`、`math_template.md`、cache 数学节 | 所有 PI、所有 draft、整本 PDF（证明可定点读页） |
| Stage 5 | 当前批次 Ledger、`_INDEX.md`、推荐 MD 的未来方向/总体判断节（§9 / 九、未来 Promising 研究方向；§10 / 本期总体判断，若有）、本轮变更 method §0/§2、新 Math Notes、`03_Research_Ideas/README.md`、`Idea_Registry.yaml` 相关条目、`CHANGELOG.md`、当前 version 相关节 | `PAPER_IDEAS_Versions/*` 历史、最新 version 全文、所有 PI、PDF、所有 method |
| Stage 6 | `SYSTEM_CONFIG.yaml`、各项目 `RESEARCH.md`、本文件、Ledger、`_INDEX.md`、推荐 MD 的数学节/未来方向节/总体判断节（仅覆盖检查）、`run_state.json`、校验报告 | PI 正文、PDF、draft |

项目进程隔离：处理 ProjectA 的进程不得读取 `04_Projects/ProjectB` 等其他项目目录；跨项目信息只能来自当前批次 Ledger 和 `_INDEX.md`。

## 0.7 全局材料处理：数学与未来方向同等重要

推荐 MD 中的 **数学方法与理论工具**、**未来 Promising 研究方向**、**本期总体判断 / 论文启发** 是全局材料，不属于任何单个项目。节号可能写作 §8/§9/§10，也可能写作 八/九 或无编号；按标题语义定位，不按字面编号。

| 材料 | 唯一全局处理阶段 | 必须产出 |
|---|---|---|
| 数学节（§8 / 八、数学方法与理论工具） | Stage 4 Math Analyst | Math Note（→ `INDEX.md` + AGENDA 带编号）；或 AGENDA-only（工具节加行、编号 `—`、不写 INDEX）；或在 `_INDEX.md`「数学覆盖」表中记录“不建”及理由 |
| 未来方向节（§9 / 九、未来 Promising 研究方向） | Stage 5 Idea Synthesizer | 先做归属判定：完全/几乎无关 → PAPER_IDEAS §5；现有方向延伸/组合 → 合并进 §2（按评分插入并重编号）；结果写入 `_INDEX.md`「方向覆盖」表 |
| 总体判断节（§10 / 本期总体判断 / 本期论文启发，若有） | Stage 5 Idea Synthesizer | 逐条对应到方向 / 方法 / 项目；无对应则记“仅背景” |

规则：

- 项目阶段（Stage 1–3）可以顺带读到这些节，但**不能替代**全局处理，也不得由单个项目独占结论。
- Stage 4 必须自己读数学节，不能只依赖 Stage 1 是否把某篇数学论文选进 Ledger；数学节中未被任何项目选中的数学论文，也要进入「数学覆盖」表。
- Stage 5 必须自己读未来方向节/总体判断节，不能只依赖项目 method / PI；每条方向必须写：来源节、关联项目 / 方法、证据等级、判断、下一步验证。
- 未来方向节每条先判定归属：只有**与现有项目线完全/几乎完全无关、现有项目无法承接**的方向才写入 PAPER_IDEAS §5；现有方向的延伸、组合、跨线迁移合并进 §2，`所属线` 写承接项目（跨线无单一承接方写 `未来`）。
- §5 不评分、不进 Top 3–5；条目后来能由现有项目承接时，移入 §2。
- 证据等级：`paper-backed`（有 P1/P2 PI 或 cache）、`math-backed`（有 Math Note）、`direction-only`（只有推荐 MD 的方向论述）。`direction-only` 条目若合并进 §2，必须注明“未来方向节延伸，待验证”，且不得进入 Top 3–5 或 `3.11 最有潜力的新研究机会`；只有给出可证伪的验证计划并明确标为未验证，才可升级。
- 数学与未来方向都必须有“未采纳记录”：不得因为没有建 Math Note / 没有升级 Idea 就从记录中消失。
- 若推荐 MD 没有数学节 / 未来方向节 / 总体判断节（Weekly / Conference 常见），在对应覆盖表写 `section absent`，不视为失败；不得凭记忆补造。
- `_INDEX.md` 必须包含两张覆盖表：`## 数学覆盖`、`## 方向覆盖`；Stage 4 / Stage 5 分别写，Stage 6 检查。

<!-- PIPELINE:COMMON:END -->

---

<!-- PIPELINE:PRE_STAGE:START -->
# Pre-Stage — 论文就绪检查（不下载）

## 目标

确认推荐 MD 引用的论文 PDF 已由用户或独立流程 `PAPER_DOWNLOAD.md` 放入 `SOURCE_MD_DIR`，再进入项目处理。流水线不执行任何下载。

## 输入

- `[RECOMMENDATION_INPUT]`（自动定位 `MD_FILE`）
- `PDF_ROOT` = `SOURCE_MD_DIR`

## 规则

- PDF 由用户手动放入 `SOURCE_MD_DIR`；文件名使用完整标题，`:`、`/` 等字符可替换为 `_` 或空格。
- 标题匹配按归一化形式进行：忽略大小写、空格、标点；`:` 与 `_` 等价。
- 已存在于 `01_Literature_Intelligence/` 其他批次的论文仍视为重复，由 Stage 1 的 `dedupe_candidates.py` 排除；不复制、不重新下载。
- 缺失 PDF 不阻塞流程：Stage 1 只做摘要级筛选并记录缺失，Stage 2 跳过精读并记录。
- 不生成 `_run/candidates.yaml`；缺失与重复由 `dedupe_candidates.py` / Stage 1 记录。
- 不覆盖原始 MD；不把 PDF 复制到 `02` / `03` / 项目目录。

## 输出

```text
论文就绪：
- 目录：01_Literature_Intelligence/.../YYYY.MM.DD/
- PDF 数：N
- 缺失：K（标题清单）
```

缺失不是重复；最终摘要不要把它们混为一谈。

<!-- PIPELINE:PRE_STAGE:END -->

---

<!-- PIPELINE:STAGE0:START -->
# Step 0 — 准备与项目清单

## 目标

建立本轮处理清单，避免跨项目混用。

## 执行

编排器调用 `07_Pipeline_Script/pipeline/list_projects.py`，不调用 LLM。

## 读取

- `04_Projects/PORTFOLIO.md`
- `04_Projects/README.md`
- `00_Dashboard/SYSTEM_CONFIG.yaml`
- `_run/projects.yaml`（脚本输出）

不读各项目 `README.md` / `RESEARCH.md`；这些在 Stage 1 各项目进程内读取。

## 输出

```markdown
| 项目 | OS 目录 | 代码目录 | Domain | Status | 本轮是否处理 |
|---|---|---|---|---|---|
```

规则：

- 以 `PORTFOLIO.md` 的 `## 总览` 为准，不硬编码项目。
- 项目代码目录从 `PORTFOLIO.md` 或 `04_Projects/README.md` 读取；不读各项目 README。
- 项目外层串行；项目内部按论文批次处理。
- 默认处理所有正式项目；`paused` 项目先标注，除非用户明确要求，否则跳过。
- 论文可同时服务多个项目，但每个项目要写独立 PI 条目。

<!-- PIPELINE:STAGE0:END -->

---

<!-- PIPELINE:PAPER_AGENT:START -->
# Step 1 — 单项目筛选

## 目标

只确定“这个项目要读哪些论文”，不写深读笔记。

## 执行

先调用：

```bash
python -I 07_Pipeline_Script/pipeline/dedupe_candidates.py --md [MD_FILE]
python -I 07_Pipeline_Script/pipeline/resolve_pdf.py --title "<title>" --arxiv-id "<id>"
```

`dedupe_candidates.py` 输出只包含新论文；已有有效 PDF 的重复论文直接省略，视为推荐文档未推荐。`resolve_pdf.py` 返回实际 PDF 路径/状态。

## 读取

- `04_Projects/[PROJECT]/README.md`
- `04_Projects/[PROJECT]/RESEARCH.md`
- `04_Projects/[PROJECT]/plan.md`
- `06_AI_Workflows/PAPER_ANALYST.md`
- `dedupe_candidates.py` / `resolve_pdf.py` 的输出（脚本内部可读 `PAPER_INDEX.md`）
- `[SOURCE_MD_DIR]` 下的推荐 MD（只看 `dedupe_candidates.py` 输出的新论文）
- 当前项目 `Paper_insight/` 的文件名、`##` 标题或索引；**不读历史 PI 正文**

不读 PDF、其他项目、draft、PAPER_IDEAS；`PAPER_INDEX.md` 由脚本读取。数学节（§8 / 八）只用于标记本项目数学候选；未来方向/总体判断（§9 / 九、§10 若有）只作背景，不在这里形成方向判断，方向由 Stage 5 统一处理。

## 输出

| Paper | 完整标题 | 推荐理由摘要（参考） | 我的筛选理由（必填） | 相关性 | 优先级 | PDF 路径/状态 | 是否采纳 / 理由 |
|---|---|---|---|---|---|---|---|

> 筛选表只完整写本项目实际评估的候选：本项目推荐节、数学节中标注关联本项目的论文、以及明确申请跨项目读取的论文。其他项目候选只在 Ledger 记一行 `Triage=Archive` 与理由，不写入 PI，也不逐篇写“我的筛选理由”。

优先级：

- **P1**：直接相关，可能改变路线/实验设计/关键假设
- **P2**：可迁移方法、数学工具、评价机制
- **P3**：prior work / 强基线 / 背景
- **Archive**：弱相关或当前不投入

**推荐 MD 的使用要求：**

- 逐篇读取推荐 MD 中的推荐理由、优先级线索和关联方向。
- **推荐 MD 只作参考，不得照搬为筛选结论。**
- 推荐理由不是论文结论；必须用 PDF 或原始来源核验。
- **P1 / P2 必须有“我的筛选理由”**：说明它与当前 Project/Idea/瓶颈的具体关系，或可迁移机制/数学工具；不能只写“推荐 MD 推荐”。
- 筛选表必须写“推荐理由摘要（参考）+ 我的筛选理由（必填）+ 是否采纳/理由”。
- 不要求全部精读，但不能只写“相关/不相关”而不解释。
- 若推荐 MD 与项目当前路线冲突，以项目 `README/RESEARCH/plan` 为准，并记录原因。

要求：

- 不要求全部精读。
- 写“选/不选”的理由。
- 检查 PDF 是否存在、标题/作者/arXiv ID 是否一致。
- 检查是否已有 PI 条目、是否旧版本重复；只读 PI 文件名/标题/ID，不读历史 PI 正文。
- 重复论文（`01_Literature_Intelligence/` 中已有有效 PDF 或 arXiv ID 已存在）不得进入筛选表；当作推荐文档未推荐。
- 数学节中与本项目相关的数学论文要标成数学候选；但最终是否建 Math Note 由 Stage 4 决定，不能因为本项目不用就当作整节不存在。
- 只读当前项目文件；不得读其他项目目录。

---

# Step 1.5 — 候选预记录（PAPER_CANDIDATE_LEDGER）

## 目标

在精读前，把“可能进入数学汇总 / PAPER_IDEAS”的论文先记录到跨项目候选表，避免后续项目重复建条目。

## 读取

- Step 1 的筛选表（已排除重复论文）
- `03_Research_Ideas/drafts/[DRAFT_DIR]/PAPER_CANDIDATE_LEDGER.md`

不读 PDF、PI 正文、draft；`PAPER_INDEX.md` 由脚本读取。

## 写入

只写：

```text
03_Research_Ideas/drafts/[DRAFT_DIR]/PAPER_CANDIDATE_LEDGER.md
```

## 规则

- **P1 / P2 全部进入 Ledger**；P3 只有存在明确数学候选或 Idea 候选时才进入；Archive 不进入。
- **重复论文不进入 Ledger**：已有有效 PDF 或 arXiv ID 已存在的论文，视为推荐文档未推荐。
- **Ledger 的 P1/P2 行就是 Stage 2 的 manifest**。每行必须带：
  - 项目维度优先级（同一论文对不同项目可有不同 P1/P2/P3）
  - 实际 `PDF` 路径与 `PDF status`
  - `Cache` 路径与 `Cache status`（无则 `missing`）
- 先按 arXiv ID / 归一化完整标题查重。
- **不存在才新建**；已存在只补充：
  - 新项目的相关性
  - 潜在数学内容
  - 潜在 Idea
  - 新的推荐来源
- 不要因为同一篇论文被多个项目选中而重复建行。
- 记录“可能进入数学汇总”不等于已建 Math Note。
- 记录“可能进入 PAPER_IDEAS”不等于已建 Idea；正式 Idea 仍由 Stage 3/5 的 Idea Synthesizer 处理。
- 每个条目至少写：
  - 完整标题、arXiv/venue、PDF 路径/状态、Cache 路径/状态
  - 推荐理由（参考）
  - 涉及项目 + 项目维度优先级 + 我的筛选理由
  - 数学候选 yes/no 与主题
  - Idea 候选 yes/no 与研究问题
  - 当前接触状态

## 输出

- 新增条目
- 已存在条目上的补充
- 重复论文不进入 Ledger；只由 `dedupe_candidates.py` 排除并在日志记录

---

# Step 2 — 单项目精读与 `Paper_insight/YYYY.MM.DD.MD`（Paper Agent）

## 目标

把 P1/P2 论文转成项目可用的 PI 条目。Paper Agent 在本步完成后必须停止；不得创建 `03_Research_Ideas/` 草稿。

## 读取

- `06_AI_Workflows/PAPER_ANALYST.md`
- `05_Templates/paper_insight_template.md`
- `04_Projects/[PROJECT]/RESEARCH.md`
- `03_Research_Ideas/drafts/[DRAFT_DIR]/PAPER_CANDIDATE_LEDGER.md` 中**本项目 P1/P2 行**
- `cache/<paper>.md`
- cache 缺信息时：`text/<paper>.txt` 对应段落，或 PDF 对应页

不读推荐 MD 正文、`PAPER_INDEX.md`、其他项目目录、历史 PI 全文、draft、PAPER_IDEAS。

## Cache 优先

- 先读 `cache/<paper>.md`；存在则不再读 PDF。
- cache 不存在：

```bash
python -I 07_Pipeline_Script/pipeline/extract_pdf_text.py \
  --pdf "[PDF_PATH]" --out "[TEXT_ROOT]/<paper>.txt"
```

  然后只读摘要、引言、核心方法、主要实验对应页，写 `cache/<paper>.md`。
- cache 缺少特定细节：只读 `text/<paper>.txt`/PDF 对应页，补进 cache；不重读整篇。
- cache 只写论文事实，不写项目判断、不写 Idea。

## 复用规则

- 先查 Ledger：该论文是否已被其他项目 `deep_read`。
- 已深读过：用 Ledger 的摘要/候选记录 + `cache/`；**不读其他项目 PI 正文**。只有当前项目提出不同问题、cache 缺公式/假设/证据、或元数据冲突时才定点补读 cache/PDF。
- 未深读过：正常精读。
- 完成后在 Ledger 更新 `deep_read:<PROJECT>`、PI-ID、`Cache status`。

## 写入

写：

```text
Daily:            04_Projects/[PROJECT]/Paper_insight/[DATE].MD
Paper set:        04_Projects/[PROJECT]/Paper_insight/[PROCESS_DATE]_[PAPER_SET].MD
Ledger:           03_Research_Ideas/drafts/[DRAFT_DIR]/PAPER_CANDIDATE_LEDGER.md  # 只更新接触状态/PI/cache 状态
Cache:            SOURCE_MD_DIR/cache/<paper>.md
Text:             SOURCE_MD_DIR/text/<paper>.txt
```

- 日期由文件名表达；文档正文不重复写“2026-11-17 Daily”之类标题。
- 同一项目同一天的小修直接改当天文件，不新建第二份。
- 论文集按处理日期排序：`[PROCESS_DATE]_[PAPER_SET].MD`。

每条 PI 使用：

```text
<DOMAIN>-PI-NNNN
```

文件结构：

- 开头：`## 本轮筛选记录` 表（Paper / 完整标题 / 推荐要点参考 / 我的筛选理由 / 相关性 / 优先级 / PDF / 采纳理由）
  - 只列本项目实际评估的候选；其他项目候选在 Ledger 记一行即可，不写入 PI。
- 中部：`## 精读笔记`（PI 条目）
- 末尾：`## 本批对本项目的净判断（只读建议，不改 plan）`

条目必须包含（只写项目判断，不重抄 cache）：

- 为什么与本项目相关
- 数学工具/定理/假设
- 可借鉴点
- Prior-work 对比
- 局限/不能迁移
- 未核验/不确定
- 关联已有实验（只填已在 `plan.md` / `protocol.md` 注册的 EXP-ID；没有写“无”）
- 候选实验（未分配 EXP-ID；只写描述，不写 `EXP-NNNN` 占位号）
- 关联 Idea

**EXP-ID 归属**：`EXP-ID` 只由项目 agent 在 `plan.md` 唯一分配；PI 不分配新 `EXP-ID`，也不写未注册的 `EXP-NNNN` 占位号。来源记录在 `plan.md` 的 `Source` 字段（如 PI-ID / paper-direct / user），不写进 ID。

**不写论文细节**：作者、venue、链接、PDF/cache 路径、核心方法/机制、实验数字都只在 `cache/<paper>.md`；PI 需要时写 `见 cache §…`，不重抄。过渡期：cache 尚不存在的旧 PI 保留原内容，不删；新 PI 必须先写 cache。

**本批净判断**：文件末尾写 `## 本批对本项目的净判断（只读建议，不改 plan）`，至少包含最值得动的一条、第二条、不建议现在做的事、prior-work 警报、与 plan / EXP 的关系；只作建议，不改 plan。

数学候选额外标记：

```text
MATH-CANDIDATE: yes/no
候选 MATH 主题：
为什么可能跨项目复用：
```

## 写作要求

- 完整描述，尽量不用缩写。
- 首次出现缩写必须写全称；紧邻已有完整说明的除外。
- 不用“同上”“见前文”代替关键信息。
- 推荐理由与独立分析分开。
- 不编造实验数字/定理/作者/venue。
- 不把摘要写成“已验证结论”。

## 禁止

- 写 `02_Knowledge_Base/`
- 写 `03_Research_Ideas/` 草稿（交给 Step 3 的 Idea Synthesizer）
- 改 `plan.md` / `protocol.md` / `reports.MD`
- 改其他项目
- 建 Paper Note / Concept / Prior Work 目录
- 为未注册实验分配或建议 `EXP-ID`（只由项目 agent 在 `plan.md` 分配）

### 批量策略

聊天输出只给**最终结果**，不粘贴整份笔记，也不逐篇复述分析过程。

例如：

```text
已全部处理完成，内容已写入：
- 04_Projects/[PROJECT]/Paper_insight/YYYY.MM.DD.MD
- 03_Research_Ideas/drafts/[DRAFT_DIR]/PAPER_CANDIDATE_LEDGER.md
```

或：

```text
本批处理 N 篇；新增 PI X 条，更新 Ledger Y 条；无缺失 PDF。
```

需要人工处理时，只列：

```text
需要确认：
- 缺失 PDF：...
- 元数据冲突：...
- 需人工决定是否建 Math Note：...
```

不要粘贴完整笔记、完整公式推导或整篇论文摘要；这些应已落盘。

<!-- PIPELINE:PAPER_AGENT:END -->

---

<!-- PIPELINE:IDEA_SYNTH:START -->
# Step 3 — 项目 Idea 与 method 草稿（Idea Synthesizer）

## 目标

由 **Idea Synthesizer** 执行，不由 Paper Agent 执行。只把真正有未来研究价值的启发写入当前批次的 `<method_slug>.md`：新方法建 §1，当前项目更新 §2 子节；不重写其他项目节。

## 读取

- `06_AI_Workflows/IDEA_SYNTHESIZER.md`
- `03_Research_Ideas/README.md`
- `05_Templates/idea_template.md`
- `03_Research_Ideas/drafts/[DRAFT_DIR]/_run/handoff/<PROJECT>_idea.md`：本项目 Ledger 行、共享论文/方法、方法表相关行、项目判断、PI 精读节选
- `03_Research_Ideas/drafts/[DRAFT_DIR]/_INDEX.md`：只定点读要更新的表，不整份重读
- 当前批次已有的 `<method_slug>.md`（只读 §0、§1、§2 中当前项目相关部分）
- `03_Research_Ideas/Draft_Registry.yaml`（临时 ID 与草案归属）
- 本项目当前批次 `Paper_insight` 已由 handoff 提供；不再单独读整份 PI。不读论文细节（cache 才有）
- 当前项目 `reports.MD` 中与本轮 Idea 相关的实验结论节
- `03_Research_Ideas/Idea_Registry.yaml` 中与当前方法/项目相关的条目
- `PAPER_IDEAS_Versions/<latest>.md` 中与当前方法/项目相关的节

不读最新 version 全文、其他 method 文件全文、其他项目 PI、PDF。
- **共享使用**：handoff 中“共享候选 / 共享 method”列出的论文或方法可以同时服务多个项目。当前项目只补自己的 §2 子节或项目判断，不新建重复 method 文件，不把共享论文改写成项目独占。

## 写入

只写当前批次的 Draft 目录：

```text
Daily:            03_Research_Ideas/drafts/YYYY.MM.DD/
Weekly/Conference: 03_Research_Ideas/drafts/[PROCESS_DATE]_[PAPER_SET]/
```

不直接改 Latest / 正式 `Idea_Registry.yaml`；`Draft_Registry.yaml` 由 Stage 5 后运行的 `sync_registry.py` 生成。

写入细则：

- 新方法：按 `idea_template.md` 建 `<method_slug>.md`，写 §1、当前项目 §2 子节、§0 总览。
- 已有方法：只更新当前项目 §2 子节和 §0 项目状态/索引；不改 §1 和其他项目节，除非有新证据。
- 更新 `_INDEX.md` 的方法表和项目判断表；不重写整个索引。

Draft 规则：

- **一个方法/主题一个文件**：`<method_slug>.md`。
- **禁止** `[PROJECT]_[method].md`；项目是 §2 子节，不是文件。
- 文件结构：
  - `## 0. 总览`：方法一句话 + 项目索引表 + 状态 + 关联 PI/MATH + 章节
  - `## 1. 方法详情`：研究问题、假设、机制、差异化、证据、风险、开放问题；必须显式包含 `### 1.8 最接近的 prior work`（3–5 行表 + 扫描状态）与 `### 1.9 最小可证伪 Pilot`（编号步骤 + 预注册判据 + kill criteria）
  - `## 2. 项目应用`：每个实际评估的项目一个子节
- 一个文件一个 `candidate_id`；只有项目应用出现实质分叉时，才在 §0 写拆分条件，Stage 5 再拆。
- 不要用正式 `IDEA-ID` 作为文件名；正式 ID 只在 Stage 5 审核通过后分配。
- 不再生成 per-project synthesis；项目级跨方法判断写入 `_INDEX.md` 的“项目判断”表。

每个 Idea 草稿写：

- `candidate_id`：建议的 `<DOMAIN>-IDEA-NNN` 或 `XDOMAIN-IDEA-NNN`（不是文件名）
- `method_slug`
- `related_projects`
- `project_status`：每个项目 `idea_only / pilot_planned / pilot_running / supported / rejected / not_applicable`
- `source_cache` / `related_pi`
- 研究问题
- 核心假设
- 方法构想
- 与现有工作的实质差异
- 最接近的 3–5 项 prior work
- 关键不确定性
- 最小可证伪 Pilot
- 证据等级 E0–E4
- 优先级 S/A/B/C
- 关联 PI / MATH / Project

要求：

- 先查重，不重复建相似 Idea。
- 不因单篇论文自动升级/降级现有 Idea。
- 不伪造 prior-work 检索结果；资料不足写 `prior-work scan incomplete`。

<!-- PIPELINE:IDEA_SYNTH:END -->

---

<!-- PIPELINE:TRIAGE:START -->
# Stage 3.5 — Triage finalization（精读后）

## 目标

在所有项目完成精读后，基于当前批次 Ledger 与其指向的 PI 条目，在当前批次 `PAPER_CANDIDATE_LEDGER.md` 中完成全局 triage。  
**不能在摘要筛选阶段定稿**：推荐 MD 只用于发现候选；Triage 必须在 Stage 2 精读之后写入。

## 读取

- 当前批次 `PAPER_CANDIDATE_LEDGER.md`
- Ledger 指向的 PI 条目：按 PI-ID / 标题定位，只读对应 `##` 节，不读整份 PI 文件
- 推荐 MD（仅作推荐理由参考）
- `06_AI_Workflows/DAILY_MANAGER.md`

不读其他批次、draft、整本 PDF。需要核验时只读对应 PDF 页。

## 写入

只写当前批次 Ledger 的两列：

```text
Triage = Deep / Fast / Ref / Archive
Reason = 我的筛选理由
```

## 规则

- Stage 1/1.5 只做候选记录，不写 Triage/Reason。
- 精读完成后才写 Triage/Reason。
- Deep / Fast：说明与 Project/Idea/瓶颈的具体关系，或可迁移机制/数学工具。
- Ref：说明为什么只作竞争/背景。
- Archive：说明为什么不处理。
- 推荐 MD 的推荐理由只能作为参考，不能替代 `Reason`。
- 不直接改 `PAPER_IDEAS_Versions/` 中最新 version；不修改原始 Daily / Weekly / Conference MD。

## 输出

内部更新 `PAPER_CANDIDATE_LEDGER.md` 的 `Triage` / `Reason`；不向用户展开逐条分类。

<!-- PIPELINE:TRIAGE:END -->

---

<!-- PIPELINE:MATH:START -->
# Step 4 — 跨项目数学汇总

## 目标

把所有项目中值得长期保留的数学内容整理成 Math Note，而不是每篇论文都建一个。

## 读取

- `03_Research_Ideas/drafts/[DRAFT_DIR]/PAPER_CANDIDATE_LEDGER.md` 的数学候选
- 推荐 MD 的数学节（§8 / 八、数学方法与理论工具）
- Ledger 指向的 PI 中 `MATH-CANDIDATE` 对应节（不读整份 PI）
- 对应 `cache/<paper>.md` 的数学节
- `06_AI_Workflows/MATH_ANALYST.md`
- `02_Knowledge_Base/Mathematical_Tools/README.md`
- `02_Knowledge_Base/Mathematical_Tools/AGENDA.md`（按需查对应工具节，不整份重读）
- `02_Knowledge_Base/Mathematical_Tools/PRIORITIES.md`
- `02_Knowledge_Base/Mathematical_Tools/INDEX.md`
- `05_Templates/math_template.md`
- 当前批次 `_INDEX.md`（只读「数学覆盖」表现有行，避免覆盖）

不读所有 PI、所有 draft、整本 PDF；证明细节只定点读对应页。

## 复用规则

- 已 `deep_read` 的论文：先用 Ledger 指向的 PI 数学节 + `cache/` 数学节；只有缺推导、假设或定义时才定点补读。
- 未接触的论文：正常精读（仍先建 cache）。
- 处理后更新 Ledger 的 `math_checked`。

## 数学节覆盖

- 先读推荐 MD 的数学节，列出全部数学论文；不能只看 Ledger 里已有的数学候选。
- 建新 Math Note 前先查 `AGENDA.md` 对应工具节与 `INDEX.md`：同一工具/定理已覆盖时更新原 Note，不新建重复 `MATH-NNNN`。
- 对每篇查 Ledger / PI / cache 状态：
  - 已被项目选中的：按上面的复用规则处理。
  - 未被任何项目选中的：用 `resolve_pdf.py` 定位 PDF；cache 缺失时先建 cache；按价值门槛判断。
    - 达标：建 Math Note，`source_papers` 记录该论文，正文来源标 `§8-global`；不建 PI，不新增项目优先级。
    - 不达标：在 `_INDEX.md`「数学覆盖」表记录“不建”及理由。
- 每篇数学节论文都必须出现在「数学覆盖」表，不能静默跳过。
- 同步 `AGENDA.md`：建/更新 Math Note → 工具节填 `MATH-NNNN` 并写 `INDEX.md`；有复用价值但不够 Note → 工具节加一行、编号 `—`、不写 INDEX；新方向映射写 AGENDA §9、新可证伪命题写 AGENDA §10。

## 汇总表

| 数学主题 | 来源（数学节 / PI） | 关联项目/Idea | 价值门槛 | 处理 |
|---|---|---|---|---|

## 价值门槛

满足任一条件才建 Math Note：

- 多论文/多项目复用
- 能形成可证明或可证伪命题
- 支撑当前 Idea/Project 的关键不确定性
- 有推导、反例、数值稳定性或机制设计价值

不满足：只保留在 `Paper_insight/YYYY.MM.DD.MD`，并写明原因。

## 写入

- `02_Knowledge_Base/Mathematical_Tools/MATH-NNNN_*.md`
- 更新 `INDEX.md`
- 必要时更新 `PRIORITIES.md`
- `_INDEX.md` 的「数学覆盖」表（文件不存在则新建；只追加/更新本表，不覆盖其他表）
- `SOURCE_MD_DIR/cache/`（仅数学节中未被项目选中的论文首次建 cache）
- 数学驱动的 Idea 只标 `MATH-IDEA-CANDIDATE`，由 Stage 5 的 Idea Synthesizer 写 `03_Research_Ideas/` 草稿

Math Note 必须使用 `math_template.md`，一个工具一个文档，不限制一页。

「数学覆盖」表格式：`| 论文/主题 | 来源节 | Ledger 状态 | 处理 | 理由 |`；Stage 6 检查。

<!-- PIPELINE:MATH:END -->

---

<!-- PIPELINE:GLOBAL_IDEA:START -->
# Step 5 — 全局 PAPER_IDEAS 汇总

## 目标

把各项目 Idea 草稿和数学机会合并成全局判断。

## 读取

- 当前批次 `PAPER_CANDIDATE_LEDGER.md`
- `03_Research_Ideas/drafts/[DRAFT_DIR]/_INDEX.md`（方法表 + 项目判断表 + 数学覆盖表 + 方向覆盖表）
- 推荐 MD 的未来方向节 / 总体判断节（§9 / 九、§10 若有）
- 本轮变更的 `<method_slug>.md`：只读 §0 和 §2 相关项目节
- 新 Math Notes
- `03_Research_Ideas/README.md`
- `03_Research_Ideas/Idea_Registry.yaml` 中相关条目
- `03_Research_Ideas/CHANGELOG.md`
- `03_Research_Ideas/Draft_Registry.yaml`（Stage 4/5 后由 `sync_registry.py` 刷新）
- 当前 version（`PAPER_IDEAS_Versions/` 中文件名日期最大者）中与变更方法/项目相关的节
- `06_AI_Workflows/IDEA_SYNTHESIZER.md`

不读 `PAPER_IDEAS_Versions/*` 历史全文、最新 version 全文、所有 PI、PDF、所有 method 文件。

## 复用规则

- 已经 `deep_read` 或已有 method 草稿的论文：参考 Ledger / `_INDEX.md` / method §0/§2。
- 信息不足：标记缺口，不在 Stage 5 重新读 PDF 或 PI 全文。
- 处理后更新 Ledger 的 `idea_checked`。

## 方向覆盖（未来方向节 / 总体判断节）

- 逐条读未来方向与总体判断条目；每一条都必须有归宿，不能只挑与现有项目直接相关的。
- 每条写：来源节、关联项目/方法、证据等级、判断（升级 / 保持 / 降级 / 淘汰 / 观察）、下一步验证。
- 证据等级：
  - `paper-backed`：有 P1/P2 PI 或 cache。
  - `math-backed`：有 Math Note。
  - `direction-only`：只有推荐 MD 的方向论述。
- `direction-only` 不得直接进 Top 3–5 或 `3.11 最有潜力的新研究机会`；除非给出可证伪的验证计划，并明确标为“未验证”。
- 没有实质变化也要写 `No material direction change`，不能省略。
- 写入 `_INDEX.md`「方向覆盖」表，格式：`| 方向/启发 | 来源节 | 关联项目/方法 | 证据 | 判断 | 下一步 |`。

## 输出

- 新增/升级/降级/保持/合并/暂停/淘汰建议
- Top 10 榜单进出（进入 / 挤出 / 原因）与 §6.6 记录
- Top 3–5 复查
- 每个 Top Idea 的最关键不确定性
- 当前 version 已更新（最新版本 = `PAPER_IDEAS_Versions/` 中日期最大的文件）
- `_INDEX.md` 的项目判断表更新
- `Draft_Registry.yaml`、草案 `related_math`、`DECISIONS_ARCHIVE.md` 更新
- `_INDEX.md` 的「方向覆盖」表更新（文件不存在则新建；只追加/更新本表，不覆盖其他表）
- PAPER_IDEAS 的 `3.11 最有潜力的新研究机会` / `3.12 暂不值得投入的方向` 相应更新；Top 10 与判断见 §2 / §3；无变化写 `No material direction change`
- `CHANGELOG.md` 仅规则/版本索引条目
- `Draft_Registry.yaml` 已刷新；草案 `related_math` 已回填；Math Note 的 `related_ideas` 均可解析到正式或临时 ID（`sync_registry.py`）
- §6.5 只保留最近 2 个批次、最多 12 条决策；更早条目移入 `DECISIONS_ARCHIVE.md`。批次内“不做什么”的细节留在 `_INDEX.md` / method draft，不写入 §6.5
- 需注意的冲突 / 缺口（不是发布审批）

要求：

- 保留 1–6 框架
- 不只改 Top 1
- 无实质变化写 `No material ranking change`
- 未来方向/总体判断必须逐条进入「方向覆盖」表；无实质变化也要写 `No material direction change`，不能跳过
- `Draft_Registry.yaml` 只能由 `sync_registry.py` 以“既有历史条目 + 本批条目”合并刷新；任何阶段不得用本批条目覆盖历史条目
- **最新版本判定**：`PAPER_IDEAS_Versions/` 中文件名 `YYYY.MM.DD.md` 最大者；不建 `PAPER_IDEAS_LATEST.md`
- **当天微小调整**：直接改当天 `PAPER_IDEAS_Versions/YYYY.MM.DD.md`
- **新论文集**：复制当前最新 version 到新日期文件，旧文件不变，在新文件上调整
- 当天第一次 touch 且当天 version 不存在：复制当前最新 version 到当天文件
- 历史日期版本只读，不回溯修改

<!-- PIPELINE:GLOBAL_IDEA:END -->

---

<!-- PIPELINE:AUDIT:START -->
# Step 6 — 一致性审计

## 执行

```bash
python -I 07_Pipeline_Script/pipeline/validate_run.py --run [DRAFT_DIR]
python -I 07_Pipeline_Script/pipeline/summarize_run.py --run [DRAFT_DIR]
```

先跑脚本；LLM 只处理脚本报告中的失败项，不手工替代校验。

## 读取

- `00_Dashboard/SYSTEM_CONFIG.yaml`
- 各项目 `RESEARCH.md`
- 本文件
- 当前批次 Ledger、`_INDEX.md`、`_run/run_state.json`、校验报告
- 推荐 MD 的数学节/未来方向节/总体判断节（仅覆盖检查）

不读 PI 正文、PDF、draft 全文。

## 检查

- [ ] 每个 PI-ID 唯一，且只属于一个项目
- [ ] PI 未分配新 `EXP-ID`，未写未注册的 `EXP-NNNN` 占位号
- [ ] 每个 MATH-CANDIDATE 有处理结论（建 Note 或写明不建）
- [ ] 数学节每篇论文都出现在 `_INDEX.md`「数学覆盖」表
- [ ] 新建/更新 Math Note 后，`AGENDA.md` 对应工具节、AGENDA §9 方向映射、AGENDA §10 命题已同步（或记录无需更新）
- [ ] 未来方向/总体判断每一条都出现在 `_INDEX.md`「方向覆盖」表
- [ ] `direction-only` 的方向没有直接进入 Top 3–5 或 `3.11 最有潜力的新研究机会`
- [ ] PAPER_CANDIDATE_LEDGER 无重复 Key；重复论文只补充、不新建
- [ ] 已深读论文的 Ledger 状态与 PI/REP 一致
- [ ] 每个新 Idea 有 key uncertainty / pilot / prior-work 状态
- [ ] `Draft_Registry.yaml` 覆盖全部草案临时 ID；Math Note `related_ideas` 均可解析
- [ ] §6.5 不超过 12 条，更早决策已归档
- [ ] 没有修改 `plan.md` / `protocol.md` / `reports.MD`
- [ ] 没有修改其他项目
- [ ] 没有修改原始 Daily / Weekly / Conference
- [ ] 没有创建 `runs/` / `experiments/` / `decisions/` / `reports/` 目录
- [ ] 论文标题完整，描述尽量无缩写
- [ ] 重复论文未进入 Ledger / PI / draft / MATH / PAPER_IDEAS
- [ ] 没有 `[PROJECT]_[method].md`；method 草稿为 `<method_slug>.md`
- [ ] 没有生成 `_run/candidates.yaml`
- [ ] 每个 P1/P2 有 cache 或明确 `cache missing` 记录
- [ ] 没有 `READ_OUT_OF_SCOPE` 违规；实际读取未超出阶段白名单
- [ ] 所有实际写入路径已列出

## 输出

```text
本轮实际修改文件：
- ...
需注意但未修改：
- ...
```

---

# 推荐执行顺序

```text
编排器（无 LLM）
→ 论文就绪检查（PDF 由用户预先放入；重复由 dedupe 跳过）
→ Stage 0 list_projects.py
→ 项目 1 Paper Agent 进程：Stage 1 + 1.5 + 2
→ 项目 1 Idea Synthesizer 进程：Stage 3
→ 项目 2 Paper Agent 进程：Stage 1 + 1.5 + 2
→ 项目 2 Idea Synthesizer 进程：Stage 3
→ ...
→ Stage 3.5 独立进程
→ Stage 4 独立进程
→ Stage 5 独立进程
→ Stage 6 validate_run.py + summarize_run.py
```

项目阶段失败只重试该阶段；全局阶段失败只重试该阶段。已完成阶段不重跑。

## 停止条件

- PDF/元数据缺失超过可接受范围
- 当前项目筛选后 P1/P2 超过 15 篇（拆成两次）
- 数学候选过多且无法在单次会话内完成价值判断（拆成两次）
- 上下文接近上限：先落盘当前进度，输出 checkpoint，不压缩质量

<!-- PIPELINE:AUDIT:END -->
