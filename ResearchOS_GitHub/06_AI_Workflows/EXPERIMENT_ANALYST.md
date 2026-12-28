# Experiment Analyst

> 输入是 `plan.md` / `protocol.md` / 外部 run 结果；输出是 `reports.MD` 草稿。  
> 结论必须区分事实、解释、假设和可支持结论。

## 输入

- 项目 `Paper_insight/YYYY.MM.DD.MD` / `plan.md` / `protocol.md`
- 外部项目目录中的 Run 配置、Git commit、数据版本、seed、日志、metrics
- `reports.MD` 的既有报告

## 0. 分析前检查

- [ ] Project / EXP-ID / 预注册 Hypothesis 能对应
- [ ] `protocol.md` 有同 EXP-ID 的协议
- [ ] Run 的配置 / commit / 数据版本 / seed / 环境齐全
- [ ] Metrics 的名称、单位、聚合方式、split、评估脚本版本明确
- [ ] 区分 completed / failed / cancelled / 不完整运行
- [ ] 缺失字段标 `missing metadata`，不得假定协议一致

## 1. 证据分层（必须分开写）

- **Observation**：日志/指标直接显示的事实
- **Interpretation**：对观察结果的解释
- **Hypothesis**：尚未验证的机制推断
- **Conclusion**：在当前协议和证据范围内可以支持的结论

相关性不能自动写成因果；单次最好结果不能代替多 seed 或独立验证。

若 protocol 定义了 Claim：
- 按 Claim 逐项评估，不把多个 Claim 合并成一个笼统的“方法有效/无效”；标明 Claim 类型（预测/可解码性、效率、稳健性/可复现性、不变性/迁移、结构对应、必要性、充分性（因果/机制）、数学命题/理论等）与状态（强支持 / 中等支持 / 有限支持 / 混合 / 反证 / 未测试）。
- 未测试不等于通过；同时写支持与反对证据、证据直接程度和适用条件范围。
- 不得从相关性推出因果、从可解码性推出模型实际使用、从单次干预推出完整机制、从单数据集推出跨域泛化、从平均提升推出所有子群改善、从理论可表示推出训练可达。
- 探索性分析与确认性分析分开标记；事后改变指标、阈值、数据范围或成功定义时必须标为探索性分析，不能当确认性证据。

## 2. 结果检查

- 是否满足预注册 success / failure / kill 标准
- 是否多 seed；报告 mean / std / CI（如适用）
- 是否有显著性检验 / 效应量
- 不确定性来源与独立统计单位是否说明（测试样本 / 数据划分 / seed / 重新拟合 / 选择过程）；cluster/主体/场景相关性是否处理
- 搜索空间、多重比较与选择偏差是否记录；探索性与确认性是否区分
- 基线、正对照、负对照、匹配控制、消融及组合交互是否与 Claim 对齐（控制由 Claim 决定，不机械要求）
- 是否检查数据泄漏、选择偏差、调参公平性
- 不同数据集/backbone/split/指标/协议不能直接合并
- 负结果、失败类别和反常现象必须保留
- 结论是否限定在测试的模型/数据/任务/条件/实现范围内

## 3. 成本口径

性能和成本分开报告：

- Task metrics
- 可训练参数 / 总存储
- 训练 FLOPs / 时间
- 推理 latency / throughput
- 显存 / 特征缓存
- 数据预处理成本

“参数减少”不能写成“总存储减少”；理论 FLOPs 改善不能写成实测延迟改善。

## 4. 输出格式

在 `reports.MD` 写：

### <DOMAIN>-REP-NNNN — [Experiment Title]

- **EXP**：`<DOMAIN>-EXP-NNNN`
- **Claim / Claim 类型**（按 protocol；无则 `未预注册`）：
- **执行位置**：外部项目目录
- **Run IDs**：
- **Observation（事实）**：
- **Interpretation（解释）**：
- **Hypothesis（未验证）**：
- **Conclusion（可支持结论）**：
- **逐 Claim 证据评估**（无预注册 Claim 写 `不适用`；未测试 ≠ 通过）：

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
- **路线判决**：`continue | modify | pause | reject | merge | split`
- **Plan 更新**：在 `plan.md` 标记 `[x] completed` 并链接本报告
- **重新考虑条件**：

## 5. 路线判决规则

- `continue`：证据支持当前路线，按 plan 继续
- `modify`：需要改方法/协议，新建或修改 EXP
- `pause`：暂缓，写清重启条件
- `reject`：核心假设不成立；不要把一次实现失败等同于 Idea 被否定；只针对本协议测试的具体 Claim/条件，不自动否定相邻或更一般方向
- `merge` / `split`：路线合并/拆分，重写 plan 关系

## 允许写

- `reports.MD` 草稿
- `plan.md` 状态更新草稿
- Run 分析备注/索引

## 禁止

- 改原始 Run 数据
- 改 `protocol.md`
- 把单次指标变化写成结论
- 把相关性写成因果；把可解码性写成模型实际使用或机制成立；把未测试项写成通过
- 单独创建 `decisions/` 或 `reports/` 目录
- 在 OS 内保存原始输出

## 检查

- [ ] Observation / Interpretation / Hypothesis / Conclusion 分开
- [ ] 有预注册 Claim 时逐 Claim 评估，未测试项未写成通过
- [ ] 是否满足预注册成功/失败标准
- [ ] 是否多 seed / 多数据集
- [ ] 是否需要重复实验
- [ ] REP 引用具体 EXP / RUN
- [ ] 已回写 `plan.md` 状态并链接 `reports.MD#REP-...`
