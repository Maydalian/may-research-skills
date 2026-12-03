---
name: final-advanced-volcano-plot
description: Reproduce the approved advanced SCI volcano-plot style for treatment-versus-control Excel differential-result tables containing log2FC, raw P values, and BH-FDR. Use when the user asks for the final volcano plot, the approved volcano style, or consistent Drug-versus-Control volcano exports; do not use for a different requested volcano design or a statistics-only audit.
---

# Final Advanced Volcano Plot

Use the deterministic Python script at `scripts/plot_final_volcano.py`. Preserve the rules below unless the user explicitly requests a variant.

## Fixed figure contract

- Required Excel fields: `FeatureID`, `Genes`, `log2FC`, `P.Value`, and `BH_FDR`.
- Plot every input row; fail on missing, non-finite, or non-positive raw P values instead of silently excluding data.
- Map x to `log2FC` with common symmetric limits `[-5.5, 5.5]`.
- Map y to `-log10(P.Value)` and draw the horizontal raw-P cutoff at `-log10(0.05) = 1.301`.
- Color a point only when `BH_FDR < 0.05` and `|log2FC| >= 1`: blue for down, red for up, light gray otherwise. A gray point may therefore lie above the raw-P line.
- Retain the approved marginal log2FC density, pale directional backgrounds, restrained red/blue/gray palette, direct counts, white canvas, and publication-safe sans-serif typography.
- Label at most 10 unique genes per direction, ranked by raw P value, using italic text and collision-spread leader lines.
- Set the y maximum from the observed raw-P transformation plus plotting headroom; do not cap it.
- Export PNG at 300 dpi, TIFF at 600 dpi with LZW compression, SVG with editable text, clean source-data CSV files, and a QA JSON record.

## Run

Execute:

```powershell
python scripts/plot_final_volcano.py --input-dir <Input> --output-dir <Output>
```

The default workbook pattern is `*_vs_Control*.xlsx`, and exactly two workbooks are expected. Use `--expected-count 0` only when the user explicitly supplies a different number of treatment groups.

Before delivery, inspect both PNGs for clipping and label overlap, confirm that colored-point classification exactly matches the declared BH-FDR/fold-change rule, and verify raster resolution plus SVG text editability. Keep user-requested experimental variants in a separate output folder so the approved final version remains reproducible.

## 发布包使用说明

本目录是独立可复制的技能包。先阅读 [PORTABILITY.md](PORTABILITY.md) 核对客户端能力与依赖。工具名称仅代表能力需求，应映射到当前客户端实际提供的工具；缺失的能力须如实说明，不假定存在。安装本技能不安装软件、其他技能或 API 密钥。

成果按独立模块连续 V1、V2、V3 编号，历史版本保留；日期及更新内容写入日志，配置和程序入口保持固定名称。
