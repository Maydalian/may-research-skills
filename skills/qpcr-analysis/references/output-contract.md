# qPCR delivery and figure-style contract

## Initial delivery — PNG and results report only

After the analysis plan is approved, deliver only:

- `<analysis_id>_qpcr.png` — 300 dpi by default; use clearly named PNGs if multiple figures are needed.
- `<analysis_id>_results.html` — one results report, unless the user requests a different report format.

Do not generate SVG, PDF, TIFF, JPEG or other figure formats during initial delivery or ordinary style revisions, including hidden intermediate exports. Do not automatically generate a ZIP or present a full file bundle. Requests to finish the analysis, provide “final results”, or approve a style do not by themselves request additional formats.

Retain necessary sample-level source data, statistics, scripts, the approved plan, provenance and QA records internally for reproducibility. They are not additional user-facing deliverables at this stage and need not be split into every publication-bundle file below if their content is preserved reliably. Never omit statistical detail from the report merely because an internal CSV exists.

### Results report content

- Main findings, linked or embedded PNG figures, and figure legends.
- Input scope, groups, genes, independent sample counts and technical-replicate handling.
- Processing route, reference gene, calibrator, transformations, exclusions and missing-data policy.
- Analysis scale, model/test, sidedness, comparison family and correction method.
- Group summaries and every planned comparison, including exact adjusted p values and effect estimates/confidence intervals where estimable. Include non-significant results.
- Relevant assumptions, QC findings, limitations and unresolved facts; use `NA` with a reason when a field is not estimable.

Use tables or expandable sections to keep detailed results readable. Explain the results without requiring the reader to open internal CSVs. Match the user's language; default to HTML and do not create extra Markdown, PDF or Word reports unless requested. A requested PDF report is not permission to export the plots separately as PDF figures.

## Output organization

Honor project-specific output rules first. When no project convention exists, create:

```text
output/qpcr-analysis/<analysis_id>/
├── Figures/
├── Reports/
├── SourceData/
├── Scripts/
├── Json/
└── QA/
```

Create only the folders that receive files. Never write generated results into protected input folders. Preserve historical figures already present; the PNG-only initial-delivery policy does not require deleting previous exports.

## Additional exports — only when requested

Export from the current accepted style and generate only the requested formats. A request for SVG alone does not also require PDF/TIFF. Do not rerun inference merely to change an export format, and generate vectors from plotting code rather than wrapping a PNG in a vector container.

For an explicitly requested full publication bundle, use one stable `<analysis_id>` prefix and deliver the following files plus the results report. This list is not mandatory for initial delivery.

### Figures

- `<analysis_id>_qpcr.svg` — primary editable vector;
- `<analysis_id>_qpcr.pdf` — editable vector;
- `<analysis_id>_qpcr.tiff` — 600 dpi, LZW compression;
- `<analysis_id>_qpcr.png` — 300 dpi preview.

### Source Data

- `<analysis_id>_source_data.csv` — one row per independent sample×gene with original and derived columns;
- `<analysis_id>_summary.csv` — gene, group, `n`, mean, SD, and other approved summaries;
- `<analysis_id>_statistics.csv` — complete test and comparison results;
- `<analysis_id>_figure_legend.txt` — ready-to-use legend;
- `<analysis_id>_approved_plan.txt` — exact approved processing/statistics/plotting plan.

### Reproducibility and QA

- `<analysis_id>_analysis.py` or approved R equivalent;
- `<analysis_id>_manifest.json`;
- `<analysis_id>_qa.txt`.

When a field is not applicable or not estimable, use `NA` plus a reason. Never fabricate it.

## Source-data columns for internal records or requested bundle

Retain as applicable:

```text
experiment_batch,replicate_id,sample_id,group,time,dose,gene,
technical_n,mean_ct_target,mean_ct_reference,delta_ct,delta_delta_ct,
rq_supplied,rq_calculated,presentation_value,included,exclusion_reason
```

Add rather than overwrite columns. Preserve supplied sample IDs verbatim and keep a separate cleaned label if needed.

## Statistics columns for internal records or requested bundle

Retain as applicable:

```text
gene,endpoint,analysis_scale,model,test,comparison,multiplicity_family,
n_control,n_treatment,estimate,ci_low,ci_high,statistic,df,
p_raw,p_adjusted,p_report,omnibus_statistic,omnibus_df1,omnibus_df2,
omnibus_p,software
```

## Project-specific figure style

Resolve style in this order:

1. Current explicit user instructions.
2. The project's recorded style or existing approved figures.
3. A supplied reference figure.
4. The fallback below when no project style is available.

