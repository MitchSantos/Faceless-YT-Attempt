# Vision and roadmap (owner's notes)

These are the owner's notes, kept in the repo so they travel to the PC. Ideas are recorded here; they are not decisions until they're marked as such.

## The end goal
A group of **faceless content channels that run headless**: ideas, writing, review, animation, voice, editing, packaging, posting and analytics all happen without the owner. A human approval step stays in place until the quality is proven. After that the owner only looks at the dashboard.

## Order of work
1. **Now: the kids channel (Cubópolis).** Get it fully automated and running: Shorts first, then a weekly long format.
2. **Next: more channels** reuse the same engine (writer, isolated reviewers, renderer, voices, publisher). Each channel gets its own bible, prompts and reviewers.
3. **Then: more platforms and one hub.**

## Kids channel: decisions and open questions
- **Decided:**
  - Brazilian Portuguese
  - an original blocky "game look" (as close to the genre as possible without copying any real game's assets or brand)
  - narrated story Shorts
  - ElevenLabs voices (narrator: Bane)
  - reviewers that are isolated and not yes-men
- **Open:** the **long format**. The owner is leaning towards a *recurring story* but hasn't chosen which one. Don't write story details for it until we revisit.
  - The research on the leading channels is done (`docs/RESEARCH_NICHE.md`). The options it supports are: 15–35 min compilations (the niche standard), a recurring original 10–15 min episode (biggest per-video views, more work), or a hybrid (a story arc as Shorts during the week plus a long episode at the weekend).
- **Ongoing:** keep pushing the look and writing **away from "AI-made"**. The current renders are a good base; keep developing them.

## Channel ideas (not started)
| Channel | Audience | Notes |
|---|---|---|
| **Horror stories** | Teens and adults, maybe older kids | "Not so serious, but scary enough": spooky and fun rather than gory. Could be a kid-safe version plus an older one. |
| **Fun explainers** | General | Teaching how things work with animation, e.g. basic architecture concepts animated step by step. Short stories or information delivered in an entertaining way. |
| More niches | ? | Same family: short stories or fun information sharing. |

## Platforms
- YouTube (Shorts and long-form) first, then **TikTok** and **Instagram Reels** (and others) for every channel.
- Each platform needs its own upload path, format rules (length, captions, safe zones, music rights) and policy checks (made-for-kids and child-safety rules differ per platform).

## The hub (to build later)
One dashboard across every channel and platform:
- Analytics in one place: views, retention / "stayed to watch", followers, revenue.
- What's scheduled, what's waiting for approval, and what failed.
- Feedback flows back into the writers: which hooks, premises and lengths actually work for each channel.
- Possible sources: YouTube Analytics API, TikTok and Instagram APIs, or exports where an API isn't available.

## The network plan (owner's goal, Dec 2026)
**Picture:** several niches (kids, horror, science/explainers, more), each on YouTube, TikTok, Instagram and Facebook, in several languages, all running headless, with **one hub** where the owner checks everything and decides what to improve.

### What can and can't be automated
| Step | Automatable? | How |
|---|---|---|
| Creating accounts and channels | **No (and shouldn't be).** Every platform forbids bot-created accounts. They need phone/SMS checks and CAPTCHAs, and getting caught can ban the whole network. | Do it by hand, about 5 minutes each. YouTube: **one Google account can own many channels** (Brand Accounts), created in a minute from the phone. Meta: **one Business Portfolio** (Meta Business Suite) holds every Facebook Page and Instagram account. |
| Everything about a channel *after* it exists | Yes | A **channel kit** we generate: names and handles to choose from, bios and descriptions in each language, avatar and banner rendered by our pipeline, playlists, first-week schedule. The owner pastes; nothing to invent. |
| Posting | Yes, after one authorisation per platform | YouTube Data API (done, private until our API project is audited). **Instagram and Facebook** through the Graph API: one Meta app plus a Business Portfolio token can post Reels to all of the owner's Pages and Instagram accounts; working only on your own accounts doesn't need app review. **TikTok** Content Posting API: until the app passes TikTok's audit, posts are private, the same idea as YouTube. Or a connector (below). |
| Analytics | Yes | YouTube Analytics API, Instagram/Facebook insights, the TikTok API, or one aggregator connector. Pulled daily into the hub. |
| Deciding what to make next | Partly | A "niche scout" finds outliers (small channels with big views) and new topics. Performance per premise, hook and length feeds back into the writers. The owner sets the direction. |

### Connectors (found in the claude.ai directory; none installed yet)
- **Windsor.ai for Social Media**: *analyses and posts* organic content across Instagram, Facebook, TikTok and YouTube. A candidate both for posting and for the hub's data source.
- **Windsor.ai** and **Supermetrics**: analytics from all platforms in one place (hub data).
- **vidIQ**: YouTube/Instagram/TikTok research: outliers, trending videos, keyword research, channel stats. Fits the niche scout.
- **Zapier**: generic glue (for example, "new video in folder" → post to platform X).
- Check the costs and terms of each before relying on it. The official APIs are free but need one-time setup per platform.

### Languages
- **YouTube: one channel per niche, many languages.** Use translated titles (built) plus **dubbed audio tracks** on the same video. That's what the Brazilian channels leading the kids niche do. It keeps all views, subscribers and algorithm momentum on one channel instead of splitting them across 3.
- **TikTok, Instagram, Facebook:** these lack YouTube's multi-audio. Start with one account per niche in the biggest language for that platform, and add language accounts once a niche proves itself.
- **Order:** Portuguese (home market, the strongest creators in this niche) and English (the biggest market) first, then Spanish (all of Latin America). Asian languages later, and only with native-quality voices and cultural review; a bad dub looks more "AI" than anything.

### The account count stays manageable
3 niches × (1 multi-language YouTube channel + TikTok + Instagram + Facebook) = **12 accounts**, not 36. The hub shows them as 3 rows (one per niche) with platform and language breakdowns, plus alerts ("horror/TikTok views dropped 40% this week").

### Order of work
1. Kids channel on YouTube until Shorts reliably pass every gate. **(now)**
2. Automate upload, then a daily scheduled run.
3. The hub v1: a YouTube Analytics daily snapshot, plus feedback to the writers.
4. Kids on TikTok, Instagram and Facebook (same videos, platform-specific packaging).
5. A second niche (horror-lite?), reusing the engine with its own bible, reviewers and look.
6. The niche scout, then more niches and languages.

### Why the owner's music channels faded (likely, from the research)
A strong start followed by a decline is the classic pattern: YouTube tests each upload on a small seed audience and widens only if people stay watching. A saturated niche with interchangeable uploads loses that test. The defences are the same as here: a distinct identity, strong hooks and packaging, steady posting, and reading retention data to fix the next video.

## Principles
- **Original work only:** original characters and worlds, and no third-party assets, logos or brand names.
- **No yes-men:** every step is checked by isolated reviewers against real evidence.
- **Automate the bar, not just the volume:** platforms are demonetising mass-produced, template-like content. Quality gates come first.
- **Secrets never go in the repo** (it's public). Keys live in environment variables on the PC.
