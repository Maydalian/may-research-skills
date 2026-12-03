# Measurement and reporting workflow

## Image audit

Inventory originals without rewriting them; save SHA-256, dimensions, dtype, channel equality and author-confirmed exposure provenance. Review full scans and exposure contact sheets with consistent grayscale mapping. Get lane mapping from the author. Match target/reference by membrane and lane; exposures of one membrane are not extra biological or technical experiments.

Inspect extrema, plateaus, saturated connected regions, background and overlap for both target/reference. Export cutoffs can occur above zero. Gray≤8 was an empirical diagnostic in the original project, not a universal detector-saturation threshold. Do not diagnose acquisition saturation from export pixels alone. Select exposures by documented quantitative quality, never effect size or P value. Unvalidated exports support only explicitly bounded exploratory measurements; consistent trends across exposures do not establish linearity.

## Densitometry

Use native grayscale or the documented acquisition channel. Identical RGB channels permit one-channel reading; do not blindly average colored channels. Use fixed rectangular ROI dimensions within each band row and local background boxes free of signal. Check bounds and no background/signal overlap.

For dark bands on light background: `S = A * mean(background_pixels) - sum(band_pixels)`. Reverse the sign for light-on-dark. A is **pixel count**, not DPI-calibrated physical area. Concatenate the local background boxes before averaging; document median if used. Do not threshold away weak pixels, impute failed bands, absolute-value negative signals or floor them to arbitrary positive numbers. Resolve nonpositive signals before ratios/logs.

Animal i: `R_i = S_target,i / S_reference,i`; display: `E_i = R_i / mean(R_control)`.

Keep control variability. log2(E) differs from log2(R) by a shared constant, so comparisons are invariant. Retain raw R for traceability. For multi-gel/batch designs, choose a batch-aware model rather than assuming within-gel scaling resolves confounding.

Save per-lane IDs, source hash, ROI/background coordinates, pixel area/sum, background, corrected signals, ratio, calibration, normalized value, QC and exclusion decisions. Keep display crops separately. Lane-position labels are not supplied animal identifiers.

## Statistics

Define independent unit, pairing, contrasts, transformation and multiplicity before inference. For independent groups, two-sided Welch on positive log2 ratios is one exploratory option; it is not universal. Holm uses the entire defined protein-by-contrast family, even when exported as separate figures. Retain raw/adjusted P, statistic, df, n, geometric mean ratios and CIs with their adjustment status. Exponentiated log2 differences are geometric-mean ratios; ordinary Welch 95% intervals are not simultaneous intervals.

For very small groups, report suitable exact-rank/permutation sensitivity; ties require a valid tie-aware method. Do not select tests based on significance. ROI/background perturbations and exposure sensitivity diagnose fragility; they do not increase n or determine which preferred P to publish.

## Report and English Methods

Include author-confirmed groups/n, species/tissue only when established for these samples, all-lane retention, exposure rationale, image properties, ROI/background formula, normalization, boxplot definitions and exact statistics. Separate technical limitations from biological interpretation. Link PNGs, source data, legend and Methods.

Draft only work actually done. A prepared Fiji macro does not mean Fiji was executed. Do not invent experiments, linearity validation, registration, public deposition or independent blot repeats.

The verified image-analysis Methods subsection includes software/versions, native image type, exposure selection, ROI geometry/background, formula, normalization, exclusions and display operations. The statistics subsection includes n, test, sidedness, transform, correction family, uncertainty, sensitivity and stars.

Missing wet-lab items remain explicit AUTHOR_INPUT_NEEDED fields: sample source when unconfirmed; extraction/inhibitors; assay/load; gel/membrane/transfer/blocking; antibody supplier/catalogue/RRID/dilution/incubation; washing/detection; imager/exposure; replicate blots. For a full manuscript also flag ethics, randomization/blinding, strain/sex/age, disease induction, dose/schedule and sample-size rationale if absent. Do not block an authorized image revision on unrelated missing details.

## Normative sources

Verified 2026-09-16; check the named journal's current requirements for final submission:

- [Nature WB guidance](https://www.nature.com/documents/Western_blot_guidelines.pdf): matched controls, replicate definitions, original full scans, transparent assembly, antibodies.
- [ImageJ measurements](https://imagej.net/ij/docs/menus/analyze.html): pixel versus calibrated area, mean gray and raw integrated density; citing definitions does not imply software use.
- [Nature figure specifications](https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/): venue-specific formatting. The 600-dpi TIFF default is a workflow choice, not a universal compliance claim.
