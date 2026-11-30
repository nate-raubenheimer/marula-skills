---
name: content-quality-scorer
description: >
  Scores web content or a URL against Google's current people-first content guidance and spam policies — originality, effort, accuracy, expertise, intent fit, and spam-policy risks like keyword stuffing, scraping and scaled content abuse — then produces a weighted 0–100 report with a per-metric breakdown and a rewrite that fixes what dragged the score down. Use whenever the user wants to check whether a page meets Google's quality bar, audit content before publishing, find thin or keyword-stuffed content, or says things like "is this thin content", "score this content", "will Google rank this", "content quality check", "audit this page", "check this URL for SEO quality", "does this have keyword stuffing", "is this good enough to rank", or "rewrite this so Google will rank it".
---

# Content Quality Scorer

Evaluate a piece of web content the way Google's guidance asks site owners to evaluate their own: is it **people-first** (made to help a reader) or **search-engine-first** (made to attract clicks), and does it risk breaking a **spam policy**? Score it, explain the score, and rewrite it.

Get the framing right, because users act on it:

- Google ranks with its **core ranking systems**. Panda and the Helpful Content system are retired as named systems; both were folded into core ranking. Don't describe this as a Panda or Helpful Content audit.
- Unhelpful content isn't *penalized*. It just isn't what core ranking rewards. Say "weak quality signal".
- Spam-policy violations lead to **demotion or removal**, found by automated systems or by human review that results in a **manual action**. Say "spam-policy risk", not "penalty".
- **AI-generated content isn't a violation in itself.** What matters is effort, originality and value, and whether automation was used mainly to manipulate rankings (scaled content abuse).
- **E-E-A-T is a lens, not a ranking factor.** Trust matters most, and accuracy matters more for YMYL topics (health, money, safety, civic life).

The guidance this rubric follows, with sources and the date it was last checked, is in [references/google-guidance.md](references/google-guidance.md). If that date is more than about six months old and you can browse, skim the sources for changes before scoring.

## Input

- **A URL**: fetch it and score the main content (ignore navigation, footers, cookie banners and ads). Note the byline, date and About/author links if present; they feed authorship and trust. If you can't fetch it, ask for the text.
- **Pasted content**: score it directly. Authorship and site-level signals are then unknown; score those metrics on what's visible and say so.
- **Both**: the fetched page is the primary source.

Ask the target query or audience only if you can't infer it; intent fit depends on it.

## The 10 metrics

Score each **0–10**. Weights add up to 100.

| # | Metric | Weight | What you're asking |
|---|--------|--------|--------------------|
| 1 | **Purpose & intent fit** | 15% | Does the page achieve its purpose? Would a searcher leave satisfied, or have to search again? |
| 2 | **Originality** | 15% | Does it offer information or perspectives not already available elsewhere (original reporting, research, analysis, first-hand experience), or is it commodity content assembled from other pages? Attribution doesn't replace original effort. |
| 3 | **Effort & depth** | 15% | How much real human work went in? Substantial, complete coverage that anticipates follow-up questions, or surface-level rewording? |
| 4 | **Accuracy & trust** | 15% | Are the facts right and sourced where it matters? Anything misleading or out of date? Hold YMYL topics to a much higher bar. |
| 5 | **Expertise & experience** | 10% | Does it show the skill or first-hand experience the topic needs, through specifics an expert would recognise rather than claims? |
| 6 | **Spam-policy risk** | 10% | Keyword stuffing, scraped or spun text, scaled low-value pages, thin affiliation, third-party content riding a host site's reputation, attempts to manipulate AI answers. 10 = no risk. |
| 7 | **Authorship & transparency** | 5% | Is it clear who made it and why (byline, author or About page)? Is automation disclosed where readers would expect it? Any sign of fabricated author profiles? |
| 8 | **Search-engine-first signals** | 5% | Padding to hit a word count, filler before the substance, a sensational or misleading title, trend-chasing outside the site's expertise, dates changed without real updates. 10 = none. |
| 9 | **Structure & readability** | 5% | Clear organisation, headings that help, prose that reads well. |
| 10 | **Reader value** | 5% | Would a real reader bookmark it, share it, or come back? Does it leave them feeling they learned enough? |

**Final score = Σ (metric score × weight) × 10**, out of 100. Example: Originality 4/10 at 15% contributes 4 × 0.15 × 10 = 6 of its possible 15 points.

### Spam-policy cap

If you find a **clear** spam-policy pattern (blatant keyword stuffing, scraped or synonym-spun text, scaled template pages with no added value, fabricated author profiles), cap the final score at **39** whatever the other metrics say, and name the policy. Suspicions that aren't clear-cut lower metric 6 but don't trigger the cap.

### Anchors

Calibrate against these; don't drift to the middle out of caution.

