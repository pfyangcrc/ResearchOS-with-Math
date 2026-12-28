# pipeline

`PAPER_PIPELINE` 的编排器与确定性脚本目录。

> 本目录脚本已实现。设计规则见 `06_AI_Workflows/PAPER_PIPELINE.md` 的 `0.4` / `0.5` / `0.6`。
> 编排器只注入 `COMMON + 当前执行单元 + Runtime`，不会把整篇 `PAPER_PIPELINE.md` 传给子进程。
> 下载与归档是独立流程 `PAPER_DOWNLOAD`（脚本在 `../Paper_download/`）；本目录从已就绪 PDF 开始，不下载 PDF。

## 原则

- 这些脚本不调用 LLM，不产生模型 token。
- 所有脚本幂等、非交互、有明确退出码；输出 JSON/YAML 或固定格式。
- 不修改原始 Daily / Weekly / Conference MD。
- **重复论文直接跳过，不复制。**
- **不生成 `_run/candidates.yaml`。**
- 脚本只向 LLM 输出路径、状态和必要摘要，不输出全文。

## 脚本

| 脚本 | 作用 | 状态 |
|---|---|---|
| `pipeline_common.py` | 共享路径、标题归一化、PDF 校验、PAPER_PIPELINE 标记切片 | 已实现 |
| `run_pipeline.py` | 无 LLM 编排器：项目循环、全局阶段、校验、最终摘要 | 已实现 |
| `list_projects.py` | 解析 `04_Projects/PORTFOLIO.md`，输出 `_run/projects.yaml` | 已实现 |
| `dedupe_candidates.py` | 从推荐 MD 中排除其他批次已有有效 PDF / arXiv ID 的重复论文，只输出新候选 | 已实现 |
| `resolve_pdf.py` | 按 title / arXiv ID 在 `01_Literature_Intelligence/` 中定位有效 PDF | 已实现 |
| `extract_pdf_text.py` | PDF → `text/<stem>.txt`，供定点读取；已存在且未变化则跳过 | 已实现 |
| `sync_registry.py` | 登记草案临时 ID、回填 `related_math`、校验 Math Note 的 `related_ideas` | 已实现 |
| `validate_run.py` | 校验阶段产物、ID、命名、重复论文、cache 状态、读取范围 | 已实现 |
| `summarize_run.py` | 从 `run_state.json` 生成最终简报，不调用 LLM | 已实现 |
| `record_run.py` | 记录批次聚合统计到 `Paper/records/runs.jsonl`（OS 技术报告用） | 已实现 |

## 各脚本用法

### `run_pipeline.py`

```bash
python -I 07_Pipeline_Script/pipeline/run_pipeline.py \
  --md 01_Literature_Intelligence/Daily/2026.11.23/2026.11.23.MD \
  --auto
```

- 解析 `MD_FILE`，创建 `_run/run_state.json`、`_run/logs/`、`_run/prompts/`。
- 不下载 PDF；PDF 由用户预先放入推荐 MD 所在目录。
- 调 `list_projects.py`；不调用 LLM 做 Stage 0。
- 调一次 `dedupe_candidates.py`；候选列表只存在内存/运行日志中，不生成 `candidates.yaml`。
- 对每个项目启动两个独立 Claude 进程：
  - Paper Agent：Stage 1 → 1.5 → 2
  - Idea Synthesizer：Stage 3（只读 PI/Ledger/method，不继承 Paper Agent 聊天历史）
- 全局 Stage 3.5 / 4 / 5 / 6 各启动一个独立进程；Stage 6 先调 `validate_run.py`，失败才调 `AUDIT`。
- Stage 3 读 `_run/handoff/<PROJECT>_idea.md`（本项目 Ledger 行 + 共享论文/方法 + PI 节选），不再整份读 Ledger/PI。
- Stage 4 自己读推荐 MD 的数学节（§8 / 八），写 `_INDEX.md`「数学覆盖」；Stage 5 自己读未来方向/总体判断节（§9 / 九、§10 若有），写「方向覆盖」。数学与未来方向同等重要，不由项目阶段替代。
- `run_state.json` 记录 `pending/running/done/failed/skipped`；失败阶段可单独重试。
- 全部完成后调 `summarize_run.py`，终端只输出一次最终简报。
- `--dry-run`：不调 Claude，只生成 prompts 并打印计划。
- `--project DEMO1`：只跑指定项目；`--gate stage2|stage3|stage5` 设置人工检查点。
- 默认 `--permission-mode acceptEdits --permission-prompts none`；如果 Bash 被拒，需要在允许写入的沙箱中使用 `--permission-mode bypassPermissions`。
- `--claude-bin` / `--claude-arg` / `--model` / `--budget-usd` 用于适配本机 CLI。

