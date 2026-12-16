# Evidence: YouTube ranking mechanics and a viral-video audit

All sources were checked in **December 2026**. Labels:
- **[Official]**: a YouTube Help Center page, YouTube blog post or Google research paper that was loaded and read.
- **[Interview]**: a YouTube employee's own words, reported by a third-party write-up (the original video was not watched).
- **[Heuristic]**: an industry or creator figure that YouTube has not confirmed. Use it as a starting point, not a rule.

Re-check quotes against the live pages before you rely on them word for word. YouTube edits its Help Center often.

---

## Part 1: How ranking works, by surface

### Search
| # | Finding | Label | Source |
|---|---|---|---|
| S1 | Search ranks on **relevance, engagement and quality**, and how much each counts depends on the query. | Official | https://support.google.com/youtube/answer/16090438 |
| S2 | Relevance means "how well the title, tags, description, and video content match your search query." | Official | same |
| S3 | "Engagement signals are a valuable way to determine relevance", for example how long people watch a video after searching for that query. | Official | same |
| S4 | Quality means channels that "demonstrate expertise, authoritativeness, and trustworthiness" on the topic. | Official | same |
| S5 | Results are personalized from search and watch history. | Official | same |

### Home / Browse
| # | Finding | Label | Source |
|---|---|---|---|
| B1 | "The homepage is primarily a personalized surface." Its signals are watch and search history, subscriptions, likes, dislikes, "Not interested", "Don't recommend channel" and **satisfaction surveys** ("helps the system understand satisfaction, not just watch time"). | Official | https://support.google.com/youtube/answer/16089387 |
| B2 | Clicks alone mislead: "clicking on a video doesn't mean you actually watched it" (learned in 2011). Only videos rated 4–5 stars in surveys count as "valued watchtime", and a model predicts survey answers for everyone. Viewers are more satisfied by videos they share or like. | Official | https://blog.youtube/inside-youtube/on-youtubes-recommendation-system/ (2021) |
| B3 | The recommendations overview names likes, dislikes, subscriptions, feedback and satisfaction surveys, and says channel reputation and quality are considered. | Official | https://www.youtube.com/howyoutubeworks/product-features/recommendations/ |
| B4 | Recommendations are "pulled for each viewer"; "Each viewer gets a different ranking". New uploads reach people "who've never watched the channel before". The first hour does not decide everything. "No metric on its own is a good indicator of value." Subscribers click roughly 10% or less of uploads. | Interview (Todd Beaupré, YouTube, Sep 2026) | https://ppc.land/subscribers-skip-90-of-uploads-in-their-feed-youtube-director-says/ |
| B5 | The system learns "from other viewers like you"; it is "pulling" rather than "pushing"; old videos can become "relevant again" months later. | Interview (Beaupré, Jan 2025) | https://www.searchenginejournal.com/how-youtubes-recommendation-system-works-in-2025/538379/ |
| B6 | "The algorithm follows the audience": serve the audience you have, and use the Audience tab. | Interview (René Ritchie, YouTube, 2024) | https://www.tubefilter.com/2024/08/26/rene-ritchie-shorts-creator-faqs/ |
| B7 | Doing well in one traffic source mostly brings more traffic from that same source (search → search, Home → Home). | Interview, seen only in secondary summaries | (unverified, so it is a working assumption) |

### Suggested / Up next
| # | Finding | Label | Source |
|---|---|---|---|
| U1 | Up next uses "the video you're currently watching as the main signal", plus watch history and current topic trends. | Official | https://support.google.com/youtube/answer/16089387 |
| U2 | The ranking objective is "a simple function of expected watch time per impression". "Ranking by click-through rate often promotes deceptive videos that the user does not complete ('clickbait')". Users prefer fresh content "though not at the expense of relevance". A video shown repeatedly to a user who never clicks it is demoted. | Official (2016 paper; the system has changed since) | https://research.google.com/pubs/archive/45530.pdf |
| U3 | The next-video ranker balances several engagement and satisfaction objectives and corrects for position bias. | Official (2019 paper, abstract) | https://research.google/pubs/recommending-what-video-to-watch-next-a-multitask-ranking-system/ |

