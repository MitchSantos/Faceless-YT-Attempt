---
name: youtube-seo
description: Evidence-backed YouTube packaging and SEO for long-form videos and Shorts - titles, thumbnail text, descriptions, chapters, tags, hashtags, Shorts hooks, Test & Compare plans and a pre-publish audit - tuned separately for Browse/Home, Suggested, Search and the Shorts feed. Use when writing or reviewing YouTube titles, thumbnails, descriptions, chapters, tags, a publish pack or upload metadata, when planning a Short's hook, when auditing why a video is not getting impressions, or when the user asks for "YouTube SEO", "optimize my video", "better title/thumbnail", or invokes /youtube-seo.
---

# YouTube SEO and packaging

Rules here are split into **what YouTube officially says** and **what currently viral videos actually do**. Every claim is traced in `references/algorithm-and-viral-audit.md`. When the two disagree, this skill follows the evidence for the surface you are targeting, and says so.

## 0. The model to keep in your head

1. **Recommendations are pulled per viewer, not pushed per video.** Home and Suggested pick, for each viewer, the video they are most likely to click *and be satisfied by*. Satisfaction is measured by watch time, likes/dislikes, "Not interested", shares and **viewer surveys** (a model predicts survey answers for everyone).
2. **A click without a watch hurts.** YouTube has said since 2011 that clicks alone mislead; its ranking objective is closer to *expected watch time per impression* plus satisfaction. Test & Compare picks winners by **watch time share, not CTR**. So: maximise CTR *only* with packaging the video pays off fast.
3. **Search is the one text-matching surface.** It ranks on relevance (title, description, tags, video content vs. the query), engagement for that query, and quality (expertise, authority, trust).
4. **Assume each surface mostly feeds itself** (reported from YouTube staff, not in official docs): search success brings more search, Browse success more Browse. Decide the primary surface per video before writing anything.
5. **Shorts are shown to a seed audience first**, then widened or tapered on how many stay to watch (Studio: "Stayed to watch"). No official threshold exists.

## 1. Pick the target surface first

| Video type | Primary surface | Packaging bias |
|---|---|---|
| Story, documentary, essay, entertainment about a subject few people already search for | Browse + Suggested | Curiosity title, emotional thumbnail, hook-first description |
| Answer, tutorial, review, explainer of a known term, news about a known name | Search | Keyword-first title, keyword-rich description, noun chapters |
| Story about a famous person/event (both apply) | Browse + Search | **Hybrid** (§4): curiosity title that still contains the name, keyword in description sentence 1 |
| Short | Shorts feed | First-3-second hook; metadata is minor |

## 2. Browse/Home and Suggested (CTR × curiosity × retention)

**Title**
- Build a **curiosity gap around one concrete, true, specific fact**: a number, an impossible outcome, a contradiction ("survived 438 days", "an overdose equal to 200 coffees").
- 40–70 characters is the sweet spot so it is not cut on mobile (hard limit 100). Put the strongest words first.
- Write for someone who has **never heard of the subject**. Hits in the audit (`fern`, `Kurzgesagt`, `MrBallen`) often hid the keyword entirely; for story/documentary niches prefer the hybrid (§4) because it keeps search alive at no CTR cost.
- The video must pay off the title's promise inside the first 30–60 seconds. Clickbait that is not paid off lowers watch time per impression and survey scores, which is what ranking actually uses.
- No ALL CAPS sentences, no fake quotes, no misleading numbers. Every number must be sourced.

**Thumbnail**
- One focal subject (usually a face with a readable emotion, or one striking object), extreme contrast, no clutter.
- **0–4 words of text that complement, never repeat, the title** (audit: "This feels illegal.", "We tested it", "I have proof they're fake!"). Several top hits use no text at all; text is optional, repetition is a waste.
- Check legibility at **168 px wide** (mobile feed) and in dark mode.
- Title + thumbnail are one unit: title = the question, thumbnail = the emotion or stakes.

**First 30–60 seconds (retention is packaging too)**
- Open on the payoff of the thumbnail/title, then the stakes. No logo intro, no "before we begin", no sponsor before the hook.
- Re-hook at every structural boundary (chapter, story change): a new question or a number.

**Description for Browse**
- The first ~150 characters show in search and under the player: write them as **1–2 hook sentences that also name the subject** (person, event, place). Sponsor lines above the hook are common among big channels but cost search relevance; put them after the hook.

## 3. Search

- **Title:** the main query phrase in the first ~40 characters, in the words people actually type (check YouTube search autocomplete). Natural language, one phrase, no stuffing.
- **Description, first 150–200 characters:** restate the query naturally, plus 1–2 related terms (names, place, year). Official guidance: the first lines are what viewers see first, and keywords help search. (The 150–200 figure is an industry heuristic; YouTube publishes no number.)
- **Chapters:** manual timestamps, first at `0:00`, at least 3, each ≥ 10 s. Name them with **searchable nouns** ("The Draupner rogue wave", "Rescue off Brazil"), not teasers ("You won't believe this").
- **Captions:** upload an accurate caption file; the spoken words are part of "video content" relevance.
- **Tags (tiered, 5–15, low priority):** YouTube says tags play a "minimal role" and matter mainly for misspellings.
  1. Exact main query, 2. names/places/events in the video, 3. common misspellings and alternate spellings, 4. one or two broad category terms. Stop there.
