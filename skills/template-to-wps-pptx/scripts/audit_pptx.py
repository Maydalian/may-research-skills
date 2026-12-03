#!/usr/bin/env python3
"""Audit PPTX integrity and search XML for placeholder or template residue."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path


DEFAULT_FORBIDDEN = ["Lorem", "Click to edit", "单击此处", "双击此处"]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--forbid", action="append", default=[])
    parser.add_argument("--output", type=Path)
    return parser.parse_args()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def main() -> int:
    args = parse_args()
    pptx_path = args.input.resolve()
    if not pptx_path.is_file():
        raise SystemExit(f"PPTX not found: {pptx_path}")

    custom_forbidden = list(dict.fromkeys(args.forbid))
    forbidden = list(dict.fromkeys(DEFAULT_FORBIDDEN + custom_forbidden))
    hits = []
    corrupt_entry = None
    slide_count = 0

    with zipfile.ZipFile(pptx_path) as archive:
        corrupt_entry = archive.testzip()
        slide_count = sum(
            1 for name in archive.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", name)
        )
        for name in archive.namelist():
            if not name.endswith((".xml", ".rels")):
                continue
            text = archive.read(name).decode("utf-8", errors="ignore")
            is_content_slide = bool(
                re.fullmatch(r"ppt/slides/slide\d+\.xml", name)
                or re.fullmatch(r"ppt/notesSlides/notesSlide\d+\.xml", name)
            )
            terms_for_entry = custom_forbidden + (DEFAULT_FORBIDDEN if is_content_slide else [])
            for term in dict.fromkeys(terms_for_entry):
                if term and term.casefold() in text.casefold():
                    hits.append({"term": term, "entry": name})

    result = {
        "file": str(pptx_path),
        "size_bytes": pptx_path.stat().st_size,
        "sha256": sha256(pptx_path),
        "slide_count": slide_count,
        "zip_integrity_ok": corrupt_entry is None,
        "corrupt_entry": corrupt_entry,
        "forbidden_terms": forbidden,
        "residue_hits": hits,
        "clean": corrupt_entry is None and not hits,
    }
    payload = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload, encoding="utf-8")
        print(args.output.resolve())
    else:
        print(payload)
    return 0 if result["clean"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
