# [Project] Plan

> 本文件写完整计划：当前路线 + 每项实验的完成/暂停/放弃状态。  
> `reports.MD` 只写实验结果、统计证据与路线判决。

## 当前认知

### 已确认
- [有 Paper/Experiment 证据的事实]

### 有支持但未完全确认
- [有 pilot/文献支持，但证据不足]

### 开放问题
- [当前最需要实验回答的问题]

## 实验登记

| EXP ID | 状态 | Source | Protocol | Report |
|---|---|---|---|---|
| `[DOM]-EXP-0001` | `planned` | `[DOM]-PI-0001` / `paper-direct` / `user` | `protocol.md#[dom]-exp-0001` | — |

## 当前优先级

| Rank | EXP-ID | 预期信息增益 | 成本 | 依赖 | 理由 |
|---:|---|---|---|---|---|
| 1 | `[DOM]-EXP-0001` | [高/中/低] | [低/中/高] | [依赖] | [为什么现在做] |

## P1 — Problem / Prior-work
- [ ] TODO

## P2 — Method Validation
- [ ] TODO

## P3 — Generalization & Robustness
- [ ] TODO

## P4 — Paper & Delivery
- [ ] TODO

## 补充任务 / 候选方向（未分配 EXP-ID）
- [ ] TODO

## 阶段验收

- **G1**：[标准]
- **G2**：[标准]
- **G3**：[标准]

## 实验状态与编号约定

- 每个实验使用 `[DOM]-EXP-NNNN`，编号不复用；**编号只由项目 agent 在 `plan.md` 唯一分配**，PI 不分配 `EXP-ID`。
- **Source** 记录来源（如 `[DOM]-PI-0001`、`paper-direct`、`user`）；来源不进入 ID，同一实验可列多个来源。
- PI 只引用已注册的 `EXP-ID`；尚未立项的写“候选实验（未分配 EXP-ID）”，不写 `EXP-NNNN` 占位号。
- 状态：`planned` → `running` → `completed` / `paused` / `abandoned`。
- 完成实验标 `[x] completed`，并链接 `reports.MD#REP-...`。
- 执行前必须在 `protocol.md` 有同 `EXP-ID` 的协议条目。
- 实验在外部项目目录执行；OS 不保存 `runs/`。
- **冻结规则**：EXP 进入 `running` 后协议冻结；任何会改变已有臂输出的修改（指标定义、数据划分、阈值、seed 集、结果目录）必须新建 `[DOM]-EXP-NNNN`，不原地改；原 ID 只做勘误/补记录。
- **输出隔离**：新 EXP-ID 使用独立结果目录（如 `results_<exp_id>_v1/`），不得复用旧 CSV、`selected_img_list`、缓存或 seed 集。