### Shorts
| # | Finding | Label | Source |
|---|---|---|---|
| H1 | Since 31 Mar 2025 a Shorts view counts each start or replay. The older metric, now called **"Engaged views"**, still decides YPP eligibility. Shorts can be up to 3 minutes long. | Official | https://support.google.com/youtube/answer/10059070 |
| H2 | Since 24 Aug 2026 the first-frame view count applies to all formats. CTR, average view duration (AVD) and retention still use engaged views. Recommendations are unchanged. | Official | https://blog.youtube/inside-youtube/engaged-views-youtube-explained/ |
| H3 | Studio's swipe metric is **"Stayed to watch"**: "the percentage of times viewers stayed to watch past the initial seconds of a Short" (formerly "Viewed vs. swiped away"). | Official | https://support.google.com/youtube/answer/12220281 |
| H4 | Each Short goes first to a **seed audience**; it then "may get a lot more traffic or it may taper off". No threshold is published. | Interview (Todd Sherman, YouTube Shorts, 2023) | https://techcrunch.com/2023/08/25/youtube-demystifies-the-shorts-algorithm-views-and-answers-other-creator-questions/ |
| H5 | A Short can link to a **Related video** from the same channel. This needs advanced feature access. | Official | https://support.google.com/youtube/answer/14075157 |
| H6 | "Stayed to watch" targets of 70–80% and swipe-away under 30% come from creators. | Heuristic | https://1of10.com/blog/youtube-shorts-analytics/ , https://contentmatch.io/youtube-shorts-algorithm-viewed-vs-swiped-ratio-2026/ |

### Metadata
| # | Finding | Label | Source |
|---|---|---|---|
| M1 | Titles are limited to 100 characters, descriptions to 5,000. | Official | https://support.google.com/youtube/answer/57404 |
| M2 | Tags "play a minimal role in your video's discovery"; they mostly help with misspellings. "Your video's title, thumbnail, and description are more important." | Official | https://support.google.com/youtube/answer/146402 |
| M3 | Use "the first few lines of your description" to describe the video, because viewers see them first. Keywords help search. | Official | https://support.google.com/youtube/answer/12948449 |
| M4 | Up to 3 hashtags, chosen as "most engaging", show by the title. More than 60 hashtags means all of them are ignored. | Official | https://support.google.com/youtube/answer/6390658 |
| M5 | Chapter rules: the first timestamp is `00:00`, at least 3 in ascending order, each at least 10 s. Manual chapters override auto chapters. | Official | https://support.google.com/youtube/answer/9884579 |
| M6 | A "150–200 characters above the fold" figure is an industry convention; YouTube gives no number. | Heuristic | vidIQ, HubSpot and similar guides |
| M7 | CTR "good" figures (4–10%) are third-party benchmarks. | Heuristic | https://air.io/en/trending/youtube-algorithm-in-2026-month-by-month-changes-that-affect-your-views , https://gyre.pro/blog/the-youtube-algorithm-how-it-works-in-2026 |

### Testing
| # | Finding | Label | Source |
|---|---|---|---|
| T1 | Test & Compare tests up to 3 titles, thumbnails or pairs and picks the one "with the highest watch time". "We optimize tests for overall watch time over other metrics, like click-through-rate." Tests take up to about two weeks. | Official | https://support.google.com/youtube/answer/16391400 |

---

## Part 2: Viral-video audit (published 1 Nov – 8 Dec 2026, counted 8 Dec 2026)

**Method.** Exact titles, descriptions, chapters, hidden tags, view counts and dates came from each channel's RSS feed and the watch-page player data. Thumbnails were downloaded and looked at. The first 3 seconds of the Shorts could not be checked. View counts are a snapshot and will have changed.

