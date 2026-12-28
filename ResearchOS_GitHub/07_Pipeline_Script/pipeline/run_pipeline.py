#!/usr/bin/env python
"""PAPER_PIPELINE orchestrator.

One command; deterministic scripts + one fresh Claude process per execution unit.

Normal mode is silent: subprocess output goes to _run/logs/, and only the final
summary is printed.  --dry-run writes prompts and prints the plan without
calling Claude.

PDFs are prepared by the user in the source MD directory; the orchestrator
does not download.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from datetime import date, datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pipeline_common import (  # noqa: E402
    DRAFTS_ROOT,
    LIT_ROOT,
    PIPELINE_DIR,
    PROJECTS_ROOT,
    ROOT,
    atomic_write_json,
    dump_yaml,
    extract_section,
    iso_now,
    load_json,
    read_yaml,
    rel,
)

PIPELINE = ROOT / "06_AI_Workflows" / "PAPER_PIPELINE.md"
VERSIONS = ROOT / "03_Research_Ideas" / "PAPER_IDEAS_Versions"


def resolve_md(path: Path) -> Path:
    path = path.resolve()
    if path.is_file():
        return path
    if path.is_dir():
        candidates = sorted(path.glob("*.MD")) + sorted(path.glob("*.md"))
        if not candidates:
            raise SystemExit(f"no .MD/.md in {path}")
        exact = [p for p in candidates if p.stem == path.name]
        if exact:
            return exact[0]
        return max(candidates, key=lambda p: p.stat().st_mtime)
    raise SystemExit(f"input not found: {path}")


def source_kind(md: Path) -> str:
    parts = set(md.parts)
    if "Daily" in parts:
        return "daily"
    if "Weekly" in parts:
        return "weekly"
    if "Conference" in parts:
        if not re.match(r"GPT-(.+)\.MD$", md.name, re.I):
            raise SystemExit(f"conference MD must be named GPT-<CONF>.MD: {md}")
        return "conference"
    raise SystemExit(f"cannot infer source type: {md}")


def draft_dir_for(md: Path, kind: str, explicit: Path | None) -> Path:
    if explicit:
        p = explicit if explicit.is_absolute() else ROOT / explicit
        return p.resolve()
    if kind == "daily":
        return (DRAFTS_ROOT / md.parent.name).resolve()
    if kind == "weekly":
        paper_set = md.parent.name
        existing = sorted(DRAFTS_ROOT.glob(f"*_weekly_{paper_set}"))
        if existing:
            return existing[-1].resolve()
        return (DRAFTS_ROOT / f"{date.today().isoformat()}_weekly_{paper_set}").resolve()
    m = re.match(r"GPT-(.+)\.MD$", md.name, re.I)
    if not m:
        raise SystemExit(f"conference MD must be named GPT-<CONF>.MD: {md}")
    conf = m.group(1)
    existing = sorted(DRAFTS_ROOT.glob(f"*_{conf}"))
    if existing:
        return existing[-1].resolve()
    return (DRAFTS_ROOT / f"{date.today().isoformat()}_{conf}").resolve()


def save_state(state: dict[str, Any], path: Path) -> None:
    state["updated_at"] = iso_now()
    atomic_write_json(path, state)


def set_status(
    state: dict[str, Any],
    path: str,
    status: str,
    **extra: Any,
) -> None:
    cur: Any = state
    keys = path.split(".")
    for k in keys[:-1]:
        cur = cur.setdefault(k, {})
    cur[keys[-1]] = status
    for k, v in extra.items():
        cur[k] = v


def run_logged(
    cmd: list[str], log_path: Path, display_cmd: list[str] | None = None
) -> int:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    shown = display_cmd or cmd
    with log_path.open("a", encoding="utf-8") as log:
        log.write("\n$ " + " ".join(str(x) for x in shown) + "\n")
        log.flush()
        r = subprocess.run(
            cmd,
            cwd=ROOT,
            stdout=log,
            stderr=subprocess.STDOUT,
            text=True,
        )
    return r.returncode


def run_capture(cmd: list[str], stderr_path: Path) -> subprocess.CompletedProcess[str]:
    stderr_path.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True)
    stderr_path.write_text(
        (r.stdout or "") + ("\n" if r.stdout and r.stderr else "") + (r.stderr or ""),
        encoding="utf-8",
    )
    return r


def latest_paper_ideas() -> Path:
    versions = sorted(VERSIONS.glob("*.md"))
    if not versions:
        raise SystemExit(f"no PAPER_IDEAS versions in {VERSIONS}")
    return versions[-1]


def common_for_stage(section: str) -> str:
    """Inject only the COMMON blocks a stage actually needs.

    Orchestration rules (0.3/0.4) and the per-step document table (0.1) are
    not repeated to every subprocess.  Global material rules (0.7)
    are only relevant to the global stages.
    """
    common = extract_section("COMMON")
    parts = re.split(r"(?m)^(?=## 0\.)", common)
    keep = ("## 0.0", "## 0.2", "## 0.5", "## 0.6")
    if section in {"TRIAGE", "MATH", "GLOBAL_IDEA", "AUDIT"}:
        keep += ("## 0.7",)
    body = "\n\n".join(p for p in parts[1:] if p.startswith(keep))
    return parts[0].rstrip() + "\n\n" + body


def _project_ledger_blocks(text: str) -> list[tuple[str, str]]:
    matches = list(re.finditer(r"(?m)^##\s+\d+\.\s+.+$", text))
    out = []
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        out.append((m.group(0), text[m.start():end]))
    return out


def _projects_in_block(block: str) -> list[str]:
    return re.findall(r"-\s+`([^`]+)`\s*/", block)


def _index_table_rows(text: str, heading: str) -> tuple[list[str], list[str]]:
    """Return (header rows, data rows) for the first table under heading."""
    lines = text.splitlines()
    in_section = False
    header: list[str] = []
    rows: list[str] = []
    for line in lines:
        if line.startswith("## "):
            in_section = line.strip() == heading
            continue
        if not in_section or not line.startswith("|"):
            continue
        if line.startswith("| `"):
            rows.append(line)
        elif len(header) < 2:
            header.append(line)
    return header, rows


def build_idea_handoff(project: str, draft_dir: Path, pi_file: Path) -> Path:
    """Build a per-project Stage-3 handoff while preserving shared use.

    The handoff contains every Ledger entry that names the project (including
    papers shared with other projects), every method row that names it, its
    project-judgment row, and the PI's deep-read section.  Shared papers and
    methods are listed explicitly so they are not mistaken for project-exclusive
    material.
    """
    ledger = draft_dir / "PAPER_CANDIDATE_LEDGER.md"
    index = draft_dir / "_INDEX.md"
    ledger_text = ledger.read_text(encoding="utf-8") if ledger.exists() else ""
    index_text = index.read_text(encoding="utf-8") if index.exists() else ""

    blocks = _project_ledger_blocks(ledger_text)
    mine: list[str] = []
    shared: list[str] = []
    for title, block in blocks:
        projects = _projects_in_block(block)
        if project not in projects:
            continue
        mine.append(block.rstrip())
        if len(projects) > 1:
            clean = re.sub(r"^\d+\.\s*", "", title.lstrip('# ').strip())
            shared.append(f"| {clean} | {', '.join(projects)} |")

    m_header, m_rows = _index_table_rows(index_text, "## 方法表")
    my_rows = [r for r in m_rows if project in [x.strip() for x in r.split("|")[4].split(",")]]
    shared_rows = [
        r for r in my_rows if len([x for x in r.split("|")[4].split(",") if x.strip()]) > 1
    ]

    j_header, j_rows = _index_table_rows(index_text, "## 项目判断表")
    my_judgment = [r for r in j_rows if r.split("|")[1].strip() == project]

    pi_text = ""
    if pi_file.exists():
        pi = pi_file.read_text(encoding="utf-8")
        pos = pi.find("## 精读笔记")
        pi_text = pi[pos:] if pos >= 0 else pi

    out = [
        f"# Idea handoff — {project}",
        "",
        "> 本文件由 run_pipeline.py 生成，只读。共享论文/方法可以同时属于多个项目；"
        "不要因为这里只列当前项目就视为独占。方法表出现多个项目时，更新同一 method 文件的项目子节，不新建重复文件。",
        "",
    ]
    if shared:
        out += ["## 共享候选（跨项目）", "", "| Paper / Method | Projects |", "|---|---|"]
        out += shared
        out += [""]
    if shared_rows:
        out += ["## 共享 method（已有文件）", "", "| File | Projects |", "|---|---|"]
        for r in shared_rows:
            cells = [c.strip() for c in r.strip().strip("|").split("|")]
            out.append(f"| {cells[0]} | {cells[3]} |")
        out += [""]
    out += ["## 本项目 Ledger 条目", ""]
    out += mine or ["（无）"]
    out += ["", "## 方法表（本项目相关）", ""]
    out += m_header + my_rows
    if j_header or my_judgment:
        out += ["", "## 项目判断", ""]
        out += j_header + my_judgment
    out += ["", "## PI 精读节选", "", pi_text.strip() or "（无）", ""]

    path = draft_dir / "_run" / "handoff" / f"{project}_idea.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(out), encoding="utf-8")
    return path


def build_prompt(section: str, runtime: dict[str, Any]) -> str:
    common = common_for_stage(section)
    stage = extract_section(section)
    rt = dump_yaml(runtime)
    return f"""{common}

