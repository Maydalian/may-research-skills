# Fixed figure format

Python/matplotlib, Arial with DejaVu Sans fallback, white canvas, 8-pt labels, 10-pt bold lowercase panel letters, 0.8-pt axes, no top/right spines, 600-dpi PNG. Colors in group order: #A3ACB5 control, #CA8178 disease, #74A2B6 treatment; group position/text also convey identity.

Single protein: 89-mm width, blot above boxplot. Two-protein composite: 183 mm, side by side. Also produce individual blot-only and boxplot-only PNGs. Keep shared quantitative limits when meaningful and expand to include all data/brackets; never clip new measurements to a case-specific fixed limit.

Show target/reference names left and group labels over contiguous lane blocks. Preserve all lanes and crop aspect ratios. Default gap=6 source-coordinate units (original strips commonly 88 high); keep a visible blank boundary. Tighten layout whitespace, not biological content. Record display crops separately from measurement ROIs. Use full 0–255 mapping for 8-bit grayscale by default. Other bit depths require a documented common linear display mapping; never autoscale per lane/band.

Boxplots: Q1–Q3 with linearly interpolated percentiles, median, min–max whiskers and every biological value with deterministic small x offsets. Show n/group. Keep points by default; an unrelated qPCR no-point choice does not change the WB default. On a requested no-point variant retain n, source data and the prior point-bearing plot.

Brackets show analyzed pairs only. Stars use exact adjusted P, not rounded values: ns≥0.05, *<0.05, **<0.01, ***<0.001, max three. Define the actual test/correction family in the legend and retain exact P in report/source data. Add a short exploratory-status footer when acquisition linearity is unresolved.

The PNG is the review master. After approval/request, export TIFF as RGB (no alpha), LZW lossless, 600×600 dpi. Verify compression tag=5, one frame, pixel equality to approved PNG, dimensions and hashes. Other formats require a separate request and venue-specific review.
