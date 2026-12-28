#!/usr/bin/env python
"""Return only new candidates from a recommendation MD.

Duplicate papers are defined as:
  * a valid PDF with the same normalized title exists outside the current batch;
  * PAPER_INDEX has the same normalized title / arXiv ID outside the current batch.

Duplicate papers are omitted entirely; they are treated as if the recommendation
document did not mention them.  No manifest file is written.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from pathlib import Path
from typing import Callable

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pipeline_common import (  # noqa: E402
    LIT_ROOT,
    PAPER_INDEX,
    ROOT,
    existing_pdf_index,
    norm,
)

DAILY_DIR = ROOT / "07_Pipeline_Script" / "Paper_download" / "Download_daily"
WEEKLY_DIR = ROOT / "07_Pipeline_Script" / "Paper_download" / "Download_weekly"
CONF_DIR = ROOT / "07_Pipeline_Script" / "Paper_download" / "Download_conference"


def source_kind(md: Path) -> str:
    parts = set(md.parts)
    if "Daily" in parts:
        return "daily"
    if "Weekly" in parts:
        return "weekly"
    if "Conference" in parts:
        return "conference"
    raise SystemExit(f"cannot infer source type from path: {md}")


def load_parser(md: Path, kind: str) -> Callable[[Path], list[tuple[str, str]]]:
    if kind == "daily":
        sys.path.insert(0, str(DAILY_DIR))
        import download_daily  # type: ignore

        return download_daily.parse_md
    if kind == "weekly":
        sys.path.insert(0, str(WEEKLY_DIR))
        import download_weekly  # type: ignore

        return download_weekly.parse_weekly
    m = re.match(r"GPT-(.+)\.MD$", md.name, re.I)
    if not m:
        raise SystemExit(f"conference MD must be named GPT-<CONF>.MD: {md}")
    conf = m.group(1)
    script = CONF_DIR / conf / "download_conference.py"
    if not script.exists():
        raise SystemExit(f"missing conference script: {script}")
    spec = importlib.util.spec_from_file_location(f"download_conference_{conf}", script)
    if not spec or not spec.loader:
        raise SystemExit(f"cannot load conference script: {script}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return mod.parse_conference


def arxiv_id(url: str) -> str:
    if not url:
        return ""
    m = re.search(r"(?:abs/|pdf/|arxiv/|papers/)(\d{4}\.\d{4,5})(?:v\d+)?", url)
    return m.group(1) if m else ""


def _under(path: Path, parent: Path) -> bool:
    try:
        path.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def paper_index_entries(exclude_dir: Path) -> tuple[set[str], set[str]]:
    """Return normalized titles and arXiv IDs from PAPER_INDEX outside exclude_dir."""
    titles: set[str] = set()
    ids: set[str] = set()
    if not PAPER_INDEX.exists():
        return titles, ids
    for line in PAPER_INDEX.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| PAP-"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 6:
            continue
        aid, title = cells[1], cells[2]
        pdf_rel = cells[5].strip("`").strip()
        if pdf_rel and _under(LIT_ROOT / pdf_rel, exclude_dir):
            continue
        if aid:
            ids.add(aid)
        if title:
            titles.add(norm(title))
    return titles, ids


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--md", type=Path, required=True)
    ap.add_argument("--json", action="store_true", help="emit JSON (default)")
    ap.add_argument("--out", type=Path, help="optional debug output; default stdout only")
    args = ap.parse_args()

    md = args.md.resolve()
    kind = source_kind(md)
    parser = load_parser(md, kind)
    items = parser(md)

    existing = existing_pdf_index(LIT_ROOT, exclude_dir=md.parent)
    index_titles, index_ids = paper_index_entries(md.parent)

    candidates: list[dict[str, str]] = []
    duplicate_count = 0
    seen: set[str] = set()
    for title, url in items:
        title = re.sub(r"\s+", " ", title).strip()
        key = norm(title)
        if not key or key in seen:
            continue
        seen.add(key)
        aid = arxiv_id(url)
        if key in existing or key in index_titles or (aid and aid in index_ids):
            duplicate_count += 1
            continue
        candidates.append({"title": title, "url": url, "arxiv_id": aid})

    data = {
        "source": kind,
        "md": str(md),
        "total": len(items),
        "duplicates_skipped": duplicate_count,
        "candidates": candidates,
    }
    text = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
    sys.stdout.write(text)
    print(
        f"candidates={len(candidates)} duplicates={duplicate_count} total={len(items)}",
        file=sys.stderr,
    )


if __name__ == "__main__":
    main()
