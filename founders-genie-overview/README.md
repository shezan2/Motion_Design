# Founders Genie: overview film

A 40.7 s motion-design overview of [Founders Genie](https://www.linkedin.com/company/founders-genie) (startup advisory, Gurgaon): who they are, how the 1:1 model works and the six areas they help with. Built as a deterministic HTML page (every frame a pure function of time) and rendered frame by frame in headless Chromium.

| File | What |
| --- | --- |
| `final/founders-genie-overview-9x16-v3-vo.mp4` | **voiced cut** (Hope, ElevenLabs), voice + SFX, no music, 46.0 s, retimed to the voice |
| `final/founders-genie-overview-9x16.srt` | captions for the voiced cut |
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
bash tools/export.sh <folder with the CC0 sfx kit> v4 edit/vo/hope-take1.mp3   # voiced, no music -> final/*-v4-vo.mp4 + .srt
node tools/stills.cjs preview/stills 0,300,700 0.5         # quick stills
```
Needs Node with Playwright + Chromium, ffmpeg, Python 3 with numpy and scipy. Fonts (Poppins, Instrument Serif, both OFL) are in `html/fonts/`.

To change copy, edit the strings in `html/index.html`. To retime, edit `T` in `html/index.html` and the same `T` in `tools/sound.py`; voice lines are placed by the `VO` table there.

Note: the v2 files (music, 40.7 s) were rendered from the earlier timing; the current code builds the 46.0 s voiced timing.
