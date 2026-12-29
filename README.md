<p align="center"> <b>EN</b> | <a href="README-ZH.md">ZH</a></p>

# ResearchOS User Guide

> ResearchOS is a file-based research workflow system built for collaboration with AI agents.  
> It runs the loop **PORTFOLIO → paper discovery → PAPER_DOWNLOAD → PAPER_PIPELINE → Paper Insight → Plan / Protocol → Reports → PORTFOLIO** to manage multiple research projects, while reducing context loss and token consumption through "files as state, scripts for deterministic operations, and LLMs only for understanding and judgment."

This guide uses `DEMO1` as an example for the full workflow. In actual use, replace `DEMO1` with your own project directory name.

---

## 0. Core Features



### Multi-Project Management

- Each project has its own documents under `04_Projects/<project>/`: `README.md`, `RESEARCH.md`, `plan.md`, `protocol.md`, `reports.MD`, and `Paper_insight/`;
- Projects are tracked through `PORTFOLIO.md` (goals, current bottlenecks, and stage progress), which makes it easy to review each project and lets the project agent advance experiments according to `plan.md` / `protocol.md`; cross-project Ideas and links are managed in `Idea_Registry.yaml`;
- Each project runs in its own session, so AI context is naturally isolated; at the document level, the OS requires that protocols, data, metrics, and conclusions from different projects are not mixed;
- `EXP-ID` is allocated only by the project agent in `plan.md` and traced through the `PI → Plan/EXP → Protocol → Reports` ID chain.

### Token Efficiency

- **Files as state**: long-term information lives in structured documents rather than chat history;
- **Lookup on demand**: read only relevant sections through the relationships among `PORTFOLIO`, `plan.md`, `protocol.md`, `reports.MD`, and `Paper_insight`, instead of loading entire directories;
- **Script-first**: downloading, parsing, deduplication, text extraction, validation, and statistics are handled by scripts and consume no LLM tokens;
- **Deduplication and reuse**: the same paper is not downloaded or copied repeatedly; historical versions are read-only, and the latest version is determined by the largest filename date;
- **Read whitelists and Lean Mode**: each stage reads only allowed paths, and reports contain only paths, counts, and missing items.

### Paper Pipeline

- Download and close reading are separate: `PAPER_DOWNLOAD` downloads papers into the MD directory and registers them in `PAPER_INDEX.md`;
- `PAPER_PIPELINE` handles project-level Paper Agents, Idea Synthesizers, global Ledger Triage, Math Analyst, global PAPER_IDEAS, and audit;
- Outputs include project `Paper_insight`, method drafts, Math Notes, candidate Ledger, coverage tables, and global research opportunity updates;
- Papers and methods shared across projects are explicitly marked to avoid duplicate files.

### Mathematical Tool Flow

- Mathematical methods in papers first enter project `Paper_insight`, then `MATH_ANALYST` evaluates their value;
- Tools passing the value threshold are recorded as `MATH-NNNN_*.md` Math Notes, including definitions, assumptions, derivations, applicability boundaries, falsifiable propositions, and experiment designs;
- Long-term tools are maintained in `02_Knowledge_Base/Mathematical_Tools/INDEX.md` and `AGENDA.md`, and can be further deepened and linked to new Ideas and experiments.

---

## 1. Directory and Core Concepts

![ResearchOS Architecture](assets/diagrams/architecture_en.svg)

*Figure 1: ResearchOS architecture*

```text
ResearchOS/
├── 00_Dashboard/               Global rules and configuration
├── 01_Literature_Intelligence/ Paper Daily / Weekly / Conference and PAPER_INDEX
├── 02_Knowledge_Base/          Math Notes (long-term mathematical tools)
├── 03_Research_Ideas/          PAPER_IDEAS, Idea Registry, method drafts
├── 04_Projects/                PORTFOLIO and project documents
├── 05_Templates/               Templates for plans, protocols, reports, Paper Insight, etc.
├── 06_AI_Workflows/            AI roles and PAPER_DOWNLOAD / PAPER_PIPELINE workflows
└── 07_Pipeline_Script/         Download scripts and deterministic pipeline scripts
```

Key objects:

| Object                  | Purpose                                                      |
| ----------------------- | ------------------------------------------------------------ |
| `PORTFOLIO.md`          | Project portfolio view; contains only "project description" and "current bottleneck", not experiment logs |
| `plan.md`               | Complete project plan and EXP registry                       |
| `protocol.md`           | Protocol for experiments to be run                           |
| `reports.MD`            | Results and route decisions for completed experiments        |
| `Paper_insight/`        | Paper implications and transferable points for a project     |
| `PAPER_IDEAS_Versions/` | Global research opportunity leaderboard; the latest version has the largest date in its filename |
| `Math Notes`            | Reusable mathematical tools, theorems, and falsifiable propositions |

