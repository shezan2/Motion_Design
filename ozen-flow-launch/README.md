# Ozen Flow launch film (Remotion)

A 24-second 16:9 launch film for **Ozen Flow**, Ozen Digital's motion design studio. Pure brand motion, beats and sound effects only (no music). The beat-by-beat plan, caption and checks are in [`BEAT-PLAN.md`](BEAT-PLAN.md).

| Output | Use |
|---|---|
| `out/ozen-flow-launch-16x9-120fps.mp4` | Master, 1920×1080 at 120 fps |
| `out/ozen-flow-launch-16x9-60fps.mp4` | Posting file (LinkedIn, YouTube, X, website) |

## How it's built

- **Logo:** `scripts/trace_logo.py` traces the supplied ÖZEN wordmark (`brand-src/wordmark.png`) into separate SVG parts (umlaut bars, the Ö with its star, ZEN) in `src/logo.json`, so each part animates on its own. The chrome finish is an animated SVG gradient sampled from the brand's chrome logo panels.
- **Arc:** `auroraCss` in `src/components.tsx` rebuilds the Ozen gradient (a dark dome ringed cobalt → lilac → heat → cream) from the Primary Logo panel, with 30 fps film grain on top.
- **Timing:** scenes are written on a 30 s "scene clock". `src/timeline.json` → `warp` maps film time to scene time, which is how the film plays faster than the original layout and makes room for the tile-wall montage. Change pacing there; picture and sound both follow it.
- **Motion:** expo-out arrivals, SwiftUI-style springs (`spring(t, start, response, damping)` in `src/anim.ts`), ease-in exits, camera punch-ins on the hits (`punch` in `timeline.json`).
- **Sound:** `sfx-src/` holds the 20 ElevenLabs one-shots. `scripts/mix.py` writes `public/audio/mix_sfx.wav`.

## Commands

```bash
npm i
npm run dev                                   # Remotion Studio
python3 scripts/mix.py                        # rebuild the sound (needs numpy, pyloudnorm, ffmpeg)
npx remotion render OzenFlow-16x9-SFX out/ozen-flow-launch-16x9-120fps.mp4 --crf=16
scripts/deliver.sh                            # 60 fps posting file
node scripts/stills.mjs 1,5,14.8 0.5 review   # review stills + contact sheet
```

On a machine without a Chrome download, set `REMOTION_CHROME=/path/to/chrome-headless-shell`.