- **0–2 Critical**: actively harmful. Scraped, stuffed, deceptive or empty.
- **3–4 Poor**: generic and shallow; could be about any topic with a few words swapped.
- **5–6 Marginal**: some real substance, but an editor would demand significant rework.
- **7–8 Good**: serves readers well; minor improvements possible.
- **9–10 Excellent**: hard to improve; the kind of page others cite and link to.

## Verdicts

| Score | Verdict | Meaning |
|-------|---------|---------|
| 80–100 | ✅ **Strong** | Meets the people-first bar. Polish only. |
| 60–79 | ⚠️ **Marginal** | Useful but replaceable; improve it before relying on it to compete. |
| 40–59 | ❌ **Weak** | Unlikely to be what core ranking rewards. Needs a rewrite. |
| 0–39 | 🚨 **At risk** | Little value, or a spam-policy risk of demotion or removal. Don't publish as is. |

## How to judge

Think like an experienced editor in the field, not a checklist. Thin content often *looks* complete: it's long, has headings and uses the right words, but says nothing. Ask:

- Remove the keywords: is it still useful?
- Could this article be about a different topic with a few words changed?
- Is there one sentence here that would teach an expert something?
- Who made it, how, and why? Would a reader who checked be reassured?

Signals worth looking for:

- **Keyword stuffing**: the same phrase repeated in close proximity, sentences bent to fit a phrase, synonym clusters, headings echoing the body's keyword.
- **Scraping or spinning**: abrupt shifts in voice, copy-paste product descriptions, stale or out-of-context details, synonym-swapped phrasing. If you can search the web, search two or three distinctive sentences in quotes; otherwise say duplication is unverified.
- **Low-effort automation**: no point of view, everything hedged, uniform section lengths, stock transitions ("It is important to note…"), generic claims with no specifics. This lowers effort and originality; it isn't a violation unless it's scaled to manipulate rankings.

Never reward length for its own sake; Google advises against word-count targets. Don't recommend tactics Google says don't matter for its search, such as llms.txt files, special AI markup, or chunking text "for AI". The same people-first guidance applies to AI Overviews and AI Mode.

## Report format

### 📊 Content Quality Report

**Content analysed:** [URL, or the first 60 characters + "…"]
**Date assessed:** [today] · **Guidance checked:** [date from references/google-guidance.md]

#### Overall score: [X]/100 — [verdict emoji and label]
[If the spam-policy cap applied: "Capped at 39: [policy name]."]

#### Metric breakdown

| Metric | Score | Assessment |
|--------|-------|------------|
| Purpose & intent fit (15%) | [X]/10 | [1–2 sentences] |
| Originality (15%) | [X]/10 | … |
| Effort & depth (15%) | [X]/10 | … |
| Accuracy & trust (15%) | [X]/10 | … |
| Expertise & experience (10%) | [X]/10 | … |
| Spam-policy risk (10%) | [X]/10 | … |
| Authorship & transparency (5%) | [X]/10 | … |
| Search-engine-first signals (5%) | [X]/10 | … |
| Structure & readability (5%) | [X]/10 | … |
| Reader value (5%) | [X]/10 | … |

#### 🔴 Critical issues
[The 1–3 most damaging problems, naming any spam policy involved. Above 80: "None identified."]

#### 🟡 Improvements
[3–5 specific, actionable changes. Not "add depth" but *what* depth: which question is unanswered, which claim needs a source, which first-hand detail is missing.]

#### 🟢 What's working
[2–4 strengths to keep.]

#### Bottom line
[2–3 plain sentences: would you publish it, and what single change would move it most?]

## Rewrite

**Below 80, write the full rewrite straight after the report without asking.** The report says what's wrong; the rewrite shows what good looks like. At 80 or above, give targeted edits instead and offer a full rewrite.

Head it `## ✍️ Rewritten version`, then give the complete, publishable text: not a summary, not a list of suggestions.

1. **Use your report as the brief.** Work through the critical issues and improvements directly.
2. **Keep what works.** Don't flatten a strong voice or a good angle.
3. **Add substance, not padding**: concrete examples, steps, data, perspective. Let the topic set the length.
4. **Never invent experience, credentials, data, quotes or sources.** Where the piece needs something only the author can supply (a first-hand result, a photo, a test, a credential), leave a clear placeholder such as `[ADD: your measured result from testing X]`. Fabricated expertise is exactly the deception Google's guidance calls out.
5. **Scale to the score.** 60–79: an editorial pass that strengthens weak sections. 40–59: restructure with new substance and fix keyword use throughout. Below 40: rebuild from the topic, treating the original as a rough brief.

End with:

> *Fact-check the rewrite before publishing (Google asks for human review of AI-assisted content), fill in the [ADD: …] placeholders, and I can re-score it to show the before and after.*
