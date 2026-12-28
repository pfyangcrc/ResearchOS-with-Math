#!/usr/bin/env python
"""Download papers from a Conference/*.MD report into the report directory.

Usage:
    python download_conference.py --md 01_Literature_Intelligence/Conference/GPT-CVPR.MD

Supports numbered links:
    1. [Full Title](https://openaccess.thecvf.com/..._paper.pdf)
    1. [Full Title](https://openaccess.thecvf.com/..._paper.html)
    1. [Full Title](https://arxiv.org/abs/2611.12345)

CVF ``.../html/..._paper.html`` links are converted to
``.../papers/..._paper.pdf``.  Other direct PDF links are downloaded as-is.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import re
import subprocess
import sys
from pathlib import Path

from urllib.parse import urlparse

# Reuse the mature daily downloader helpers instead of duplicating them.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "Download_daily"))
from download_daily import (  # noqa: E402
    arxiv_api,
    existing_pdf_index,
    in_research_directions,
    norm,
    safe,
    valid,
)


def parse_conference(md: Path) -> list[tuple[str, str]]:
    text = md.read_text(encoding="utf-8")
    items: list[tuple[str, str]] = []
    direction_section = False
    for line in text.splitlines():
        mh = re.match(r"^(#{1,2})\s+(.*?)\s*$", line)
        if mh:
            direction_section = in_research_directions(mh.group(2))
        if direction_section:
            continue
        m = re.match(r"^\s*\d+\.\s+\[([^\]]+)\]\((https?://[^)]+)\)", line)
        if m:
            items.append((m.group(1).strip(), m.group(2).strip()))
            continue
        # Some conference reports list plain numbered titles and only name the
        # venue; try an arXiv title lookup later. Skip Chinese bullet prose.
        m = re.match(r"^\s*\d+\.\s+(.+?)\s*$", line)
        if m:
            title = m.group(1).strip().strip("*").strip()
            if len(title) > 20 and re.search(r"[A-Za-z]{3}", title) and not title.endswith("。"):
                items.append((title, ""))
    # dedupe by normalized title, preserving order
    seen, out = set(), []
    for title, url in items:
        k = norm(title)
        if k not in seen:
            seen.add(k)
            out.append((title, url.split("?")[0]))
    return out


def pdf_url(url: str) -> tuple[str, str | None]:
    """Return (download_url, arxiv_id_or_None)."""
    m = re.search(r"https?://arxiv\.org/(?:abs|pdf)/(\d{4}\.\d{4,5})", url)
    if m:
        return f"https://arxiv.org/pdf/{m.group(1)}", m.group(1)
    if url.lower().endswith(".pdf"):
        return url, None
    # CVF OpenAccess article page -> PDF
    if "openaccess.thecvf.com" in url and "/html/" in url:
        p = url.replace("/html/", "/papers/").removesuffix(".html") + ".pdf"
        return p, None
    return "", None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--md", type=Path, required=True)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    md = args.md
    out = args.out or md.parent
    out.mkdir(parents=True, exist_ok=True)
    items = parse_conference(md)
    print(f"MD: {md}\nOUT: {out}\nFound {len(items)} unique links")

    index = existing_pdf_index(out)
    jobs, manual = [], []
    dups: set[str] = set()
    for title, url in items:
        dest = out / safe(title)
        if valid(dest):
            print("SKIP", dest.name)
            continue
        reuse = index.get(norm(title))
        if reuse:
            print("DUP", title[:90], "->", reuse)
            dups.add(norm(title))
            continue
        dl_url, aid = pdf_url(url)
        if not dl_url and not url:
            aid = arxiv_api(title)
            dl_url = f"https://arxiv.org/pdf/{aid}" if aid else ""
        if not dl_url:
            manual.append((title, url))
            print("MANUAL", title[:90], url or "(no link)")
            continue
        jobs.append((title, dl_url, dest, aid))
        print("OK  ", title[:90], "->", dl_url)

    if args.dry_run:
        print(f"Dry run: {len(jobs)} to download, {len(manual)} manual")
        return

    def dl(job):
        title, url, dest, aid = job
        tmp = dest.with_suffix(".part")
        for _ in range(2):
            r = subprocess.run(
                [
                    "wget", "-c", "-q", "--timeout=120", "--tries=1",
                    "-U", "Mozilla/5.0", "-O", str(tmp), url,
                ],
                timeout=600,
            )
            if r.returncode == 0 and valid(tmp):
                tmp.replace(dest)
                return f"ok   {aid or 'pdf':>12} {dest.name}"
        tmp.unlink(missing_ok=True)
        return f"fail {title[:70]}"

    with cf.ThreadPoolExecutor(max_workers=args.workers) as ex:
        for line in ex.map(dl, jobs):
            print(line, flush=True)

    missing = [(t, u) for t, u in items if norm(t) not in dups and not valid(out / safe(t))]
    new_total = len(items) - len(dups)
    print(f"\nNew PDFs present: {new_total - len(missing)}/{new_total}")
    if dups:
        print(f"Duplicates skipped: {len(dups)}")
    for t, u in missing:
        print("MISSING", t, u)


if __name__ == "__main__":
    main()
