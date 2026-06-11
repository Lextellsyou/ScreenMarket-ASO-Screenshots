---
name: screenmarket-aso-screenshots
description: Generate App Store ASO screenshot plans and production-ready PNG store screenshots from PRDs, product docs, app descriptions, or simulator screenshots. Use when Codex needs to analyze app features, extract marketing benefits, write screenshot headlines, pair benefits with app screens, inspect screenshot quality, or render App Store screenshots with phone frames.
---

# ScreenMarket ASO Screenshots

Create App Store screenshots from product understanding to final assets. Follow the workflow in order unless the user asks for a specific phase.

## Quick Start

For users who download this skill:

1. Put the app PRD/product doc in the project, for example `docs/prd.md`.
2. Put 1-10 portrait app screenshots in a folder, for example `screens/`.
3. Ask Codex: `Use $screenmarket-aso-screenshots to generate App Store screenshots from docs/prd.md and screens/`.
4. Codex should analyze the PRD, choose ASO-friendly headlines/subtitles, infer `themeColor`, inspect screenshot quality, and create a render config.
5. Codex should run `scripts/render_screenshots.py` and export PNG files to an output folder.
6. Review the contact sheet or generated PNGs. Ask Codex to adjust copy, order, color, or screenshot pairing if needed.
7. Use the final PNGs or ZIP for App Store upload.

Minimum input:

- One PRD/product description/app description.
- One matching portrait screenshot per final App Store image.

Fast prompt:

```text
Use $screenmarket-aso-screenshots.
PRD: docs/prd.md
Screenshots: screens/
Generate 5 App Store screenshots, inspect screenshot quality, infer theme color from the PRD, and export PNG + ZIP.
```

Agent workflow:

1. Analyze the product doc or app code.
2. Draft 3-10 user-benefit screenshot ideas.
3. Ask the user to confirm or edit the benefits.
4. Ask for matching app screen screenshots.
5. Inspect screenshots with `scripts/inspect_screenshots.py`.
6. Pair each confirmed benefit with a usable screenshot.
7. Render final PNGs with `scripts/render_screenshots.py`.
8. Validate dimensions and readability before delivery.

## Defaults

- Canvas: `1284x2778`.
- Format: PNG.
- Layout: headline and subtitle at top, phone mockup below.
- Theme: light.
- Primary color: infer from the PRD/app brand. Use explicit theme colors first; otherwise choose a category-appropriate color.
- Device frame: iPhone-like black frame by default.
- Do not draw Dynamic Island, notch, camera cutout, or any overlay on top of the user screenshot.
- Do not draw a white stroke or 1px gap around the user screenshot inside the phone frame.
- Screenshot ratings: `Great`, `Usable`, `Retake`.

## Workflow

Read `references/workflow.md` before running a full project from PRD to final screenshots.

Use this sequence:

1. **Benefit discovery**: Extract target users, core problems, features, differentiators, and conversion-focused benefits.
2. **Screenshot plan**: For each benefit, write headline, subtitle, recommended screen, and capture instructions.
3. **Screenshot inspection**: Rate each provided app screenshot and give retake guidance.
4. **Pairing**: Match benefits to screenshots that directly demonstrate the value.
5. **Rendering**: Generate final App Store screenshot PNGs.
6. **QA**: Check size, text overflow, screenshot crop, frame placement, and visual consistency.

## Scripts

Inspect app screenshots:

```bash
python3 scripts/inspect_screenshots.py ./screens --recommended-screen "学习概览页"
```

Render final screenshots from a JSON config:

```bash
python3 scripts/render_screenshots.py assets/templates/default-config.json --out output/appstore-screenshots
```

Both scripts require Pillow:

```bash
python3 -m pip install Pillow
```

## References

- `references/workflow.md`: full ASO workflow and decision rules.
- `references/layout-spec.md`: rendering layout, typography, phone frame, and QA rules.
- `references/prompt-templates.md`: reusable analysis, copywriting, and screenshot-inspection prompts.
- `references/app-store-size-spec.md`: App Store screenshot size notes and export rules.

## Output Contract

When finishing a screenshot generation task, report:

1. Final benefit list.
2. Screenshot pairing table.
3. Generated file paths.
4. Any screenshots rated `Usable` or `Retake`.
5. Any skipped generation or validation limitations.
