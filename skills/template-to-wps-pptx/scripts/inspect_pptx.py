#!/usr/bin/env python3
"""Extract a compact content and visual inventory from a PPTX package."""

from __future__ import annotations

import argparse
import json
import re
import zipfile
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET


NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
}


def slide_number(name: str) -> int:
    match = re.search(r"slide(\d+)\.xml$", name)
    return int(match.group(1)) if match else 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    pptx_path = args.input.resolve()
    if not pptx_path.is_file():
        raise SystemExit(f"PPTX not found: {pptx_path}")

    colors: Counter[str] = Counter()
    fonts: Counter[str] = Counter()
    slides = []

    with zipfile.ZipFile(pptx_path) as archive:
        archive.testzip()
        presentation = ET.fromstring(archive.read("ppt/presentation.xml"))
        size = presentation.find("p:sldSz", NS)
        width = int(size.attrib["cx"]) if size is not None else None
        height = int(size.attrib["cy"]) if size is not None else None

        slide_names = sorted(
            [name for name in archive.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", name)],
            key=slide_number,
        )
        for name in slide_names:
            root = ET.fromstring(archive.read(name))
            texts = [node.text for node in root.findall(".//a:t", NS) if node.text]
            for node in root.findall(".//a:srgbClr", NS):
                value = node.attrib.get("val")
                if value:
                    colors[value.upper()] += 1
            for tag in ("a:latin", "a:ea", "a:cs"):
                for node in root.findall(f".//{tag}", NS):
                    value = node.attrib.get("typeface")
                    if value:
                        fonts[value] += 1
            slides.append(
                {
                    "number": slide_number(name),
                    "text": texts,
                    "shape_count": len(root.findall(".//p:sp", NS)),
                    "picture_count": len(root.findall(".//p:pic", NS)),
                    "table_count": len(root.findall(".//a:tbl", NS)),
                }
            )

        media_names = [name for name in archive.namelist() if name.startswith("ppt/media/") and not name.endswith("/")]

    result = {
        "file": str(pptx_path),
        "size_bytes": pptx_path.stat().st_size,
        "slide_count": len(slides),
        "slide_width_emu": width,
        "slide_height_emu": height,
        "aspect_ratio": round(width / height, 4) if width and height else None,
        "media_count": len(media_names),
        "top_colors": colors.most_common(12),
        "top_fonts": fonts.most_common(12),
        "slides": slides,
    }
    payload = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload, encoding="utf-8")
        print(args.output.resolve())
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
