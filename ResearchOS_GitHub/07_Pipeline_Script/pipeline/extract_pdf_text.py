#!/usr/bin/env python
"""Extract PDF text to a sidecar .txt file.

The text file is only for grep/locating sections; it is not sent wholesale to
the model.  Cache/<paper>.md is written later by the Paper Agent.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pipeline_common import sha256_file, text_path_for, valid_pdf  # noqa: E402


def extract_with_pypdf(pdf: Path) -> str:
    from pypdf import PdfReader

    reader = PdfReader(str(pdf))
    parts: list[str] = []
    for i, page in enumerate(reader.pages, 1):
        try:
            text = page.extract_text() or ""
        except Exception as exc:  # keep going; one bad page should not kill the run
            text = f"\n[page {i} extraction failed: {exc}]\n"
        parts.append(f"\n\n===== PAGE {i} =====\n\n{text}")
    text = "".join(parts)
    # Some PDFs embed lone UTF-16 surrogates; strip them so utf-8 write cannot fail.
    return text.encode("utf-8", "replace").decode("utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pdf", type=Path, required=True)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    pdf = args.pdf.resolve()
    if not valid_pdf(pdf):
        print(json.dumps({"status": "error", "error": f"not a valid PDF: {pdf}"}, ensure_ascii=False))
        raise SystemExit(2)

    out = (args.out or text_path_for(pdf)).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    hash_path = out.with_suffix(out.suffix + ".sha256")
    pdf_hash = sha256_file(pdf)

    if not args.force and out.exists() and hash_path.exists():
        if hash_path.read_text(encoding="utf-8").strip() == pdf_hash:
            print(
                json.dumps(
                    {"status": "cached", "out": str(out), "pdf_sha256": pdf_hash},
                    ensure_ascii=False,
                    indent=2,
                )
            )
            return

    method = "pypdf"
    pdftotext = shutil.which("pdftotext")
    if pdftotext:
        method = "pdftotext"
        r = subprocess.run(
            [pdftotext, "-layout", str(pdf), str(out)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        if r.returncode != 0:
            method = "pypdf"
            out.write_text(extract_with_pypdf(pdf), encoding="utf-8")
    else:
        out.write_text(extract_with_pypdf(pdf), encoding="utf-8")

    hash_path.write_text(pdf_hash + "\n", encoding="utf-8")
    size = out.stat().st_size if out.exists() else 0
    print(
        json.dumps(
            {
                "status": "ok",
                "out": str(out),
                "method": method,
                "chars": size,
                "pdf_sha256": pdf_hash,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
