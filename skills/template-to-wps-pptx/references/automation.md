# Automation Helpers

The scripts operate on copies or read-only inputs. Keep generated diagnostics under the project's `_work/` directory and use a new WPS render directory for each QA cycle.

## Inspect a PPTX

```powershell
py -3 scripts/inspect_pptx.py input.pptx --output _work/inventory.json
```

This records slide count, aspect ratio, slide text, shape and picture counts, recurring colors and fonts, and media inventory. Use it for both the content deck and the visual-reference deck.

## Discover WPS

```powershell
powershell -ExecutionPolicy Bypass -File scripts/discover_wps.ps1
```

The script reports whether `KWPP.Application` is registered and, when WPS exposes them, its version and application path.

## Render with WPS

```powershell
powershell -ExecutionPolicy Bypass -File scripts/render_wps.ps1 `
  -InputPptx input.pptx `
  -OutputDir _work/wps-render-01 `
  -Width 1600 `
  -Height 900
```

The output directory must not already contain files. For the next QA cycle, use a new directory such as `wps-render-02` so fixes remain auditable.

## Create a contact sheet

```powershell
py -3 scripts/make_contact_sheet.py _work/wps-render-01 _work/contact-sheet-01.png
```

Use the contact sheet for whole-deck consistency, then inspect dense or image-heavy slides at full resolution.

## Audit the final package

```powershell
py -3 scripts/audit_pptx.py output.pptx `
  --forbid "旧项目名称" `
  --forbid "旧申报人姓名" `
  --output _work/final-audit.json
```

The audit checks package integrity, slide count, generic placeholder text, user-supplied forbidden terms, and SHA-256. A clean package audit does not replace WPS visual QA.
