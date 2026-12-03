"""Read-only structural inventory for qPCR CSV/TSV/XLSX inputs.

This utility is intentionally limited to Stage 1. It reports file structure,
column names, missingness, uniqueness and likely qPCR-related fields. It does
not calculate Ct-derived endpoints, statistics, or figures, and it writes no
output files.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import pandas as pd


FIELD_HINTS = {
    "sample": ("sample", "样本"),
    "group": ("group", "condition", "treatment", "组别", "分组", "处理"),
    "gene": ("gene", "target", "assay", "基因"),
    "ct": ("ct", "cq", "cycle"),
    "delta_ct": ("deltact", "delta_ct", "δct", "Δct"),
    "delta_delta_ct": ("deltadeltact", "delta_delta_ct", "δδct", "ΔΔct"),
    "rq": ("rq", "2^-", "2−", "fold", "relative", "相对表达"),
    "well": ("well", "孔"),
    "batch": ("batch", "experiment", "plate", "批次", "实验"),
    "replicate": ("replicate", "repeat", "重复"),
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def likely_fields(columns: list[str]) -> dict[str, list[str]]:
    hits: dict[str, list[str]] = {}
    for role, tokens in FIELD_HINTS.items():
        matched = []
        for column in columns:
            normalized = column.lower().replace(" ", "").replace("-", "_")
            if any(token.lower().replace(" ", "") in normalized for token in tokens):
                matched.append(column)
        if matched:
            hits[role] = matched
    return hits


def frame_inventory(frame: pd.DataFrame) -> dict[str, Any]:
    columns = [str(column) for column in frame.columns]
    missing = {str(column): int(frame[column].isna().sum()) for column in frame.columns}
    unique = {str(column): int(frame[column].nunique(dropna=True)) for column in frame.columns}
    return {
        "rows": int(len(frame)),
        "columns": columns,
        "missing_by_column": {key: value for key, value in missing.items() if value > 0},
        "unique_nonmissing_by_column": unique,
        "fully_duplicated_rows": int(frame.duplicated().sum()),
        "likely_fields": likely_fields(columns),
    }


def read_inventory(path: Path) -> dict[str, Any]:
    suffix = path.suffix.lower()
    report: dict[str, Any] = {
        "path": str(path.resolve()),
        "size_bytes": path.stat().st_size,
        "sha256": sha256(path),
        "mode": "read-only structural audit; no qPCR calculation performed",
    }
    if suffix in {".csv", ".tsv", ".txt"}:
        separator = "\t" if suffix in {".tsv", ".txt"} else ","
        frame = pd.read_csv(path, sep=separator)
        report["tables"] = {path.stem: frame_inventory(frame)}
        return report
    if suffix in {".xlsx", ".xlsm"}:
        workbook = pd.ExcelFile(path)
        tables = {}
        for sheet in workbook.sheet_names:
            frame = pd.read_excel(workbook, sheet_name=sheet)
            tables[str(sheet)] = frame_inventory(frame)
        report["tables"] = tables
        return report
    raise ValueError(f"Unsupported input type: {suffix}. Use CSV, TSV, TXT, XLSX or XLSM.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="qPCR CSV/TSV/XLSX input path")
    args = parser.parse_args()
    if not args.input.is_file():
        raise FileNotFoundError(args.input)
    print(json.dumps(read_inventory(args.input), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
