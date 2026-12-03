---
name: qpcr-analysis
description: Plan-first qPCR input auditing, normalization, statistics, and project-styled figures for raw Ct/Cq or sample-level ΔCt, ΔΔCt, RQ, fold-change, and relative-expression tables. Present the processing and plotting plan for approval before analysis. Initially deliver only PNG figures and a results report; revise the style for each project and generate other figure formats only when explicitly requested.
---

# qPCR analysis

Apply a two-stage workflow with a hard approval gate. Accept either raw Ct/Cq values or already calculated sample-level values. Choose the statistical model from the experimental design. Default to PNG figures plus a results report for initial delivery, with styling adapted to the project.

## Mandatory approval gate

### Stage 1 — audit and plan only

1. Read applicable project instructions and preserve all input files unchanged.
2. Inspect the supplied files read-only. Identify sheets, columns, row counts, value level, groups, genes, sample IDs, technical wells, batches, controls, missing values, and obvious mapping ambiguities.
3. Classify the input as one or more of:
   - raw technical-well Ct/Cq;
   - sample-level mean Ct and/or ΔCt;
   - sample-level ΔΔCt, RQ, `2^-ΔΔCt`, fold change, or relative expression;
   - summary-only data that cannot support inferential statistics.
4. Define the independent experimental unit. Distinguish biological/culture/animal/donor/experiment replicates from technical wells and repeated readings.
5. Present the complete processing, statistical, plotting, and output plan using the template below.
6. End with a direct request for explicit approval. Do not execute Stage 2 in the same turn unless the user already supplied an unambiguous approval to that exact plan.

During Stage 1, do not calculate new ΔCt, ΔΔCt, RQ, p values, confidence intervals, or final summaries; do not exclude observations; do not draw or export final figures; and do not create final analysis artifacts. File-structure inspection, row/group counts, missingness checks, and design clarification are allowed.

### Stage 1 response template

```text
qPCR输入审计
- 文件和数据层级：
- 分组、基因和样本映射：
- 独立统计单位与技术重复：
- 已确认质量信息：
- 缺失或歧义信息：

数据处理规划
1. ...

统计分析规划
- 分析尺度：
- 模型/检验：
- 比较家族和校正：
- n定义、误差和效应量：
- 假设与敏感性检查：

作图规划
- 面板和顺序：
- 柱、点、误差线：
- 配色、标注和p值显示：
- 项目风格依据（当前要求、既有图、参考图或默认样式）：
- 导出规格：初步仅PNG；其他图片格式仅在明确要求时导出。

初步交付
- PNG结果图＋结果报告（默认HTML，含方法、汇总、完整统计及图注）。
- 必要的源数据、脚本和质控记录保留于项目内部。

等待确认
- 请确认是否按上述方案执行；任何修改将在执行前重新列出。
```

### Stage 2 — execute only after approval

Treat phrases such as “同意”“按此执行”“开始处理” as approval only when they clearly refer to the latest complete plan. If the design, comparison family, exclusion rule, analysis scale, or statistical meaning of the plot changes, revise the affected plan before execution and obtain approval if that change has not already been explicitly authorized. A user-requested style-only revision (colors, fonts, spacing, panel layout, point/bar appearance or annotation placement) is already authorized: apply it without repeating the analysis approval gate. Preserve the approved data, tests and statistical meaning during styling.

After approval:

1. Record the approved plan and input hashes.
2. Build a clean sample-level table without modifying the supplied source.
3. Apply only approved transformations and exclusions.
4. Run the approved statistical model on the correct independent units.
5. Generate PNG figures and the results report using the project style. Retain necessary reproducibility records internally; generate additional figure formats only if explicitly requested.
6. Validate source-data row counts, plotted points, summary values, p-value labels, PNG resolution, report completeness and visual layout. Check vector editability or TIFF properties only when those formats are requested.
7. Report scientific conclusions separately from design limitations.

## Route the input correctly

Read [references/input-contract.md](references/input-contract.md) for accepted schemas, required metadata, and blocking conditions.

- For raw Ct/Cq, average acceptable technical wells within each sample before biological inference. Calculate reference-normalized values only after the reference gene, calibrator, efficiency assumption, undetermined policy, and technical-well rule are approved.
- For precomputed values, preserve the supplied values and document their meaning. Never infer that an `RQ` column is sample-level if it contains only group means.
- If only group means or mean±SD are available, provide descriptive plotting only or request sample-level values; do not invent individual points or p values.
- Never use technical wells as independent `n`.

