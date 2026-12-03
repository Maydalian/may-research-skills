---
name: western-blot-analysis
description: Audit Western blot images and exposure series, quantify matched target/loading-control bands, create consistent blot and boxplot PNGs, and draft methods and results reports. Use for WB条带定量、WB结果图、WB箱线图 and reviewed publication exports. Initial delivery is PNG plus a report; generate TIFF or other publication formats only after user review or explicit current-session authorization.
---

# Western blot analysis

Preserve original measurements and make every displayed lane and comparison traceable. Standard figures use a compact blot above a boxplot with all biological observations, muted colors and significance stars. Adapt style to a project's approved reference without changing scientific meaning.

## Delivery contract

- **First delivery: PNG figures and an HTML results report only.** Scripts, CSV and QA JSON may be stored internally. Do not proactively create TIFF, PDF, SVG, EPS or other submission figures.
- Revise PNGs until the user approves; then export only requested formats from the approved version. Silence and your own visual QA are not user approval.
- An explicit current-conversation request to revise and export TIFF authorizes that export now. Do not ask again. Future projects return to PNG-first.
- Use versioned filenames, preserve prior results and Input originals, write under the existing Output module, and update project progress/result links.

## Workflow

1. **Inventory and design.** Read project progress/manifests. Record source hashes, dimensions, bit depth, channels, full-blot availability and exposure provenance. Establish sample-to-lane mapping, groups, independent n, pairing/batches, targets, matched controls and planned contrasts. Ask only material unanswered questions. Do not infer identities or exposure durations from appearance/filenames.
2. **Audit images.** Read [analysis-and-reporting.md](references/analysis-and-reporting.md). Inspect full images and exposure contact sheets for clipping, low-gray plateaus, background and band separation. Prefer native quantitative data and demonstrably unsaturated linear-range exposures. An unadjusted export is not proof of linearity. Never choose exposure/ROI/test/exclusions to obtain a desired trend or P value. If validity is unresolved, label interim analysis exploratory or deliver descriptive images only.
3. **Freeze measurement rules.** Save target/control ROIs, local backgrounds, display crops, polarity and exposure rationale. Quantify native pixels using consistent ROI rules within a row; never measure resized or enhanced figure panels. Retain corrected signal, target/control ratio and calibration divisor per animal. Exposures are repeated imaging, not additional n.
4. **Analyze the actual design.** Preserve observations unless exclusions are justified. Normalize matched lanes and, if appropriate, to the arithmetic control-group mean; retain individual control variability. Choose a design-appropriate test. The original independent-group case used two-sided Welch tests on log2 target/control, with Holm across all protein-by-contrast tests; do not apply that plan blindly to paired, blocked or repeated designs. Keep exact P values, effect intervals and small-n sensitivity results.
5. **Render PNG.** Read [figure-format.md](references/figure-format.md), [render-input.md](references/render-input.md), and use [wb_figure.py](scripts/wb_figure.py). The helper renders already analyzed data; it does not select ROIs or statistical models. It supports one/two proteins and up to three contiguous groups. Adapt for other designs/references. Preserve every lane and native crop aspect ratio. Default inter-row display gap=6 source-coordinate units for typical 88-high strips; retain a visible boundary.
6. **Report and Methods.** State confirmed design, image selection, formula, normalization, n, contrasts, correction family, exact results, boxplot definition and limitations. Describe software actually run. Write verified image-analysis/statistics Methods in English when requested; use AUTHOR_INPUT_NEEDED for missing wet-lab parameters, never guessed antibodies, dosing, transfer conditions or ethics details.
7. **QA and review.** Check source hashes, independent counts, lane mapping, normalization, positive log inputs, P-to-star mapping, no point loss, ROI/crop provenance, text bounds and visual overlap. Inspect final-size PNGs. Deliver PNG/report and stop for review unless export is already expressly requested.
8. **Approved export.** The separate helper `export` command validates review-manifest PNG/data/config hashes and creates pixel-identical RGB, LZW, 600-dpi TIFFs. Record actual user authorization in `--approval-note`; never fabricate authorization to bypass the gate. Export only requested figures/formats. Scientific/style changes after approval require an updated PNG review. High DPI does not create new source detail.

## Scientific guardrails

- No hidden lane splicing/reordering, local brightness changes, background erasure, reconstructed bands, AI image editing or hidden excluded animals. Mark and disclose legitimate nonadjacent-lane composites; the bundled template supports continuous crops only.
- Map corrected P exactly: `ns` if P≥0.05; `*` if 0.01≤P<0.05; `**` if 0.001≤P<0.01; `***` if P<0.001. Maximum three stars, never force significance. Preserve exact values in source data/report.
- With n=3, do not assert established normality. Disclose nonsignificant exact-test sensitivity alongside positive parametric results. Movement toward control does not prove full recovery/equivalence.
- Matched controls and unadjusted exports do not establish reference stability or detection linearity. Record uncertainty. Never invent kDa calibration. Retain uncropped originals.

## 发布包使用说明

本目录是独立可复制的技能包。先阅读 [PORTABILITY.md](PORTABILITY.md) 核对客户端能力与依赖。工具名称仅代表能力需求，应映射到当前客户端实际提供的工具；缺失的能力须如实说明，不假定存在。安装本技能不安装软件、其他技能或 API 密钥。

成果按独立模块连续 V1、V2、V3 编号，历史版本保留；日期及更新内容写入日志，配置和程序入口保持固定名称。
