# ResearchOS

**Status:** template / example scaffold

> 本仓库是 ResearchOS 框架的公开模板版本：保留目录约定、AI 工作流、模板与确定性脚本；不含真实论文 PDF、个人路径与未发表研究内容。示例研究内容使用虚构的 `DEMO1` / `DEMO2` 两个项目与示例论文。

**Design refs:** `ResearchOS.MD` / `Scaffolding.MD`（历史设计稿，仅作背景）

## 先读什么

1. `00_Dashboard/README.MD` — 全局规则、边界、AI 权限。
2. `00_Dashboard/SYSTEM_CONFIG.yaml` — 路径、ID、状态、证据等级。
3. `04_Projects/PORTFOLIO.md` — 当前项目组合。
4. `04_Projects/<project>/plan.md` — 各项目完整计划。
5. `03_Research_Ideas/PAPER_IDEAS_Versions/YYYY.MM.DD.md` — 全局研究机会排行榜；最新版取文件名日期最大者。

> 如果上下文被压缩或换会话，先读 `00_Dashboard/README.MD` 和 `SYSTEM_CONFIG.yaml`，不要凭记忆改文件。
> 按需（正式实验设计、结果解释、主张审查时）：`05_Templates/protocol_template.md`、`05_Templates/reports_template.md` 与 `06_AI_Workflows/EXPERIMENT_ANALYST.md` 中的 Claim 类型、对照、不确定性与结论边界约束；日常阅读、下载、格式修复不加载。

## 核心不变量

- **Idea ≠ Project；Project ≠ EXP-ID ≠ 一次 run。**
- **PAPER_IDEAS 是全局研究判断，不属于任何单个项目。**
- **Daily / Weekly 是信息输入，不直接决定研究方向。**
- **Registry 是 ID/状态/关联的唯一真相源；Markdown 负责分析与解释。**
- **研究主张按 Claim 分类并匹配证据**：可解码性、相关性、单次干预或单数据集结果不能升级为因果、机制或泛化结论。
- **Paper Analyst 写 `Paper_insight` 与候选预记录；Idea Synthesizer 写 Idea 草稿；Math Analyst 写 Math Note。**
- **原始 Daily / Weekly / Conference 文档不随意修改；PDF 不重复下载。**
- **PAPER_IDEAS 只维护 `PAPER_IDEAS_Versions/YYYY.MM.DD.md`；最新版按文件名日期判断，不建 `LATEST` 副本。**

## 目录

```text
00_Dashboard/              全局规则、配置
01_Literature_Intelligence/ Weekly / Daily / Conference + Paper Index
02_Knowledge_Base/          Mathematical_Tools（长期 Math Note）
03_Research_Ideas/          PAPER_IDEAS_Versions + Registry + drafts
04_Projects/                PORTFOLIO + 示例项目 DEMO1 / DEMO2
05_Templates/               Portfolio / Paper Insight / Reports / Idea / Project 等模板
06_AI_Workflows/            AI 角色与两个论文流程（PAPER_DOWNLOAD / PAPER_PIPELINE）
07_Pipeline_Script/         Paper_download/ 下载与归档脚本；pipeline/ 编排器与确定性脚本
```

## 当前示例内容

- [x] 示例项目骨架：`DEMO1/`、`DEMO2/`（`04_Projects/DEMO1/`、`04_Projects/DEMO2/`）
- [x] 示例 Daily / Weekly 文档与 `PAPER_INDEX.md` 样例行
- [x] 示例 Math Note：`MATH-0001_example_tool.md`
- [x] 示例 PAPER_IDEAS 版本：`PAPER_IDEAS_Versions/2026.01.01.md`
- [x] 论文下载与归档流程：`06_AI_Workflows/PAPER_DOWNLOAD.md`
- [x] 论文处理流水线：`06_AI_Workflows/PAPER_PIPELINE.md`
- [x] 单篇 PDF 处理：`06_AI_Workflows/SINGLE_PAPER_PIPELINE.md`
- [x] 下载脚本：`07_Pipeline_Script/Paper_download/`（Daily / Weekly / Conference）
- [x] 编排器与确定性脚本：`07_Pipeline_Script/pipeline/`

## 刻意暂缓

- 不建 Paper Note / Concept / Prior Work；论文只建 `PAPER_INDEX.md` 索引。
- 不做自动化实验启动。
- 不做多用户权限系统。
- 不在 Registry 和 Validator 稳定前上 AI 自动提交。

## 成功标准

任意时刻能回答：

1. 这个 Idea 为什么存在？
2. 支持/反对它的证据在哪？
3. 下一步为什么是它，而不是别的？
