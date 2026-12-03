# qPCR analysis contract

## Separate three levels

Always distinguish:

1. technical-well QC and averaging;
2. sample-level normalization and fold-change calculation;
3. inferential statistics across independent experimental units.

Technical wells contribute precision to one sample; they do not increase biological `n`.

## Raw-Ct processing route

After approval:

1. Apply the approved technical-well QC rule.
2. Calculate the mean Ct for each sample×gene from retained technical wells.
3. Calculate reference Ct from the approved reference gene or multi-reference rule.
4. Calculate `ΔCt = Ct_target − Ct_reference`.
5. Calculate the calibrator mean ΔCt for each target gene.
6. Calculate `ΔΔCt = ΔCt_sample − mean(ΔCt_calibrator)`.
7. Calculate `RQ = 2^-ΔΔCt` only when the approved efficiency assumption supports it; otherwise use the approved efficiency-corrected method.
8. Preserve all intermediate sample-level values in Source Data.

## Precomputed-value route

- Use the supplied sample-level values without back-calculating unavailable quantities.
- Preserve an untouched value column and create separate derived columns.
- If setting control mean to 1 for presentation, divide every sample-level value for that gene by the same control mean. Do not replace individual controls by 1.
- A positive common scale factor does not change t/ANOVA/Dunnett statistics, but record the transformation.

## Analysis-scale decision

State the scale in Stage 1.

- Prefer sample-level ΔCt for parametric inference when raw Ct/ΔCt is available and fold change is used for visualization.
- Use sample-level RQ when reproducing an approved RQ-based analysis or when only valid RQ values are available.
- Do not test group means or technical wells.
- Do not mix ΔCt and fold-change observations in one model.

## Statistical routing

| Design | Candidate analysis to propose |
|---|---|
| Two independent groups | Welch two-sided t-test or approved robust/nonparametric alternative |
| Two paired groups | Paired t-test or paired nonparametric alternative |
| One factor, several groups, all versus one control | One-way ANOVA plus two-sided Dunnett |
| One factor, all pairwise comparisons | One-way ANOVA plus Tukey or approved alternative |
| Treatment×time with independent units | Two-way model with interaction and prespecified contrasts |
| Same units followed over time | Repeated-measures or mixed-effects model |
| Multiple batches/donors with matched conditions | Blocked or mixed-effects model using batch/donor ID |
| Many exploratory genes | Define a cross-gene family and consider FDR in addition to within-gene contrasts |

Do not infer an interaction because one subgroup is significant and another is not. Test the interaction directly.

## One-factor control-comparison default

For each gene:

1. include all approved sample-level observations across groups;
2. fit the approved one-factor model;
3. report omnibus F, degrees of freedom, and p value when available;
4. compare every approved treatment group with the common control using a two-sided Dunnett test;
5. define one multiplicity family per gene unless the approved plan specifies a broader family;
6. report control and treatment `n`, mean difference or model estimate, confidence interval when available, test statistic, raw p when meaningful, adjusted p, and display label.

If numerical integration returns zero by floating-point underflow, report a threshold such as `p < 0.0001`, not `p = 0`.

## Assumptions and limitations

Check or discuss:

- independence at the stated experimental-unit level;
- paired/repeated/batch structure;
- residual distribution and variance comparability;
- influence of extreme observations without post-hoc deletion;
- whether small `n` prevents reliable assumption testing;
- whether one batch limits generalization across experiments;
- whether time-matched untreated controls are absent.

Do not claim that a non-significant result proves no effect. Report the exact adjusted p value in Source Data.

## Stable significance display

- `*`: adjusted `p < 0.05`
- `**`: adjusted `p < 0.01`
- `***`: adjusted `p < 0.001`
- `****`: adjusted `p < 0.0001`
- `ns`: adjusted `p ≥ 0.05`

The figure may use symbols, but the statistics table must retain exact adjusted p values and the correction family.
