# Reports — [Project]

> 已完成实验的结论 + 路线判决；合并 decisions 职能。  
> 完整计划在 `plan.md`；本文件只写结果与判决。
> 每条 `REP-ID` 必须关联一个 `EXP-ID`。  
> 结论按 Claim 逐项评估；不得把单一维度的证据升级为其他维度（相关性→因果、可解码→模型实际使用、单次干预→完整机制、单数据集→跨域泛化、平均提升→所有子群改善、理论可表示→训练可达）。

## Report Index

| REP ID | EXP ID | Decision | Date | Report |
|---|---|---|---|---|
| `[DOM]-REP-0001` | `[DOM]-EXP-0001` | `pending` | [YYYY-MM-DD] | [link] |

Decision: `continue` / `modify` / `pause` / `reject` / `merge` / `split`

## 报告模板

### [DOM]-REP-0001 — [Experiment Title]

- **EXP**：`[DOM]-EXP-0001`
- **Protocol version**：`v1.0`
- **Claim / Claim 类型**（按 protocol；无则 `未预注册`）：
- **Result dir**：`results_exp0001_v1/`
- **执行位置**：`[external project path]`
- **Run IDs**：
- **Observation（事实）**：
- **Interpretation（解释）**：
- **Hypothesis（未验证）**：
- **Conclusion（可支持结论）**：
- **逐 Claim 证据评估**（无预注册 Claim 写 `不适用`；每个 Claim 单独判断，不合并成单一总评分；未测试 ≠ 通过）：

| Claim | 类型 | 支持证据 | 反对/缺失证据 | 条件与范围 | 状态 |
|---|---|---|---|---|---|
| | | | | | 强支持 / 中等支持 / 有限支持 / 混合 / 反证 / 未测试 |

- **统计证据**（mean/std/CI/paired test）：
- **不确定性范围**（测试样本 / 数据划分 / seed / 重新拟合 / 选择过程）：
- **Missing metadata**：
- **Cost**：
- **其他解释 / 混杂因素**：
- **结论适用范围**（模型、数据、任务、条件、实现）：
- **下一项区分性实验**：
- **路线判决**：`continue | modify | pause | reject | merge | split`（`reject` 只针对本协议测试的具体 Claim/条件，不自动否定相邻或一般方向）
- **Plan 更新**：将 `[DOM]-EXP-0001` 标为 `[x] completed`，链接本报告。
- **重新考虑条件**：
