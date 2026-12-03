# qPCR input contract

## Accepted input levels

### A. Raw technical-well Ct/Cq

Preferred long schema:

```text
experiment_batch,sample_id,replicate_id,group,time,dose,gene,well,ct,well_type
B1,S01,R1,Con,0,,AQP1,A01,23.41,sample
B1,S01,R1,Con,0,,AQP1,A02,23.36,sample
B1,S01,R1,Con,0,,GAPDH,B01,18.20,sample
B1,NTC,,NTC,,,AQP1,H12,,NTC
```

Require or identify:

- unique sample ID and experimental batch;
- biological/culture/animal/donor replicate ID;
- group, treatment, dose, time, and control/calibrator;
- gene, well, Ct/Cq, and well type;
- reference gene or approved multi-reference rule;
- technical-well rejection rule and handling of undetermined Ct;
- NTC/no-RT status and melt/amplification-curve QC conclusion;
- amplification efficiency or an approved equal-efficiency assumption.

Do not silently set a technical-well SD threshold. Propose the threshold or supplied laboratory rule in Stage 1 and wait for approval.

### B. Sample-level calculated values

Preferred long schema:

```text
experiment_batch,sample_id,replicate_id,group,time,dose,gene,delta_ct,delta_delta_ct,rq
B1,S01,R1,Con,0,,AQP1,5.21,-0.04,1.03
```

Accept one or more of mean Ct, ΔCt, ΔΔCt, RQ, `2^-ΔΔCt`, fold change, or relative expression. Require the author or report to define each column and whether technical wells were averaged before it was calculated.

If only RQ is supplied, preserve it and state whether any presentation scaling will be applied. If the control mean is to equal 1, divide all sample-level values for that gene by the control-group arithmetic mean; retain the control samples' dispersion.

### C. Summary-only values

Group means, mean±SD, bar heights, screenshots, or a single value per group cannot support new sample-level p values. Do not synthesize points. Request sample-level values or limit output to a clearly labelled descriptive plot.

## Required design metadata

Collect before execution:

- experimental system and endpoint;
- exact groups and intended order;
- control group and planned comparisons;
- meaning of `n`;
- independent, paired, repeated, blocked, nested, or longitudinal structure;
- batch/date/passage/donor/animal identifiers;
- technical-replicate structure;
- prespecified exclusions and missing-data rule;
- gene role if it affects panel order;
- requested control normalization and analysis scale.

## Blocking conditions

Stop Stage 1 and request factual clarification when any of the following changes the analysis materially:

- no reliable sample-to-group mapping;
- no distinction between technical and independent replicates;
- unknown control/calibrator or reference gene for raw Ct;
- group summaries without sample-level observations but inferential statistics requested;
- paired/repeated measurements without a pairing ID;
- multiple batches without a batch ID;
- unknown meaning of an already calculated value column;
- contradictory inclusion/exclusion instructions.

## Input audit record

Record:

- source filenames and SHA-256 hashes;
- sheet names and selected sheet;
- rows before/after processing;
- columns used and ignored;
- group/gene/sample counts;
- duplicate and missing-value findings;
- mapping supplied by the user versus inferred from the file;
- unresolved questions and approved assumptions.
