#!/usr/bin/env python
"""Synchronize draft IDs and Math-Note back-links.

- Scan the current batch draft directory for `<method_slug>.md` files.
- Register every provisional `candidate_id` in `03_Research_Ideas/Draft_Registry.yaml`.
- Fill each draft's `related_math` from arXiv-ID matches against Math Notes.
- Check Math Note `related_ideas` against formal + provisional IDs.

Deterministic, no LLM, no network.  Existing formal IDs in
`Idea_Registry.yaml` are never renumbered or overwritten.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pipeline_common import KNOWLEDGE_ROOT, ROOT, iso_now, norm, rel  # noqa: E402

DRAFTS_ROOT = ROOT / "03_Research_Ideas" / "drafts"
FORMAL_REGISTRY = ROOT / "03_Research_Ideas" / "Idea_Registry.yaml"
DRAFT_REGISTRY = ROOT / "03_Research_Ideas" / "Draft_Registry.yaml"
MATH_DIR = KNOWLEDGE_ROOT / "Mathematical_Tools"
ARXIV = re.compile(r"(\d{4}\.\d{4,5})")


def frontmatter(path: Path) -> tuple[dict, str, str]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return {}, text, ""
    end = text.find("\n---", 4)
    if end < 0:
        return {}, text, ""
    raw = text[4:end]
    try:
        data = yaml.safe_load(raw) or {}
    except yaml.YAMLError:
        data = {}
    return data, text, raw


def arxiv_ids(value) -> set[str]:
    if value is None:
        return set()
    if isinstance(value, (list, tuple)):
        value = " ".join(str(x) for x in value)
    return set(ARXIV.findall(str(value)))


def math_index(math_dir: Path) -> tuple[dict[str, str], dict[str, str]]:
    """Return (arXiv ID -> MATH ID, normalized title -> MATH ID)."""
    by_arxiv: dict[str, str] = {}
    by_title: dict[str, str] = {}
    for path in sorted(math_dir.glob("MATH-*.md")):
        data, _, _ = frontmatter(path)
        mid = str(data.get("id") or path.name.split("_", 1)[0])
        for aid in arxiv_ids(data.get("source_urls")):
            by_arxiv.setdefault(aid, mid)
        papers = data.get("source_papers") or []
        if isinstance(papers, str):
            papers = [papers]
        for title in papers:
            by_title.setdefault(norm(str(title)), mid)
    return by_arxiv, by_title


def update_related_math(path: Path, math_ids: list[str]) -> bool:
    if not math_ids:
        return False
    _, text, raw = frontmatter(path)
    if not text.startswith("---\n"):
        return False
    end = text.find("\n---", 4)
    if end < 0:
        return False
    lines = raw.splitlines()
    value = "[" + ", ".join(math_ids) + "]"
    replaced = False
    for i, line in enumerate(lines):
        if line.startswith("related_math:"):
            lines[i] = f"related_math: {value}"
            replaced = True
            break
    if not replaced:
        lines.append(f"related_math: {value}")
    new = "---\n" + "\n".join(lines) + text[end:]
    if new != text:
        path.write_text(new, encoding="utf-8")
        return True
    return False


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--draft-dir", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=DRAFT_REGISTRY)
    ap.add_argument("--check", type=Path, default=None)
    args = ap.parse_args()

    draft_dir = args.draft_dir.resolve()
    by_arxiv, by_title = math_index(MATH_DIR)

    prior: list[dict] = []
    if args.out.exists():
        try:
            old = yaml.safe_load(args.out.read_text(encoding="utf-8")) or {}
            prior = [d for d in old.get("drafts", []) if isinstance(d, dict) and d.get("candidate_id")]
        except yaml.YAMLError:
            prior = []

    drafts: list[dict] = []
    for path in sorted(draft_dir.glob("*.md")):
        data, _, _ = frontmatter(path)
        cid = data.get("candidate_id")
        if not cid:
            continue
        related = data.get("related_papers") or []
        if isinstance(related, str):
            related = [related]
        aids = arxiv_ids(related)
        matched = {by_arxiv[a] for a in aids if a in by_arxiv}
        for item in related:
            mid = by_title.get(norm(str(item)))
            if mid:
                matched.add(mid)
        matched = sorted(matched)
        existing = data.get("related_math") or []
        if isinstance(existing, str):
            existing = [existing]
        math_ids = sorted(set(map(str, existing)) | set(matched))
        if update_related_math(path, math_ids):
            data["related_math"] = math_ids
        drafts.append(
            {
                "candidate_id": str(cid),
                "candidate_aliases": data.get("candidate_aliases") or [],
                "method_slug": data.get("method_slug") or path.stem,
                "title": data.get("title") or path.stem,
                "status": "draft",
                "tier": data.get("tier"),
                "score": data.get("score"),
                "evidence_level": data.get("evidence_level"),
                "related_projects": data.get("related_projects") or [],
                "related_papers": data.get("related_papers") or [],
                "related_math": math_ids,
                "draft_path": rel(path),
                "batch": draft_dir.name,
            }
        )

    current_ids = {d["candidate_id"] for d in drafts}
    merged = [d for d in prior if d.get("candidate_id") not in current_ids] + drafts

    # Duplicate provisional IDs are an error; never silently overwrite.
    seen: dict[str, str] = {}
    dupes = []
    for d in merged:
        cid = d["candidate_id"]
        if cid in seen:
            dupes.append({"candidate_id": cid, "paths": [seen[cid], d["draft_path"]]})
        seen[cid] = d["draft_path"]

    out = {
        "version": "0.1.0",
        "updated_at": iso_now(),
        "source": rel(draft_dir),
        "id_policy": "provisional; formal IDs stay in Idea_Registry.yaml",
        "drafts": merged,
    }
    args.out.write_text(
        yaml.safe_dump(out, allow_unicode=True, sort_keys=False), encoding="utf-8"
    )

    formal = {}
    if FORMAL_REGISTRY.exists():
        data = yaml.safe_load(FORMAL_REGISTRY.read_text(encoding="utf-8")) or {}
        formal = {str(i.get("id")): i.get("title", "") for i in data.get("ideas", []) if i.get("id")}
    known = set(formal) | {d["candidate_id"] for d in merged}

    math_refs = {}
    missing = []
    for path in sorted(MATH_DIR.glob("MATH-*.md")):
        data, _, _ = frontmatter(path)
        refs = data.get("related_ideas") or []
        if isinstance(refs, str):
            refs = [refs]
        refs = [str(x) for x in refs]
        math_refs[path.name] = refs
        for ref in refs:
            if ref not in known:
                missing.append({"math": path.name, "idea_id": ref})

    check = {
        "draft_count": len(merged),
        "current_batch_drafts": len(drafts),
        "formal_count": len(formal),
        "provisional_ids": sorted(d["candidate_id"] for d in merged),
        "duplicate_ids": dupes,
        "missing_math_idea_refs": missing,
        "ok": not dupes and not missing,
    }
    check_path = args.check or (draft_dir / "_run" / "registry_check.json")
    check_path.parent.mkdir(parents=True, exist_ok=True)
    check_path.write_text(json.dumps(check, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(
        f"drafts={len(merged)} (current={len(drafts)}) formal={len(formal)} "
        f"dupes={len(dupes)} missing_refs={len(missing)}"
    )


if __name__ == "__main__":
    main()
