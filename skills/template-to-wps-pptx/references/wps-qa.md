# WPS Presentation QA

Use WPS Presentation as the final rendering authority.

## Environment record

Record the detected WPS version, Presentation executable path when available, and COM ProgID when used. Prefer the registered `KWPP.Application` automation interface on Windows.

## Rendering cycle

1. Open the output PPTX in WPS Presentation.
2. Export all slides to PNG at a useful review resolution, such as 1600 × 900 for a 16:9 deck.
3. Create or inspect a contact sheet for consistency.
4. Inspect dense, image-heavy, data-heavy, and process slides individually at full resolution.
5. Correct issues and render again to a new review directory so before/after evidence remains available.

## Must-fix checks

- text overlap, clipping, missing glyphs, and isolated-character line breaks;
- numbers, units, percentages, and paired labels split across lines;
- unreadable document scans, charts, captions, or evidence images;
- inconsistent logo, header, footer, page number, or section numbering;
- distorted or badly cropped images;
- connectors that do not meet their nodes;
- flattened diagrams that should be editable;
- slide-specific elements overlapping conclusion bars or page edges;
- hidden content from the reference template or placeholder text.

## Final checks

- WPS opens the file without repair warnings.
- Exported slide count matches the PPTX slide count.
- The original source and template files remain unchanged.
- The final package contains no old-project names or placeholder residue.
- The user receives the PPTX plus any promised project and replacement notes.
