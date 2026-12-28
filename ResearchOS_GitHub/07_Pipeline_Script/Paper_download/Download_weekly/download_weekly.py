#!/usr/bin/env python
"""Download papers from a Weekly/*.MD report into the report directory.

Weekly MDs use `### N. Full Title` or `### **N. Full Title**` headings, with
some papers (e.g. prior-work callouts) written as a standalone `**Title**` line.
Links (arXiv, DOI, journal) sit inside the block rather than on the heading line.

Usage:
    python -I 07_Pipeline_Script/Paper_download/Download_weekly/download_weekly.py \
        --md 01_Literature_Intelligence/Weekly/2026.11.16-2026.11.22/2026.11.16-2026.11.22.MD
    ... --dry-run
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import re
import subprocess
import sys
from pathlib import Path

# Reuse the mature daily downloader helpers instead of duplicating them.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "Download_daily"))
from download_daily import (  # noqa: E402
    arxiv_api,
    existing_pdf_index,
    indexed_titles,
    in_research_directions,
    norm,
    record_index,
    safe,
    valid,
)


def parse_weekly(md: Path) -> list[tuple[str, str]]:
    """Return (title, pdf_url_or_empty). Empty means unresolved; arxiv_api is tried later."""
    items: list[tuple[str, str]] = []
    cur: str | None = None
    block: list[str] = []
    parent = ""

    def flush() -> None:
        nonlocal cur, block
        if not cur:
            return
        text = "\n".join(block)
        # Require paper-like content so inline bold labels are not captured.
        if "作者" not in text and "核心方法" not in text and "arxiv.org/" not in text:
            return
        m = re.search(r"https?://arxiv\.org/(?:abs|pdf)/(\d{4}\.\d{4,5})", text)
        if m:
            url = f"https://arxiv.org/pdf/{m.group(1)}"
        else:
            m = re.search(r"\((https?://journals\.[^/)]+/article\?id=[^)]+)\)", text)
            url = ""
            if m:
                page = m.group(1).split("?utm_source")[0]
                base, qs = page.split("?", 1)
                url = f"{base.rstrip('/')}/file?{qs}&type=printable"
        items.append((cur, url))

    for line in md.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        mh = re.match(r"^(#{1,2})\s+(.*?)\s*$", s)
        if mh:
            parent = mh.group(2).strip().strip("*").strip()
        if in_research_directions(parent):
            continue
        m = re.match(r"^#{2,4}\s+\d+\.\s+\*{0,2}(.+?)\*{0,2}\s*$", s)
        m = m or re.match(r"^#{2,4}\s+\*\*(\d+\.\s*.+?)\*\*$", s)
        m = m or re.match(r"^\*\*([^*]+)\*\*$", s)
        if m:
            title = re.sub(r"^\d+\.\s*", "", m.group(1)).strip().strip("*").strip()
            if title and not title.endswith(("：", ":")):
                flush()
                block = []
                cur = title if len(title) > 15 else None
                continue
        if s.startswith("#"):
            flush()
            block = []
            cur = None
            continue
        if cur is not None:
            block.append(s)
    flush()

    seen, out = set(), []
    for t, u in items:
        k = norm(t)
        if k not in seen:
            seen.add(k)
            out.append((t, u))
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--md", type=Path, required=True)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--workers", type=int, default=3)
    args = ap.parse_args()

    md = args.md.resolve()
    out = (args.out or md.parent).resolve()
    out.mkdir(parents=True, exist_ok=True)
    items = parse_weekly(md)
    print(f"MD: {md}\nOUT: {out}\nFound {len(items)} papers")

    index = {k: p for k, p in existing_pdf_index(out).items() if out not in p.parents}
    local = {norm(p.stem): p for p in out.glob("*.pdf") if valid(p)}
    index_path = Path(__file__).resolve().parent.parent.parent.parent / "01_Literature_Intelligence" / "PAPER_INDEX.md"
    indexed = indexed_titles(index_path)
    index_entries: list[tuple[str, str, Path]] = []
    jobs: list[tuple[str, str, Path]] = []
    dups: set[str] = set()
    for title, url in items:
        dest = out / safe(title)
        aid_m = re.search(r"arxiv\.org/pdf/(\d{4}\.\d{4,5})", url)
        aid = aid_m.group(1) if aid_m else ""
        present = dest if valid(dest) else local.get(norm(title))
        if present:
            # Still record the PDF in PAPER_INDEX; the file may have been
            # downloaded manually before it was ever indexed.
            if norm(title) not in indexed and aid:
                index_entries.append((aid, title, present))
                indexed.add(norm(title))
            print("SKIP", present.name)
            continue
        reuse = index.get(norm(title))
        if reuse:
            print("DUP", title[:90], "->", reuse)
            dups.add(norm(title))
            continue
        if not aid:
            aid = arxiv_api(title)
            url = f"https://arxiv.org/pdf/{aid}" if aid else url
        if not url:
            print("MISS", title[:90])
            continue
        jobs.append((title, url, dest))
        if aid:
            index_entries.append((aid, title, dest))
        print("OK  ", title[:90], "->", url)

    if args.dry_run:
        print(f"Dry run: {len(jobs)} to download")
        return

    def dl(job: tuple[str, str, Path]) -> str:
        title, url, dest = job
        tmp = dest.with_suffix(".part")
        for _ in range(2):
            r = subprocess.run(
                ["wget", "-c", "-q", "--timeout=120", "--tries=1", "-O", str(tmp), url],
                timeout=600,
            )
            if r.returncode == 0 and valid(tmp):
                tmp.replace(dest)
                return f"ok   {dest.stat().st_size:>9d} {dest.name}"
        tmp.unlink(missing_ok=True)
        return f"fail {url} {title[:70]}"

    with cf.ThreadPoolExecutor(max_workers=args.workers) as ex:
        for line in ex.map(dl, jobs):
            print(line, flush=True)

    record_index([e for e in index_entries if valid(e[2])], index_path, False)

    missing = [
        t
        for t, _ in items
        if norm(t) not in dups and norm(t) not in local and not valid(out / safe(t))
    ]
    new_total = len(items) - len(dups)
    print(f"New PDFs present: {new_total - len(missing)}/{new_total}")
    if dups:
        print(f"Duplicates skipped: {len(dups)}")
    for t in missing:
        print("MISSING", t)


if __name__ == "__main__":
    main()
