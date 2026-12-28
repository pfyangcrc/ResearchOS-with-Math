#!/usr/bin/env python
"""Download arXiv papers listed in a Daily/*.MD file.

Usage:
    python download_daily.py --md 2026.11.16/2026.11.16.MD
    python download_daily.py --md 2026.11.16/2026.11.16.MD --dry-run

Supports both forms used in Daily MDs:
    1. [Paper Title](https://arxiv.org/abs/2611.12345)
    1. Paper Title
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import datetime
import re
import subprocess
import sys
from difflib import SequenceMatcher
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "pipeline"))
from pipeline_common import (  # noqa: E402
    SECTION_EXCLUDE as _SECTION_EXCLUDE,
    SECTION_NUM as _SECTION_NUM,
    clean_title as _clean_title,
    heading as _heading,
    in_research_directions,
    norm,
)

S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0"})
UA = {"User-Agent": "Mozilla/5.0"}



def safe(title: str) -> str:
    t = re.sub(r'[\\/:*?"<>|\n\r\t]', " ", title)
    t = re.sub(r"\s+", " ", t).strip(" .")
    return (t[:180].rsplit(" ", 1)[0] if len(t) > 180 else t) + ".pdf"


_BOOK_TITLE_ID = re.compile(
    r"《([^》]{10,})》[^\n]{0,40}?(?:arXiv\s*[:：]\s*)?(\d{4}\.\d{4,5})", re.I
)


def _plain_title(text: str) -> str:
    """Clean a title and drop Chinese book-title marks around the whole title."""
    t = _clean_title(text)
    if len(t) >= 2 and t.startswith("《") and t.endswith("》"):
        t = t[1:-1].strip()
    return t


def parse_md(md: Path) -> list[tuple[str, str]]:
    """Extract paper titles, skipping numbered research directions.

    Supports both Daily layouts:
      1. project heading -> numbered bold papers (older batches);
      2. project heading -> `推荐论文` / `拓展研究` subsections (newer batches).
    `拓展研究` entries are research directions, not papers.  Math sections use
    `来源论文：**Title**` / `来源：**Title**` and are always collected.
    """
    items: list[tuple[str, str]] = []
    section = ""  # nearest numbered level-1/2 heading
    sub = ""  # nearest heading of any level
    top = ""  # nearest level-1 heading

    raw_text = md.read_text(encoding="utf-8")
    # Highlight sections often carry the arXiv ID inline (`《Title》（arXiv:...）`)
    # while the project section repeats only the title; keep a title -> ID map.
    title_ids: dict[str, str] = {}
    for m in _BOOK_TITLE_ID.finditer(raw_text):
        title_ids.setdefault(norm(_plain_title(m.group(1))), m.group(2))

    for raw in raw_text.splitlines():
        line = raw.strip()
        h = _heading(line)
        if h:
            level, text = h
            if level == 1:
                top = text
            if level <= 2 and _SECTION_NUM.match(text):
                section = text
                sub = text
            else:
                sub = text
            continue

        if not line:
            continue

        # Math-section table rows: 2nd column is `**Title**` or `*Title*`.
        if "数学" in section and line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) >= 2:
                m = re.match(r"^\*{1,2}(.+?)\*{1,2}$", cells[1])
                if m:
                    title = _plain_title(m.group(1))
                    if len(title) > 15 and not re.search(r"[一-鿿]", title):
                        items.append((title, title_ids.get(norm(title), "")))
            continue

        # Explicit reference links, e.g. §9 future directions:
        # `[Full Paper Title](https://papers.cool/arxiv/2612.12345)`
        for m in re.finditer(r"\[([^\]]{16,})\]\((https?://[^)]+)\)", line):
            t = _plain_title(m.group(1))
            u = m.group(2).split("?")[0]
            if (
                re.search(r"arxiv|papers\.cool", u, re.I)
                and not re.search(r"[一-鿿]", t)
            ):
                items.append((t, u))
        if re.match(r"^\[[^\]]{16,}\]\((https?://[^)]+)\)", line):
            continue

        # `来源论文：**Title**` / `**所属论文：Title**` / with trailing citation
        m = re.match(
            r"^(?:\*\*)?(?:来源|所属)(?:论文)?[：:]\s*(?:\*\*)?(.+?)(?:\*\*)?\s*[.。]?\s*(?:【[^】]*】)?\s*$",
            line,
        )
        if m:
            # One source line may cite several papers separated by `；`.
            for part in re.split(r"[；;]", _plain_title(m.group(1))):
                title = part.strip()
                if len(title) <= 15:
                    continue
                url = title_ids.get(norm(title), "")
                if url and not url.startswith("http"):
                    url = f"https://arxiv.org/abs/{url}"
                items.append((title, url))
            continue

        in_ext = "拓展研究" in sub or "拓展研究" in section
        in_rec = "推荐论文" in sub
        top_global = bool(_SECTION_NUM.match(top)) and (
            any(k in top for k in _SECTION_EXCLUDE) or "最终" in top
        )
        is_project = (
            bool(_SECTION_NUM.match(section))
            and not top_global
            and not any(k in section for k in _SECTION_EXCLUDE)
        )

        title = ""
        url = ""
        m = re.match(r"^\d+\.\s+\[([^\]]+)\]\((https?://[^)]+)\)", line)
        if m:
            title, url = m.group(1).strip(), m.group(2).split("?")[0]
        else:
            # **1. Full Title** / 1. **Full Title** / 1. Plain Title
            m = re.match(r"^\*\*(\d+)\.\s*(.+?)\*\*\s*$", line)
            if m:
                title = _plain_title(m.group(2))
            else:
                m = re.match(r"^\d+\.\s+\*\*(.+?)\*\*\s*$", line)
                if m:
                    title = _plain_title(m.group(1))
                else:
                    m = re.match(r"^\d+\.\s+(.+?)\s*$", line)
                    if m:
                        title = _plain_title(m.group(1))
                    else:
                        # `- **Full Title** — note` / `\- **Full Title** — note`
                        m = re.match(
                            r"^(?:\\?[-*])\s+\*\*(.+?)\*\*\s*(?:[—–\-:：]|$)", line
                        )
                        if m:
                            title = _plain_title(m.group(1))

        if not title:
            # Highlight entries: `《Full Title》（arXiv:2611.12345，...）`
            m = re.match(r"^《([^》]{10,})》", line)
            if m:
                title = _plain_title(m.group(1))
        if not title and in_rec:
            # Newer Daily layout: a whole line of `**Full Title**`.
            m = re.match(r"^\*\*(.{16,})\*\*\s*$", line)
            if m and "Cool Papers" not in m.group(1) and "Immersive Paper" not in m.group(1):
                title = _plain_title(m.group(1))

        if not title or len(title) <= 15 or in_ext:
            continue
        if not url:
            url = title_ids.get(norm(title), "")
            if url and not url.startswith("http"):
                url = f"https://arxiv.org/abs/{url}"
        if in_rec or is_project or url:
            items.append((title, url))

    # dedupe by normalized title, preserving order
    out, seen = [], set()
    for title, url in items:
        k = norm(title)
        if k in seen:
            continue
        seen.add(k)
        out.append((title, url))
    return out


def arxiv_id_from_url(url: str) -> str | None:
    m = re.search(r"(?:abs/|pdf/|arxiv/|papers/)(\d{4}\.\d{4,5})(?:v\d+)?", url)
    if m:
        return m.group(1)
    return None


def resolve_arxiv_id(url: str) -> str | None:
    """Resolve mirror pages such as arxiv-troller.com/paper/3384362/."""
    if not url or "arxiv.org" in url:
        return None
    try:
        html = S.get(url, timeout=30).text
        m = re.search(r"https?://arxiv\.org/(?:abs|pdf)/(\d{4}\.\d{4,5})", html)
        return m.group(1) if m else None
    except Exception:
        return None


def openalex(title: str) -> str | None:
    try:
        r = S.get(
            "https://api.openalex.org/works",
            params={"search": title, "per-page": 5},
            timeout=25,
        )
        if r.status_code != 200:
            return None
        best, bs = None, 0.0
        for w in r.json().get("results", []):
            s = SequenceMatcher(None, norm(title), norm(w.get("title") or "")).ratio()
            if s > bs:
                bs, best = s, w
        if not best or bs < 0.72:
            return None
        urls = []
        for loc in [best.get("best_oa_location")] + (best.get("locations") or []):
            if loc and loc.get("pdf_url"):
                urls.append(loc["pdf_url"])
        for u in urls:
            if "arxiv.org" in u:
                m = re.search(r"(\d{4}\.\d{4,5})", u)
                if m:
                    return m.group(1)
        doi = best.get("doi") or ""
        m = re.search(r"10\.48550/arxiv\.([0-9.]+)", doi, re.I)
        if m:
            return m.group(1)
        return None
    except Exception:
        return None


def arxiv_api(title: str) -> str | None:
    try:
        r = S.get(
            "https://export.arxiv.org/api/query",
            params={"search_query": f'ti:"{title}"', "max_results": 5},
            timeout=20,
        )
        if r.status_code != 200:
            return None
        best, bs = None, 0.0
        for e in re.findall(r"<entry>(.*?)</entry>", r.text, re.S):
            mt = re.search(r"<title>(.*?)</title>", e, re.S)
            mi = re.search(r"<id>http://arxiv.org/abs/([^<]+)</id>", e)
            if not mt or not mi:
                continue
            s = SequenceMatcher(None, norm(title), norm(mt.group(1))).ratio()
            if s > bs:
                bs, best = s, mi.group(1)
        return best.split("v")[0] if best and bs >= 0.75 else None
    except Exception:
        return None


def existing_pdf_index(out: Path) -> dict[str, Path]:
    """Index already-downloaded PDFs by normalized title across the literature tree."""
    root = Path(__file__).resolve().parent.parent.parent.parent / "01_Literature_Intelligence"
    idx: dict[str, Path] = {}
    for p in root.rglob("*.pdf"):
        if p == out or not valid(p):
            continue
        idx.setdefault(norm(p.stem), p)
    return idx

def arxiv_page_title(aid: str) -> str | None:
    try:
        r = requests.get(
            "https://export.arxiv.org/api/query",
            params={"id_list": aid, "max_results": 1},
            timeout=20,
        )
        if r.status_code != 200:
            return None
        m = re.search(r"<entry>.*?<title>(.*?)</title>", r.text, re.S)
        if not m:
            return None
        return re.sub(r"\s+", " ", m.group(1)).strip()
    except Exception:
        return None


def record_index(entries: list[tuple[str, str, Path]], index_path: Path, dry_run: bool) -> None:
    """Append downloaded/reused papers to PAPER_INDEX.md, keyed by arXiv ID."""
    if not entries:
        return
    if not index_path.exists():
        return
    text = index_path.read_text(encoding="utf-8")
    # Count every `| PAP-` row: some older rows carry "-" instead of an arXiv ID.
    existing = set(re.findall(r"^\| (PAP-\d+) \| (\S+) \|", text, re.M))
    existing_ids = {x[1] for x in existing if x[1] != "-"}
    nums = [int(x[0].split("-")[1]) for x in existing]
    next_id = max(nums, default=0) + 1
    rows = []
    for aid, fallback_title, dest in entries:
        if aid in existing_ids:
            continue
        title = arxiv_page_title(aid) or fallback_title
        title = title.replace("|", " ")
        rel = dest.resolve().relative_to(index_path.parent.resolve())
        rows.append(f"| PAP-{next_id:04d} | {aid} | {title} | {datetime.date.today().year} | preprint | `{rel}` | |")
        existing_ids.add(aid); next_id += 1
    if not rows:
        return
    if dry_run:
        print("INDEX would add", len(rows), "rows")
        return
    with index_path.open("a", encoding="utf-8") as f:
        prefix = "" if text.endswith("\n") else "\n"
        f.write(prefix + "\n".join(rows) + "\n")
    print("INDEX added", len(rows), "rows")


def indexed_titles(index_path: Path) -> set[str]:
    """Normalized titles already listed in PAPER_INDEX.md."""
    if not index_path.exists():
        return set()
    out: set[str] = set()
    for line in index_path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| PAP-"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 3 and cells[2]:
            out.add(norm(cells[2]))
    return out


def valid(path: Path) -> bool:
    try:
        return (
            path.stat().st_size > 20000
            and path.read_bytes()[:5] == b"%PDF-"
        )
    except OSError:
        return False


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--md", type=Path, help="path to a Daily/*.MD file")
    ap.add_argument("--out", type=Path, help="output directory (default: MD parent)")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    if args.md:
        md = args.md
    else:
        candidates = sorted((Path(__file__).resolve().parent.parent.parent.parent / "01_Literature_Intelligence").glob("*/*.MD"))
        if not candidates:
            sys.exit("No Daily/*.MD found; pass --md")
        md = candidates[-1]
    out = args.out or md.parent
    out.mkdir(parents=True, exist_ok=True)

    items = parse_md(md)
    print(f"MD: {md}\nOUT: {out}\nFound {len(items)} unique titles")
    index_path = Path(__file__).resolve().parent.parent.parent.parent / "01_Literature_Intelligence" / "PAPER_INDEX.md"
    indexed = indexed_titles(index_path)
    index = existing_pdf_index(out)
    jobs = []
    index_entries: list[tuple[str, str, Path]] = []
    dups: set[str] = set()
    for title, url in items:
        dest = out / safe(title)
        if valid(dest):
            # Still record the PDF in PAPER_INDEX; a previous run may have
            # downloaded it before the index write failed.
            if norm(title) not in indexed:
                aid = arxiv_id_from_url(url)
                if aid:
                    pt = arxiv_page_title(aid)
                    if (
                        not pt
                        or SequenceMatcher(None, norm(title), norm(pt)).ratio() < 0.75
                    ):
                        aid = None
                aid = aid or openalex(title) or arxiv_api(title)
                if aid:
                    index_entries.append((aid, title, dest))
            print("SKIP", dest.name)
            continue
        reuse = index.get(norm(title))
        if reuse:
            print("DUP", title[:90], "->", reuse)
            dups.add(norm(title))
            continue
        raw_link_aid = arxiv_id_from_url(url)
        link_aid = raw_link_aid
        if link_aid:
            # Guard against mismatched links copied from another paper's ID.
            page_title = arxiv_page_title(link_aid)
            if (
                not page_title
                or SequenceMatcher(None, norm(title), norm(page_title)).ratio() < 0.75
            ):
                link_aid = None
        aid = (
            link_aid
            or (None if raw_link_aid else resolve_arxiv_id(url))
            or openalex(title)
            or arxiv_api(title)
        )
        print(("OK  " if aid else "MISS"), title[:90], "->", aid or "")
        if aid:
            jobs.append((title, aid, dest))
            index_entries.append((aid, title, dest))

    if args.dry_run:
        record_index([e for e in index_entries if valid(e[2])], index_path, True)
        print(f"Dry run: {len(jobs)} to download")
        return

    def dl(job):
        title, aid, dest = job
        tmp = dest.with_suffix(".part")
        url = f"https://arxiv.org/pdf/{aid}"
        for _ in range(2):
            r = subprocess.run(
                ["wget", "-c", "-q", "--timeout=120", "--tries=1", "-O", str(tmp), url],
                timeout=600,
            )
            if r.returncode == 0 and valid(tmp):
                tmp.replace(dest)
                return f"ok   {aid} {dest.stat().st_size:>9d} {dest.name}"
        tmp.unlink(missing_ok=True)
        return f"fail {aid} {title[:70]}"

    with cf.ThreadPoolExecutor(max_workers=args.workers) as ex:
        for line in ex.map(dl, jobs):
            print(line, flush=True)

    record_index([e for e in index_entries if valid(e[2])], index_path, args.dry_run)

    missing = [t for t, _ in items if norm(t) not in dups and not valid(out / safe(t))]
    new_total = len(items) - len(dups)
    print(f"\nNew PDFs present: {new_total - len(missing)}/{new_total}")
    if dups:
        print(f"Duplicates skipped: {len(dups)}")
    for t in missing:
        print("MISSING", t)


if __name__ == "__main__":
    main()