### `list_projects.py`

```bash
python -I 07_Pipeline_Script/pipeline/list_projects.py \
  --portfolio 04_Projects/PORTFOLIO.md \
  --out 03_Research_Ideas/drafts/2026.11.23/_run/projects.yaml
```

- 解析 `## 总览` 表格。
- 输出项目名、代码目录、OS 目录、状态。
- 不读各项目 README / RESEARCH。

### `dedupe_candidates.py`

```bash
python -I 07_Pipeline_Script/pipeline/dedupe_candidates.py --md [MD_FILE]
```

- 复用 Daily MD 解析逻辑，提取推荐 MD 的候选。
- 按归一化标题 / arXiv ID 查 `PAPER_INDEX.md` 和 `01_Literature_Intelligence/` 中的有效 PDF。
- 只扫描**当前批次之外**的目录；用户放入当前批次的 PDF 不算重复。
- **只输出新候选**；重复项不输出、不复制、不写 Ledger、不进入后续 Stage。
- 不生成 `candidates.yaml`；stdout 直接给 Stage 1 使用。

### `resolve_pdf.py`

```bash
python -I 07_Pipeline_Script/pipeline/resolve_pdf.py \
  --title "Full Paper Title" --arxiv-id "2611.12345"
```

- 在 `01_Literature_Intelligence/` 中按归一化标题 / arXiv ID 查找有效 PDF。
- 输出 JSON：`{"status": "ok|missing", "pdf_path": "..."}`，并附带 `cache_path` / `text_path` 及存在状态。
- 只返回路径/状态，不读 PDF 内容。

### `extract_pdf_text.py`

```bash
python -I 07_Pipeline_Script/pipeline/extract_pdf_text.py \
  --pdf "/.../Paper A.pdf" \
  --out "/.../text/Paper A.txt"
```

- 优先 `pdftotext -layout`；失败时可用 `pypdf`。
- 已存在且 PDF hash 未变化则跳过。
- 不生成 cache；cache 由 Stage 2 首次精读写入 `cache/<stem>.md`。

### `validate_run.py`

```bash
python -I 07_Pipeline_Script/pipeline/validate_run.py --run [DRAFT_DIR]
```

校验：

- 阶段产物是否存在。
- Ledger 的 P1/P2 行是否有项目优先级、PDF 路径/状态、cache 状态。
- 重复论文是否未进入 Ledger / PI / draft / MATH / PAPER_IDEAS。
- 是否没有 `[PROJECT]_[method].md`。
- 是否没有 `_run/candidates.yaml`。
- method 文件是否有 §0 / §1 / §2。
- `_INDEX.md` 是否有「数学覆盖」「方向覆盖」表（Stage 4/5 完成后）。
- 是否没有 `READ_OUT_OF_SCOPE` 违规。

### `summarize_run.py`

```bash
python -I 07_Pipeline_Script/pipeline/summarize_run.py --run [DRAFT_DIR]
```

- 只读 `_run/run_state.json` 和校验报告。
- 输出一次最终简报：已完成文件、缺失、冲突、需用户裁决项。
- 不调用 LLM。

### `record_run.py`

```bash
python -I 07_Pipeline_Script/pipeline/record_run.py --run [DRAFT_DIR]
python -I 07_Pipeline_Script/pipeline/record_run.py --all
```

- 汇总单个或全部批次的运行统计（项目状态、候选/去重、Triage、method 草稿、Math Note、覆盖表、校验结果、耗时等），写入 `Paper/records/runs.jsonl`；同 batch 幂等覆盖。
- 由 `run_pipeline.py` 在 Stage 6 和最终简报之后自动调用。
- 只写聚合统计与文件名/ID，不写研究正文；不调用 LLM。字段定义与计划见 `Paper/plan.MD`。

## 运行目录

```text
03_Research_Ideas/drafts/[DRAFT_DIR]/_run/
├── run_state.json
├── projects.yaml
├── validation.json
├── dedupe.log
├── prompts/
│   ├── <PROJECT>_paper_agent.md
│   ├── <PROJECT>_idea_synth.md
│   └── global_<stage>.md
├── handoff/
│   └── <PROJECT>_idea.md
└── logs/
    ├── <PROJECT>/
    │   ├── paper_agent.log
    │   └── idea_synth.log
    └── global/
        ├── stage0.log
        ├── stage3_5.log
        ├── stage4.log
        ├── stage5.log
        ├── stage6_validate.log
        └── summary.log
```

所有子进程 stdout/stderr 写入上述日志；终端保持零输出，直到最终简报。
