# Han: comedy shorts for Outtakes

Vertical (1080×1920, 30 fps) comedy shorts for Outtakes, starring Han, a sports photographer in Singapore. Other characters take local names (Suki, Rudy, Kim).

| Episode | Length | Composition | Script |
|---|---|---|---|
| Han Gets Dumped (series episode 1) | 33 s | `DumpedShort` | [SCRIPT-ep2-dumped.md](SCRIPT-ep2-dumped.md) |
| Pilot, not in the series: Dave Got Paid in Seagull | 66 s | `SeagullShort` | [SCRIPT.md](SCRIPT.md) |
 The film is built with the look of the [cartoon-3d-short skill](https://github.com/mromidev/claude-animated-shorts): flat pen-drawn characters inside a low-poly three.js world, rendered by Remotion.

## What's here

| Path | What it is |
|---|---|
| `src/videos/seagull/kit.ts` | What every episode shares: the shot type, camera helpers and `makeFilm()` |
| `src/videos/seagull/film.ts` | Episode 1's timeline: 28 shots, cameras, staging, kicks and flashes, all timed to `voice/words.json` |
| `src/videos/seagull/dumped.ts` | Episode 2's timeline: 16 shots timed to `voice/ep2/words.json` |
| `src/videos/seagull/world.ts`, `sets.ts` | The 3D world: pitch, bedroom, doorstep, lounge, street with the Outtakes shop, studio |
| `src/videos/seagull/stage.ts`, `art.ts` | Characters (Dave, the seagull, the captain, Mum and others) and canvas-drawn props and phone screens |
| `src/videos/seagull/Seagull.tsx` | The composition: post chain (ink, lens blur, bloom, grade), one-word captions, end card |
| `src/videos/bridge/` | Shared pieces adapted from the skill's template (pen drawing, cards, ink and grade passes; MIT, see `audio/LICENSE-cartoon-3d-short`) |
| `voice/`, `voice/ep2/` | Narration takes, the final `voice.wav` and per-word timings `words.json` for each episode |
| `audio/sfxlib.py`, `audio/sound.py`, `audio/sound_dumped.py` | Shared sound effects, score and master bus, plus one mix script per episode (uses the skill's `dsp.py`, `instruments.py`, `sfx_gen.py`; MIT licence in `audio/LICENSE-cartoon-3d-short`) |
| `scripts/stills.mjs` | Renders chosen frames as PNGs for checking framings |

## Build it

Needs Node, Python 3 with `numpy` and `scipy`, and ffmpeg.

```bash
cd dave-seagull-short
npm install

# sound: audio/mix.wav (episode 1, ~4 min) and audio/mix-dumped.wav (episode 2, ~1.5 min)
python3 audio/sound.py
python3 audio/sound_dumped.py

# picture at 720×1280 (about 35 minutes on a 4-core cloud machine with software WebGL; much faster on a Mac)
npx remotion render SeagullShort out/seagull.mp4 \
  --scale=0.6666666666666666 --props='{"post":{"dpr":0.6666666666666666}}' \
  --concurrency=4 --timeout=240000

# episode 2: same flags, composition DumpedShort, output out/dumped.mp4 (about 17 minutes)

# mux
ffmpeg -i out/seagull.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest out/dave-got-paid-in-seagull.mp4
```

For full 1080×1920, drop the `--scale` and `--props` flags (about 2.5× slower).

Check framings without a full render:

```bash
node scripts/stills.mjs out/stills 0.5 30 300 900 1500                   # episode 1, frame numbers
COMP=DumpedShort node scripts/stills.mjs out/stills 0.5 30 300 600         # episode 2
```

## Notes

- `remotion.config.ts` uses software WebGL (`swangle`) and the preinstalled Chromium when it finds the cloud browser, and the GPU (`angle`) elsewhere.
- Every Remotion bundle copies `public/` into a temp folder and never deletes it. Clear old `remotion-webpack-bundle-*` folders now and then.
- The skill's reference frames from another channel were used for style study only; the story, characters and shots here are original.
