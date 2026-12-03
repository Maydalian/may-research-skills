---
name: general-research-project-structure
description: Build, inspect, reorganize, resume, and maintain a general scientific research project using protected Input sources, traceable type-organized Output artifacts, and a root PROJECT_PROGRESS.md with a current summary, result tracker, todos, guardrails, and append-only work log. Use when Codex needs to initialize or clean a research workspace, organize generated scripts, figures, JSON, manuscripts, and Markdown reports into stable Output subfolders, repair paths after reorganization, explain file organization, preserve original data, recover context, record work, track results, or return all outstanding tasks when the user asks for “待办事项”.
---

# 一般科研项目架构

## 跨平台脚本入口

Windows、macOS、Linux 均可使用 Python 3.10+：`python scripts/project_structure.py init --root <project> --name <name>` 或 `python scripts/project_structure.py inspect --root <project>`，路径相对本技能目录。macOS/Linux 通常使用 `python3`。仅在用户授权创建项目时初始化；检查命令只读。原 `.ps1` 工具保留给 Windows。

## Core layout

Use this default structure:

```text
<ProjectRoot>/
  Input/                 # User-provided and original source files
  Output/                # Codex-generated and derived artifacts
    Scripts/             # Codex-authored Python and PowerShell source files
    Figures/             # Final/derived figure PDF, PNG, TIFF, or SVG files
    Json/                # Manifests, figure QA records, and other JSON metadata
    Manuscript/          # Revised/derived DOCX manuscripts
    md报告文件/             # Assessment, audit, extracted-text, and change-report Markdown
    *_media/             # Linked extraction/media folders kept stable when required
  PROJECT_PROGRESS.md    # Project-level context, state, todos, and log
```

Treat `.agents/`, `.codex/`, and `.git/` as internal metadata rather than research content. Ignore Microsoft Office lock files such as `~$*.docx`; do not classify or move them while the application may be open.

Keep the root small. Allow only intentional project-control files at the root. Create type or module subfolders only when actual files require them; never create empty folder trees pre-emptively.

## Output organization policy

### Figure-module projects and final component images

For manuscript projects already organized by figure modules, use the module layout recorded in `AGENTS.md` / `PROJECT_STRUCTURE.md` instead of flattening their outputs into the generic directories below. Main `Figure N` and the corresponding supplementary-figure module are peers under `Output`; preserve the project's actual spelling of module names. Keep generated code, reports, references, tables and metadata under `Process/<category>/<type>`, editable artifacts under the appropriate editable folder by type/version, and only the current approved release under each module's `final`.

When a project requires standalone components with each final composite (as in the manuscript figure-module workflow), apply this release contract:

- Alongside the combined figure exports, create `final/Individual_panels/TIFF/` and save a separate TIFF for **every source picture actually used in the approved composition**. Use stable panel/order names, such as `a_UMAP.tiff` or `01_QC.tiff`.
- Export from the actual pre-composition source or approved component asset, not by screenshotting or slicing the flattened composite. A source picture already containing several subplots remains one component unless the user requests further separation. Preserve its data, aspect ratio, labels, statistics, colour and transparency handling; do not replot or retypeset it to create this archive.
- When the user specifies their `Input` images for standalone delivery, that source choice overrides use of generated component assets: copy an existing original TIFF byte-for-byte; otherwise convert the original input image directly without layout edits. Keep original legends, margins and internal arrangement even when the composite uses an adjusted layout. Record this distinction in the manifest; never substitute a panel extracted from the composite or its generated component group. If an input report embeds the only original image, extract its original image payload with provenance. Do not silently replace missing input pictures with generated artwork.
- Prefer lossless TIFF compression. Preserve native raster pixels; for vector sources, render at the agreed physical size and resolution (normally 600 ppi for this workflow). DPI metadata alone does not improve image detail. Do not invent missing source images or silently upscale raster content.
- Record component order, source path/hash, export path/hash, pixel dimensions and resolution in the module's `Process` metadata. Verify that the component set matches the approved composite. On a later approved release, replace the current combined files and the corresponding component set together; keep older versions in editable history, not in `final`.
- Apply this to **approved** main and supplementary modules. A review-only PNG does not become final merely because another module is approved. Create file-type folders when files are actually exported; do not create empty TIFF folders for unfinished figures.

