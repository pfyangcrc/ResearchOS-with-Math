---
id: DRAFT
candidate_id: DEMO1-IDEA-001
type: research_idea_draft
title: "Example Method: Projection-Error Audit"
kind: method
method_slug: example_method
domain: DEMO1
related_projects: [PRJ-DEMO1-001]
project_status: {PRJ-DEMO1-001: idea_only}
related_papers: []
related_math: [MATH-0001]
source_cache: []
tier: B
score: 70
lifecycle: candidate
evidence_level: E0
created_at: 2026-01-01
updated_at: 2026-01-01
---

# Example Method: Projection-Error Audit

## 0. 总览

一句话：示例方法用于演示“误差分解 → 受控小实验 → 项目应用”的 draft 结构。

| Project | 相关性 | 状态 | 最佳切入点 | 证据 | 关联 PI | 章节 |
|---|---|---|---|---|---|---|
| DEMO1 | 示例 | idea_only | 投影误差审计 | E0 | — | §2.1 |

### 0.1 拆分条件

> 只有项目应用出现实质分叉时才拆成多个文件/候选。

## 1. 方法详情

### 1.1 研究问题

示例：投影保留能量能否解释下游误差？

### 1.2 核心假设

示例假设：残差能量比例与下游误差呈稳定单调关系。

### 1.3 机制 / 方法构想

使用 `MATH-0001` 的投影误差分解，在合成数据上比较保留能量与残差能量。

### 1.4 与现有工作的实质差异

仅用于演示格式；无真实 prior-work 比较。

### 1.5 证据与反证

尚无证据；`evidence_level: E0`。

### 1.6 风险与失败模式

示例：子空间选择偏差可能混淆误差比例与下游表现。

### 1.7 开放问题

如何构造无泄漏的受控评估？

### 1.8 最接近的 prior work

| Prior work | 共同点 | 实质差异 | 剩余空缺 |
|---|---|---|---|
| Example Prior Work | 使用低秩投影 | 示例差异 | 示例空缺 |

> prior-work scan incomplete（示例文本）。

### 1.9 最小可证伪 Pilot

1. 生成不同噪声水平的合成数据。
2. 固定子空间维度，计算残差能量比例与误差。
3. 比较不同噪声条件下的相关性。

**预注册判据**：在预设条件下相关性方向一致且置信区间不含 0。

**Kill criteria**：相关性方向不稳定或无法复现。

## 2. 项目应用

### 2.1 DEMO1

- 项目缺口：示例缺口。
- 适配方式：复用 `MATH-0001` 做零训练审计。
- 需要改动：仅新增示例分析脚本。
