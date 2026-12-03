#!/usr/bin/env python3
"""Create a labeled contact sheet from WPS-rendered slide images."""

from __future__ import annotations

import argparse
import math
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def natural_key(path: Path) -> tuple:
    parts = re.split(r"(\d+)", path.name.lower())
    return tuple(int(part) if part.isdigit() else part for part in parts)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--columns", type=int, default=4)
    parser.add_argument("--thumb-width", type=int, default=400)
    parser.add_argument("--label-height", type=int, default=30)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.columns < 1 or args.thumb_width < 100 or args.label_height < 0:
        raise SystemExit("columns, thumb-width, and label-height must be positive")

    paths = sorted(
        [p for p in args.input_dir.iterdir() if p.suffix.lower() in {".png", ".jpg", ".jpeg"}],
        key=natural_key,
    )
    if not paths:
        raise SystemExit(f"No slide images found in {args.input_dir}")

    with Image.open(paths[0]) as first:
        ratio = first.height / first.width
    thumb_height = round(args.thumb_width * ratio)
    cell_height = thumb_height + args.label_height
    rows = math.ceil(len(paths) / args.columns)
    sheet = Image.new("RGB", (args.columns * args.thumb_width, rows * cell_height), "white")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    for index, path in enumerate(paths, start=1):
        col = (index - 1) % args.columns
        row = (index - 1) // args.columns
        x = col * args.thumb_width
        y = row * cell_height
        with Image.open(path) as image:
            preview = image.convert("RGB")
            preview.thumbnail((args.thumb_width, thumb_height), Image.Resampling.LANCZOS)
            offset_x = x + (args.thumb_width - preview.width) // 2
            offset_y = y + (thumb_height - preview.height) // 2
            sheet.paste(preview, (offset_x, offset_y))
        if args.label_height:
            draw.rectangle((x, y + thumb_height, x + args.thumb_width, y + cell_height), fill="#F3F6FA")
            draw.text((x + 10, y + thumb_height + 8), f"Slide {index}", fill="#1F2937", font=font)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(args.output, format="PNG", optimize=True)
    print(args.output.resolve())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