For a project explicitly reserving `final` for confirmed artwork, requests to match folder structures or export formats do not themselves confirm that a figure is final. Track each module's approval state separately. If the user says a populated module is not final, preserve generated exports in editable history, clear that module's `final`, and resume the stated review-only formats; do not disturb other approved modules.

Persist this release contract in the project's own rules when the user adopts it so subsequent figure modules follow the same convention.

Before delivering any figure-module preview or final export, inspect the **composed output at its intended physical size**, not only the source images. Check axis titles against tick labels and the plotting region, and also check legends, statistical annotations, panel letters, clipping and adjacent-panel boundaries. Font normalization and subsequent placement can introduce collisions even when the source figure was clear. Reserve explicit axis-title and tick-label gutters; fix spacing or placement rather than hiding text or altering data. For source-preserving panels, keep glyph/data geometry together under a uniform transform. Align panel rows/columns and legend blocks where feasible without stretching plots to fill space. Record the overlap/clipping check and recheck after the final layout change; a successful render alone does not pass this gate.

When allocating multi-panel space, define each panel's content region, center the complete visible artwork (including its associated side legend) inside that region, and then align the panel rows and columns. Use visible-content bounds instead of white source-page margins. Preserve aspect ratio and check clipping/spacing after centering. An optional QA-only guide image can document content bounds and centers; do not add guide boxes to manuscript artwork.

Apply this policy to loose files directly under `Output/`:

- Move Codex-authored `.py` and `.ps1` files to `Output/Scripts/`.
- Move final or derived scientific figure deliverables to `Output/Figures/`; include figure `.pdf`, `.png`, `.tif`, `.tiff`, and `.svg` files. Classify by semantic role before extension: do not move a manuscript PDF or narrative report PDF merely because it is a PDF.
- Move JSON manifests, figure QA records, and other generated metadata to `Output/Json/`.
- Move revised or derived `.docx` manuscripts to `Output/Manuscript/`; keep original manuscripts protected under `Input/`.
- Move Markdown assessment, review, audit, change-report, and extracted-text files to `Output/md报告文件/`.
- Preserve existing linked asset folders such as `*_media/`, `*_media_preview/`, and named preview folders when moving them would break Markdown, manifest, DOCX-extraction, or script references. Reorganize such folders only when the user explicitly requests full consolidation and all dependent paths can be updated safely.
- Do not classify non-image files as figures solely by filename. Place QA JSON in `Json/`, not `Figures/`.

Before moving files, search `.py`, `.ps1`, `.md`, `.json`, and project-control files for affected names and paths. Patch dependent paths with the files, including `Path(__file__).resolve().parents[...]`, plotting output directories, manuscript replacement scripts, report links, and `PROJECT_PROGRESS.md`. Move rather than duplicate large artifacts, and never overwrite a same-named destination.

## Workflow

### 1. Inspect before changing

1. Read `PROJECT_PROGRESS.md` first when it exists.
2. Inspect the complete file tree, file extensions, hidden metadata folders, lock files, and current active artifacts.
3. Explain the observed organization before moving or creating files.
4. For a read-only audit, run `scripts/inspect_research_project.ps1`.
5. Report loose top-level scripts, figure deliverables, JSON, DOCX, and Markdown separately from linked media subfolders.
6. If provenance is ambiguous, preserve the file in place and ask or infer conservatively from filename and context.

### 2. Classify files

- Put original manuscripts, raw data, source spreadsheets, original figures, upstream objects, and user-authored scripts in `Input/`.
- Put revised manuscripts, reports, derived tables, rendered HTML, generated figures, converted files, and Codex-authored scripts in `Output/`.
- Within `Output/`, apply the `Scripts/`, `Figures/`, `Json/`, `Manuscript/`, and `md报告文件/` policy above to loose files.
- Keep `PROJECT_PROGRESS.md` and other explicitly project-wide control documents at the root.
- Preserve source contents and filenames unless the user explicitly requests changes.
- Prefer moving over duplicating large files. Present a move plan before reorganizing an existing populated project.
- Do not overwrite an input file with a derived version.

