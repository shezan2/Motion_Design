# Outtakes 3D brand film v2: "The game happens once"

A 30-second, Nike-style brand film for **Outtakes** ([outtakes.sg](https://outtakes.sg)), aimed at clients booking a sports
photographer. Every shot is a 3D scene rendered in **Blender 5.3 (Cycles)**. There is no website or app interface.

v2 replaces the first cut, which the client rejected as slow, boring and cheap-looking at the 25 s transition. This version is
built around a 120 BPM pulse: 46 shots, hard cuts on the beat, 3D type slams, the collective's real photos as the hero material,
and one continuous move for the ending.

- **Formats:** 1080×1920 master for Reels, TikTok and Shorts, and a 1920×1080 cut composed for its own frame. Both are 30 fps,
  exactly 30.0 s.
- **Sound:** sound effects only, synthesised locally:
  - **Pulse:** ball-thump kicks, stadium stomp-claps, and camera shutters as hats.
  - **Moments:** a referee whistle, crowd roar, type hits and whooshes.
  - **Loudness:** −14 LUFS, true peak −1.7 dBTP.
- **Copy:**
  - From the live site: "Every sideline shot starts with a search", "Grand or private", "Stories told through frames".
  - New: "The game happens once" and "No retakes".
  - CTA: "Find a photographer at outtakes.sg".
- **Brand:**
  - Accent #94FF83 and badge green #AFFC92.
  - Barlow Condensed Black Italic (display type, extruded in 3D) and Archivo (CTA).
  - The badge texture is cut from the logo, not redrawn.
- **Photos:** the collective's photos from the live site (35 portfolio images at 2048 px, 23 used after removing avatars,
  photographers' logos, caption overlays and non-sport shots) plus the 16 from the earlier capture.

## The film (120 BPM, a beat is 15 frames)

| Time | Shots | Picture | Type |
|---|---|---|---|
| 0–1.5 s | S01–S02 | Full-bleed photos slammed by type, on a whistle | THE GAME / HAPPENS |
| 1.5–5 s | S03 | ONCE. lands on a white flash and hit. The camera dives through the O (a white wipe) into a corridor of prints, each exposed by a flash on the 8ths, then brakes to a stop in front of one print | ONCE. |
| 5–7 s | S05a–h | Eight hard cuts on the 8ths, each a punch, slide or tilt | none |
| 7–9 s | S06 | Bullet time: the camera orbits a sepak takraw print frozen mid-kick | NO / RETAKES. |
| 9–13 s | S07 | Rush back to reveal a wall of about 200 prints. A light scans it, one print is found and framed in green, and the camera zooms into it | EVERY / SIDELINE / SHOT · STARTS WITH / A SEARCH. |
| 13–15 s | S08 | The found photo, full frame; the crowd swells | none |
| 15–17 s | S09 | Low angle: a photo standing like a stadium screen behind floodlights | GRAND. |
| 17–19 s | S10 | Sudden quiet: a small print in shallow focus, a ball bouncing | OR / PRIVATE. |
| 19–23 s | S11 | 29 accelerating cuts (10 frames down to 2) on a motor-drive shutter, into a whiteout and a beat of silence | none |
| 23–30 s | S12 | The last line lands letter by letter, with FRAMES filled by photos. The letters fall away and the camera pushes into the green full stop, which flips into the OUTTAKES badge. Light sweep, then the CTA | STORIES / TOLD / THROUGH / FRAMES. · Find a photographer at outtakes.sg |

## Files

| Path | What |
|---|---|
| `final/` | the delivered MP4s |
| `edit/timeline.json` | every timing in one place: shots, words, flashes, shakes, whiteout, CTA. Picture, finishing and sound all read it |
| `edit/3d/film.py` | every shot, built procedurally in Blender (type, prints, wall, corridor, badge, cameras) |
| `edit/3d/prep_tex.py` | builds `plates/` (full-bleed photos) and `prints/` (photos with a paper border) from `tex/` and `photos/` |
| `edit/3d/photos/` | the live site's portfolio photos (`urls.txt` lists their source paths on outtakes.sg) |
| `edit/comp/comp.py` | finishing pass: grade, bloom, flash frames, impact shake, whiteout, grain, CTA, encode |
| `edit/sound/sfx_build.py` | the sound synthesiser; writes `sfx_mix.wav` and stems |
| `edit/brand/` | site capture, fonts, logo badge texture |

## Rebuild

```bash
pip install bpy==5.3.0 scipy opencv-python-headless pillow
cd edit/3d && python prep_tex.py
python film.py -- --format portrait  --out ../../render/portrait            # 16-bit PNG frames, resumable (add --gpu to use a graphics card)
python film.py -- --format landscape --out ../../render/landscape
python film.py -- --format portrait --out /tmp/look --still 60,300,850 --scale 0.33 --samples 6   # quick look
python film.py -- --format portrait --out ../../render/portrait --shots S07  # one shot only
cd ../sound && python sfx_build.py
cd ../comp && python comp.py --format portrait --frames ../../render/portrait --audio ../sound/sfx_mix.wav \
    --out ../../final/outtakes-the-game-happens-once-9x16.mp4
```

Each shot is its own small scene, so shots can be rendered, re-rendered or resumed on their own. Frames that already exist are skipped.

---

# "Freeze." (15 s Reel)

A 15-second, 9:16 Reel built from three real photos on outtakes.sg (sepak takraw, rugby, football; sources in
`edit/freeze/photos/urls.txt`). Each photo starts flat. On a shutter click time freezes: the colour drains from the
background, dust hangs in the air and the camera swings round the frozen moment, so the player and the ball stand out in
3D in front of the print. A whip carries you to the next photo. On the last photo the layers glide back into the print,
the shutter fires once more, and the print falls away under "THE GAME HAPPENS ONCE." and the CTA.

- **Format:** 1080×1920, 30 fps, exactly 15.0 s (450 frames). Sound effects only, −14 LUFS.
- **Timing (120 BPM):**
  - Clicks at 0.5 s, 5.5 s, 10 s and 13.5 s.
  - FREEZE. lands on the first click.
  - The end line lands at 13.6 s, the CTA at 14.1 s.
- **How the 3D works:**
  - `seg.py` cuts out the player and ball: MediaPipe MagicTouch with point prompts, then matting for clean edges.
  - `prep_layers.py` fills the background where they stood. The filled patch darkens on the click, so it reads as the shadow the flash throws.
  - In `freeze.py` every layer floats in front of the print, scaled so the home camera sees exactly the original photo.

| Path | What |
|---|---|
| `final/outtakes-freeze-9x16.mp4` | the delivered Reel |
| `edit/freeze/timeline.json` | clicks, whips, words, flashes, shakes, CTA |
| `edit/freeze/layers.json` | the point prompts for each cut-out layer |
| `edit/freeze/freeze.py` | the three layered scenes, cameras and type (helpers from `edit/3d/film.py`) |
| `edit/freeze/freeze_sfx.py` | the sound (voices from `edit/sound/sfx_build.py`) |
| `edit/freeze/freeze_comp.py` | the finishing pass (`edit/comp/comp.py` driven by this timeline) |

```bash
cd edit/freeze
pip install mediapipe pymatting opencv-python-headless   # cut-outs only; put magic_touch.tflite in models/ (URL in seg.py)
python prep_layers.py
python freeze.py -- --out ../../render/freeze --samples 16
python freeze_sfx.py
python freeze_comp.py --format portrait --frames ../../render/freeze --audio sound/sfx_mix.wav --out ../../final/outtakes-freeze-9x16.mp4
```
