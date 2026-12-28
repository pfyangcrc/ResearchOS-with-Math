"""Shared helpers for the PAPER_PIPELINE scripts.

No LLM calls and no network access.  These helpers only read/write local files.
"""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
PIPELINE_PATH = ROOT / "06_AI_Workflows" / "PAPER_PIPELINE.md"
LIT_ROOT = ROOT / "01_Literature_Intelligence"
PAPER_INDEX = LIT_ROOT / "PAPER_INDEX.md"
DRAFTS_ROOT = ROOT / "03_Research_Ideas" / "drafts"
PROJECTS_ROOT = ROOT / "04_Projects"
KNOWLEDGE_ROOT = ROOT / "02_Knowledge_Base"
PIPELINE_DIR = Path(__file__).resolve().parent


def norm(text: str) -> str:
    """Normalize a title for duplicate matching."""
    return re.sub(r"[^a-z0-9]+", "", text.lower())


SECTION_NUM = re.compile(r"^(?:\d+|[一二三四五六七八九十百]+)[、.．]\s*")
SECTION_EXCLUDE = (
    "数学",
    "未来",
    "Promising",
    "本期",
    "研究线索",
)


def heading(line: str) -> tuple[int, str] | None:
    """Return (level, text) for a markdown heading, else None."""
    m = re.match(r"^(#{1,6})\s+(.*?)\s*$", line)
    if not m:
        return None
    return len(m.group(1)), m.group(2).strip().strip("*").strip()


def clean_title(text: str) -> str:
    text = re.sub(r"^\[[^\]]+\]\s*", "", text.strip())
    return text.strip().strip("*").strip()


def in_research_directions(text: str) -> bool:
    """True when a section heading marks ideas, not papers."""
    return any(
        k in text
        for k in ("拓展研究", "未来研究方向", "Promising Research Directions")
    )


def safe_stem(title: str) -> str:
    """Match the download scripts' PDF filename convention."""
    t = re.sub(r'[\\/:*?"<>|\n\r\t]', " ", title)
    t = re.sub(r"\s+", " ", t).strip(" .")
    return t[:180].rsplit(" ", 1)[0] if len(t) > 180 else t


def valid_pdf(path: Path) -> bool:
    try:
        return path.stat().st_size > 20000 and path.read_bytes()[:5] == b"%PDF-"
    except OSError:
        return False


def existing_pdf_index(
    root: Path = LIT_ROOT, exclude_dir: Path | None = None
) -> dict[str, Path]:
    """Map normalized PDF stem -> existing valid PDF path.

    ``exclude_dir`` is used by dedupe: PDFs already in the current batch are not
    cross-batch duplicates.
    """
    out: dict[str, Path] = {}
    excluded = exclude_dir.resolve() if exclude_dir else None
    for pdf in root.rglob("*.pdf"):
        if excluded:
            try:
                pdf.resolve().relative_to(excluded)
                continue
            except ValueError:
                pass
        if valid_pdf(pdf):
            out.setdefault(norm(pdf.stem), pdf)
    return out


def _norm_sibling(folder: Path, suffix: str, stem: str) -> Path | None:
    """Find an existing sidecar whose stem differs only in punctuation."""
    if not folder.is_dir():
        return None
    key = norm(stem)
    for p in folder.glob(f"*{suffix}"):
        if norm(p.stem) == key:
            return p
    return None


def cache_path_for(pdf: Path) -> Path:
    folder = pdf.parent / "cache"
    path = folder / f"{pdf.stem}.md"
    if path.exists():
        return path
    return _norm_sibling(folder, ".md", pdf.stem) or path


def text_path_for(pdf: Path) -> Path:
    folder = pdf.parent / "text"
    path = folder / f"{pdf.stem}.txt"
    if path.exists():
        return path
    return _norm_sibling(folder, ".txt", pdf.stem) or path


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def iso_now() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def read_yaml(path: Path) -> Any:
    import yaml

    return yaml.safe_load(path.read_text(encoding="utf-8"))


def dump_yaml(data: Any) -> str:
    import yaml

    return yaml.safe_dump(data, allow_unicode=True, sort_keys=False)


def atomic_write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def extract_section(name: str, pipeline_path: Path = PIPELINE_PATH) -> str:
    """Extract a marked section from PAPER_PIPELINE.md.

    Markers are HTML comments:
        <!-- PIPELINE:NAME:START -->
        <!-- PIPELINE:NAME:END -->
    """
    text = pipeline_path.read_text(encoding="utf-8")
    pattern = re.compile(
        rf"<!--\s*PIPELINE:{re.escape(name)}:START\s*-->(.*?)"
        rf"<!--\s*PIPELINE:{re.escape(name)}:END\s*-->",
        re.S,
    )
    m = pattern.search(text)
    if not m:
        raise SystemExit(f"missing pipeline section: {name} in {pipeline_path}")
    return m.group(1).strip()


def rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)
