# Founders Genie: overview film

A 40.7 s motion-design overview of [Founders Genie](https://www.linkedin.com/company/founders-genie) (startup advisory, Gurgaon): who they are, how the 1:1 model works and the six areas they help with. Built as a deterministic HTML page (every frame a pure function of time) and rendered frame by frame in headless Chromium.

| File | What |
| --- | --- |
| `final/founders-genie-overview-9x16-v2.mp4` | master, 1080x1920, 30 fps, music bed + SFX, -14 LUFS |
| `final/founders-genie-overview-9x16-v2-nomusic.mp4` | SFX only (add an in-app or licensed track) |
| `final/founders-genie-overview-9x16-v2-preview.mp4` | light 720p copy for WhatsApp |
| `final/founders-genie-overview-cover-9x16.jpg` | cover frame |
| `NOTE.md` | idea, beats, real vs illustrative, QA numbers |
| `edit/brief.md`, `edit/brand/brand-sheet.md`, `edit/storyboard.md` | brief, brand sheet, idea and beat sheet |
| `edit/brand/mark.svg` | the logo mark rebuilt from the screenshot (placeholder) |
| `html/index.html` | the film. All timings are in the `T` table at the top |
| `tools/sound.py` | music bed synthesis + SFX placement, writes `edit/cues.json` |
| `tools/export.sh` | render (4 parallel parts) → sound → loudness → mux |
| `tools/stills.cjs` | render pinned frames to PNG for checking |

## Rebuild

```bash
bash tools/export.sh <folder with the CC0 sfx kit> v3      # -> final/founders-genie-overview-9x16-v3*.mp4
node tools/stills.cjs preview/stills 0,300,700 0.5         # quick stills
```
Needs Node with Playwright + Chromium, ffmpeg, Python 3 with numpy and scipy. Fonts (Poppins, Instrument Serif, both OFL) are in `html/fonts/`.

To change copy, edit the strings in `html/index.html`. To retime, edit `T` (and the matching frames in `tools/sound.py` `CUES`).