- **Hashtags:** 1–3 relevant ones at the end of the description. YouTube shows up to 3 near the title ("most engaging", not necessarily the first three); more than 60 voids them all. No channel-name hashtag spam.
- **Freshness/news:** for a news-driven term, publish fast and put the term in the title; search for trending queries rewards being early and relevant.

## 4. The hybrid formula for story and documentary videos

The audit's best fit for narrative niches (`Fascinating Horror`, `Veritasium`, `Johnny Harris`):

```
Title:       [Curiosity hook with a sourced number]  +  [name or event, if it fits in ≤ 70 chars]
Thumbnail:   [Emotion/stakes image]  +  [0–4 words that add new info]
Desc line 1: [Hook sentence that names the person/event/place and the key number]
Desc line 2: [Second hook or the question the video answers]
Chapters:    [Searchable noun names]
Tags:        [Names, events, places, misspellings]  (5–15)
```

If the name cannot fit the title without killing the hook, leave it out of the title and put it in description sentence 1, the chapters and the tags.

## 5. Shorts feed

- **First 3 seconds decide distribution.** Open on the most visceral moment or the most surprising line, with hook text on screen. No intro, no "wait for it", no slow scene-setting.
- **Title:** one plain story sentence that states the twist or stakes, ideally with a number (audit: "Woman Donates A Kidney And Gets Fired", "He Was Wrongly Declared Brain Dead"). Under ~50 characters reads fully in the feed. An emotion emoji is optional.
- **Description and hashtags are minor.** The top Shorts in the audit had empty descriptions; hashtag-heavy Shorts were the weakest. Use one short line and at most 1–3 hashtags (`#shorts` is optional; vertical ≤ 3 min is classified as a Short anyway).
- **Loopability:** an ending that flows back into the start adds replays (replays now count as views; "engaged views" exclude loops).
- **Safe zones:** keep text out of the bottom ~20 % and the right-hand button column.
- **Drive long-form:** set the Short's **Related video** to the full video (needs advanced features; the linked video must be on your channel). End on an unanswered question that the long video answers.
- Judge a Short by "Stayed to watch" and average percentage viewed in Studio; there are no official targets, so compare against your own channel's median.

## 6. Testing

- Use **Test & Compare** (desktop Studio, advanced features) on up to 3 titles, thumbnails or pairs. It optimises **watch time share**, so it will not reward a clickbait variant that loses viewers.
- Test **one idea per variant** (different emotion, different number, text vs. no text), not tiny colour tweaks. Let it run to completion (up to ~2 weeks).
- Recommendations can revive a video months later; if a video under-performs, change the title/thumbnail rather than deleting it.

## 7. Pre-publish audit checklist

Run this on every upload and print the result as a pass/fail table.

**Packaging**
- [ ] Primary surface chosen (Browse / Search / hybrid / Shorts).
- [ ] Title ≤ 70 characters (hard limit 100), strongest words first, one concrete sourced fact.
- [ ] Title promise is paid off in the first 30–60 s of the video.
- [ ] Thumbnail: one focal subject, readable at 168 px, text ≤ 4 words and **not** a repeat of the title.
- [ ] Every number in title, thumbnail and Shorts titles is in the sources.

**Description**
- [ ] First ~150 characters: hook that names the subject (person/event/place) and the key number.
- [ ] No sponsor, links or boilerplate above the hook.
- [ ] Chapters: first `0:00`, ≥ 3, each ≥ 10 s, named with searchable nouns; times match the final cut.
- [ ] Sources/credits and any required disclosures are present.
- [ ] 1–3 relevant hashtags at the end (never > 60 in total).

**Search extras**
- [ ] Main query phrase appears in the title (search videos) or description sentence 1 (story videos).
- [ ] 5–15 tiered tags: query, names, misspellings, 1–2 broad terms. No tag over-stuffing.
- [ ] Accurate captions uploaded.

**Shorts**
- [ ] Hook in the first 3 s, on screen and spoken.
- [ ] Title is one story sentence with the stakes (~≤ 50 chars ideal).
- [ ] Text stays out of UI safe zones.
- [ ] Related video set to the long-form video (or noted as pending advanced features).

**After publishing (not a gate)**
- [ ] At 48 h and 7 days: impressions CTR, average view duration, retention dip in the first 30 s, traffic-source split. If CTR is low but retention is good, change packaging (Test & Compare); if CTR is good but retention drops at 0:30, fix the opening next time.

## 8. Output format

When asked to produce or update packaging, deliver:
1. The surface decision in one line.
2. Title (+ 2 alternatives, each with character count).
3. Thumbnail text and image brief.
4. Description (hook lines, body, chapters, sources, hashtags) in a copy-paste block.
5. Tags (tiered).
6. For each Short: title, first-3-second hook, one-line description, Related video.
7. The checklist table from §7, with any failure explained.

Never invent statistics, quotes or source URLs. If the evidence for a rule is a heuristic rather than an official statement, say so when you rely on it.