### 3. Initialize a project

Run:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/init_research_project.ps1 -Root <project-root> -ProjectName <name>
```

The script creates `Input/`, `Output/`, and `PROJECT_PROGRESS.md` only when missing. It must not overwrite an existing progress file.

### 4. Maintain PROJECT_PROGRESS.md

Keep the file short and operational:

1. **Top: latest summary** — active artifact, current phase, key decisions, result status, constraints, and immediate next actions.
2. **Middle: result/todo tracker** — concise tables and unchecked tasks using `- [ ]`.
3. **Bottom: append-only work log** — one dated entry per work session.

After meaningful work:

- update `Last updated` and the top summary;
- remove explicitly completed tasks from the active todo section, record them in the work log, and add newly discovered tasks;
- update result status or writing guardrails when decisions change;
- append a dated log entry describing changes, verification, and remaining work;
- do not turn the top section into a chronological ledger.

Use `assets/PROJECT_PROGRESS.template.md` when a progress file is absent.

### 5. Handle todo requests

When the user enters “待办事项” or asks for outstanding work:

1. Read the root `PROJECT_PROGRESS.md`.
2. Search project-control Markdown files for unchecked tasks matching `- [ ]`.
3. De-duplicate equivalent tasks and retain source paths when tasks come from multiple files.
4. Return every outstanding task directly in the conversation as a CommonMark task-list item beginning with `- [ ]`; group items by priority or module without replacing the boxes with numbered lists. Treat the boxes as visual markers only.
5. When the user clearly states that a named task is complete, remove that task from the active todo section in `PROJECT_PROGRESS.md`, append a concise completion note to the work log, and omit it from later todo responses.
6. Preserve unchecked tasks and do not infer completion from discussion, partial work, or an ambiguous reference. Ask a concise clarification only when the named completed task could match more than one active item.
7. Do not generate a separate HTML checklist or require task identifiers unless the user explicitly asks for them.
8. Do not start the tasks unless the user also requests execution.

Use `scripts/inspect_research_project.ps1` to retrieve the current unchecked-task list deterministically.

### 6. Validate before handoff

Confirm:

- original inputs remain unchanged;
- generated artifacts are under `Output/`;
- no loose `.py` or `.ps1` remains directly under `Output/` after `Output/Scripts/` is created;
- no loose final figure PDF/PNG/TIF/TIFF/SVG remains directly under `Output/` after `Output/Figures/` is created;
- no loose `.json`, derived `.docx`, or `.md` remains directly under `Output/` after `Json/`, `Manuscript/`, and `md报告文件/` are created;
- moved scripts still parse/run and all changed figure/manuscript paths resolve;
- moved Markdown files still resolve pre-existing linked media via corrected relative paths;
- pre-existing linked media and preview directories still satisfy their Markdown/manifest references;
- only intentional control documents remain loose at the root;
- no empty type folders were created;
- lock files were ignored;
- `PROJECT_PROGRESS.md` reflects the current state and has a new log entry;
- filenames cited in the progress file match files that actually exist.

## Current-project pattern captured by this skill

The source project used to derive this pattern has:

- `Input/Manuscript-revision.docx` as the protected original manuscript;
- `Output/Scripts/`, `Output/Figures/`, `Output/Json/`, `Output/Manuscript/`, and `Output/md报告文件/` as the derived-artifact type folders;
- existing `Output/*_media/` and preview directories retained when extracted Markdown or manifests depend on them;
- root `PROJECT_PROGRESS.md` for rapid context recovery, result tracking, guardrails, checkbox todos, and an append-only log;
- internal `.agents/`, `.codex/`, and `.git/` folders;
- a transient Word lock file at the root that must be ignored.

## 发布包使用说明

本目录是独立可复制的技能包。先阅读 [PORTABILITY.md](PORTABILITY.md) 核对客户端能力与依赖。工具名称仅代表能力需求，应映射到当前客户端实际提供的工具；缺失的能力须如实说明，不假定存在。安装本技能不安装软件、其他技能或 API 密钥。

成果按独立模块连续 V1、V2、V3 编号，历史版本保留；日期及更新内容写入日志，配置和程序入口保持固定名称。
