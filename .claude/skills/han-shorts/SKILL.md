---
name: han-shorts
description: Make a new episode of the Han comedy shorts for Outtakes (vertical 30-40 s cartoon, flat pen-drawn characters in a low-poly three.js world, Remotion, one-word captions, synthesized score/SFX, Outtakes end card). Use when asked for a new Han episode, a new hook/script in this series, or changes to an existing episode in dave-seagull-short/.
---

# Han shorts: how to make an episode

The project is `dave-seagull-short/` in this repository (branch `claude/quirky-cori-dimj39` until it is merged).
The reference episode is **Han Gets Dumped**: `src/videos/seagull/dumped.ts`, `audio/sound_dumped.py`,
`voice/ep2/`, `SCRIPT-ep2-dumped.md`. Copy its patterns. Read those four files before writing anything.
(`film.ts` / `SeagullShort` is an old pilot with a character called Dave: not part of the series, never touch it.)

## The series bible

- **Han**: the lead, a young sports photographer in Singapore. Outfit `HAN` in `stage.ts` (blue jacket, lanyard).
- Other characters get short local names: **Suki** (Han's ex, `SUKI`), **Rudy** (her boyfriend, `RUDY`), **Kim**, and
  more in that style. Never "Dave". New outfits go in `stage.ts` next to `SUKI`/`RUDY`, with a `SEED` entry.
- **The mynah**: Singapore's cheeky bird, the recurring gag animal: `S.gull({ mynah: true, ... })`.
- Audience: young Singaporeans (students, NS age, early 20s). Local flavour through places and habits (Bishan, Jurong,
  HDB blocks, void deck, hawker, kopi, "can send?", group chats, NS, CCA). Light Singlish only in dialogue.
  No adult topics (BTO, ROM, CPF).
- Tone: unhinged, dumb, fast. Original stories only; never recreate an existing show's characters or story.
- **Outtakes claims: only these are true.** Clients search for a photographer, book a package, and pay securely;
  Shot of the Week exists; the sample package price on the profile page is $70. Never invent other features
  (split payments, delivery times, refunds, ratings...). The end card is fixed: wordmark + "Get found, booked and paid."
- Two kinds of episode: **photographer-facing** (Han's pain: unpaid, ghosted, "exposure") and **client-facing**
  (the player/parent/captain's pain: bad photos, DM runaround; they book Han on Outtakes).

## Format (30-40 s)

1. 0-3 s: a ridiculous second-person hook ("Your girlfriend dumps you. Over Telegram. With a sticker."), hard cut per sentence.
2. Escalation to ~20 s: things get worse; local specifics.
3. The Outtakes turn: search, book a package, pay securely (reuse the shop-window shot).
4. A closing gag (usually the mynah), then the end card (added automatically, 2.6 s).
About 75-90 words of narration. Write the script into `SCRIPT-<slug>.md` (narration, cast, shot table) and show it to
the user before spending credits.

## Pipeline

### 1. Voice (ElevenLabs connector)
- `creative_create_flow`, then `creative_generate_speech` with `model_id: "eleven_v4"`,
  `voice_id: "MwKAMKxsWVSOLiX2IIgI"` ("Ryan - Storytelling", the series voice), `generations_count: 1` or 2.
  About 500 credits per 30 s take. Never call it twice to retry. `[short pause]` tags work.
- Poll `creative_get_flow_run_status`; the result has `content_url` and per-word `words` with start/end. Download the
  mp3 into `voice/<slug>/take1.mp3`, convert: `ffmpeg -i take1.mp3 -ac 1 -ar 48000 voice.wav`.
- Write `voice/<slug>/words.json` as `[{w, s, e}]`, dropping bracket tokens like `[short`/`pause]`. The word after a
  pause tag often gets a wrong start: check the RMS of voice.wav in 0.1 s windows and fix it. Copy the file to
  `src/videos/seagull/words-<slug>.json`.

### 2. Shots (`src/videos/seagull/<slug>.ts`)
- Structure exactly like `dumped.ts`: `const w = (i) => W[i].s; const L = 2 / FPS;` every cut and reaction lands at
  `w(i) - L` (2 frames before the word). `VOICE_END` = last word's end + ~0.2 s. Shots must have increasing `t0`.
- Export `makeFilm("<slug>", SHOTS, W, VOICE_END, KICKS, FLASHES, /hot|caption|words/i)` from `kit.ts`.
  KICKS = camera shakes `[time, strength]` on impacts; FLASHES = white flashes `[time, frames]` for shutters;
  the regex lists caption words drawn in green.
- Register it: in `Seagull.tsx` import it and add `export const XShort = () => <Short film={X} />` and
  `X_FRAMES = X.total`; in `src/Root.tsx` add a `<Composition id="XShort" ... width={1080} height={1920} fps={30}>`.
- A shot: `{ name, t0, set, light, cam, dof?, focus?, stage, studio?, lid? }`.
  - `cam`: `creep(tA, tB, C(pos, look, fov), C(pos2, look2, fov2))` (slow push-in; every hold should push in) or
    `keys([[t, C(...)], [t2, C(...), dur]])`. Coordinates are local to the set.
  - `light`: `day` (pitch, street), `night` (bedroom), `indoor`, `studio2` for studio inserts (any backdrop colour
    via `studio: "#hex"`).
  - `stage(S, t)`: `S.person(who, OUTFIT, { mode: "stand"|"stroll"|"sit", prop: null|"hold"|"camera"|"phone"|"hug",
    expr, facing, look, headTilt, wave, phase }, x, y, z, { scale, blob })`; `S.gull({ mynah, pose: "stand"|"fly",
    flap: flap(t), boot, look: 2 /*at camera*/, open, gulp }, x, y, z, size)`; `S.fx(key, cw, ch, drawFn, x, y, z, w,
    h, { glow, face: "cam"|0|"flat", rot })` for props, screens, bubbles, stickers. Use `pop(t, t0)` to pop things in.
  - Expressions: neutral stern grin laugh nervous shock relief relief_open dazed pained smile smile_closed.
- Sets (`sets.ts`, origins far apart, one shown per shot):
  - `pitch`: football pitch, goal at z=-20, touchline x=17, HDB blocks behind the goal end (z -40..-74, shown in every
    film except the pilot). Han's usual spot `[16.6, 0, -12.2]`; looking toward -z shows the HDB blocks.
  - `bed`: bedroom at night. Han sits at the desk: `S.person("han", HAN, { mode: "sit", ... }, 0, 0.33, -2.62, { blob: false })`.
    `lid: () => 0` closes the laptop. Full-screen phone: an fx at `(0, 1.2, -1.2)`, size 0.55 x 1.0, `face: 0`, camera
    `C([0, 1.2, 0.75], [0, 1.2, -1.2], 36)` (see `chat()` in dumped.ts).
  - `street`: the shop window with `outtakesPage(p, state)` (0 page, 1 Book pressed, 2 Paid securely) at
    `(0, 1.85, -4.45)`, 1.8 x 2.6; clients walk in from the sides (see the `join` shot).
  - `studio`: plain backdrop for inserts (camera, bookings, trophy, heart).
  - `door`, `lounge`: doorstep and living room.
- Drawings in `art.ts` (canvas, ink pen): `phoneChat2(p, msgs, title, avatar, dots)` (msgs `[fromMe, text]`, text
  `"@bye"` = the sticker), `bubble(p, lines)`, `bookingToast(p, n)`, `paidStamp`, `placeSign(p, "BISHAN", col)`,
  `trophy`, `heartPop`, `sparkle(p, t)`, `burstWord(p, word)`, `smallPhone`, `bootCard`, `calendar`, `invoice`,
  `outtakesPage`, `noSticker`. Add new ones at the bottom in the same style (fixed canvas size in the doc comment).
- **Framing in 9:16:** the horizontal field of view is narrow. Half-width visible at distance d is about
  `d * tan(fov/2) * 0.5625` (fov 40 at 5 m: ±1.0 m). Keep everyone inside that; widen fov or pull back otherwise.

### 3. Check before rendering
```bash
cd dave-seagull-short && npx tsc --noEmit -p .
COMP=XShort node scripts/stills.mjs out/xstills 0.5 <one frame per shot>   # ~2.5 s per still
ffmpeg -pattern_type glob -i 'out/xstills/f*.png' -vf "scale=240:-1,tile=7x3" -frames:v 1 out/xsheet.png
```
Look at the sheet (Read the png). Fix cut-off characters, props covering faces, empty frames, then re-check.

### 4. Sound (`audio/sound_<slug>.py`)
Copy `audio/sound_dumped.py`: `from sfxlib import *`, place SFX with `S(time, sound, gain, pan)` at the same
`w(i) - L` times as the picture, then `mus = score(N, [(start, end, brightness, fade_out), ...])` (cut the music dead
on gags) and `master(voice_wav, W, sfx, mus, N, out_wav)` (-14 LUFS, peaks -1.5 dBFS). Available SFX: shutter,
sparkle_chord, squawk, ref_whistle, kick_thud, achoo, flaps, net_swish, pop, cha_ching, key_click, msg_whoosh,
seen_ding, ping, paper_flip, laptop_close, knock, door_slam, gulp, hope_chime, record_scratch, shop_bell, creak,
ui_tick, pay_chime, bonk, twinkle, fanfare, stamp, rustle, logo_hit, murmur, whoosh, stroll_step, bird_chirps
(+ buzz, mynah_call defined in sound_dumped.py). Add the output wav to `.gitignore`.

### 5. Render, mux, deliver
```bash
npx remotion render XShort out/x.mp4 --scale=0.6666666666666666 \
  --props='{"post":{"dpr":0.6666666666666666}}' --concurrency=4 --timeout=240000   # run in the background
ffmpeg -i out/x.mp4 -i audio/mix-x.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest out/<title>.mp4
ffmpeg -i out/<title>.mp4 -vf "fps=1/1.5,scale=160:-1,tile=11x2" -frames:v 1 out/qa/sheet.png   # final check
```
In a cloud session (software WebGL) 720p takes ~17 min for 33 s; on a Mac it is minutes, and full 1080p (drop the
two scale flags) is realistic. Send the mp4 to the user, then commit (`src`, `audio/*.py`, `voice/<slug>`, script;
never `node_modules`, `out`, mix wavs) and push.

## Pitfalls
- The pen caches drawings by key: an fx key must change whenever its drawing changes (e.g. `"page" + state`).
- `S.person` faces the camera always (flat cards). Profile walks need `S.side`.
- Studio shots: use `light: "studio2"`; plain `studio` bands saturated backdrops.
- Remotion copies `public/` into a temp folder on every bundle: clear old `remotion-webpack-bundle-*` folders.
- Don't regenerate voice to fix one word's timing; edit words.json.