---

{stage}

---

## Runtime

```yaml
{rt}
```

## Hard rules

- 只读 COMMON `0.6` 白名单与 Runtime 中列出的路径。
- 不要读 `PAPER_PIPELINE.md`；完整指令已经在本 prompt 中。
- 不要读其他项目、其他阶段说明或历史对话。
- 不要向终端播报阶段、进度、文件清单或工具输出。
- 完成后只输出一句简短完成信息。
"""


def invoke_claude(
    prompt: str,
    log_path: Path,
    *,
    claude_bin: str,
    permission_mode: str,
    allowed_tools: str,
    model: str | None,
    budget_usd: float | None,
    extra_args: list[str],
) -> int:
    exe = shutil.which(claude_bin) or claude_bin
    if not Path(exe).exists() and not shutil.which(exe):
        raise SystemExit(f"claude binary not found: {claude_bin}")
    cmd = [
        exe,
        "-p",
        "--output-format",
        "text",
        "--permission-mode",
        permission_mode,
        "--permission-prompts",
        "none",
        f"--allowedTools={allowed_tools}",
    ]
    if model:
        cmd += ["--model", model]
    if budget_usd is not None:
        cmd += ["--max-budget-usd", str(budget_usd)]
    cmd += list(extra_args)
    display = cmd + ["<prompt omitted>"]
    cmd.append(prompt)
    return run_logged(cmd, log_path, display_cmd=display)


def wait_gate(name: str) -> None:
    print(f"[gate:{name}] press Enter to continue, Ctrl-C to stop")
    input()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--md", type=Path, required=True)
    ap.add_argument("--draft-dir", type=Path)
    ap.add_argument("--auto", action="store_true")
    ap.add_argument("--gate", action="append", choices=["stage2", "stage3", "stage5"], default=[])
    ap.add_argument("--project", action="append", default=[])
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--no-resume", action="store_true")
    ap.add_argument("--fail-fast", action="store_true")
    ap.add_argument("--claude-bin", default="claude")
    ap.add_argument("--claude-arg", action="append", default=[])
    ap.add_argument("--permission-mode", default="acceptEdits")
    ap.add_argument("--allowed-tools", default="Read,Write,Edit,Bash")
    ap.add_argument("--model")
    ap.add_argument("--budget-usd", type=float)
    args = ap.parse_args()

    md = resolve_md(args.md)
    kind = source_kind(md)
    draft_dir = draft_dir_for(md, kind, args.draft_dir)
    run_meta = draft_dir / "_run"
    logs = run_meta / "logs"
    prompts_dir = run_meta / "prompts"
    for p in (draft_dir, run_meta, logs, prompts_dir):
        p.mkdir(parents=True, exist_ok=True)

    state_path = run_meta / "run_state.json"
    if (args.force or args.no_resume) and state_path.exists():
        state_path.unlink()
    if state_path.exists():
        state = load_json(state_path)
        if state.get("md_file") != str(md):
            raise SystemExit(
                f"run_state belongs to another MD: {state.get('md_file')} != {md}"
            )
        if state.get("batch") != draft_dir.name:
            raise SystemExit(
                f"run_state belongs to another batch: {state.get('batch')} != {draft_dir.name}"
            )
    else:
        state = {
            "batch": draft_dir.name,
            "md_file": str(md),
            "draft_dir": str(draft_dir),
            "source_type": kind,
            "started_at": iso_now(),
            "projects": {},
            "global": {
                "stage3_5": "pending",
                "stage4": "pending",
                "stage5": "pending",
                "stage6": "pending",
            },
        }
    save_state(state, state_path)

    # Stage 0
    projects_path = run_meta / "projects.yaml"
    rc = run_logged(
        [
            sys.executable,
            "-I",
            str(PIPELINE_DIR / "list_projects.py"),
            "--portfolio",
            str(PROJECTS_ROOT / "PORTFOLIO.md"),
            "--out",
            str(projects_path),
        ],
        logs / "global" / "stage0.log",
    )
    if rc != 0:
        raise SystemExit(f"list_projects failed with exit {rc}")
    projects = read_yaml(projects_path).get("projects", [])
    if args.project:
        wanted = {x.lower() for x in args.project}
        projects = [p for p in projects if p["name"].lower() in wanted]
    if not projects:
        raise SystemExit("no projects selected")

    # Dedupe once; no manifest file is written.
    dedupe = run_capture(
        [sys.executable, "-I", str(PIPELINE_DIR / "dedupe_candidates.py"), "--md", str(md)],
        run_meta / "dedupe.log",
    )
    if dedupe.returncode != 0:
        raise SystemExit(f"dedupe failed; see {run_meta / 'dedupe.log'}")
    dedupe_data = json.loads(dedupe.stdout)
    candidates = dedupe_data.get("candidates", [])

    for p in projects:
        name = p["name"]
        cur = state["projects"].setdefault(
            name,
            {
                "paper_agent": "pending",
                "idea_synth": "pending",
                "pi_file": str(
                    PROJECTS_ROOT / name / "Paper_insight" / f"{md.stem}.MD"
                ),
            },
        )
        cur.setdefault(
            "pi_file",
            str(PROJECTS_ROOT / name / "Paper_insight" / f"{md.stem}.MD"),
        )
    save_state(state, state_path)

    if not candidates and not args.dry_run:
        for p in projects:
            name = p["name"]
            state["projects"][name]["paper_agent"] = "skipped"
            state["projects"][name]["idea_synth"] = "skipped"
        state["no_new_candidates"] = True
        save_state(state, state_path)
        summary = run_capture(
            [sys.executable, "-I", str(PIPELINE_DIR / "summarize_run.py"), "--run", str(draft_dir)],
            logs / "global" / "summary.log",
        )
        print(summary.stdout, end="")
        run_logged(
            [
                sys.executable,
                "-I",
                str(PIPELINE_DIR / "record_run.py"),
                "--run",
                str(draft_dir),
            ],
            logs / "global" / "record_run.log",
        )
        return

    if args.dry_run:
        print("# dry run")
        print(f"- md: {md}")
        print(f"- draft_dir: {draft_dir}")
        print(f"- source: {kind}")
        print(f"- projects: {', '.join(p['name'] for p in projects)}")
        print(f"- candidates: {len(candidates)}")
        for p in projects:
            print(f"  - {p['name']}: {state['projects'][p['name']]['pi_file']}")
        # Write prompts without calling Claude.
        for p in projects:
            name = p["name"]
            info = state["projects"][name]
            base = {
                "project": name,
                "project_dir": rel(PROJECTS_ROOT / name),
                "code_path": p.get("code_path", ""),
                "md_file": rel(md),
                "source_md_dir": rel(md.parent),
                "draft_dir": rel(draft_dir),
                "ledger": rel(draft_dir / "PAPER_CANDIDATE_LEDGER.md"),
                "pi_file": info["pi_file"],
                "method_index": rel(draft_dir / "_INDEX.md"),
                "project_readme": rel(PROJECTS_ROOT / name / "README.md"),
                "project_research": rel(PROJECTS_ROOT / name / "RESEARCH.md"),
                "project_plan": rel(PROJECTS_ROOT / name / "plan.md"),
                "project_reports": rel(PROJECTS_ROOT / name / "reports.MD"),
                "candidates": candidates,
            }
            base["handoff"] = rel(draft_dir / "_run" / "handoff" / f"{name}_idea.md")
            (prompts_dir / f"{name}_paper_agent.md").write_text(
                build_prompt("PAPER_AGENT", base), encoding="utf-8"
            )
            (prompts_dir / f"{name}_idea_synth.md").write_text(
                build_prompt("IDEA_SYNTH", base), encoding="utf-8"
            )
        print(f"- prompts: {prompts_dir}")
        return

    # Per-project processes.
    for p in projects:
        name = p["name"]
        info = state["projects"][name]
        pi_file = Path(info["pi_file"])
        pi_file.parent.mkdir(parents=True, exist_ok=True)
        base = {
            "project": name,
            "project_dir": rel(PROJECTS_ROOT / name),
            "code_path": p.get("code_path", ""),
            "md_file": rel(md),
            "source_md_dir": rel(md.parent),
            "draft_dir": rel(draft_dir),
            "ledger": rel(draft_dir / "PAPER_CANDIDATE_LEDGER.md"),
            "pi_file": rel(pi_file),
            "method_index": rel(draft_dir / "_INDEX.md"),
            "project_readme": rel(PROJECTS_ROOT / name / "README.md"),
            "project_research": rel(PROJECTS_ROOT / name / "RESEARCH.md"),
            "project_plan": rel(PROJECTS_ROOT / name / "plan.md"),
            "project_reports": rel(PROJECTS_ROOT / name / "reports.MD"),
            "candidates": candidates,
        }

        if args.force or info.get("paper_agent") != "done":
            prompt = build_prompt("PAPER_AGENT", base)
            ppath = prompts_dir / f"{name}_paper_agent.md"
            ppath.write_text(prompt, encoding="utf-8")
            set_status(state, f"projects.{name}.paper_agent", "running")
            save_state(state, state_path)
            rc = invoke_claude(
                prompt,
                logs / name / "paper_agent.log",
                claude_bin=args.claude_bin,
                permission_mode=args.permission_mode,
                allowed_tools=args.allowed_tools,
                model=args.model,
                budget_usd=args.budget_usd,
                extra_args=args.claude_arg,
            )
            set_status(state, f"projects.{name}.paper_agent", "done" if rc == 0 else "failed")
            state["projects"][name]["paper_agent_exit"] = rc
            save_state(state, state_path)
            if rc != 0 and args.fail_fast:
                raise SystemExit(f"{name} paper_agent failed; see {logs / name / 'paper_agent.log'}")
            if "stage2" in args.gate and not args.auto:
                wait_gate("stage2")

        if info.get("paper_agent") == "failed" and not args.force:
            set_status(state, f"projects.{name}.idea_synth", "skipped")
            save_state(state, state_path)
            continue

        if args.force or info.get("idea_synth") != "done":
            handoff = build_idea_handoff(name, draft_dir, pi_file)
            base["handoff"] = rel(handoff)
            prompt = build_prompt("IDEA_SYNTH", base)
            ppath = prompts_dir / f"{name}_idea_synth.md"
            ppath.write_text(prompt, encoding="utf-8")
            set_status(state, f"projects.{name}.idea_synth", "running")
            save_state(state, state_path)
            rc = invoke_claude(
                prompt,
                logs / name / "idea_synth.log",
                claude_bin=args.claude_bin,
                permission_mode=args.permission_mode,
                allowed_tools=args.allowed_tools,
                model=args.model,
                budget_usd=args.budget_usd,
                extra_args=args.claude_arg,
            )
            set_status(state, f"projects.{name}.idea_synth", "done" if rc == 0 else "failed")
            state["projects"][name]["idea_synth_exit"] = rc
            save_state(state, state_path)
            if rc != 0 and args.fail_fast:
                raise SystemExit(f"{name} idea_synth failed; see {logs / name / 'idea_synth.log'}")
            if "stage3" in args.gate and not args.auto:
                wait_gate("stage3")

    global_runtime = {
        "md_file": rel(md),
        "source_md_dir": rel(md.parent),
        "draft_dir": rel(draft_dir),
        "ledger": rel(draft_dir / "PAPER_CANDIDATE_LEDGER.md"),
        "method_index": rel(draft_dir / "_INDEX.md"),
        "paper_ideas_latest": rel(latest_paper_ideas()),
        "validation": rel(run_meta / "validation.json"),
        "projects": [p["name"] for p in projects],
    }

    def run_global(key: str, section: str) -> int:
        if state["global"].get(key) == "done" and not args.force:
            return 0
        prompt = build_prompt(section, global_runtime)
        (prompts_dir / f"global_{key}.md").write_text(prompt, encoding="utf-8")
        set_status(state, f"global.{key}", "running")
        save_state(state, state_path)
        rc = invoke_claude(
            prompt,
            logs / "global" / f"{key}.log",
            claude_bin=args.claude_bin,
            permission_mode=args.permission_mode,
            allowed_tools=args.allowed_tools,
            model=args.model,
            budget_usd=args.budget_usd,
            extra_args=args.claude_arg,
        )
        set_status(state, f"global.{key}", "done" if rc == 0 else "failed")
        state["global"][f"{key}_exit"] = rc
        save_state(state, state_path)
        return rc

    for key, section in (
        ("stage3_5", "TRIAGE"),
        ("stage4", "MATH"),
        ("stage5", "GLOBAL_IDEA"),
    ):
        rc = run_global(key, section)
        if rc != 0:
            print(f"global {key} failed; see {logs / 'global' / f'{key}.log'}")
            break
        if key == "stage5":
            rc = run_logged(
                [
                    sys.executable,
                    "-I",
                    str(PIPELINE_DIR / "sync_registry.py"),
                    "--draft-dir",
                    str(draft_dir),
                ],
                logs / "global" / "sync_registry.log",
            )
            if rc != 0:
                print(f"sync_registry failed; see {logs / 'global' / 'sync_registry.log'}")
                break
            if "stage5" in args.gate and not args.auto:
                wait_gate("stage5")

    # Stage 6: deterministic validation, LLM audit only on error.
    rc = run_logged(
        [sys.executable, "-I", str(PIPELINE_DIR / "validate_run.py"), "--run", str(draft_dir)],
        logs / "global" / "stage6_validate.log",
    )
    if rc != 0:
        run_global("stage6", "AUDIT")
        rc = run_logged(
            [sys.executable, "-I", str(PIPELINE_DIR / "validate_run.py"), "--run", str(draft_dir)],
            logs / "global" / "stage6_validate_after_audit.log",
        )
    set_status(state, "global.stage6", "done" if rc == 0 else "failed")
    save_state(state, state_path)

    summary = run_capture(
        [sys.executable, "-I", str(PIPELINE_DIR / "summarize_run.py"), "--run", str(draft_dir)],
        logs / "global" / "summary.log",
    )
    print(summary.stdout, end="")

    # Record anonymized per-batch usage stats for the OS technical report.
    run_logged(
        [
            sys.executable,
            "-I",
            str(PIPELINE_DIR / "record_run.py"),
            "--run",
            str(draft_dir),
        ],
        logs / "global" / "record_run.log",
    )


if __name__ == "__main__":
    main()
