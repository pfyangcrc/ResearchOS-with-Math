#!/usr/bin/env python
"""Produce the one final PAPER_PIPELINE summary.

Reads run_state.json and validation.json only; no LLM, no project files beyond
the output lists.
"""

from __future__ import annotations

import argparse
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pipeline_common import KNOWLEDGE_ROOT, load_json  # noqa: E402
from validate_run import method_files  # noqa: E402


def coverage_rows(index_path: Path, heading: str) -> int | None:
    if not index_path.exists():
        return None
    text = index_path.read_text(encoding="utf-8", errors="replace")
    match = re.search(rf"(?m)^##\s*{re.escape(heading)}\s*$", text)
    if not match:
        return None
    section = text[match.end():]
    section = section.split("\n## ", 1)[0]
    rows = [ln for ln in section.splitlines() if ln.strip().startswith("|")]
    return max(0, len(rows) - 2)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--run", type=Path, required=True)
    args = ap.parse_args()

    run_dir = args.run.resolve()
    if run_dir.name == "_run":
        run_dir = run_dir.parent
    run_meta = run_dir / "_run"
    state_path = run_meta / "run_state.json"
    if not state_path.exists():
        print(f"# PAPER_PIPELINE summary\n\n- run: `{run_dir}`\n- state: missing")
        return
    state = load_json(state_path)
    validation_path = run_meta / "validation.json"
    validation = load_json(validation_path) if validation_path.exists() else {}

    lines: list[str] = []
    lines.append("# PAPER_PIPELINE summary")
    lines.append("")
    lines.append(f"- batch: `{state.get('batch', '')}`")
    lines.append(f"- md: `{state.get('md_file', '')}`")
    lines.append(f"- draft dir: `{run_dir}`")
    lines.append(f"- source: `{state.get('source_type', '')}`")
    lines.append("")

    lines.append("## 项目状态")
    lines.append("")
    lines.append("| 项目 | Paper Agent | Idea Synthesizer | PI |")
    lines.append("|---|---|---|---|")
    for name, info in state.get("projects", {}).items():
        if not isinstance(info, dict):
            continue
        pi = info.get("pi_file", "")
        pi_ok = "ok" if pi and Path(pi).exists() else "missing"
        lines.append(
            f"| {name} | {info.get('paper_agent', 'pending')} | "
            f"{info.get('idea_synth', 'pending')} | {pi_ok} |"
        )
    lines.append("")

    lines.append("## 全局阶段")
    lines.append("")
    for name, status in state.get("global", {}).items():
        if name.endswith("_exit"):
            continue
        lines.append(f"- {name}: {status}")
    lines.append("")

    methods = method_files(run_dir) if run_dir.exists() else []
    lines.append("## 输出")
    lines.append("")
    if methods:
        for p in methods:
            lines.append(f"- method: `{p.name}`")
    else:
        lines.append("- method: none")
    for name, info in state.get("projects", {}).items():
        pi = info.get("pi_file") if isinstance(info, dict) else None
        if pi and Path(pi).exists():
            lines.append(f"- PI: `{pi}`")

    index_path = run_dir / "_INDEX.md"
    math_rows = coverage_rows(index_path, "数学覆盖")
    direction_rows = coverage_rows(index_path, "方向覆盖")
    if math_rows is not None:
        lines.append(f"- 数学覆盖: {math_rows} 条")
    if direction_rows is not None:
        lines.append(f"- 方向覆盖: {direction_rows} 条")

    started = state.get("started_at")
    if started:
        try:
            start_dt = datetime.fromisoformat(started) - timedelta(seconds=60)
            notes = []
            for p in sorted((KNOWLEDGE_ROOT / "Mathematical_Tools").glob("MATH-*.md")):
                mtime = datetime.fromtimestamp(p.stat().st_mtime, tz=start_dt.tzinfo)
                if mtime >= start_dt:
                    notes.append(p)
            for p in notes:
                lines.append(f"- Math Note: `{p.name}`")
        except Exception:
            pass
    lines.append("")

    lines.append("## 缺失 / 冲突")
    lines.append("")
    errors = validation.get("errors", []) if isinstance(validation, dict) else []
    warnings = validation.get("warnings", []) if isinstance(validation, dict) else []
    if not errors and not warnings:
        lines.append("- none")
    else:
        for e in errors:
            lines.append(f"- ERROR: {e}")
        for w in warnings:
            lines.append(f"- WARN: {w}")
    lines.append("")

    lines.append("## 需要用户裁决")
    lines.append("")
    lines.append("- 无自动列出的裁决项" if not errors else "- 见上方 ERROR")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