See `00_Dashboard/README.MD` and `06_AI_Workflows/README.md` for detailed rules.

---

## 2. Roles and Modules

| Role / Module            | Main Responsibilities                                        | Main Inputs                                                  | Allowed Writes                                               |
| ------------------------ | ------------------------------------------------------------ | ------------------------------------------------------------ | ------------------------------------------------------------ |
| `PAPER_DOWNLOAD`         | Paper download and archiving; no LLM calls                   | Recommendation MD, existing PDFs, `PAPER_INDEX.md`           | PDFs in the recommendation MD directory, `PAPER_INDEX.md`    |
| `PAPER_ANALYST`          | Read papers and produce project insights and candidate records | `cache/`, `text/`, project context                           | `04_Projects/<project>/Paper_insight/*.MD`, current batch `PAPER_CANDIDATE_LEDGER.md` |
| `MATH_ANALYST`           | Identify mathematical tools, evaluate the value threshold, write Math Notes | Paper math sections, Paper Insight, project context          | Math Notes, math sections of `Paper_insight`, math coverage table in `_INDEX.md` |
| `IDEA_SYNTHESIZER`       | Turn paper insights into method drafts and global Idea suggestions | Paper Insight, reports, method drafts, future-directions sections | Drafts under `03_Research_Ideas/`, current `PAPER_IDEAS_Versions/` version, direction coverage table |
| `DAILY_MANAGER`          | Daily paper triage and project status check                  | Current batch Ledger, PI sections                            | `Triage` / `Reason` in the current batch Ledger              |
| `WEEKLY_PAPER_DISCOVERY` | Weekly paper discovery, coverage check, and weekly report generation | `Discovery_Config.yaml`, paper sources                       | `01_Literature_Intelligence/Weekly/`, Queue drafts           |
| `EXPERIMENT_ANALYST`     | Analyze experiment protocols, results, and Claim evidence    | `plan.md`, `protocol.md`, `reports.MD`, external runs        | `reports.MD`, draft suggestions for `plan.md`                |
| `PROJECT_MANAGER`        | Summarize Portfolio, plans, risks, and progress              | `PORTFOLIO.md`, `plan.md`, `reports.MD`                      | This project's Portfolio section and project document suggestions |
| Project Agent            | Maintain one project's research route, protocol, and reports | `RESEARCH.md`, Paper Insight, project status                 | This project's `plan.md`, `protocol.md`, `reports.MD`, and corresponding `PORTFOLIO.md` row/section |

For complete workflows and reading scopes, see:

- `06_AI_Workflows/README.md`
- `06_AI_Workflows/PAPER_DOWNLOAD.md`
- `06_AI_Workflows/PAPER_PIPELINE.md`
- `06_AI_Workflows/SINGLE_PAPER_PIPELINE.md`

---

## 3. Environment Setup

Recommended:

- Python 3.10+
- Common Python dependencies: `pyyaml`, `requests`
- An available AI agent tool, such as Claude Code + API, or your own agent session
- `wget` for paper downloads (or download manually when needed)

Before first use, read:

```text
00_Dashboard/SYSTEM_CONFIG.yaml
04_Projects/PORTFOLIO.md
06_AI_Workflows/PAPER_DOWNLOAD.md
06_AI_Workflows/PAPER_PIPELINE.md
```

---

## 4. Quick Start

### Step 1: Download and Extract