### Long-form
| Video | Published / views / length | Title (characters, pattern) | Start of the description | Chapters | Tags | Thumbnail text |
|---|---|---|---|---|---|---|
| Veritasium, https://youtu.be/KfODG5REyss | 4 Nov / 24.4M / 65:55 | "I finally saw quantum physics with my own eyes... (It's spookier than I expected)" (81, first-person curiosity, keyword hidden) | Hook, then a sponsor | Searchable nouns | 31 | "This feels illegal." |
| Veritasium, https://youtu.be/WbM7GP7QoEM | 25 Nov / 13.3M / 28:04 | "Are Rogue Waves Real?" (21, question, keyword shown) | Hook question, then a sponsor | Searchable nouns | 5 | "We tested it" |
| Kurzgesagt, https://youtu.be/_Jm620Z6wyo | 3 Dec / 7.4M / 6:26 | "This AI Company Has No Shame" (28, statement, name hidden) | Hook question | None | 35 (misspellings of the channel name) | "100% AI" |
| Kurzgesagt, https://youtu.be/fEjvSbI_PT4 | 10 Nov / 7.1M / 14:00 | "Dying Is Complicated" (20) | Sponsor first | None | 35 | "THIS IS DEATH" |
| Kurzgesagt, https://youtu.be/or7HNFrK3Lg | 1 Dec / 7.0M / 14:00 | "Something Is Very Wrong Inside Neptune" (38, curiosity, keyword last) | Sponsor first | None | 35 | n/a |
| fern, https://youtu.be/oc8G53Tbsvs | 6 Nov / 7.0M / 48:10 | "How the Internet Exposed a $10,000,000 Scam" (43, number + curiosity, topic hidden) | Sponsor, then the hook | None | 0 | Screenshot of a comment: "I have proof they're fake!" |
| fern, https://youtu.be/JaAn-rwwG6w | 12 Nov / 5.6M / 51:30 | "The Scariest Movement in America" (32, superlative, name hidden) | Sponsor first | None | 0 | No text |
| fern, https://youtu.be/vAis3lOIwf8 | 2 Dec / 4.5M / 25:27 | "The Hunt for the Dark Web's Worst Criminals" (43) | Sponsor first | None | 0 | n/a |
| Moon, https://youtu.be/0fC1uf1vYuA | 7 Nov / 3.3M / 18:28 | "Why Dying Civilisations Always Turn To Degeneracy" (49, provocative "why") | Sponsor line only | None | 0 | No text |
| Johnny Harris, https://youtu.be/20CgG5pUv9Q | 7 Nov / 3.1M / 41:27 | "How One River Built Egypt" (25, "how", place named) | Keyword-rich summary | Mixed nouns | 40 | Series label |
| MrBallen, https://youtu.be/CgiM1AyGwgI | 21 Nov / 1.9M / 29:42 | "Always open your fan mail" (25, curiosity, every name hidden) | Promo, then teaser chapters | Teaser phrases | 29 | "Horrifying find" |
| Wendover, https://youtu.be/Fz9vY4DVCQ8 | 6 Nov / 1.3M / 20:02 | "Why There Are So Many Different Hotel Brands" (44, keyword-led) | Sponsor + links | Auto-generated nouns | 0 | n/a |
| Fascinating Horror, https://youtu.be/senVBMu1lUI | 3 Nov / 818K / 11:14 | "An Overdose Equivalent To Two Hundred Coffees \| Fascinating Horror" (65, odd-fact curiosity) | Story summary with keywords | Searchable nouns | Many | "Two Hundred Cups Of Coffee" |

**Same-channel contrasts:**
- Fascinating Horror: "Why Did The 'Death Valley Germans' Abandon Their Car?" (curiosity, case name kept) got 577K. The keyword-first "The Kempsey And Grafton Bus Crashes" got 398K.
- Real Stories: "Ariana Grande and the Manchester Arena Bombing As It Happened" (61 characters) has the most keyword-stuffed packaging in the set, with 7 hashtags, 12 tags and no thumbnail text. It got about 111K, the lowest in the set.

