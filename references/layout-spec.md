# Layout Spec

Default canvas: `1284x2778`.

## Visual Style

- Light background.
- Primary color: infer from PRD/app brand; use `#2f80ed` only as a neutral fallback.
- Subtle gradient and soft bands should derive from the selected primary color.
- Native iOS / Material feel: simple controls, clear hierarchy, low visual noise.
- Avoid fixed orange, dark, overly decorative, or one-note purple themes unless the product calls for them.

## Text

Headline:

- Top area, centered.
- Extra-strong weight. Prefer bold CJK fonts and a subtle same-color stroke when rendering.
- Target size: 92-152px on a `1284x2778` canvas.
- Max width: about 84% of canvas.

Subtitle:

- Under headline.
- Medium weight.
- Target size: 46-70px on a `1284x2778` canvas.
- Max width: about 84% of canvas.

If text is long, reduce font size before wrapping.

## Phone Mockup

- Place phone below text, centered.
- Width: about 82% of canvas, max around 1070px.
- Height ratio: about 2.08x phone width.
- Bottom can extend beyond canvas.
- Draw rounded outer frame and inner rounded screen.
- Do not draw Dynamic Island, notch, camera cutout, or any overlay over the user screenshot.

## Screenshot Placement

- Fill the screen area with cover crop.
- Preserve aspect ratio.
- Never stretch the screenshot.
- If the screenshot is non-standard, prioritize keeping the top status bar visible.
- Do not draw a white inner stroke around the screenshot.
- The screenshot should touch the clipped screen mask directly; avoid a visible 1px gap between screenshot and phone frame.
- Use a placeholder screen only when no screenshot is available and clearly state that final output needs real screenshots.

## QA Checklist

- Canvas size matches config.
- PNG mode is RGB/RGBA and opens correctly.
- Text remains within safe width.
- Phone is horizontally centered.
- User screenshot is clipped only by screen rounded corners.
- No overlay covers app status bar.
- Generated files have stable names.
