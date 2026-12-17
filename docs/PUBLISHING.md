# Publishing kit

The pipeline writes, renders and packages. **A person** watches, approves and publishes. Nothing goes public by itself.

```
render ──► pack (title, description, tags, cover; isolated reviewer) ──► YOU watch + approve ──► upload (PRIVATE) ──► YOU publish in Studio
```

## 1. Pack: automatic after each overnight render, or by hand

```
.venv\Scripts\python -m tools.publish.pack episodes\<slug>
```

This writes `episodes\<slug>\publish\`.

| File | What it is |
|---|---|
| `publish.md` | Read this. It has the title, alternatives for Test & Compare, the description to copy and paste, the tags, the reviewer's notes, and a check table. |
| `metadata.json` | Exactly what the upload sends. |
| `cover.png` | 1080x1920 still from the sharpest caption-free frame of the moment the writer picked. |
| `thumb.png` | 1280x720, for long-form and compilations. |

How the pack is made:
- A writer proposes 3 titles, a description, hashtags, tags, a cover moment and cover text.
- Hard gates block:
  - titles over 60 characters
  - game or brand names
  - engagement bait (not allowed on made-for-kids videos)
  - shouting
  - more than 3 hashtags
- A separate reviewer judges the package blind, in random order. It sees the script with real times and the cover at feed size.
  - Each critique must quote the exact text it criticises; critiques that quote nothing are thrown out.
  - A title whose promise isn't on screen in the first 3 seconds is a major problem.
  - A title that promises something the video never shows is fatal.
- Up to 2 rewrite rounds follow. `READY` means the script passed, the render passed, the gates passed and the reviewer has no blocking note.

## 2. Approve

```
.venv\Scripts\python -m tools.publish.approve episodes\<slug>
```

- It shows `publish.md`. You type `assisti e aprovo`, then your name.
- The approval is tied to the exact video and metadata through a fingerprint (sha256). Re-render, re-pack or edit the title, and the upload refuses until you approve again.
- If the pipeline did not mark the pack ready, the approval records that you overrode it.

## 3. Upload (always private)

```
.venv\Scripts\python -m tools.publish.upload episodes\<slug> --dry-run   # see exactly what will be sent
.venv\Scripts\python -m tools.publish.upload episodes\<slug>
```

Then open the Studio link it prints. Check the video, pick the Short's thumbnail frame (`cover.png` shows which moment works), and publish or schedule it.

### One-time Google setup (about 15 minutes)

1. At console.cloud.google.com, create a project. Name it anything, e.g. "cubopolis-uploader".
2. **APIs & Services → Library → YouTube Data API v3 → Enable.**
3. **OAuth consent screen:**
   - Choose External.
   - Add your own Google account as a **test user**.
   - Add the scopes `youtube.upload` and `youtube`.
4. **Credentials → Create credentials → OAuth client ID → Desktop app.** Download the JSON as `secrets\client_secret.json`. The `secrets\` folder is gitignored.
5. Install the upload packages: `.venv\Scripts\pip install google-api-python-client google-auth-oauthlib`.
6. On the first upload a browser window opens. Log in with the channel's account. The token is saved in `secrets\youtube_token.json`.

### Limits to know

- **Unverified API projects can only upload private videos.** YouTube keeps every upload from an unaudited project private. That matches our rule anyway: you publish in Studio. YouTube's API audit form removes the limit, but there's no need for it.
- **Quota:** each upload costs 1600 of the default 10,000 units a day, so at most about 6 uploads a day.
- **Test-mode tokens expire after 7 days** while the consent screen is in "Testing". If the upload asks you to log in again, that is why.
- **Custom thumbnails** need a phone-verified channel. Shorts ignore them in the feed: pick the frame in the YouTube app instead.

## Channel settings (`series/channel.json`)

| Setting | Default | Why |
|---|---|---|
| `made_for_kids` | **true** | 8–14 with cartoon characters is child-directed under YouTube's rules and COPPA. It turns off comments, the notification bell and personalised ads, so RPM is lower. Changing it is your decision. |
| `contains_synthetic_media` | false | Disclosure is required only for *realistic* altered or synthetic content. Turn it on if you ever use a real person's cloned voice or realistic footage. |
| `playlists` | empty | A series name or `default` maps to a playlist id, and uploads are added to it. |
| `category_id` | 1 | Film & Animation. |

## Policy notes for an automated channel

- **YPP "inauthentic content"** (it replaced "repetitious content" in July 2025): mass-produced, template-like videos can be demonetised. Our defences are original characters, a continuous story, real per-episode writing that passes review, and human approval of every upload. Keep it that way; don't raise volume by lowering the bar.
- Never use game or brand names in titles, tags or thumbnails. The gates block them, and that also keeps us clear of trademark and misleading-metadata strikes.
- After publishing, check *Stayed to watch* and average percentage viewed at 48 hours and 7 days, against the channel median. If people swipe away early, fix the next opening. If the click-through rate is low but people watch, test the title.

## Weekly long-form compilation

```
.venv\Scripts\python -m tools.longform.compile --since 2026-12-10        # this week's uploaded Shorts
.venv\Scripts\python -m tools.longform.compile --series "O poder do Pip" # a whole story series, parts 1..N
.venv\Scripts\python -m tools.longform.compile --episodes episodes\a episodes\b
```

- **Format:**
  - By default every episode is **re-rendered natively in 16:9**: same animation and cameras, with the frame widened. Close-ups keep their head room because the lens fits the height and zooms 1.3× for landscape.
  - On the 5090 that's roughly 30–60 minutes per episode at 48 samples. Segments are cached, so a re-run only renders what changed.
  - `--format pillarbox` reuses the vertical videos over a blurred background instead. It's instant but looks cheaper.
- **Structure:**
  1. A ~4-second **cold open**: the packager picks the strongest moment that doesn't spoil a twist, and the reviewer checks it.
  2. Each episode follows with a 1.6-second "PARTE N" card and a whoosh. Loudness is normalised to −14 LUFS.
  3. Chapters are generated: one per episode, the first at 0:00.
  4. There is no end card, because made-for-kids videos can't have end screens.
- **Packaging:** a separate writer and blind reviewer pair handles the title, description hook, tags, thumbnail text and teaser. It works like the Shorts kit, but the bar is "the promise appears in the first ~60 seconds" and descriptions must not spoil endings.
- **Inclusion:** only episodes you approved as Shorts go in, unless you pass `--allow-unapproved` for internal drafts.
- **Output:** `episodes\_long\<slug>\long.mp4` and `publish\`. Then run the same `tools.publish.approve` and `tools.publish.upload`. Long-form gets the custom `thumb.png`, uploads private, and goes to the `long` playlist if one is set in `series/channel.json`.
- **Why compilations are fine for YouTube monetisation (YPP):** reusing your *own* Shorts is not "reused content". The cold open, part cards and chapters make it a real edited long-form, not a stitched dump.
