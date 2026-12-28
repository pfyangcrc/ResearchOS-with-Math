#!/usr/bin/env python
"""Append PAPER_INDEX.md rows for PDFs that are not indexed yet.

PDFs dropped into a Daily/Weekly folder by hand never reach PAPER_INDEX;
only the download scripts call ``record_index``.  This one-off backfill walks
the literature tree, matches each PDF to its batch MD, resolves an arXiv ID
(from the MD link first, then OpenAlex / arXiv title search) and appends
missing rows.  Existing rows are never modified.

Usage:
    python backfill_index.py --dry-run
    python backfill_index.py --workers 6
    python backfill_index.py --no-resolve      # leave unknown IDs as "-"
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import datetime
import re
import sys
from pathlib import Path

PIPELINE_DIR = Path(__file__).resolve().parent
ROOT = PIPELINE_DIR.parents[1]
LIT_ROOT = ROOT / "01_Literature_Intelligence"
INDEX_PATH = LIT_ROOT / "PAPER_INDEX.md"
DAILY_DIR = ROOT / "07_Pipeline_Script" / "Paper_download" / "Download_daily"
WEEKLY_DIR = ROOT / "07_Pipeline_Script" / "Paper_download" / "Download_weekly"

sys.path.insert(0, str(PIPELINE_DIR))
sys.path.insert(0, str(DAILY_DIR))
sys.path.insert(0, str(WEEKLY_DIR))

from pipeline_common import norm  # noqa: E402
import download_daily  # noqa: E402
import download_weekly  # noqa: E402


def read_index() -> tuple[list[str], set[str], set[str], set[str], int]:
    """Return (raw lines, indexed titles, arXiv IDs, PDF paths, max PAP number)."""
    text = INDEX_PATH.read_text(encoding="utf-8")
    lines = text.splitlines()
    titles: set[str] = set()
    aids: set[str] = set()
    paths: set[str] = set()
    nums: list[int] = []
    for line in lines:
        if not line.startswith("| PAP-"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 6:
            continue
        nums.append(int(cells[0].split("-")[1]))
        if cells[1] and cells[1] != "-":
            aids.add(cells[1])
        if cells[2]:
            titles.add(norm(cells[2]))
        if cells[5]:
            paths.add(cells[5].strip("`").strip())
    return lines, titles, aids, paths, max(nums, default=0)


def md_for(folder: Path) -> Path | None:
    mds = sorted(folder.glob("*.MD"))
    if not mds:
        return None
    for md in mds:
        if md.stem == folder.name:
            return md
    return mds[0]


def title_map(folder: Path) -> dict[str, tuple[str, str]]:
    """Normalized PDF stem -> (full title, arXiv URL) from the batch MD."""
    md = md_for(folder)
    if not md:
        return {}
    parser = (
        download_weekly.parse_weekly
        if "Weekly" in folder.parts
        else download_daily.parse_md
    )
    try:
        items = parser(md)
    except Exception as exc:  # noqa: BLE001 - report and continue
        print(f"WARN parse failed {md}: {exc}", file=sys.stderr)
        return {}
    out: dict[str, tuple[str, str]] = {}
    for title, url in items:
        out.setdefault(norm(download_daily.safe(title).removesuffix(".pdf")), (title, url))
    return out


def resolve(title: str) -> str:
    return (
        download_daily.openalex(title)
        or download_daily.arxiv_api(title)
        or ""
    )


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-resolve", action="store_true", help='leave unknown IDs as "-"')
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()

    lines, indexed_titles, indexed_aids, indexed_paths, max_id = read_index()
    next_id = max_id + 1

    candidates: list[tuple[Path, str, str]] = []  # (pdf, title, aid)
    per_folder: dict[str, list[int]] = {}
    for folder in sorted(LIT_ROOT.glob("*/*")):
        if not folder.is_dir():
            continue
        pdfs = sorted(folder.glob("*.pdf"))
        if not pdfs:
            continue
        mapping = title_map(folder)
        stats = [0, 0]  # new, already indexed
        for pdf in pdfs:
            if not download_daily.valid(pdf):
                continue
            key = norm(pdf.stem)
            rel = pdf.relative_to(LIT_ROOT).as_posix()
            if key in indexed_titles or rel in indexed_paths:
                stats[1] += 1
                continue
            title, url = mapping.get(key, ("", ""))
            if not title:
                # PDF stems longer than 180 chars are truncated; match by prefix.
                for k, (t, u) in mapping.items():
                    if len(key) > 40 and k.startswith(key):
                        title, url = t, u
                        break
            title = title or pdf.stem
            aid = download_daily.arxiv_id_from_url(url) if url else ""
            candidates.append((pdf, title, aid))
            stats[0] += 1
        per_folder[str(folder.relative_to(LIT_ROOT))] = stats

    if args.dry_run:
        for folder, (new, old) in per_folder.items():
            if new:
                print(f"{folder}: new={new} indexed={old}")
        print(f"TOTAL candidates: {len(candidates)} | will resolve IDs: {sum(1 for c in candidates if not c[2])}")
        return

    # Resolve missing IDs concurrently, preserving input order.
    pending = [i for i, (_, _, aid) in enumerate(candidates) if not aid]
    resolved: dict[int, str] = {}
    if pending and not args.no_resolve:
        with cf.ThreadPoolExecutor(max_workers=args.workers) as ex:
            futures = {
                ex.submit(resolve, candidates[i][1]): i for i in pending
            }
            done = 0
            for fut in cf.as_completed(futures):
                idx = futures[fut]
                aid = ""
                try:
                    aid = fut.result()
                except Exception:  # noqa: BLE001 - network errors are per-paper
                    pass
                resolved[idx] = aid
                done += 1
                if done % 25 == 0:
                    print(f"resolved {done}/{len(pending)}", file=sys.stderr)

    rows: list[str] = []
    year = datetime.date.today().year
    added_ids: set[str] = set()
    for i, (pdf, title, aid) in enumerate(candidates):
        aid = aid or resolved.get(i, "")
        title = title.replace("|", " ")
        if norm(title) in indexed_titles or (aid and aid in indexed_aids):
            continue
        rel = pdf.relative_to(LIT_ROOT).as_posix()
        rows.append(
            f"| PAP-{next_id:04d} | {aid or '-'} | {title} | {year} | preprint | `{rel}` | |"
        )
        indexed_titles.add(norm(title))
        if aid:
            added_ids.add(aid)
            indexed_aids.add(aid)
        next_id += 1

    if not rows:
        print("no rows to add")
        return

    text = INDEX_PATH.read_text(encoding="utf-8")
    prefix = "" if text.endswith("\n") else "\n"
    with INDEX_PATH.open("a", encoding="utf-8") as f:
        f.write(prefix + "\n".join(rows) + "\n")
    print(f"INDEX added {len(rows)} rows")
    print(f"with arXiv ID: {sum(1 for r in rows if r.split('|')[2].strip() != '-')}")
    print(f"without ID: {sum(1 for r in rows if r.split('|')[2].strip() == '-')}")


if __name__ == "__main__":
    main()
