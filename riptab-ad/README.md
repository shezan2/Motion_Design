# RipTab ad: "This is Jun."

A 15.2-second vertical ad (1080 × 1920, 30 fps, loops) for [RipTab](https://riptab.expo.app), the app that splits a trip and then roasts your friends. Jun forgot his wallet. Again. RipTab prints the receipt.

**Watch it:** [`out/riptab_final.mp4`](out/riptab_final.mp4)

Everything on screen is modelled and animated in code (three.js). The music and sound effects are synthesised in `scripts/audio.py`, so there is no track to license. The voice is AI, so the post needs Instagram's AI label.

The trip, names and amounts are the sample trip on RipTab's own site.

## How it was tested

Each cut went to Higgsfield's Virality Predictor and to five simulated viewers, and the notes shaped the next cut.

| Cut | Predictor overall | Hook | Viral | Sustain | Raw response | Raw, first 3 s | Average watch | Past 3 s | Swiped | Would like | Would send |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Earlier RipTab film, first 15.8 s | 43 | 26 | 43 | 98 | 46 | 12 | | | | | |
| V1 | 44 | 25 | 47 | 100 | 87 | 26 | 71% | 4/5 | 3/5 | 3/5 | 2/5 |
| V2 | 45 | 26 | 48 | 99 | 100 | 38 | 84% | 5/5 | 2/5 | 3/5 | 2/5 |
| V3 | 45 | 26 | 49 | 100 | 101 | 41 | 91% | 5/5 | 2/5 | 4/5 | 4/5 |
| V4 | 45 | 26 | 49 | 100 | 108 | 41 | 89% | 5/5 | 2/5 | 3/5 | 3/5 |
| V5 | 46 | 26 | 50 | 100 | 111 | 40 | 90% | 5/5 | 1/5 | 4/5 | 4/5 |
| **Final** | **45** | **26** | **49** | **100** | **109** | **40** | | | | | |

The final file is V5 with one printer sound moved off the word "Paid". The panel watched V5.

### Read these numbers with care

- **The viewers are AI agents, not people.** They saw four frames per second and a written description of the sound. Small differences between rounds are noise. Real skip rate and sends only come from posting.
- **The predictor's overall score did not reach the target set at the start** (overall 60, hook 50).
- **That target turned out to be a poor one.** A single frozen, silent frame scores 60 overall and 45 for hook, higher than every real cut. The tool scales each clip against itself, so its headline numbers can't tell a good ad from a dead one.
- **The target was therefore changed partway through** to the tool's raw response before that scaling: at least twice the earlier film (92) and a stronger first 3 seconds (above 12). The final cut passes that. Higgsfield doesn't publish a pass mark of its own.

### What the notes changed

| Cut | Main note | Change |
| --- | --- | --- |
| V1 → V2 | Second 1 is dead, the app part looks like every app ad | Bill slides in and gets pushed away; receipt is ripped out on screen |
| V2 → V3 | The same "paid" gag repeats, the laughing feels forced | Jun dodges each bill a different way; silence and one long slurp replace the laughter |
| V3 → V4 | "Is the receipt real?"; the slurp sits under the caption | Receipt is shown sent as a message; whole scene moved up |
| V4 → V5 | The end card sits still | "Delivered" turns to "Seen" and Jun looks away |

Data: [`loop/panel.json`](loop/panel.json), `loop/predictor_*.json`, and the viewers' rules in [`loop/viewer_rules.md`](loop/viewer_rules.md).

## Build it

Needs Node, Playwright with Chromium, ffmpeg, and Python with numpy, scipy and Pillow.

```bash
npm install
scripts/build.sh final          # writes out/riptab_final.mp4, about a minute
node scripts/render.mjs --stills 2.4,5.3,12.2 stills/
```

- `src/timeline.json`: every voice line and its timing. Picture and sound both read from it.
- `src/film.js`: the five scenes. `src/kit.js`: the characters and props.
- `scripts/audio.py`: music, effects and the mix.
- `scripts/kit.py`: turns a render into the viewers' second-by-second images.
- `scripts/vp.py`: reads a Virality Predictor result page.
