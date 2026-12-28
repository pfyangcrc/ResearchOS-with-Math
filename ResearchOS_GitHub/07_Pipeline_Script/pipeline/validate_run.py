#!/usr/bin/env python
"""Validate a PAPER_PIPELINE run directory.

This is a deterministic checker.  It does not call an LLM.
Exit code: 0 if no errors (warnings allowed), 1 if errors.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pipeline_common import ROOT, load_json  # noqa: E402

META_NAMES = {
    "PAPER_CANDIDATE_LEDGER.md",
    "_INDEX.md",
    "_SYNTHESIS.md",
    "README.md",
}
META_MARKERS = ("_synthesis", "_consistency_audit", "_global_update_draft")


def is_meta(name: str) -> bool:
    return name in META_NAMES or any(x in name for x in META_MARKERS)


def method_files(run_dir: Path) -> list[Path]:
    out = []
    for p in sorted(run_dir.glob("*.md")):
        if p.is_dir() or is_meta(p.name):
            continue
        head = "\n".join(p.read_text(encoding="utf-8", errors="replace").splitlines()[:120])
        if "method_slug:" in head:
            out.append(p)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--run", type=Path, required=True, help="draft directory (not _run)")
    args = ap.parse_args()

    run_dir = args.run.resolve()
    if run_dir.name == "_run":
        run_dir = run_dir.parent
    run_meta = run_dir / "_run"
    state_path = run_meta / "run_state.json"
    errors: list[str] = []
    warnings: list[str] = []

    if not run_dir.exists():
        errors.append(f"run directory missing: {run_dir}")
        state = {}
    else:
        state = load_json(state_path) if state_path.exists() else {}
        if not state:
            warnings.append(f"run_state.json missing: {state_path}")

    if (ROOT / "03_Research_Ideas" / "PAPER_IDEAS_LATEST.md").exists():
        errors.append("PAPER_IDEAS_LATEST.md exists; it must not be recreated")

    if (run_meta / "candidates.yaml").exists():
        errors.append("_run/candidates.yaml exists; it must not be generated")

    ledger = run_dir / "PAPER_CANDIDATE_LEDGER.md"
    if state and not ledger.exists():
        warnings.append(f"PAPER_CANDIDATE_LEDGER.md missing: {ledger}")
    elif ledger.exists():
        text = ledger.read_text(encoding="utf-8", errors="replace")
        if "PDF" not in text or "Cache" not in text:
            warnings.append("Ledger header lacks PDF/Cache columns")

    projects = state.get("projects", {}) if isinstance(state, dict) else {}
    for name, info in projects.items():
        if not isinstance(info, dict):
            continue
        if info.get("paper_agent") == "done":
            pi = info.get("pi_file")
            if not pi:
                warnings.append(f"{name}: no pi_file recorded")
            elif not Path(pi).exists():
                errors.append(f"{name}: PI file missing: {pi}")

    for p in method_files(run_dir):
        text = p.read_text(encoding="utf-8", errors="replace")
        for heading in ("## 0.", "## 1.", "## 2."):
            if heading not in text:
                errors.append(f"{p.name}: missing required heading {heading}")
        for name in projects:
            if p.name.startswith(f"{name}_"):
                errors.append(
                    f"{p.name}: project-prefixed method file; use <method_slug>.md"
                )
                break

    reg_check = run_meta / "registry_check.json"
    if reg_check.exists():
        check = load_json(reg_check)
        if not check.get("ok", True):
            errors.append("registry_check.json reports unresolved draft/Math-Note IDs")
    elif method_files(run_dir):
        warnings.append("registry_check.json missing; run sync_registry.py")

    versions = sorted((ROOT / "03_Research_Ideas" / "PAPER_IDEAS_Versions").glob("*.md"))
    if versions:
        latest = versions[-1].read_text(encoding="utf-8", errors="replace")
        m = re.search(r"(?ms)^## 6\.5.*?(?=^## 6\.6|\Z)", latest)
        if m and len(re.findall(r"(?m)^\d+\.\s+\*\*", m.group(0))) > 12:
            warnings.append("latest PAPER_IDEAS §6.5 has more than 12 decisions; archive older entries")

    log_dir = run_meta / "logs"
    if log_dir.exists():
        for log in log_dir.rglob("*.log"):
            # Validation/summary logs only quote earlier errors; scanning them
            # would make the check flag itself forever.
            if log.name.startswith("stage6_validate") or log.name == "summary.log":
                continue
            text = log.read_text(encoding="utf-8", errors="replace")
            if "READ_OUT_OF_SCOPE" in text:
                errors.append(f"{log.relative_to(run_meta)}: READ_OUT_OF_SCOPE detected")

    index = run_dir / "_INDEX.md"
    if any(v.get("idea_synth") == "done" for v in projects.values() if isinstance(v, dict)):
        if not index.exists():
            warnings.append(f"_INDEX.md missing: {index}")
    if index.exists():
        index_text = index.read_text(encoding="utf-8", errors="replace")
        global_state = state.get("global", {}) if isinstance(state, dict) else {}
        if global_state.get("stage4") == "done" and "数学覆盖" not in index_text:
            warnings.append("_INDEX.md missing 「数学覆盖」 table after Stage 4")
        if global_state.get("stage5") == "done" and "方向覆盖" not in index_text:
            warnings.append("_INDEX.md missing 「方向覆盖」 table after Stage 5")


    report = {
        "run": str(run_dir),
        "errors": errors,
        "warnings": warnings,
        "method_files": [p.name for p in method_files(run_dir)],
        "ok": not errors,
    }
    run_meta.mkdir(parents=True, exist_ok=True)
    (run_meta / "validation.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
