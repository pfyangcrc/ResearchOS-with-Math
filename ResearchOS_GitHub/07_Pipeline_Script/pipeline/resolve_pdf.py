#!/usr/bin/env python
"""Resolve a paper title / arXiv ID to an existing valid PDF path."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pipeline_common import (  # noqa: E402
    LIT_ROOT,
    PAPER_INDEX,
    cache_path_for,
    existing_pdf_index,
    norm,
    text_path_for,
    valid_pdf,
)


def from_paper_index(arxiv_id: str) -> Path | None:
    if not arxiv_id or not PAPER_INDEX.exists():
        return None
    for line in PAPER_INDEX.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| PAP-"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 6 or cells[1] != arxiv_id:
            continue
        pdf_rel = cells[5].strip("`").strip()
        if not pdf_rel:
            continue
        pdf = (LIT_ROOT / pdf_rel).resolve()
        if valid_pdf(pdf):
            return pdf
    return None


def by_title(title: str) -> Path | None:
    index = existing_pdf_index()
    key = norm(title)
    pdf = index.get(key)
    if pdf is not None:
        return pdf
    # Filenames may omit a subtitle that the MD title carries (or add one), as
    # in `... LLMs.pdf` vs `... LLMs (Or: Why ...?)`.  Accept a unique longest
    # prefix match, ignoring very short stems that would over-match.
    best: Path | None = None
    best_len = 0
    for stem, path in index.items():
        if len(stem) < 30:
            continue
        if key.startswith(stem) or stem.startswith(key):
            if len(stem) > best_len:
                best, best_len = path, len(stem)
    return best


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--title", required=True)
    ap.add_argument("--arxiv-id", default="")
    args = ap.parse_args()

    pdf = by_title(args.title)
    if pdf is None:
        pdf = from_paper_index(args.arxiv_id)

    if pdf is None:
        data = {
            "status": "missing",
            "title": args.title,
            "arxiv_id": args.arxiv_id,
            "pdf_path": None,
            "cache_path": None,
            "text_path": None,
        }
    else:
        cache = cache_path_for(pdf)
        text = text_path_for(pdf)
        data = {
            "status": "ok",
            "title": args.title,
            "arxiv_id": args.arxiv_id,
            "pdf_path": str(pdf),
            "cache_path": str(cache),
            "cache_exists": cache.exists(),
            "text_path": str(text),
            "text_exists": text.exists(),
        }
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
