# Prompt Templates

## Product Analysis

```text
You are a mobile app product and ASO analyst. Analyze the provided PRD, app description, codebase notes, or screenshots.

Return structured JSON:
{
  "appName": "string",
  "category": "string",
  "themeColor": "#RRGGBB",
  "themeColorReason": "string",
  "targetUsers": ["string"],
  "coreProblems": ["string"],
  "coreFeatures": [
    {
      "name": "string",
      "description": "string",
      "userBenefit": "string",
      "suitableScreen": "string"
    }
  ],
  "differentiators": ["string"],
  "tone": "string",
  "missingFields": ["string"],
  "risks": ["string"]
}

Rules:
- Do not invent unavailable features.
- Prefer user benefits over implementation details.
- Extract brand/theme/UI colors when present. If absent, infer one suitable theme color from product category and tone.
- Mark missing information explicitly.
```

## Screenshot Plan

```text
You are an App Store screenshot strategist. Generate {count} screenshot plans for this app.

Each item must include:
- headline
- subheadline
- asoKeywords
- benefit
- recommendedScreen
- captureInstruction
- priorityReason

Rules:
- Write headline like large App Store screenshot text, but include a strong generic search term when accurate.
- Prefer category/use-case/problem/action words users would search for over abstract slogans.
- Use the subheadline for the specific differentiator or outcome.
- Avoid keyword stuffing and unsupported SEO/ASO terms.
- Keep the claim provable by a real app screenshot.
- Order strongest conversion benefits first.
- Avoid vague claims and unsupported promises.
```

## Screenshot Inspection

```text
You are reviewing whether an app screenshot is suitable for an App Store marketing screenshot.

Recommended screen: {recommendedScreen}

Rate it:
- Great
- Usable
- Retake

Check:
- Correct screen relevance.
- Portrait orientation.
- Rich real content.
- No empty state.
- No debug UI.
- No blocking modal, keyboard, or unusual status bar.
- Understandable at thumbnail size.

Return:
rating, summary, issues, retakeInstruction.
```

## Render Config Request

```text
Create a render config for scripts/render_screenshots.py.

Use:
- width: 1284
- height: 2778
- themeColor: from PRD/app brand; if absent, infer from product category and tone
- frameColor: black
- no Dynamic Island or notch overlay
- no white stroke or 1px gap around the app screenshot inside the phone frame

Each item needs:
- headline
- subheadline
- asoKeywords
- screenshotPath
- outputName
```
