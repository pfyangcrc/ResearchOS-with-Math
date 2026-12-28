#!/usr/bin/env python
"""Parse the project overview table in 04_Projects/PORTFOLIO.md.

Output is a small YAML file consumed by run_pipeline.py.  No LLM, no token.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pipeline_common import ROOT, dump_yaml  # noqa: E402


def strip_cell(cell: str) -> str:
    return cell.strip().strip("`").strip()


def parse_portfolio(path: Path) -> list[dict[str, str]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    in_table = False
    projects: list[dict[str, str]] = []
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("## "):
            if stripped == "## 总览":
                in_table = True
                continue
            if in_table:
                break
        if not in_table or not stripped.startswith("|"):
            continue
        cells = [strip_cell(x) for x in stripped.strip("|").split("|")]
        if len(cells) < 5:
            continue
        if cells[0] in {"项目名", "---"} or set(cells[0]) <= {"-", ":"}:
            continue
        name = cells[0]
        if not re.match(r"^[A-Za-z][A-Za-z0-9_-]*$", name):
            continue
        # Current layout: name | description | bottleneck | code_path | os_path.
        # Legacy 6-column layout kept a "needed_methods" cell at index 3.
        if len(cells) >= 6:
            needed_methods, code_path, os_path = cells[3], cells[4], cells[5]
        else:
            needed_methods, code_path, os_path = "", cells[3], cells[4]
        projects.append(
            {
                "name": name,
                "description": cells[1],
                "bottleneck": cells[2],
                "needed_methods": needed_methods,
                "code_path": code_path,
                "os_path": os_path,
                "status": "active",
            }
        )
    if not projects:
        raise SystemExit(f"no projects parsed from {path}")
    return projects


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--portfolio", type=Path, default=ROOT / "04_Projects" / "PORTFOLIO.md")
    ap.add_argument("--out", type=Path, help="write YAML here; default stdout")
    args = ap.parse_args()

    projects = parse_portfolio(args.portfolio)
    data = {
        "portfolio": str(args.portfolio),
        "count": len(projects),
        "projects": projects,
    }
    text = dump_yaml(data)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
        print(f"projects={len(projects)} out={args.out}")
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