## Route the statistics from the design

Read [references/analysis-contract.md](references/analysis-contract.md) before proposing or running statistics.

Use the established default only for a one-factor experiment with several groups compared with one common control:

- one model per gene;
- ordinary one-way ANOVA followed by a two-sided Dunnett test when independence and the planned model are defensible;
- define the multiplicity family as all approved treatment-versus-control contrasts within that gene;
- retain exact adjusted p values in the results report and internal statistics records; use exact values or defined symbols on the figure according to the project style.

Do not mechanically reuse this test for paired, repeated-measures, factorial, nested, donor-blocked, or multi-batch designs. State the proposed alternative in Stage 1.

When raw Ct or sample-level ΔCt is available, explicitly plan whether inference will use ΔCt while visualization uses fold change. When reproducing a user-approved RQ-based workflow, state that inference will use sample-level RQ. Never switch analysis scale silently.

## Adapt the figure style to the project

Read [references/output-contract.md](references/output-contract.md) before plotting or delivering files.

Use, in order: the user's current style instructions, the project's recorded style or existing approved figures, a supplied reference figure, then the fallback style in the output contract. The grey/blue palette and mean±SD bar-plus-point design are defaults, not a style mandated for every project.

Adapt colors, fonts, layout, size, bar/point appearance and annotation placement to the project, and record the chosen mapping for subsequent revisions. Keep every independent sample visible and preserve the approved summary and comparison definitions. A different plot type may be used when it accurately represents the approved data and its statistical meaning is clear.

Default to 300 dpi PNG for initial delivery and style revisions. Do not generate SVG, PDF, TIFF, JPEG or other figure formats, even as hidden preview intermediates, unless requested. Approval of the visual style or a request for “final results” alone does not request additional formats.

For plotting, use the installed `nature-figure` workflow when available. For statistical reporting, use `nature-statistics` when available. Tell these supporting workflows that the current export contract is PNG-only; their general full-bundle examples and vector/TIFF QA requirements do not expand this deliverable scope. The analysis approval gate remains in force.

## Deliver and report

Initially deliver only the PNG figure(s) and one results report, defaulting to HTML unless the user requests another report format. The report must be self-contained in its explanation: include methods, sample counts, normalization, group summaries, all planned comparisons with exact adjusted p values, effect estimates/intervals when estimable, figure legends, conclusions and relevant limitations. Link or embed the PNG figures. Retain the source data, scripts and necessary QA/provenance records internally for reproducibility; do not require the user to navigate a full bundle or generate an unsolicited ZIP.

Generate requested additional figure formats or a publication/reproducibility bundle only on explicit request, using [references/output-contract.md](references/output-contract.md). Export from the current accepted figure style without rerunning statistics solely for a format change. A specifically requested PDF results report is separate from a PDF figure export and does not authorize additional image formats.

State explicitly:

- what each plotted point represents;
- biological and technical replicate counts;
- normalization and analysis scale;
- test/model and multiplicity family;
- exclusions and missing-data handling;
- exact p-value location;
- limitations from batch structure, small sample size, absent controls, or unverifiable assumptions.

## Red lines

- Never skip the plan-and-approval stage for newly supplied qPCR data.
- Never modify or overwrite source files.
- Never invent Ct values, sample identities, group mappings, reference genes, calibrators, exclusions, p values, or independent replicates.
- Never treat technical wells, cells, fields, or repeated readings as independent biological `n`.
- Never force the control variance to zero by replacing all control observations with 1.
- Never report a numerical underflow as `p = 0`; use the approved threshold, normally `p < 0.0001`.
- Never choose tests to obtain desirable stars. Match the test to the design.
- Never hide non-significant comparisons or remove points for appearance.

## Utility

Use `scripts/inspect_qpcr_input.py` during Stage 1 for a read-only structural audit of CSV, TSV, or XLSX inputs. It prints a JSON inventory and does not calculate qPCR endpoints or write analysis outputs.

## 发布包使用说明

本目录是独立可复制的技能包。先阅读 [PORTABILITY.md](PORTABILITY.md) 核对客户端能力与依赖。工具名称仅代表能力需求，应映射到当前客户端实际提供的工具；缺失的能力须如实说明，不假定存在。安装本技能不安装软件、其他技能或 API 密钥。

成果按独立模块连续 V1、V2、V3 编号，历史版本保留；日期及更新内容写入日志，配置和程序入口保持固定名称。
