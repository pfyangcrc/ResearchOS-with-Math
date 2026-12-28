# Drafts

> 论文处理与 Idea 综合的中间结果。不是正式 Idea，不直接进入最新 `PAPER_IDEAS_Versions/YYYY.MM.DD.md`。  
> 所有 draft 批次统一放在本目录下，用文件夹名表达日期/论文集。

## 目录结构

```text
drafts/
├── 2026.11.17/                    # Daily 批次
├── 2026.11.23_2026-W47/           # Weekly 论文集
├── 2026.11.23_CVPR2027/           # Conference 论文集
└── README.md
```

## 放哪里

| 来源 | 目录 |
|---|---|
| Daily 推荐清单 | `drafts/YYYY.MM.DD/` |
| Weekly 论文集 | `drafts/YYYY.MM.DD_<paper_set>/` |
| Conference 论文集 | `drafts/YYYY.MM.DD_<paper_set>/` |

## 文件命名

- 一个方法/主题一个文件：`<method_slug>.md`。
- **禁止** `[PROJECT]_[method].md`；项目是 §2 子节。
- 文件结构：
  - `## 0. 总览`
  - `## 1. 方法详情`
  - `## 2. 项目应用`
- 全局更新草案：`<YYYY.MM.DD>_global_update_draft.md`
- 一致性审计：`<YYYY.MM.DD>_consistency_audit.md`
- 不再生成 per-project synthesis；确有需要时只保留一个批次级 `_SYNTHESIS.md`。

## 规则

- 不使用正式 Idea ID 作为文件名。
- 同一批次内先查重；同方法不重复建文件。
- 正式 `<DOMAIN>-IDEA-NNN` 只在 Stage 5 审核通过、进入 Registry 时分配。
- 历史 draft 目录只读；新一轮处理在新日期/新论文集目录下写。
- 2026-11-23 之前的 `<PROJECT>_<method>.md` 视为 legacy，不删除、不改造。
- 项目级跨方法判断写入 `_INDEX.md` 的“项目判断”表，不单独建项目 synthesis。

## 批次索引

每个批次目录应有一个 `_INDEX.md`：

1. **方法表**：Method / Kind / Projects / Status / Changed sections
2. **项目判断表**：Project / Adopted / Rejected / Key reason / Next
3. **数学覆盖表**（Stage 4 写）：Paper/Topic / Source / Ledger / Disposition / Reason
4. **方向覆盖表**（Stage 5 写）：Direction/Inspiration / Source / Related / Evidence / Judgment / Next

数学覆盖与方向覆盖同等重要：§8 每篇数学论文、§9.x / §10.n 每条方向都必须出现在对应表中，未采纳也要写理由。

人先看索引，再只打开本轮变更方法的相关章节。
