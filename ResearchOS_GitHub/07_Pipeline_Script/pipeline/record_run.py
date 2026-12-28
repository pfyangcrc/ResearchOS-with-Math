#!/usr/bin/env python
"""Record anonymized per-batch usage stats for the ResearchOS technical report.

Usage:
    python -I 07_Pipeline_Script/pipeline/record_run.py --run 03_Research_Ideas/drafts/2026.12.11
    python -I 07_Pipeline_Script/pipeline/record_run.py --all
    python -I 07_Pipeline_Script/pipeline/record_run.py --all --dry-run

Writes one JSON line per batch to Paper/records/runs.jsonl (idempotent: an
existing record for the same batch is replaced).  Reads only pipeline artifacts
(run_state.json, validation.json, dedupe_debug.json, logs, Ledger, _INDEX.md)
and counts PDFs / PAPER_INDEX rows; never calls an LLM and never copies
research content into the record.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
DRAFTS = ROOT / "03_Research_Ideas" / "drafts"
DEFAULT_RECORD_DIR = ROOT / "Paper" / "records"
LIT = ROOT / "01_Literature_Intelligence"

KNOWN_MD = {"_INDEX.md", "PAPER_CANDIDATE_LEDGER.md", "README.md", "README.MD"}


def load_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def load_json_prefix(path: Path) -> dict:
    """Parse a file whose content starts with a JSON object (e.g. dedupe.log)."""
    try:
        text = path.read_text(encoding="utf-8").lstrip()
        obj, _ = json.JSONDecoder().raw_decode(text)
        return obj if isinstance(obj, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def parse_iso(value: str) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return None


def section(text: str, heading: str) -> str:
    """Return the body of a markdown `## heading` section (until next `## `)."""
    m = re.search(rf"^##\s+{re.escape(heading)}\s*$", text, re.M)
    if not m:
        return ""
    rest = text[m.end():]
    nxt = re.search(r"^##\s+", rest, re.M)
    return rest[: nxt.start()] if nxt else rest


def section_kw(text: str, keyword: str) -> str:
    """Return the body of the first `##` section whose heading contains keyword."""
    for m in re.finditer(r"^(#{2,3})\s+(.+?)\s*$", text, re.M):
        if keyword in m.group(2):
            level = len(m.group(1))
            rest = text[m.end():]
            nxt = re.search(rf"^#{{1,{level}}}\s+", rest, re.M)
            return rest[: nxt.start()] if nxt else rest
    return ""


def parse_tables(text: str) -> list[list[list[str]]]:
    """Split markdown pipe tables into blocks of rows (separator rows removed)."""
    tables: list[list[list[str]]] = []
    cur: list[list[str]] = []
    for line in text.splitlines():
        s = line.strip()
        if not s.startswith("|"):
            if cur:
                tables.append(cur)
                cur = []
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if all(re.fullmatch(r":?-{2,}:?", c.replace(" ", "")) for c in cells if c):
            continue
        cur.append(cells)
    if cur:
        tables.append(cur)
    return tables


def table_rows(block: str) -> list[list[str]]:
    rows: list[list[str]] = []
    for t in parse_tables(block):
        rows.extend(t)
    return rows


def count_table_data_rows(block: str) -> int:
    total = 0
    for t in parse_tables(block):
        total += max(len(t) - 1, 0)
    return total


TRIAGE_LABELS = ("Deep", "Fast", "Ref", "Archive")


def _triage_values(cell: str) -> list[str]:
    vals: list[str] = []
    for label in TRIAGE_LABELS:
        if re.search(rf"(?:^|[:：]\s*){label}(?:\b|[（(]|\s*—|\s*$)", cell):
            vals.append(label)
    return vals


def ledgers_stats(ledger: Path) -> dict:
    if not ledger.exists():
        return {}
    text = ledger.read_text(encoding="utf-8")
    counts: Counter[str] = Counter()
    for t in parse_tables(text):
        if len(t) < 2:
            continue
        header = t[0]
        triage_idx = next(
            (i for i, c in enumerate(header) if "Triage" in c), None
        )
        if triage_idx is None:
            continue
        combined = "Reason" in header[triage_idx] or "理由" in header[triage_idx]
        for row in t[1:]:
            if len(row) <= triage_idx:
                continue
            v = row[triage_idx].strip()
            if not v or v == "—":
                continue
            if combined:
                # e.g. "ProjectA: Deep — ...；ProjectB: Fast — ..." (older ledger format)
                for m in re.finditer(
                    r"[:：]\s*(Deep|Fast|Ref|Archive)(?=\s*(?:[—\-:：]|$|[；;]))", v
                ):
                    counts[m.group(1)] += 1
            else:
                for label in _triage_values(v):
                    counts[label] += 1
    # Older ledgers use bullet lists: `- Triage：Deep` / `- **Triage**：Deep`.
    for m in re.finditer(
        r"(?m)^\s*[-*]\s*\*{0,2}Triage\*{0,2}\s*[：:]\s*(Deep|Fast|Ref|Archive)\b",
        text,
    ):
        counts[m.group(1)] += 1
    return {"triage_counts": dict(sorted(counts.items()))}


def math_notes_new(index_text: str) -> list[str]:
    block = section_kw(index_text, "数学覆盖")
    if not block:
        return []
    found: set[int] = set()
    skip_tokens = ("更新", "增补", "复用", "不建", "不新建", "§17", "addendum")

    def add(a: int, b: int | None) -> None:
        b = b if b is not None else a
        if b < a or b - a > 50:
            b = a
        found.update(range(a, b + 1))

    # Primary: read the 处理 column of each coverage table row.
    for t in parse_tables(block):
        if len(t) < 2:
            continue
        header = t[0]
        proc_idx = next((i for i, c in enumerate(header) if "处理" in c), None)
        if proc_idx is None:
            continue
        for row in t[1:]:
            if len(row) <= proc_idx:
                continue
            cell = row[proc_idx]
            ids = re.findall(r"MATH-(\d{4})", cell)
            if not ids:
                continue
            if any(tok in cell for tok in skip_tokens) and "新建" not in cell:
                continue
            if "不新建" in cell or "更新" in cell:
                continue
            for h in ids:
                add(int(h), None)

    # Fallback for prose mentions / intro ranges.
    pat_new = re.compile(
        r"(?<!不)(?:新建|建)\s*(?:Math Note\s*)?\*{0,2}`?(MATH-(\d{4}))`?\*{0,2}"
        r"(?:\s*[–\-—~]\s*\*{0,2}`?(?:MATH-)?(\d{4})`?\*{0,2})?"
    )
    for m in pat_new.finditer(block):
        add(int(m.group(2)), int(m.group(3)) if m.group(3) else None)
    pat_note = re.compile(r"(?<![复更])Math Note\s*`?(MATH-(\d{4}))`?")
    for m in pat_note.finditer(block):
        ctx = block[max(0, m.start() - 8):m.start()]
        if "复用" in ctx or "更新" in ctx:
            continue
        add(int(m.group(2)), None)
    return [f"MATH-{n:04d}" for n in sorted(found)]


def count_out_of_scope(logs_dir: Path) -> int:
    n = 0
    if not logs_dir.is_dir():
        return 0
    for p in logs_dir.rglob("*.log"):
        try:
            n += p.read_text(encoding="utf-8", errors="ignore").count("READ_OUT_OF_SCOPE")
        except OSError:
            pass
    return n


def count_llm_invocations(logs_dir: Path) -> int:
    n = 0
    if not logs_dir.is_dir():
        return 0
    for p in logs_dir.rglob("*.log"):
        try:
            text = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        n += len(re.findall(r'(?m)^\$ .*claude -p', text))
    return n


def valid_pdf(p: Path) -> bool:
    try:
        return p.stat().st_size > 20000 and p.read_bytes()[:5] == b"%PDF-"
    except OSError:
        return False


def summarize(run_dir: Path) -> dict:
    meta = run_dir / "_run"
    state = load_json(meta / "run_state.json")
    validation = load_json(meta / "validation.json")
    dedupe = load_json(meta / "dedupe_debug.json")
    if not dedupe:
        dedupe = load_json_prefix(meta / "dedupe.log")

    projects = state.get("projects") or {}
    project_status: dict[str, dict] = {}
    pi_missing: list[str] = []
    for name, info in projects.items():
        if not isinstance(info, dict):
            continue
        pi_file = info.get("pi_file", "")
        pi_ok = bool(pi_file) and Path(pi_file).is_file()
        if not pi_ok:
            if pi_file:
                pi_missing.append(pi_file)
            elif info.get("paper_agent") == "done":
                # Expected PI path is not recorded; count as missing without path.
                pi_ok = False
        project_status[name] = {
            "paper_agent": info.get("paper_agent"),
            "idea_synth": info.get("idea_synth"),
            "pi_ok": pi_ok,
        }

    global_state = state.get("global") or {}
    global_flags = {
        k: v for k, v in global_state.items() if not k.endswith("_exit")
    }

    method_files = sorted(
        p.name
        for p in run_dir.glob("*.md")
        if p.is_file() and p.name not in KNOWN_MD and not p.name.startswith("_")
    )

    ledger = run_dir / "PAPER_CANDIDATE_LEDGER.md"
    lstats = ledgers_stats(ledger)

    index_path = run_dir / "_INDEX.md"
    index_text = index_path.read_text(encoding="utf-8") if index_path.exists() else ""
    math_ids = math_notes_new(index_text)
    math_rows = count_table_data_rows(section_kw(index_text, "数学覆盖"))
    dir_rows = count_table_data_rows(section_kw(index_text, "方向覆盖"))

    started = parse_iso(state.get("started_at", ""))
    updated = parse_iso(state.get("updated_at", ""))
    duration = round((updated - started).total_seconds() / 60, 1) if started and updated else None

    md_file = state.get("md_file", "")
    md_dir = Path(md_file).parent if md_file else None
    pdf_count = 0
    index_rows = 0
    if md_dir and md_dir.is_dir():
        pdf_count = sum(1 for p in md_dir.glob("*.pdf") if valid_pdf(p))
        idx_path = LIT / "PAPER_INDEX.md"
        if idx_path.exists():
            try:
                rel_dir = md_dir.resolve().relative_to(LIT.resolve()).as_posix()
                index_rows = idx_path.read_text(encoding="utf-8").count(f"`{rel_dir}/")
            except ValueError:
                pass

    logs_dir = meta / "logs"
    record = {
        "batch": state.get("batch") or run_dir.name,
        "source_type": state.get("source_type", ""),
        "md_file": md_file,
        "draft_dir": state.get("draft_dir", str(run_dir)),
        "started_at": state.get("started_at", ""),
        "updated_at": state.get("updated_at", ""),
        "duration_minutes": duration,
        "recorded_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "projects_total": len(project_status),
        "project_status": project_status,
        "pi_missing": pi_missing,
        "global": global_flags,
        "validation_ok": validation.get("ok"),
        "validation_errors": len(validation.get("errors", []) or []),
        "validation_warnings": len(validation.get("warnings", []) or []),
        "candidates_total": dedupe.get("total"),
        "duplicates_skipped": dedupe.get("duplicates_skipped"),
        "candidates": len(dedupe.get("candidates", []) or []),
        "triage_counts": lstats.get("triage_counts", {}),
        "method_drafts": len(method_files),
        "method_files": method_files,
        "math_notes_new": math_ids,
        "math_coverage_rows": math_rows,
        "direction_coverage_rows": dir_rows,
        "pdf_count": pdf_count,
        "index_rows": index_rows,
        "llm_invocations": count_llm_invocations(logs_dir),
        "read_out_of_scope": count_out_of_scope(logs_dir),
    }
    return record


def write_records(records: list[dict], out_path: Path, dry_run: bool) -> None:
    existing: dict[str, dict] = {}
    if out_path.exists():
        for line in out_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            existing[rec.get("batch") or rec.get("draft_dir", "")] = rec
    for rec in records:
        existing[rec["batch"]] = rec
    ordered = [existing[k] for k in sorted(existing)]
    text = "\n".join(json.dumps(r, ensure_ascii=False) for r in ordered) + "\n"
    if dry_run:
        print(f"DRY RUN: would write {len(ordered)} records to {out_path}")
        return
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_path.with_suffix(".jsonl.tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(out_path)
    print(f"Wrote {len(ordered)} records to {out_path}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", type=Path, help="draft dir for a single batch")
    ap.add_argument("--all", action="store_true", help="scan all drafts with run_state.json")
    ap.add_argument("--record-dir", type=Path, default=DEFAULT_RECORD_DIR)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    runs: list[Path] = []
    if args.run:
        runs = [args.run.resolve()]
    elif args.all:
        runs = sorted(
            p.parent.parent for p in DRAFTS.glob("*/_run/run_state.json")
        )
    else:
        ap.error("pass --run <DRAFT_DIR> or --all")

    records = []
    for d in runs:
        if not (d / "_run" / "run_state.json").exists():
            print(f"SKIP (no run_state.json): {d}", file=sys.stderr)
            continue
        records.append(summarize(d))
    if not records:
        sys.exit("No run_state.json found")
    write_records(records, args.record_dir / "runs.jsonl", args.dry_run)


if __name__ == "__main__":
    main()
