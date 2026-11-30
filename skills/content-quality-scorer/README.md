# content-quality-scorer

A Claude skill that audits web content for Google content quality signals, scores it across 10 weighted metrics, and produces a full rewrite — all in one pass.

## What it does

Drop in a URL or paste content and get back:

- A scored report across 10 Google quality dimensions (thin content, keyword stuffing, E-E-A-T, AI slop signals, and more)
- A weighted final score out of 100 with a plain-English verdict
- A complete rewritten version that fixes the specific issues that dragged the score down

No vague "add more depth" suggestions. The rewrite *is* the suggestion.

## Scoring system

| # | Metric | Weight |
|---|--------|--------|
| 1 | Originality | 15% |
| 2 | User Intent Satisfaction | 15% |
| 3 | Depth & Comprehensiveness | 15% |
| 4 | Keyword Naturalness | 10% |
| 5 | Scraping / Duplication Risk | 10% |
| 6 | E-E-A-T Signals | 10% |
| 7 | Added Value Beyond Basics | 10% |
| 8 | Content Structure & Readability | 5% |
| 9 | Real Human Usefulness | 5% |
| 10 | Auto-Generation / AI Slop Risk | 5% |

### Verdict thresholds

| Score | Verdict |
|-------|---------|
| 80–100 | ✅ Passes — likely to rank well |
| 60–79 | ⚠️ Marginal — improvements needed |
| 40–59 | ❌ Needs Rewrite — high risk of suppression |
| 0–39 | 🚨 Critical — do not publish as-is |

## How to trigger it

Load this skill in Claude and use it any time you want to:

- Check whether a page would be penalized by Google
- Audit content for thin content signals before publishing
- Score a piece of writing and get a better version back
- Answer questions like "is this good enough to rank?" or "does this have keyword stuffing?"

Trigger phrases that invoke this skill automatically:

> "is this thin content", "score this content", "will Google rank this", "content quality check", "audit this page", "check this URL for SEO quality", "does this have keyword stuffing", "is this good enough to rank", "rewrite this so Google will rank it"

## Installation

### In Claude (Cowork / Claude Code)

1. Download or clone this repo
2. Copy `SKILL.md` into your skills directory (e.g. `_Resources/Skills/content-quality-scorer/SKILL.md`)
3. Load the skill in your Claude session

### As a `.skill` file

If you have a `.skill` bundle, install it directly via the Claude desktop app: **Settings → Capabilities → Install Skill**.

## Input formats

The skill accepts:

- **A URL** — fetches and analyses the full visible body text
- **Pasted content** — analyses directly
- **Both** — uses the fetched URL as the primary source, cross-referenced with pasted content

## Output structure

```
📊 Google Content Quality Report
   Content analysed: [URL or excerpt]
   Date assessed: [date]

Overall Score: X/100 — [VERDICT]

Metric Breakdown
   [10 rows with per-metric scores and 1–2 sentence assessments]

🔴 Critical Issues
🟡 Improvements to Consider
🟢 What's Working

Bottom Line
   [2–3 sentence plain-language verdict]

---

✍️ Rewritten Version
   [Complete rewritten content, ready to publish]
```

## Analytical approach

The skill evaluates content the way a thoughtful Google engineer would — not as a checklist robot. The calibration questions it uses internally:

- If I removed the keywords, would this still be useful?
- Could this exact article have been written about a different topic with minimal changes?
- Is there a single sentence here that would surprise an expert in this field?
- Would a subject matter expert cringe reading this?

This cuts through surface signals (length, headings, keyword presence) to the actual quality of the thinking underneath.

## License

MIT
