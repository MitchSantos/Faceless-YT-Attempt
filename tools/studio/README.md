# tools/studio: Cubópolis episodes filmed in Roblox Studio, with no hand animation

Our pipeline still writes the script, voices, captions, SFX, music and runs the test viewers. Studio only makes the
picture: real Roblox avatars on a real (or built) map, acted and filmed by code.

```
timeline.json ──package.py──▶ studio_package.json ──drive.py──▶ Studio (plugin installs runtime + package, Play)
                                                          │            │ OBS records the screen
                                                          ▼            ▼
                                        post.py: find sync card → crop/trim → frames → assemble.py → Short.mp4
```

| file | what |
|---|---|
| `package.py` | timeline → package: cast + looks, start spots, every act on a clock (pop victims, flinches, get-ups, talk), every shot with who MUST be in frame |
| `runtime/*.luau` | runs inside Studio. `Set` (fallback sets), `Cast` (R15 avatars + Bop), `Acts` (every action), `Fx`, `Runner.server` (fires acts on a shared clock, ends the test), `Camera.client` (frames each shot, 9:16 sync cards) |
| `plugin/CubopolisBridge.server.lua` | Studio plugin: long-polls `bridge.py` on 127.0.0.1:44800 and installs/plays/reports |
| `bridge.py` | the local HTTP server the plugin polls |
| `obs.py` | start/stop OBS recording over obs-websocket |
| `post.py` | recording → finished Short (sync via the magenta card, end via the green card) |
| `drive.py` | the CLI: `ping`, `verify-anims`, `run`, `install`, `episode` |

`python -m tools.studio.drive episode episodes/<slug>/timeline.json` films and finishes an episode in one go.
Setup on the cloud PC: [docs/STUDIO_SETUP.md](../../docs/STUDIO_SETUP.md).
Things to fill on setup day: `series/studio_cast.json` (catalog accessory/face/clothing ids per character, map ids),
then `drive verify-anims`.
