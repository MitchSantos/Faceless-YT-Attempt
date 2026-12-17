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

## Principles
- **Original work only:** original characters and worlds, and no third-party assets, logos or brand names.
- **No yes-men:** every step is checked by isolated reviewers against real evidence.
- **Automate the bar, not just the volume:** platforms are demonetising mass-produced, template-like content. Quality gates come first.
- **Secrets never go in the repo** (it's public). Keys live in environment variables on the PC.
