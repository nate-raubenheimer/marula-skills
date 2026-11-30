# content-quality-scorer

Scores a web page or pasted copy against Google's current guidance for people-first content and its spam policies, then rewrites it to fix what dragged the score down. Works in any agent that supports Agent Skills (Claude Code, Codex, Cursor, Gemini CLI/Antigravity, VS Code), with any model.

## What you get

- **A report**: 10 weighted metrics, a score out of 100, a plain verdict, the critical issues, specific improvements, and what to keep.
- **A rewrite** when the score is under 80: the complete, publishable text, not a list of suggestions. At 80 or above you get targeted edits and the offer of a full rewrite.

The rewrite never invents experience, credentials, data or quotes. Where the piece needs something only you can supply, such as a test result or first-hand detail, it leaves an `[ADD: …]` placeholder. Fact-check it before publishing; Google asks for human review of AI-assisted content.

## What it measures

The rubric follows Google's *Creating helpful, reliable, people-first content* page, including the main-content attributes it added in 2026 (effort, originality, talent or skill, accuracy), and the *Spam policies*. The sources, the date they were last checked, and a log of recent updates are in [references/google-guidance.md](references/google-guidance.md).

| # | Metric | Weight |
|---|--------|--------|
| 1 | Purpose & intent fit | 15% |
| 2 | Originality | 15% |
| 3 | Effort & depth | 15% |
| 4 | Accuracy & trust (stricter for health, money and safety topics) | 15% |
| 5 | Expertise & experience | 10% |
| 6 | Spam-policy risk (keyword stuffing, scraping, scaled content, thin affiliation…) | 10% |
| 7 | Authorship & transparency | 5% |
| 8 | Search-engine-first signals (padding, filler, misleading titles, fake freshness) | 5% |
| 9 | Structure & readability | 5% |
| 10 | Reader value | 5% |

**Score** = Σ (metric score × weight) × 10. A clear spam-policy violation caps the score at 39 whatever the other metrics say.

| Score | Verdict |
|-------|---------|
| 80–100 | ✅ Strong: meets the people-first bar |
| 60–79 | ⚠️ Marginal: useful but replaceable |
| 40–59 | ❌ Weak: needs a rewrite |
| 0–39 | 🚨 At risk: little value, or a spam-policy risk |

## How it talks about Google

It uses Google's own terms. Panda and the Helpful Content system are retired as named systems; both now sit inside core ranking. Unhelpful content isn't "penalized"; it just isn't what core ranking rewards. Spam-policy violations lead to demotion or removal, sometimes through a manual action. AI-written content isn't a violation in itself, and E-E-A-T is a lens rather than a ranking factor. The scorer won't recommend tactics Google says don't matter, such as word-count targets, llms.txt or special AI markup.

## Using it

Paste content or give a URL and ask, for example:

> "Score this content", "Is this thin content?", "Audit this page: https://…", "Does this have keyword stuffing?", "Is this good enough to rank?", "Rewrite this so Google will rank it"

For a URL it fetches the page and scores the main content, taking the byline, date and author links into account. For pasted text, authorship signals are unknown and the report says so.

## Install

```bash
npx skills add nate-raubenheimer/marula-skills --skill content-quality-scorer
```

Or install the Claude Code plugin (`/plugin marketplace add nate-raubenheimer/marula-skills`, then `/plugin install marula-skills@marula-skills`), or copy this folder into your agent's skills directory. The [repo README](../../README.md#install) has the details.

## Keeping it current

Google revises this guidance several times a year. When `references/google-guidance.md` is more than about six months old, or after a core or spam update, re-check the sources it lists and update the rubric and the date. The skill itself prompts a browsing-capable agent to skim the sources when the date is stale.

## License

MIT