Adapt palette, typography, dimensions, panel layout, point/bar appearance and annotation placement to each project. Record the chosen style in existing project records or analysis metadata for subsequent revisions. Do not force the fallback palette onto other projects or turn a project-specific choice into a global default.

A requested appearance-only change authorizes revising the PNG directly. Reuse the accepted statistical results without asking to approve the same analysis again. If the change alters inclusion, normalization, analysis scale, summary/error definitions or comparisons, revise the affected plan and obtain any approval not already supplied. Preserve all independent observations and statistical meaning; never hide non-significant comparisons.

### Fallback when no project style is available

- Archetype: compact quantitative grid, ordered by biological logic.
- Background: white; no background grid.
- Fallback ordered palette: control `#C8C8C8`; treatment/time/dose levels from light to dark blue `#C7D7EE`, `#91B2D8`, `#537FB8`, `#0F4D92`.
- Treat the blue sequence as discrete categorical fills, not a continuous decorative gradient. Map ordered groups explicitly in the manifest and legend. If there are fewer or more than four ordered treatment levels, sample or interpolate within the same light-to-dark blue family while retaining the grey control.
- Bar edge/error bars: `#2E2E2E`, thin strokes.
- Sample points: white hollow circles (`#FAFAFA`) with dark outlines (`#2E2E2E`), approximately 9 pt², 0.45 pt edge, deterministic narrow jitter (typically ±0.06 category units).
- Bars: approximately 0.68 category width.
- Center/spread: mean±SD by default.
- Titles: italic gene symbols; panel labels lowercase bold.
- Axes: left and bottom only, outward ticks, clear units/normalization.
- Reference line: add a subtle grey dashed line at 1 only when the plotted endpoint is fold of control.
- Annotation: exact adjusted `P` values or defined symbols according to project style; use `P<0.0001` for approved extreme-tail threshold reporting and retain complete numeric values or `NA` reasons in the report and internal statistics records.
- Text: Arial/Helvetica-compatible sans serif, 5–7 pt body at intended size. Live editable text is required when SVG/PDF export is requested.
- Typical width: approximately 183 mm for a multi-panel figure, adapted to panel count.

These are fallback choices, not a fixed visual system. Do not add a fold-one reference line for endpoints that are not expressed relative to control. Avoid continuous decorative gradients, shadows, 3D effects, or oversized points. Follow the project style without changing the underlying data or statistical meaning.

For paired/repeated data, add pairing lines or use an appropriate plot type consistent with the approved design. For factorial designs, adapt the project palette and legend to make the factors clear.

## Figure legend minimum

State:

- system, treatment, dose, and time;
- normalization and whether Ct was recalculated;
- what bars, points, and error bars represent;
- independent `n` and technical-replicate handling;
- model/test, sidedness, pairing/repeated status, and correction family;
- star thresholds and exact p-value location;
- exclusions;
- batch/passage limitation when relevant.

## Manifest minimum

Record:

- input relative paths and SHA-256 hashes;
- approved plan path and approval date/message summary;
- row counts before/after processing;
- genes, groups, order, and `n` per cell;
- independent-unit definition;
- reference gene, calibrator, transformations, and exclusions;
- statistical model and correction family;
- project style parameters and their source;
- delivery stage and specifically requested export formats;
- software/package versions;
- actual output paths and hashes where practical; do not list ungenerated formats as delivered.

## QA by delivery stage

### Initial PNG/report and style revisions

- Every included independent observation appears once in Source Data and once as a plotted point per relevant panel.
- Summary means and SD reproduce the plotted bars and error bars.
- Figure P-value labels reproduce the statistics table values or approved thresholds; all planned comparisons and complete statistics are available in the report.
- Exact adjusted p values are present in the report and internal records; no `p = 0` is reported.
- Technical wells are not counted as independent `n`.
- No source files were modified.
- PNG dimensions and resolution match the plan; 300 dpi by default.
- Labels, error bars, points, and annotations are not clipped or overlapping.
- Inspect the actual PNG at its intended size and check report image links/embeds and numeric tables.
- Ensure export code generates only the requested figure formats. Use a PNG-only path; do not run an all-format helper and then delete unwanted exports.
- Apply supporting `nature-figure` checks to requested deliverables only. Missing SVG/PDF/TIFF is intentional at this stage, not a reason to generate them or reject the PNG delivery.
- Retain enough source data, code and metadata to reproduce the result and subsequent requested exports.

### When additional formats are requested

Apply the above data/style checks plus only the relevant export checks: editable text for SVG/PDF, 600 dpi LZW for TIFF, and completeness of the specifically requested bundle. Verify that exported figures reproduce the accepted style and results without changing data or inference.
