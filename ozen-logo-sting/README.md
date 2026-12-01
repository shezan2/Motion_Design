# Ozen Digital logo sting: "The Ease"

A 6.6-second logo animation for **Ozen Digital** (ozendigital.co), built from the studio's real logo file and the
approved direction "The Ease". Sound effects only.

| File | Format |
| --- | --- |
| `final/client/ozen-logo-sting-9x16-v1.mp4` | 1080x1920, Reels / TikTok / Shorts (master) |
| `final/client/ozen-logo-sting-16x9-v1.mp4` | 1920x1080, YouTube / LinkedIn / website |
| `final/client/ozen-logo-sting-1x1-v1.mp4` | 1080x1080, feeds |
| `final/client/ozen-logo-sting-9x16-v1-cover.jpg` (and the 16x9 / 1x1 covers) | cover frame per format |

## The idea

The Ö of the ÖZEN mark is one continuous S-shaped stroke wound around a four-point star, with two slanted dashes on top.
That is a motion designer's toolkit: an eased bezier curve, a keyframe and two handles. So the film builds the mark out of
those tools.

| Time | Beat | What happens |
| --- | --- | --- |
| 0.0-0.9 s | Linear | A keyframe diamond slides at constant speed along a straight path (evenly spaced ghosts and spacing dots), hits the end and stops dead. A cursor flies in. |
| 0.9-2.7 s | Shape the ease | The cursor drags handle 1, then handle 2. The path becomes an S and the spacing dots bunch at the ends: the motion is eased. |
| 2.7-4.1 s | The curve is the mark | The keyframe glides to the centre with the ease it was just given. The S winds up into the Ö stroke, the diamond grows into the real star, the handles fly up and land as the umlaut dashes. |
| 4.1-6.6 s | ÖZEN | The camera pulls back, Z, E and N cascade in, the site's blue hero gradient floods the ground, "Motion design videos" rises. Short hold. |

## How it is built

- **Logo:** `brand/logo/ozen-title-logo.png` from ozendigital.co, never redrawn. It is split into six exact layers
  (`brand/logo/parts/`: O, two dashes, Z, E, N; reassembly is alpha-identical to the source) so parts can move. The Ö is
  revealed through masks along its measured centreline and star outline, so every visible logo pixel is the real file. At
  rest the whole logo is drawn as one image, drawn white as the site does.
- **Engine:** a deterministic canvas scene (`html/scene.js`, Director HTML starter): every frame is a pure function of
  time, rendered frame by frame with Playwright and ffmpeg. Fast moves get float sub-frame motion blur.
- **Timing:** one source, `edit/beat_cues.json` -> `edit/beats.json` (scene timing). Sound cues are in `edit/cues.json`.
- **Type:** Geist and Radley, the two fonts ozendigital.co loads (both OFL).
- **Sound:** seven CC0 recordings (`edit/sfx/CREDITS.md`), mixed with `mix.py`: tick, click, whoosh, one riser into the
  reveal, one low hit under the logo, a triangle shimmer. About -14 LUFS, true peak under -1.5 dBTP.

## Re-render

```bash
cd ozen-logo-sting/html
mkdir -p node_modules && ln -s "$(node -e "console.log(require.resolve('playwright').replace(/\/index.js$/,''))")" node_modules/playwright
node render.mjs --page index.html        --out ../preview/vNN/video-9x16.mp4 --crf 16
node render.mjs --page index-16x9.html   --out ../preview/vNN/video-16x9.mp4 --crf 16
node render.mjs --page index-1x1.html    --out ../preview/vNN/video-1x1.mp4  --crf 16
node stills.mjs --page index.html --frames 0,70,119,197 --out ../preview/stills   # quick stills
```
Mux the sound:
```bash
ffmpeg -i video-9x16.mp4 -i ../edit/mix_v2/mix_rt.wav -map 0:v -map 1:a -c:v copy \
  -c:a aac -b:a 320k -ar 48000 -shortest -movflags +faststart ozen-logo-sting-9x16-vN.mp4
```
`?logoOnly=1` on any page renders the logo alone at its final transform (used for the final-frame check).