Download the archive from [GitHub Release](https://github.com/pfyangcrc/ResearchOS-with-Math/releases/tag/v1.0.1) and extract it to a target directory, for example:

```text
/path/to/ResearchOS
```

### Step 2: Configure Project Paths

Using `DEMO1` as an example, open:

```text
/path/to/ResearchOS/04_Projects/DEMO1/RESEARCH.md
```

Replace the path placeholders with your actual paths, for example:

```text
/path/to/ResearchOS/04_Projects/DEMO1
/path/to/code/DEMO1
```

Change `/path/to/...` to real paths on your machine.

### Step 3: Copy `RESEARCH.md` to the Code Directory

Copy the project responsibility document to the project code directory:

```text
/path/to/ResearchOS/04_Projects/DEMO1/RESEARCH.md
        ↓ copy
/path/to/code/DEMO1/RESEARCH.md
```

`RESEARCH.md` is the read-only responsibility document for the project agent. If you have multiple projects, configure one copy for each project in the same way.

### Step 4: Initialize the Project Portfolio

Enter the project agent session (for example Claude Code + API) and send:

```text
/path/to/code/DEMO1/RESEARCH.md
Update the portfolio.
Note: the portfolio is the research narrative, not an experiment log; do not include excessive detail.
```

Repeat the configuration and initialization for all projects. After all projects are complete, continue to the next step.

### Step 5: Let the Model Remember the Project Narrative

Copy all expanded content from `04_Projects/PORTFOLIO.md` to a large language model (for example GPT), and first send:

```text
Only remember "Project Description" and "Current Bottleneck"; ignore everything else.
```

Then, when screening papers, the model only needs to focus on each project's goal and bottlenecks.

---

## 5. Paper Discovery and Recommendation

In the same LLM session, send the following prompt. Replace `[URL]` with your paper collection URL, and replace `DEMO1` and `DEMO2` with your actual project names:

```text
Paper collection [URL]

Based on the papers here, help me select potentially useful algorithms, inspiring ideas, theories, mathematical methods, and directions that may have great research value in the future.

Global requirements:
- Treat the paper collection at this link as the authoritative source (papers may not have been submitted today).
- Always refer to papers by their full titles; do not use abbreviations.
- Recommended papers must come only from [URL]; for extended research that cites external papers, indicate the source.
- Each recommendation must include 1–2 concrete reasons: which project's bottleneck it relates to, and what transferable method/theorem/experiment design it offers; do not write generic "related work".
- Do not fabricate papers, conclusions, or links; mark uncertain items as "unverified".
- Keep it concise: recommended papers list only title + reason; extended research entries should be 2–4 sentences each.
- The screening principle is not keyword similarity, but whether the paper can bring new mechanisms, testable hypotheses, mathematical tools, or experiment designs to the existing research.
- Ignore statements such as "terminated/paused" in projects; still recommend relevant content.
- In addition, output: "Total papers in this document: XX | Papers after deduplication: XX". The total papers is not the number of papers on the input link page, but the sum of the papers in each entry in this document (including duplicates).

I. DEMO1

Recommended Papers
- Full paper title — reason for selection (relation to this project's bottleneck, usable method/evidence)
(Recommended papers do not have to be directly related to the "project description" or directly solve the "current bottleneck"; they can be inspiring, borrowable, or transferable papers from the same or different fields)

Extended Research
(Future Promising Research Directions)
- Direction name: related papers + how their methods can be transferred; if there is no direct paper, briefly explain what question, minimal experiment/data, and metric to start with.

II. DEMO2

(Same as above)
.
.
.

V. Mathematical Methods and Theoretical Tools
- Specific tools/theorems/algorithms; which project line they relate to (DEMO1/DEMO2/...); what problem they can be transferred to; validity conditions or risks.
(They do not have to be directly related or solve the problem; they can be inspiring, borrowable, or transferable)
- You may also select concrete tools/theorems/algorithms unrelated to current projects but potentially useful for future research.
- For each tool/theorem/algorithm, state its source paper.
- Refer to papers by full title, not abbreviations. If abbreviations are used for tables, list the mapping between the tool/theorem/algorithm and its source paper below the table.

VI. Future Promising Research Directions
- Select based on the current state of AI research (which may come from research communities or news).
- Directions related to my projects (2–4).
- Directions completely unrelated to my projects (2–4).
- For each direction: why it is worth doing now, the core gap, the difference from existing work, and how to validate the first step; display reference links explicitly as [Title](URL).
(Show explicit links in this section; in other sections, only write paper names.)
```

Save the output to the corresponding collection directory, for example:

```text
/path/to/ResearchOS/01_Literature_Intelligence/Conference/ICLR/ICLR_2026/ICLR_2026.MD
```

> If the directory does not exist, create it first.

---

## 6. Download Papers: PAPER_DOWNLOAD

Create and enter a ResearchOS Agent session, then send:

```text
/path/to/ResearchOS/06_AI_Workflows/PAPER_DOWNLOAD.md
/path/to/ResearchOS/01_Literature_Intelligence/Conference/ICLR/ICLR_2026/ICLR_2026.MD
Download the papers to
/path/to/ResearchOS/01_Literature_Intelligence/Conference/ICLR/ICLR_2026
```

You can also filter and download papers manually.

You can also use the single-entry script from the command line (for Daily / Weekly and Conference MD files named by convention):

```bash
python -I 07_Pipeline_Script/Paper_download/download_papers.py \
  --md 01_Literature_Intelligence/Daily/2026.01.01/2026.01.01.MD
```

Download results:

- Paper PDFs are saved to the directory containing the recommendation MD;
- Paper entries are appended to `01_Literature_Intelligence/PAPER_INDEX.md`;
- Existing valid PDFs and duplicate papers are skipped automatically, without copying.

### Why Separate Download and Close Reading?

- Paper download is mostly deterministic and can be handled by scripts without consuming LLM tokens;
- If parsing fails, you can manually supplement missing papers according to the "papers after deduplication" count and the download results;
- Close reading requires understanding and judgment, so `PAPER_PIPELINE` processes the papers separately once they are ready.

---

## 7. Batch Close Reading: PAPER_PIPELINE

After download is complete, enter the following in the ResearchOS Agent session:

```text
/path/to/ResearchOS/01_Literature_Intelligence/Conference/ICLR/ICLR_2026
/path/to/ResearchOS/06_AI_Workflows/PAPER_PIPELINE.md
```

Let the ResearchOS Agent process the downloaded papers.

### What the Pipeline Outputs

After processing, you will usually see the following in project and global directories:

- Each project's `04_Projects/<project>/Paper_insight/ICLR_2026.MD`
- Method drafts under `03_Research_Ideas/drafts/ICLR_2026/`
- New or updated Math Notes under `02_Knowledge_Base/Mathematical_Tools/`
- Current batch `_INDEX.md` and `PAPER_CANDIDATE_LEDGER.md`
- Global update suggestions in `03_Research_Ideas/PAPER_IDEAS_Versions/`

Core roles and stages:

![PAPER_PIPELINE Flow](assets/diagrams/pipeline_en.svg)

*Figure 2: PAPER_PIPELINE flow*

---

## 8. Project Agent Updates Plan / Protocol

After paper analysis is complete, enter the following in the project agent:

```text
/path/to/code/DEMO1/RESEARCH.md
/path/to/ResearchOS/04_Projects/DEMO1/Paper_insight/ICLR_2026.MD
Updated. Please analyze it.
Also focus on
/path/to/ResearchOS/01_Literature_Intelligence/Conference/ICLR/ICLR_2026/ICLR_2026.MD
within this project's content and the "Future Promising Research Directions" relevant to this project (papers are in the same directory, as supplementary material to the insight; read as needed).
Then update plan and protocol according to the rules.
```

The project agent updates according to its responsibilities:

- `04_Projects/DEMO1/plan.md`
- `04_Projects/DEMO1/protocol.md`
- If necessary, update `reports.MD` and this project's section in `PORTFOLIO.md`

Notes:

- `EXP-ID` is allocated only by the project agent in `plan.md`;
- Paper Insight only references registered `EXP-ID`s or writes unallocated candidates;
- Experiments run in the external project code directory; the OS does not store raw runs.

---

## 9. Run Experiments and Update Portfolio

The project agent runs experiments according to `plan.md` and `protocol.md` and writes results to `reports.MD`.

After experiments are complete, use the following prompt to update the Portfolio:

```text
Update the portfolio according to the current main line.

Note: the portfolio is not an experiment and result log; it is the narrative of this project.
```

Do not include experiment metric tables, progress logs, or per-experiment conclusions.

---

## 10. Full Loop Recap

![ResearchOS Multi-Project Closed Loop](assets/diagrams/loop_en.svg)

*Figure 3: ResearchOS multi-project closed loop*

---

## 11. Scope and Limitations

### Suitable For

- Managing multiple research projects simultaneously while maintaining the long-term chain "paper → idea → experiment → conclusion";
- Using Claude Code, GPT, or other LLM tools without letting context and token usage spiral out of control;
- Prioritizing traceability, auditability, and evidence boundaries over fully automated research;
- Turning paper reading, mathematical tool accumulation, and project plan updates into a reusable workflow.

### Current Limitations

- **Human-AI collaboration, not full automation**: the system assists with organization and judgment, but research decisions and conclusions still require human confirmation;
- **Cannot replace experiments or validation**: the OS does not run experiments or store raw runs; experiment protocols and conclusions must come from real execution;
- **LLMs may hallucinate or exceed scope**: all conclusions must be traceable to Paper Insight, Report, EXP-ID, or Math Note;
- **Cross-project information isolation**: each project has its own session and documents; protocols, data, metrics, and unpublished conclusions from different projects must not be mixed;
- **Download workflow still requires checking**: if the recommendation document format is abnormal or link parsing fails, papers must be completed manually;
- **Quality depends on inputs and human review**: the quality of Portfolio, Plan, Protocol, and paper recommendations depends on the user's ongoing maintenance;
- **Not a multi-user permission system**: better suited for individual or small-team research workflows than enterprise permission management.

### Usage Boundaries

- Do not modify original Daily / Weekly / Conference MD files;
- Do not repeatedly download or copy the same paper;
- Do not fabricate papers, experiment IDs, results, or conclusions;
- Do not treat template examples (`DEMO1` / `DEMO2`) as real research conclusions;
- Do not turn correlation into causation, or extrapolate a single experiment or single-dataset result into a universal conclusion.

---

## 12. Notes

- Do not modify original Daily / Weekly / Conference MD files;
- Do not repeatedly download PDFs or copy existing PDFs;
- Use full paper titles for papers;
- `PAPER_DOWNLOAD` and `PAPER_PIPELINE` are two independent workflows; start them separately as needed;
- Daily reporting uses Lean Mode: report only paths, counts, and missing items;
- Public examples use `DEMO1` / `DEMO2`; replace them with your own project names and paths in actual use.
