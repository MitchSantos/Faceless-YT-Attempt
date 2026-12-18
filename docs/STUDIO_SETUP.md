# Setting up the Studio PC (cloud)

Goal: a Windows PC in the cloud that has Roblox Studio + OBS, where Claude can run `python -m tools.studio.drive
episode ...` by itself. You do this once (~1 hour); after that, episodes are filmed without you.

## 1. The cloud PC

Roblox Studio needs Windows or macOS with a GPU; it does not run on Linux servers. Any Windows cloud desktop with a
GPU works. Two sensible kinds (check current prices yourself, they change):

- **Shadow PC** (consumer cloud gaming PC, monthly plan, always the same machine with your files). Easiest.
- **AWS EC2 g4dn.xlarge / g5.xlarge with Windows** (pay per hour, stop it when idle; remember to stop it).

Ask for a display of **1440p or bigger**: the 9:16 picture is cut out of the middle of the Studio viewport, so a
taller viewport gives a sharper Short.

## 2. Install on it

1. **Roblox Studio**. Log in with the Roblox account for the channel. Open any baseplate and save it as
   `Cubopolis.rbxl`.
2. **The plugin**: in Studio, *Plugins* tab → *Plugins Folder*; copy `tools/studio/plugin/CubopolisBridge.server.lua`
   there; restart Studio. When it first talks to the bridge Studio asks to allow HTTP to `127.0.0.1`: **Allow**.
3. **OBS Studio** (free). One *Display Capture* (or *Window Capture* of Studio) source. *Settings → Output*:
   recording format mp4 or mkv, 60 fps. *Tools → WebSocket Server Settings*: enable, note the password.
   Set the password on the PC as a user environment variable `OBS_PASSWORD` (not in the repo, not in chat).
4. **Git, Python 3.11+, ffmpeg** (`winget install Git.Git Python.Python.3.12 Gyan.FFmpeg`), then in the repo:
   `pip install obsws-python numpy pillow`.
5. **Clone the repo** and check out the working branch.
6. **Claude desktop app** → Settings → Claude Code → **Remote Control**: add the repo folder. Leave the app running.
   From then on, a Claude cloud session can ask to attach that folder (you approve once on your phone) and drive
   Studio itself.

## 3. First run (Claude can do this once attached, you just watch)

```
python -m tools.studio.drive ping            # plugin answers → Studio is connected
python -m tools.studio.drive verify-anims    # are the R15 animation ids loadable
python -m tools.studio.drive episode episodes/pip-vs-bop-o-caminho/timeline.json --no-obs   # watch the take play
python -m tools.studio.drive episode episodes/pip-vs-bop-o-caminho/timeline.json            # record + finish
```

During a take, keep the Studio viewport visible and don't touch the mouse: OBS records the screen.

## 4. Make it look like the big channels (setup day, together)

- `series/studio_cast.json`: pick each character's catalog hair/accessories, face and clothing ids from the Roblox
  avatar shop (free items are fine). Until then they're plain avatars with block hair.
- `maps`: a Creator Store map per set (`{"asset_id": 123, "pivot": [0, 0, 0]}`), or keep the built-in fallback sets.
  The map needs open ground near its origin for the cast's marks.
