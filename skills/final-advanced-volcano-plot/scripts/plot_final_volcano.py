#!/usr/bin/env python3
"""Create final advanced volcano plots using raw P values on the y-axis."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.gridspec import GridSpec
from matplotlib.patches import Rectangle
from matplotlib.ticker import FormatStrFormatter, MultipleLocator


FDR_THRESHOLD = 0.05
LOG2FC_THRESHOLD = 1.0
TOP_LABELS_PER_DIRECTION = 10
X_LIMITS = (-5.5, 5.5)
EXPORT_OPTIONAL_PDF = False

COLORS = {
    "Down": "#2F6FAF",
    "Not significant": "#C7CBD0",
    "Up": "#C84A4D",
    "Ink": "#202428",
    "Muted": "#6B747C",
}

mpl.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans", "sans-serif"],
        "svg.fonttype": "none",
        "pdf.fonttype": 42,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.linewidth": 1.0,
        "xtick.major.width": 1.0,
        "ytick.major.width": 1.0,
        "xtick.major.size": 4,
        "ytick.major.size": 4,
    }
)


def classify(df: pd.DataFrame) -> pd.Series:
    """Classify points with the declared BH-FDR and fold-change thresholds."""
    significant = df["BH_FDR"].lt(FDR_THRESHOLD)
    return pd.Series(
        np.select(
            [
                significant & df["log2FC"].le(-LOG2FC_THRESHOLD),
                significant & df["log2FC"].ge(LOG2FC_THRESHOLD),
            ],
            ["Down", "Up"],
            default="Not significant",
        ),
        index=df.index,
        name="Direction",
    )


def prepare(df: pd.DataFrame) -> pd.DataFrame:
    required = {"FeatureID", "Genes", "log2FC", "P.Value", "BH_FDR"}
    missing = sorted(required.difference(df.columns))
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    numeric = ["log2FC", "P.Value", "BH_FDR"]
    if df[numeric].isna().any().any():
        raise ValueError("Required numeric columns contain missing values.")
    if not np.isfinite(df[numeric].to_numpy(dtype=float)).all():
        raise ValueError("Required numeric columns contain non-finite values.")
    if df["P.Value"].le(0).any():
        raise ValueError("P.Value must be strictly positive for -log10 transformation.")

    out = df.copy()
    out["minus_log10_P"] = -np.log10(out["P.Value"].astype(float))
    out["Direction"] = classify(out)

    colored = out["Direction"].ne("Not significant")
    cutoff_y = -math.log10(FDR_THRESHOLD)
    if not out.loc[colored, "minus_log10_P"].gt(cutoff_y).all():
        raise AssertionError("A colored point does not exceed the raw-P horizontal threshold.")
    if not out.loc[colored, "log2FC"].abs().ge(LOG2FC_THRESHOLD).all():
        raise AssertionError("A colored point does not exceed the fold-change threshold.")
    return out


def choose_labels(df: pd.DataFrame, direction: str) -> pd.DataFrame:
    """Label the most significant unique genes, ranked by raw P value."""
    subset = df.loc[df["Direction"].eq(direction)].copy()
    subset["Genes"] = subset["Genes"].astype("string").str.strip()
    subset = subset.loc[subset["Genes"].notna() & subset["Genes"].ne("")]
    return (
        subset.sort_values(["P.Value", "BH_FDR", "log2FC"], ascending=[True, True, True])
        .drop_duplicates("Genes", keep="first")
        .head(TOP_LABELS_PER_DIRECTION)
    )


def spread_positions(values: np.ndarray, upper: float, lower: float = 4.55,
                     min_gap: float = 0.39) -> np.ndarray:
    if len(values) < 2:
        return values.astype(float, copy=True)
    order = np.argsort(values)
    placed = values[order].astype(float, copy=True)
    for idx in range(1, len(placed)):
        placed[idx] = max(placed[idx], placed[idx - 1] + min_gap)
    if placed[-1] > upper:
        placed -= placed[-1] - upper
    for idx in range(len(placed) - 2, -1, -1):
        placed[idx] = min(placed[idx], placed[idx + 1] - min_gap)
    if placed[0] < lower:
        placed += lower - placed[0]
    result = np.empty_like(placed)
    result[order] = placed
    return result


def add_density(ax: mpl.axes.Axes, df: pd.DataFrame) -> None:
    values = df["log2FC"].to_numpy(dtype=float)
    hist, edges = np.histogram(values, bins=120, range=X_LIMITS, density=True)
    centers = (edges[:-1] + edges[1:]) / 2
    kernel = np.array([1, 2, 3, 4, 3, 2, 1], dtype=float)
    smooth = np.convolve(hist, kernel / kernel.sum(), mode="same")

    ax.fill_between(centers, 0, smooth, color="#D9DDE1", alpha=0.95, linewidth=0)
    ax.fill_between(
        centers, 0, smooth, where=centers <= -LOG2FC_THRESHOLD,
        color=COLORS["Down"], alpha=0.22, linewidth=0,
    )
    ax.fill_between(
        centers, 0, smooth, where=centers >= LOG2FC_THRESHOLD,
        color=COLORS["Up"], alpha=0.22, linewidth=0,
    )
    ax.plot(centers, smooth, color="#727B83", lw=0.9)
    ax.axvline(-LOG2FC_THRESHOLD, color="#8A9298", lw=0.8, ls=(0, (3, 3)))
    ax.axvline(LOG2FC_THRESHOLD, color="#8A9298", lw=0.8, ls=(0, (3, 3)))
    ax.set_xlim(*X_LIMITS)
    ax.set_ylim(0, max(smooth) * 1.15)
    ax.axis("off")


def add_gene_labels(ax: mpl.axes.Axes, df: pd.DataFrame, y_max: float) -> dict:
    records = {}
    for direction, side in (("Down", -1), ("Up", 1)):
        selected = choose_labels(df, direction)
        records[direction] = selected["Genes"].astype(str).tolist()
        y_text = spread_positions(
            selected["minus_log10_P"].to_numpy(dtype=float),
            upper=y_max + 0.42,
        )
        for (_, row), label_y in zip(selected.iterrows(), y_text):
            x = float(row["log2FC"])
            y = float(row["minus_log10_P"])
            ax.annotate(
                str(row["Genes"]),
                xy=(x, y),
                xytext=(x + side * 0.13, float(label_y)),
                textcoords="data",
                ha="right" if side < 0 else "left",
                va="center",
                fontsize=8.1,
                fontstyle="italic",
                color=COLORS["Ink"],
                bbox={
                    "boxstyle": "round,pad=0.10",
                    "facecolor": "white",
                    "edgecolor": "none",
                    "alpha": 0.82,
                },
                arrowprops={
                    "arrowstyle": "-",
                    "color": "#8A9298",
                    "lw": 0.75,
                    "shrinkA": 2,
                    "shrinkB": 3,
                },
                annotation_clip=False,
                zorder=7,
            )
        if not selected.empty:
            ax.scatter(
                selected["log2FC"],
                selected["minus_log10_P"],
                s=28,
                marker="o",
                facecolor=COLORS[direction],
                edgecolor="white",
                linewidth=0.65,
                alpha=0.98,
                zorder=6,
            )
    return records


def save_figure(fig: mpl.figure.Figure, output_stem: Path) -> None:
    output_stem.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_stem.with_suffix(".png"), dpi=300, facecolor="white")
    fig.savefig(output_stem.with_suffix(".svg"), dpi=600, facecolor="white")
    if EXPORT_OPTIONAL_PDF:
        fig.savefig(output_stem.with_suffix(".pdf"), facecolor="white")
    fig.savefig(
        output_stem.with_suffix(".tiff"),
        dpi=600,
        facecolor="white",
        pil_kwargs={"compression": "tiff_lzw"},
    )
    plt.close(fig)


def plot_one(df: pd.DataFrame, title: str, output_stem: Path) -> dict:
    fig = plt.figure(figsize=(7.2, 6.6), facecolor="white")
    grid = GridSpec(
        2, 1, figure=fig, height_ratios=[0.65, 5.0], hspace=0.035,
        left=0.115, right=0.975, bottom=0.115, top=0.825,
    )
    ax_density = fig.add_subplot(grid[0])
    ax = fig.add_subplot(grid[1], sharex=ax_density)
    add_density(ax_density, df)

    y_threshold = -math.log10(FDR_THRESHOLD)
    y_max = float(df["minus_log10_P"].max())
    plot_top = y_max + 0.62
    ax.add_patch(
        Rectangle(
            (X_LIMITS[0], y_threshold),
            -LOG2FC_THRESHOLD - X_LIMITS[0],
            plot_top - y_threshold,
            facecolor=COLORS["Down"], edgecolor="none", alpha=0.035, zorder=0,
        )
    )
    ax.add_patch(
        Rectangle(
            (LOG2FC_THRESHOLD, y_threshold),
            X_LIMITS[1] - LOG2FC_THRESHOLD,
            plot_top - y_threshold,
            facecolor=COLORS["Up"], edgecolor="none", alpha=0.035, zorder=0,
        )
    )

    neutral = df["Direction"].eq("Not significant")
    ax.scatter(
        df.loc[neutral, "log2FC"],
        df.loc[neutral, "minus_log10_P"],
        s=7,
        marker="o",
        c=COLORS["Not significant"],
        alpha=0.30,
        linewidths=0,
        rasterized=True,
        zorder=1,
    )
    for direction in ("Down", "Up"):
        mask = df["Direction"].eq(direction)
        ax.scatter(
            df.loc[mask, "log2FC"],
            df.loc[mask, "minus_log10_P"],
            s=20,
            marker="o",
            c=COLORS[direction],
            alpha=0.78,
            linewidths=0,
            zorder=3,
        )

    dash = (0, (3, 3))
    for x in (-LOG2FC_THRESHOLD, LOG2FC_THRESHOLD):
        ax.axvline(x, color="#7C858C", lw=0.9, ls=dash, zorder=2)
    ax.axhline(y_threshold, color="#7C858C", lw=0.9, ls=dash, zorder=2)

    ax.set_xlim(*X_LIMITS)
    ax.set_ylim(-0.12, plot_top)
    ax.xaxis.set_major_locator(MultipleLocator(2))
    ax.yaxis.set_major_locator(MultipleLocator(2.5))
    ax.yaxis.set_major_formatter(FormatStrFormatter("%.1f"))
    ax.tick_params(axis="both", labelsize=9.5, direction="out", colors=COLORS["Ink"])
    ax.set_xlabel(r"$\log_{2}$ fold change", fontsize=11.5, labelpad=7)
    ax.set_ylabel(r"$-\log_{10}(P)$", fontsize=11.5, labelpad=7)
    ax.spines["left"].set_color(COLORS["Ink"])
    ax.spines["bottom"].set_color(COLORS["Ink"])

    labels = add_gene_labels(ax, df, y_max)
    counts = df["Direction"].value_counts()
    ax.text(
        0.015, 0.975, f"↓  {int(counts.get('Down', 0))} down",
        transform=ax.transAxes, ha="left", va="top", fontsize=8.6,
        fontweight="bold", color=COLORS["Down"],
    )
    ax.text(
        0.985, 0.975, f"{int(counts.get('Up', 0))} up  ↑",
        transform=ax.transAxes, ha="right", va="top", fontsize=8.6,
        fontweight="bold", color=COLORS["Up"],
    )
    ax.text(
        0.50, 0.975, f"{len(df):,} features",
        transform=ax.transAxes, ha="center", va="top", fontsize=7.8,
        color=COLORS["Muted"],
    )

    fig.text(
        0.115, 0.958, title, ha="left", va="top",
        fontsize=18, fontweight="bold", color=COLORS["Ink"],
    )
    fig.text(
        0.115, 0.905, "BH-FDR < 0.05  ·  |log2FC| ≥ 1",
        ha="left", va="top", fontsize=9.6, color=COLORS["Muted"],
    )
    save_figure(fig, output_stem)

    status_match = None
    if "Status" in df.columns:
        status_match = bool(df["Status"].astype(str).eq(df["Direction"]).all())
    return {
        "title": title,
        "rows_plotted": int(len(df)),
        "rows_excluded": 0,
        "counts": {
            "Down": int(counts.get("Down", 0)),
            "Not significant": int(counts.get("Not significant", 0)),
            "Up": int(counts.get("Up", 0)),
        },
        "thresholds": {"BH_FDR": FDR_THRESHOLD, "absolute_log2FC": LOG2FC_THRESHOLD},
        "axis_mapping": {"x": "log2FC", "y": "-log10(P.Value)"},
        "x_limits": list(X_LIMITS),
        "y_limits": [-0.12, plot_top],
        "status_matches_recalculated_classification": status_match,
        "labeled_genes": labels,
        "exports": ["png_300dpi", "tiff_600dpi_lzw", "svg_editable_text"],
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create the approved advanced volcano-plot export bundle."
    )
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--excel-glob", default="*_vs_Control*.xlsx")
    parser.add_argument("--sheet", default="0", help="Worksheet name or zero-based index.")
    parser.add_argument(
        "--expected-count", type=int, default=2,
        help="Expected workbook count; use 0 to disable the count check.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    input_dir = args.input_dir.resolve()
    output_root = args.output_dir.resolve()
    figure_dir = output_root / "figures"
    source_dir = output_root / "source_data"
    qa_dir = output_root / "qa"

    workbooks = sorted(input_dir.glob(args.excel_glob))
    if args.expected_count and len(workbooks) != args.expected_count:
        raise RuntimeError(
            f"Expected {args.expected_count} treatment-vs-control workbooks; "
            f"found {len(workbooks)} in {input_dir}."
        )
    if not workbooks:
        raise RuntimeError(f"No workbooks matched {args.excel_glob!r} in {input_dir}.")
    sheet: str | int = int(args.sheet) if args.sheet.isdigit() else args.sheet

    records = []
    for workbook in workbooks:
        treatment = workbook.name.split("_vs_Control", maxsplit=1)[0]
        title = f"{treatment} vs Control"
        df = prepare(pd.read_excel(workbook, sheet_name=sheet))
        records.append(
            plot_one(df, title, figure_dir / f"{treatment}_vs_Control_volcano_BH_FDR")
        )
        source_columns = [
            "FeatureID", "Genes", "log2FC", "P.Value", "BH_FDR",
            "minus_log10_P", "Direction",
        ]
        source_dir.mkdir(parents=True, exist_ok=True)
        df[source_columns].to_csv(
            source_dir / f"{treatment}_vs_Control_volcano_BH_FDR_source_data.csv",
            index=False,
            encoding="utf-8-sig",
        )

    qa_dir.mkdir(parents=True, exist_ok=True)
    with (qa_dir / "final_volcano_BH_FDR_qa.json").open("w", encoding="utf-8") as handle:
        json.dump(records, handle, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
