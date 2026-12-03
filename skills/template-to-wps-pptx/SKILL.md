---
name: template-to-wps-pptx
description: Use user-provided PPTX templates and source materials to plan, create, or revise editable presentations while preserving the selected template's visual language and validating the result in WPS Presentation. Trigger on requests such as 按这个模板做PPT、参照某个PPT改版、把内容套入模板、用WPS生成或修改PPT. Do not use for template-free slide requests that have no WPS or reference-deck requirement.
metadata:
  short-description: 按用户模板生成并用WPS验收可编辑PPT
---

# Template to WPS PPTX

Create a presentation from the user's content and chosen reference template without mixing the template project's facts into the new project. Treat the template as a visual system, not as a content source.

When a `.pptx` file is involved, also follow the installed `pptx` skill for file-format operations and visual QA. This skill adds reusable template analysis, content mapping, project isolation, and WPS-specific acceptance criteria.

## Select the working mode

- **Framework mode**: Use when the user asks to see the structure, outline, page plan, or framework first. Produce the page-level plan and stop before creating or modifying a PPTX.
- **Build mode**: Use after the framework is approved, or when the user explicitly asks to generate the full deck directly.
- **Revision mode**: Use when the user provides an existing content deck and asks to revise it according to another template.

Do not ask for information that can be discovered from the provided files or project folder. If a missing choice would materially change the result, state the discovered options and ask only for that choice.

## Keep projects isolated

Create or update one project record for each deck. Preserve these boundaries:

- Templates and source decks are read-only inputs unless the user explicitly asks to overwrite them.
- Store working files under the current project's `_work/` directory and deliverables under `交付/` unless the user specifies another structure.
- Do not import names, achievements, dates, page numbers, or other facts from a visual-reference deck.
- Record which file is the content source and which file is the visual reference.
- Search the final PPTX package for template-project names and placeholder residue before delivery.

Use [references/project-record.md](references/project-record.md) when creating or updating the project record.

## Analyze the template before writing

Open or render the template in WPS Presentation. Identify its reusable visual grammar:

- slide size and aspect ratio;
- cover hierarchy and section numbering;
- title, lead sentence, conclusion bar, footer, logo, and page-number rules;
- fonts, colors, spacing, grid, card styles, borders, shadows, and image treatment;
- recurring layouts and their intended information density;
- visual elements that belong to the old project's identity and must not be reused.

Do not reproduce the template by taking full-slide screenshots. Rebuild the relevant layout system as editable objects. Read [references/template-analysis.md](references/template-analysis.md) for the analysis output.

Use the reusable helpers in [references/automation.md](references/automation.md) instead of rewriting PPTX inspection, WPS rendering, contact-sheet, or residue-audit logic for each project.

## Map content to claims and evidence

Extract content from all user-provided files before drafting slide prose. Keep exact names, dates, quantities, units, statuses, and causal claims tied to their source.

For every planned slide, define:

1. one core conclusion;
2. the facts or data that support it;
3. the best evidence type: photograph, document scan, chart, diagram, table, product image, or editable text;
4. the chosen template layout or an adapted layout;
5. any missing material that should remain replaceable.

Do not invent achievements, evidence, institutions, or numerical results. If evidence is missing, use a clearly labeled replaceable placeholder and add it to the material-gap list.

## Framework mode output

Produce the framework using [references/framework-schema.md](references/framework-schema.md). The framework must show the whole story, not only a table of contents.

Include:

- presentation objective and audience assumption;
- proposed narrative sequence;
- page-by-page title, conclusion, source content, evidence, layout, editable object type, and material gaps;
- template elements that will be retained, adapted, or removed;
- expected page count and major section boundaries;
- decisions that require user approval before build mode.

Do not create the PPTX in framework mode. Wait for the user's review unless they explicitly authorize continuing automatically.

## Build or revise the deck

After approval, create a new PPTX or a new-version file. Favor WPS-safe, editable construction:

- use native text boxes, shapes, tables, charts, and connectors where practical;
- keep technical routes, timelines, process diagrams, and data cards editable;
- keep photographs and document scans as independent replaceable image objects;
- use common fonts available in WPS and avoid fragile effects;
- preserve the selected template's hierarchy and rhythm while adapting density to the new content;
- use one clear message per slide and make key numbers easy to scan;
- keep evidence large enough to remain recognizable in slideshow view.

When a source slide is already well designed, preserve useful objects instead of rebuilding them without benefit. Never overwrite the user's original unless explicitly requested.

## Validate in WPS Presentation

WPS Presentation is the acceptance environment. Discover the installed WPS version and executable or COM registration instead of hardcoding a machine-specific path.

Follow [references/wps-qa.md](references/wps-qa.md). At minimum:

1. open the generated PPTX with WPS Presentation;
2. export every slide to PNG with WPS;
3. inspect a contact sheet and full-resolution slides with dense content;
4. fix clipping, overlap, isolated-character wrapping, unreadable evidence, inconsistent headers, and broken image crops;
5. repeat WPS rendering after fixes;
6. verify slide count, file integrity, editable objects, and absence of template residue.

Complete at least one fix-and-verify cycle for a newly built or substantially revised deck.

## Deliverables

Unless the user requests less, deliver:

- the new `.pptx` file;
- a project record identifying inputs, reference template, WPS environment, status, and change history;
- a concise page-modification note;
- a material-gap and image-replacement list;
- the original files unchanged.

Lead the handoff with the finished result and state that WPS validation was completed. Mention any content still requiring confirmation, such as meeting dates or unsupported figures.

## 发布包使用说明

本目录是独立可复制的技能包。先阅读 [PORTABILITY.md](PORTABILITY.md) 核对客户端能力与依赖。工具名称仅代表能力需求，应映射到当前客户端实际提供的工具；缺失的能力须如实说明，不假定存在。安装本技能不安装软件、其他技能或 API 密钥。

成果按独立模块连续 V1、V2、V3 编号，历史版本保留；日期及更新内容写入日志，配置和程序入口保持固定名称。