### Shorts
| Short | Published / views / length | Title (characters) | Description |
|---|---|---|---|
| Zack D. Films, https://youtube.com/shorts/1iKJElCong0 | 5 Dec / 8.8M / 30 s | "Rescued Dog Gets New Front Legs 😥" (33) | Empty |
| Zack D. Films, https://youtube.com/shorts/v0iSrGWmJ3M | 7 Dec / 4.7M / 44 s | "Why We Stay When We Should Leave 😢" (34) | Empty |
| Zack D. Films, https://youtube.com/shorts/7MJxHk4iv5E | 7 Dec / 2.7M / 68 s | "The Voice On The Line 😨 (murder mystery)" (40) | Empty |
| Zack D. Films, https://youtube.com/shorts/QjFtFGmUUDI | 6 Dec / 2.7M / 53 s | "Woman Donates A Kidney And Gets Fired 😣" (39) | Empty |
| Zack D. Films, https://youtube.com/shorts/j4-TjOXh9mU | 7 Dec / 1.6M / 35 s | "He Was Wrongly Declared Brain Dead 😱" (36) | Empty |
| Veritasium, https://youtube.com/shorts/rL0qEmTRI-I | 6 Nov / 2.1M / 86 s | "Why do deserts get cold at night?" (33) | One line, no hashtags |
| Veritasium, https://youtube.com/shorts/2QSkkhbl3v4 | 11 Nov / 1.8M / 89 s | "Why you can't trust a test that's 99% accurate" (46) | One line, no hashtags |
| Kurzgesagt, https://youtube.com/shorts/_ak28Nr7JAU | 7 Dec / 646K / 74 s | "Could You Have Two Hearts?" (26) | Hook + 6 hashtags |

No Short in the set has tags. The Zack D. Films thumbnails show big word-by-word captions burned into the middle of the frame.

---

## Part 3: Textbook SEO vs. what the hits actually did

**Where the hits followed textbook SEO**
- Searchable noun chapters: Veritasium, Johnny Harris, Fascinating Horror.
- A keyword-rich first line in the description: Johnny Harris, Fascinating Horror.
- The keyword in the title for topics people already search for: "Are Rogue Waves Real?", "Why There Are So Many Different Hotel Brands".

**Where they broke it**
1. **The title hides the keyword.** The largest story and documentary hits (fern's Pokémon-card scam and New Apostolic Reformation videos, Kurzgesagt's AI company, MrBallen's fan mail) never name their subject.
2. **A sponsor comes before the hook in the description.** This applies to most of the top 10. Moon's whole description is one sponsor line.
3. **Most of the biggest hits have no chapters**: fern, Kurzgesagt and Moon.
4. **Tags are left empty or used for brand misspellings**: fern, Moon and Wendover have 0, which fits M2.
5. **Thumbnail text adds to the title rather than repeating it**, or there is no text at all.
6. **The top Shorts carry almost no metadata.** The 8.8M Short has an empty description, and the Shorts heavy with hashtags were the weakest.

**Why this works (inference: traffic-source splits are not public)**
- Millions of views within 30 days come mostly from Home, Suggested and the Shorts feed, not Search.
- Those surfaces pull a video for a viewer when the model predicts a click *and* satisfaction (B1–B4, U2). A curiosity title plus a complementary thumbnail gives a viewer who has never heard of the subject a reason to click. A keyword helps only people who already search for it.
- What made the hits safe rather than clickbait is that each one pays off its promise: the ranking objective and Test & Compare both reward watch time, not raw CTR (U2, T1).
- The textbook steps the hits skipped (chapters, tags, a keyword-first description) cost nothing in clicks. Skipping them just gave up long-tail Search traffic. The hybrid approach (curiosity title, name in the first description line, noun chapters) keeps both, which is why the skill recommends it for story niches.

**Limits of this audit:** it covers 13 long-form videos and 8 Shorts from mostly large, established channels, with a view-count snapshot and no access to traffic sources or CTR. Small channels have a weaker subscriber base for Home to build on, so for them the Search half of the hybrid matters more. Repeat the audit every few months; the date range and method above are enough to reproduce it.
