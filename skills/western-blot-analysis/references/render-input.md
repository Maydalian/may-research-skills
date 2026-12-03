# Renderer input contract

Requires Python with numpy, pandas, Pillow and matplotlib. It only plots finalized analysis tables, never recomputes tests or scans for favorable exposures.

Values CSV: `protein,lane,group,relative_expression`, one row per independent animal/protein, complete matching lane map. Calibration group mean must be 1. Values finite/nonnegative. Preserve additional measurement/source columns.

Tests CSV: `protein,group_a,group_b,n_a,n_b,p_adjusted` (or another configured exact P column), one row per requested comparison. n must match plotted data. Correct over the defined family **before** rendering separate panels. Do not supply raw P under an adjusted label.

Config JSON fields:

```json
{
  "groups": ["Sham", "CKD", "CKD+NaB"],
  "calibrator": "Sham",
  "p_column": "p_adjusted",
  "statistical_family": "Describe actual test and full multiplicity family",
  "gap": 6,
  "footer": "* adjusted P < 0.05\nExploratory densitometry",
  "proteins": [{
    "id": "ProteinA",
    "control": "GAPDH",
    "image": "path/relative/to/config/or/absolute.tif",
    "display_range": [0, 255],
    "crops": [[350, 950, 350, 438], [350, 950, 542, 630]],
    "centers": [390, 454, 518, 582, 646, 710, 774, 838, 902],
    "lane_groups": ["Sham", "Sham", "Sham", "CKD", "CKD", "CKD", "CKD+NaB", "CKD+NaB", "CKD+NaB"]
  }]
}
```

The coordinates are illustrative syntax from one layout, **not defaults for new images**. Each crop is `[x0,x1,y0,y1]` with exclusive upper bounds. Use two full-width continuous target/control strips from the same native image. Independent target/control exposure files or lane rearrangement need an explicit adapted implementation and reporting. `display_range` is image-display mapping, not a quantitative transformation. Current helper accepts grayscale or identical RGB channels only.

First render:

```text
python wb_figure.py render --config project_config.json --values values.csv --tests tests.csv --out Figures --prefix WB_v1 --manifest Json/WB_v1_review.json
```

This generates only PNGs plus the specified JSON. It preserves already analyzed values and exact P. Inspect output and write the results report. The manifest records input/PNG hashes, dimensions, correction family and each symbol.

After actual user approval or an explicit current-session export request:

```text
python wb_figure.py export --manifest Json/WB_v1_review.json --approval-note "Record the user's actual approval/request here"
```

Exports individual-protein composite, blot and boxplot TIFFs; use `--all-figures` only if the combined figure is also requested. The exporter rejects changed PNG/data/config hashes and verifies RGB/LZW/600dpi and exact pixel equality. The argument documents authorization, it does not obtain it. Do not run the command proactively during first delivery.

Renderer constraints are explicit: 1–2 proteins, 2–3 contiguous groups, nonnegative ratios, two matched strips, no biological exclusions. For another design, adapt the code without silently discarding data. Long labels may need larger layout gutters; the text-bounds check fails instead of hiding/clipping text.
