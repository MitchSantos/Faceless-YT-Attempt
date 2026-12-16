# youtube-seo: an evidence-backed YouTube SEO skill for Claude

A [Claude Code](https://claude.com/claude-code) / Agent Skills skill that writes and audits YouTube packaging: titles, thumbnail text, descriptions, chapters, tags, hashtags, Shorts hooks and Test & Compare plans. It does this separately for each place a viewer can find a video: **Browse/Home, Suggested, Search and the Shorts feed**.

## What makes it different

Most YouTube SEO advice is a mix of official guidance and folklore, such as "stuff 30 tags" or "keyword first, always". This skill keeps the two apart:

- **Rules carry evidence labels.** Each rule traces back to an official YouTube Help page, YouTube blog post, Google research paper, a YouTube staff interview, or a heuristic marked as one. See [`references/algorithm-and-viral-audit.md`](references/algorithm-and-viral-audit.md).
- **The rules were checked against real recent hits.** A December 2026 audit covered 13 long-form videos and 8 Shorts that went viral in the previous 30 days. For each one it recorded the exact title, the opening lines of the description, the chapters, hidden tags and thumbnail text. It then compared those against textbook SEO. Some findings:
  - The biggest story and documentary hits often **hide the keyword** in the title.
  - They often **skip tags and chapters**.
  - The top Shorts had **empty descriptions**.
  - The skill explains why: Browse and Suggested rank on predicted click plus satisfaction, not on matching text.
- **It decides which surface to target first.** Story videos, search answers and Shorts get different packaging. A hybrid formula keeps curiosity titles while still collecting long-tail search traffic.
- **It is built around watch time, not CTR alone.** YouTube's own Test & Compare picks winners by watch time, and its 2016 ranking paper warns that ranking on CTR promotes clickbait. The skill only pushes CTR when the opening of the video pays off the promise.
- **It ends with a pre-publish audit checklist** that prints as a pass/fail table.

## Install

Clone the repo into a skills folder.

**Global** (every project):
```bash
git clone https://github.com/ISpEedTEST/youtube-seo-skill ~/.claude/skills/youtube-seo
```

**Per project** (only this repo):
```bash
git clone https://github.com/ISpEedTEST/youtube-seo-skill .claude/skills/youtube-seo
```

On Windows PowerShell, use `$HOME\.claude\skills\youtube-seo`. Claude Code finds the skill from its `SKILL.md` frontmatter. Restart the session, or start a new one, after installing.

## Usage

The skill starts automatically when you ask for YouTube titles, thumbnails, descriptions, chapters, tags or an upload audit. You can also call it directly with `/youtube-seo`.

```text
/youtube-seo Write packaging for my 12-minute documentary about the 1977 Tenerife airport disaster. Script is in script.md.

Audit this upload's metadata before I publish: <paste title, description, tags>

My video has 2.1% CTR and 55% retention at 0:30. What should I change?

Give me 3 Shorts titles and first-3-second hooks for these clips: ...

Plan a Test & Compare run for this video's thumbnails.
```

The output contains:
- which surface to target;
- a title with alternatives and character counts;
- thumbnail text and an image brief;
- a copy-paste description with chapters;
- tiered tags;
- Shorts hooks;
- the checklist table.

## Repository layout

```
youtube-seo-skill/
├── SKILL.md                                   # the skill: rules + checklist
├── references/
│   └── algorithm-and-viral-audit.md           # sources, quotes, audit data
├── README.md
└── LICENSE                                    # MIT
```

## Keeping it current

YouTube changes its systems and Help pages often. The audit in `references/` lists its date range and method so you can repeat it. When you update a rule, update its evidence row at the same time.

## Disclaimer

This project is not affiliated with or endorsed by YouTube or Google. Figures labelled "heuristic" are not official. Channel and video names in the audit are cited only as public examples.

## License

[MIT](LICENSE)
