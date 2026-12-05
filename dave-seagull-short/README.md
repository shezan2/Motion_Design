# Dave Got Paid in Seagull

A 66-second vertical (1080×1920, 30 fps) comedy short for Outtakes. The story, cast and shot plan are in [SCRIPT.md](SCRIPT.md). The film is built with the look of the [cartoon-3d-short skill](https://github.com/mromidev/claude-animated-shorts): flat pen-drawn characters inside a low-poly three.js world, rendered by Remotion.

## What's here

| Path | What it is |
|---|---|
| `src/videos/seagull/film.ts` | The timeline: 28 shots, cameras, staging, kicks and flashes, all timed to `voice/words.json` |
| `src/videos/seagull/world.ts`, `sets.ts` | The 3D world: pitch, bedroom, doorstep, lounge, street with the Outtakes shop, studio |
| `src/videos/seagull/stage.ts`, `art.ts` | Characters (Dave, the seagull, the captain, Mum and others) and canvas-drawn props and phone screens |
| `src/videos/seagull/Seagull.tsx` | The composition: post chain (ink, lens blur, bloom, grade), one-word captions, end card |
| `src/videos/bridge/` | Shared pieces adapted from the skill's template (pen drawing, cards, ink and grade passes; MIT, see `audio/LICENSE-cartoon-3d-short`) |
| `voice/` | Narration takes, the final `voice.wav` and per-word timings `words.json` |
| `audio/sound.py` | Music, sound effects and the final mix (uses the skill's `dsp.py`, `instruments.py`, `sfx_gen.py`; MIT licence in `audio/LICENSE-cartoon-3d-short`) |
| `scripts/stills.mjs` | Renders chosen frames as PNGs for checking framings |

## Build it

Needs Node, Python 3 with `numpy` and `scipy`, and ffmpeg.

```bash
cd dave-seagull-short
npm install

# sound: writes audio/mix.wav (about 4 minutes)
python3 audio/sound.py

# picture at 720×1280 (about 35 minutes on a 4-core cloud machine with software WebGL; much faster on a Mac)
npx remotion render SeagullShort out/seagull.mp4 \
  --scale=0.6666666666666666 --props='{"post":{"dpr":0.6666666666666666}}' \
  --concurrency=4 --timeout=240000

# mux
ffmpeg -i out/seagull.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest out/dave-got-paid-in-seagull.mp4
```

For full 1080×1920, drop the `--scale` and `--props` flags (about 2.5× slower).

Check framings without a full render:

```bash
node scripts/stills.mjs out/stills 0.5 30 300 900 1500   # frame numbers
```

## Notes

- `remotion.config.ts` uses software WebGL (`swangle`) and the preinstalled Chromium when it finds the cloud browser, and the GPU (`angle`) elsewhere.
- Every Remotion bundle copies `public/` into a temp folder and never deletes it. Clear old `remotion-webpack-bundle-*` folders now and then.
- The skill's reference frames from another channel were used for style study only; the story, characters and shots here are original.
