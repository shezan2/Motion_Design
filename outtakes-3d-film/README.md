# Outtakes 3D brand film: "Stories told through frames"

A 30-second brand film for **Outtakes** ([outtakes.sg](https://outtakes.sg)), aimed at clients who want a sports photographer. It is rendered in **Blender 5.3 (Cycles)** and uses no website or app interface.

- **Formats:** 1080×1920 master for Reels, TikTok and Shorts, and a separate 1920×1080 cut. Both are 30 fps and exactly 30.0 s.
- **Sound:** sound effects only, synthesised locally. Shutter clicks set the rhythm, with floodlight clunks, whooshes, an iris ratchet and a low hit for the logo.
- **Copy:**
  - From the live site (captured 4 Dec 2026): "Every sideline shot starts with a search", "Grand or private" and "Stories told through frames".
  - New: "The game happens once".
  - CTA: "Find a photographer at outtakes.sg".
- **Brand:**
  - Accent green #94FF83, sampled from the site's CSS.
  - The badge's green #AFFC92, taken from the logo.
  - Type is the site's own: Barlow Condensed Black Italic for display, Archivo for body text.
  - The badge is cut from the logo itself, not redrawn.

## The film

The circle carries the whole film: floodlight, then lens, then aperture, then the centre circle, then the badge.

| Time | Beat | Picture | Type |
|---|---|---|---|
| 0–4 s | Lights | Floodlight banks slam on, one per click, as the camera passes under the crossbar | THE GAME / HAPPENS ONCE. |
| 4–9 s | Frozen moments | Each shutter click freezes a moment as a glossy print in the air; the camera glides through | none |
| 9–15 s | The search | The prints swirl into a ring around the centre circle; the camera orbits | EVERY SIDELINE SHOT / STARTS WITH A SEARCH. |
| 15–21 s | Grand or private | A giant print rises like a stadium screen; a small print of a kids' game flashes in close | GRAND / OR PRIVATE. |
| 21–25 s | The lens | A giant lens rises out of the centre spot; the camera dives in; the aperture closes on the last click | none |
| 25–30 s | The badge | Match cut: the aperture's green circle becomes the OUTTAKES badge over the glowing centre circle | STORIES TOLD / THROUGH FRAMES. · Find a photographer at outtakes.sg |

## Files

| Path | What |
|---|---|
| `final/` | the delivered MP4s |
| `edit/timeline.json` | every timing in one place: beats, clicks, type in and out, sound cues. Change it here and the other files follow |
| `edit/3d/scene.py` | the whole Blender scene, built procedurally (stadium, floodlights and haze, prints, lens and iris, badge, camera) |
| `edit/3d/tex/` | the print textures (the collective's photos with a paper border) |
| `edit/comp/comp.py` | finishing pass: grade, bloom, vignette, grain and the type, then encode |
| `edit/sound/sfx_build.py` | the sound-effects synthesiser; it writes `sfx_mix.wav` and the stems |
| `edit/brand/` | the site capture, the fonts and the logo badge texture |
| `edit/ref/references.md` | the reference research |

## Rebuild

```bash
pip install bpy==5.3.0 scipy opencv-python-headless pillow fonttools brotli   # Blender as a Python module
cd edit/3d
python scene.py -- --format portrait  --out ../../render/portrait  --scale 0.75 --samples 10   # PNG frames (16-bit)
python scene.py -- --format landscape --out ../../render/landscape --scale 0.75 --samples 10
python scene.py -- --format portrait --out /tmp/look --still 100,380,880 --scale 0.5 --samples 12   # quick look stills
python scene.py -- --format portrait --out . --no-render --save-blend                  # open the scene in Blender
cd ../sound && python3 sfx_build.py
cd ../comp && python3 comp.py --format portrait --frames ../../render/portrait --audio ../sound/sfx_mix.wav \
    --out ../../final/outtakes-stories-told-through-frames-9x16.mp4
```

Renders resume: frames that already exist are skipped, so a stopped render can simply be started again. `render/run_finals.sh` runs both renders and both finishing passes in order.

**Render settings:**
- Cycles on a 4-core CPU, no GPU.
- Rendered at 0.75 scale: 810×1440 portrait and 1440×810 landscape.
- 10 samples, adaptive sampling, OpenImageDenoise using albedo and normal passes.
- Motion blur at shutter 0.5.
- The finishing pass upscales with Lanczos to 1080×1920 and 1920×1080 before the grade, grain and type.

**Speed:** a full-resolution frame takes about 60 s here. Rendering both formats at that size would take about 30 hours; at 0.75 scale it is about 14 hours. On a GPU machine, run with `--scale 1 --samples 24` for native 1080p.

**Sound:** −14 LUFS integrated, true peak −1.7 dBTP, room tone at −30 LUFS so that quiet passages never drop to silence.
