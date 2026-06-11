# Workflow

Use this reference when the user asks for a complete ASO screenshot workflow, not only a single render.

## 1. Product Analysis

Extract:

- App name.
- Category.
- Brand/theme colors from the PRD, screenshots, logo, or UI.
- Target users.
- Core problems.
- Core features.
- Differentiators.
- Tone.
- Missing information.

Prefer concrete user outcomes over implementation details. Do not invent features that are not present in the product doc, codebase, screenshots, or user-provided context.

## 2. Benefit Discovery

Draft 3-10 benefits. Each benefit should include:

- `headline`: short marketing headline.
- `subheadline`: supporting value prop.
- `asoKeywords`: high-intent App Store/search terms used by the headline or subheadline.
- `benefit`: user-facing value.
- `recommendedScreen`: app page that can prove the claim.
- `captureInstruction`: exact guidance for the screenshot the user should provide.

Rules:

- Lead with user value.
- Prefer higher-weight generic ASO/search terms in headlines when accurate, such as category, use case, core action, or problem words users would search for.
- Keep the headline natural and provable; do not keyword-stuff or use irrelevant terms.
- Put the strongest search term in the headline, and use the subheadline to add the differentiator or outcome.
- Avoid generic claims such as "更高效", "更智能", "更强大" unless the object is specific.
- Prefer first screenshots that show the highest-level value or strongest conversion hook.
- Keep Chinese headlines around 4-12 characters when possible.
- Keep Chinese subtitles around 8-22 characters when possible.
- Keep English headlines around 2-5 words when possible.

## 3. Theme Color

Choose `themeColor` before rendering:

- If the PRD gives a brand color, theme color, UI accent, logo color, or design token, use it.
- If screenshots clearly show a dominant accent color, use that color.
- If no color is provided, infer one from the product category and emotional tone: finance/security can use blue or green, health can use green or cyan, productivity can use blue, lifestyle can use pink/coral, outdoor/weather can use blue/green, education can use blue/purple only when the product already supports it.
- Avoid always using orange. Avoid a one-note palette when the product does not call for it.
- Use the chosen `themeColor` in the render config so the background gradient follows the product.

## 4. Screenshot Collection

Ask the user for screenshots by directory path, individual file paths, or uploaded files.

For each planned benefit, ask for the exact screen state:

- Page name.
- Required visible data.
- Empty states to avoid.
- Any chart, list, result, or successful action that should appear.
- Light or dark mode consistency.

## 5. Inspection

Use `scripts/inspect_screenshots.py` for deterministic checks, then add visual judgment if images are visible.

Rate:

- `Great`: portrait, high resolution, rich content, directly supports a benefit.
- `Usable`: acceptable but has issues such as slight ratio mismatch, sparse content, or low resolution.
- `Retake`: wrong orientation, empty state, broken/corrupted file, debug UI, or content that does not support the benefit.

## 6. Pairing

Pair every benefit with the screenshot that best proves it. Do not reuse screenshots unless the user has too few inputs or explicitly approves.

If a benefit has no suitable screenshot, pause and give retake instructions instead of forcing a weak asset.

## 7. Rendering

Create a render config, then run:

```bash
python3 scripts/render_screenshots.py config.json --out output/appstore-screenshots
```

Use deterministic rendering first. AI image generation may be used only for optional background enhancement and must not modify:

- User screenshot contents.
- App UI.
- Text.
- Output dimensions.

## 8. QA

Check:

- Output size equals requested size.
- PNG opens correctly.
- Headline and subtitle do not overflow.
- Screenshot is not stretched.
- Phone frame does not cover the app status bar.
- User screenshot touches the inner phone screen edge with no white stroke or 1px gap.
- No Dynamic Island, notch, or camera overlay is drawn.
- Visual style is consistent across all generated images.
