#!/usr/bin/env python
"""Single entry for the PAPER_DOWNLOAD workflow (download + index/archive).

Dispatches a Daily / Weekly / Conference MD to the matching downloader:

    python -I 07_Pipeline_Script/Paper_download/download_papers.py \
        --md 01_Literature_Intelligence/Daily/2026.12.14/2026.12.14.MD

Downloaded PDFs go to the MD directory and are registered in PAPER_INDEX.md.
This workflow stops there; dedupe screening, PI, drafts and global stages are
a separate workflow (06_AI_Workflows/PAPER_PIPELINE.md).
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def resolve_md(arg: Path) -> Path:
    md = arg.resolve()
    if md.is_dir():
        mds = sorted(md.glob("*.MD")) or sorted(md.glob("*.md"))
        if not mds:
            sys.exit(f"No .MD file found in {md}")
        named = [p for p in mds if p.stem == md.name]
        return (named or mds)[-1]
    if not md.exists():
        sys.exit(f"MD not found: {md}")
    return md


def resolve_script(md: Path) -> Path:
    parts = md.resolve().parts
    if "Weekly" in parts:
        return HERE / "Download_weekly" / "download_weekly.py"
    if "Conference" in parts:
        m = re.match(r"GPT-([A-Za-z0-9]+)\.MD$", md.name, re.I)
        if not m:
            sys.exit(f"Cannot infer conference venue from MD name: {md.name}")
        script = HERE / "Download_conference" / m.group(1).upper() / "download_conference.py"
        if not script.exists():
            sys.exit(f"No downloader for venue {m.group(1).upper()}: {script}")
        return script
    if "Daily" in parts:
        return HERE / "Download_daily" / "download_daily.py"
    sys.exit(f"Cannot infer source (Daily/Weekly/Conference) from path: {md}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--md", type=Path, required=True)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    md = resolve_md(args.md)
    script = resolve_script(md)
    cmd = [sys.executable, "-I", str(script), "--md", str(md)]
    if args.out:
        cmd += ["--out", str(args.out)]
    if args.workers:
        cmd += ["--workers", str(args.workers)]
    if args.dry_run:
        cmd.append("--dry-run")
    raise SystemExit(subprocess.run(cmd).returncode)


if __name__ == "__main__":
    main()
