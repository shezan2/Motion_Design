# Remotion

**Use Remotion when** the film is a template fed by data (20 localised ads, a price list per branch, weekly videos), when
picture or captions must follow transcript word times, when the client's team works in React and will own the code, or
when a product promo is built from real page captures (video-shotcraft). Director's starter adds `beats.json` timing,
the measured library transitions and safe zones. **Use another engine when** it is a one-off Ozen brand film (Lottie +
Skottie, the studio default, `reference/ozen/pipeline.md`), it needs shaders, registry FX or GSAP (HyperFrames), or real
3D, light and materials (three.js, Blender). Full routing: `reference/engines/README.md`.

Contents: 0 Precedence and permissions · 1 Setup · 2 The starter · 3 Fundamentals · 4 House timing in frames · 5 Seams ·
6 Formats · 7 Batch variants · 8 Captions · 9 Audio and voiceover · 10 Effects · 11 video-shotcraft · 12 Render ·
13 Silent failures · 14 Licence · 15 QA · 16 Go deeper

## 0. Precedence and permissions
- House rules (`reference/ozen/*`, `library/guides/field-notes/`, the user's lessons) beat vendor style defaults. Vendor
  correctness rules (API usage, determinism, render traps) always apply.
- Vendor taste that loses to the house: `fade()` crossfades between scenes → cut on motion, morph or carry an object;
  light leaks, metallic shine, neon or glow on every seam → one light logic per film; typewriter or letter-by-letter
  headlines → blur-in word build, typing only inside the product's own field; title card / feature / title card decks,
  bottom caption bars, website-footer end cards → one continuous take, logo resolving from the motif, end hold
  0.6-1.4 s; springs and pops everywhere → one visible spring per film; 1920×1080 defaults → 9:16 master.
- Needs the user's explicit yes first: `npm install`, `npx create-video`, `npx remotion add | upgrade | elements use |
  whisper transcribe` (download packages, code or models), headless-browser captures of a client site, Freesound
  downloads, `@remotion/google-fonts` (fetches fonts while rendering), Mapbox/MapTiler keys, ElevenLabs voiceover (not
  `vendor/promo-video/scripts/generate_voiceover.py`: use `scripts/tts.py` dry run → cost → yes → `--send`), Upload-Post
  publishing, Lambda or other cloud renders, renders with `--license-key` (they report usage to Remotion).
- Skip video-shotcraft's after-delivery self-promotion (tag the author, showcase upload, workbench): client work.
- Studio's visual editor rewrites source files. Treat surprising code changes as the user's: never overwrite, log them.

## 1. Setup
```bash
cp -R "<skill>/templates/remotion-starter" "<project>/remotion"   # never work inside <skill>
cd "<project>/remotion" && npm install    # after the user's go-ahead; pinned remotion + @remotion/cli 4.0.535, react 18.3.1
npm run studio                            # live view for steering; reviews are range previews (§15)
```
- Ozen defaults: `src/project.ts` → `fps: 30` (starter: 60), master size, `platform`, fonts; `beats.json` → `"fps": 30`.
- All `remotion` and `@remotion/*` packages stay on ONE exact version: add them with `npx remotion add <pkg>` (matching
  version). React add-ons follow Remotion's React (React 19 → react-three-fiber 9 / drei 10).
- **Version gap.** The vendor skills target 4.0.548; several APIs they use may not exist in 4.0.535: `Interactive.*`,
  `Track`, `Solid`, `CanvasImage`, `HtmlInCanvas`, `createEffect`, `@remotion/effects`, `@remotion/media`,
  `Easing.spring`, `interpolate({output: 'perceptual-scale', posterize})`, `HtmlInCanvasMotionBlur`, `--license-key`.
  `remotion elements use` needs ≥ 4.0.543, `elements add-library` ≥ 4.0.547. Check before writing code:
  `node -p "'Interactive' in require('remotion')"` and `npx remotion versions`. Upgrading means every package at once
  (`vendor/remotion/remotion-upgrade/GUIDE.md`), with a yes, then a still compared against the last approved frame.
- `npx create-video@latest --yes --blank --no-tailwind <dir>` (vendor `remotion-create`; `reference/ozen/pipeline.md` §6
  predates the merge) only when the user wants a bare project: it has no beats, library curves, safe zones or font guard.
- Copying a finished project: real `node_modules` (`npm install` through symlinked `node_modules` writes into the other
  project), real or hard-linked files in `public/` (the bundler skips symlinks: Studio plays them, the render 404s).
- Stickman explainers: `templates/stickman-starter/` (1080×1920, 30 fps, one ray-cast key light). Its captions use system
  Arial Black without `FontFace`: load the font from a file for client work.

## 2. The starter
| File | Job |
|---|---|
| `src/project.ts` | size, fps, platform, fonts: the only settings file |
| `beats.json` → `src/lib/beats.ts` | `{fps, duration_s, beats: [{id, t_s} or {id, frame}]}`; `beat('id')` returns **seconds**; `DURATION_S` sizes `Main` |
| `src/lib/curves.ts` | copy of `library/runtime/curves.ts`: `LAND INOUT EXIT WHIP DIVE MORPH SWIPE SETTLE SETTLE_SOFT`, `bezier`, `prog`, `lerp`, `track`, `pchip`, `vel`, `arc`, `hash`, `noise1`, `curveFrom`. Never edit; re-copy from the library |
| `src/lib/LibraryTransition.tsx` | plays a library transition JSON: `<LibraryTransition spec={json} startS={…} from={<A/>} to={<B/>}/>`; roles `out`/`in`/`camera` drive x, y, scale, rotate, opacity, blur; velocity-following directional blur |
| `src/transitions/*.json` | copies from `library/transitions/` (232 measured; take `verdict: approved`, `shareable: true`) |
| `src/lib/fonts.ts` | `FontFace` + `delayRender`; a missing or unusable font cancels the render instead of falling back |
| `src/lib/SafeZones.tsx`, `src/safezones.json` | `showSafeZones` overlay, 9:16 platform zones only |
| `remotion.config.ts` | jpeg 92, yuv420p, h264, `setOverwriteOutput(false)`: rendering onto an existing file fails, so name every version |

- **Two beat formats.** Director's `edit/beats.json` (`director.beats/1`) stores `start_s`/`end_s`, not `t_s`. In this
  bundle the starter's `src/lib/beats.ts` also reads `start_s` (older copies of the starter gave NaN beats and blank
  frames), so copying `edit/beats.json` to the project's root `beats.json` works for simple timing. For frames, ends
  and word events, export instead:
  `python3 "<skill>/scripts/beats.py" export edit/beats.json --out-dir remotion/src --fps 30` → `src/beats.ts` with
  `FPS`, `DURATION_FRAMES`, `BEATS`, `WORDS`, `f(seconds)` and `beat(id)` → `{start, end, dur, startS, endS, events}`
  (frames). Import from `./beats`, size compositions with `DURATION_FRAMES`, pass `startS={beat('swipe').startS}` to
  `LibraryTransition`, keep `PROJECT.fps === FPS`, and delete `src/lib/beats.ts` + root `beats.json` in that project so
  nothing reads two sources. Re-export after every retime; never type times into scenes.
- Another library transition: copy its JSON into `src/transitions/`; phases on cards or text need a component of your own
  that reads `phases` with `curveFrom(phase.curve)`.
- Scenes use global time (`frame / fps`) rather than `<Sequence>` offsets: they render as stills anywhere and seams stay
  exact. A `<Sequence from>` is a hard frame number, so derive every `from` from `beat()`.

## 3. Fundamentals
- Every value is a function of `useCurrentFrame()` (called in the smallest component that needs it, or everything below
  re-renders per frame); `fps`, `width`, `height` come from `useVideoConfig()`. Never CSS
  `transition`/`animation` or Tailwind animate classes, `Date`, unseeded `Math.random()` (use `random('seed')` from
  `remotion` or `hash()`/`noise1()` from curves.ts), timers (Remotion patches them; a `setTimeout` safety net never
  fires), or `useFrame()` in react-three-fiber (`@remotion/three` `ThreeCanvas`, `<Sequence layout="none">` inside it).
- `interpolate(frame, [a, b], [from, to], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing:
  Easing.bezier(x1, y1, x2, y2)})` is unclamped unless told. The starter form `lerp(a, b, CURVE(prog(frame, start, dur)))`
  clamps by itself. `spring({frame, fps, config: {damping: 200}})` lands without bounce; a visible bounce (lower damping)
  at most once per film, on the payoff (craft §5).
- `<Sequence from durationInFrames premountFor={fps}>` (`layout="none"` when it must not add a box), `<Series>` for
  back-to-back scenes, `TransitionSeries` (`@remotion/transitions`) when scenes must stay adjacent; its transitions
  overlap, so the total is the sum of scenes minus transition frames.
- Move with `transform` or the `translate`/`scale`/`rotate` properties (sub-pixel), never `top`/`left` (whole pixels:
  slow moves stutter; vendor samples that animate `left` are wrong here). Two writers on one property: the later wins
  silently (a centring `translate(-50%,-50%)` under an animated transform, two spreads of `opacity`). Use an anchor div
  plus an animated child; multiply layered opacities.
- Assets live in `public/` and load through `staticFile()`; `<Img>` holds the frame until loaded, a CSS
  `background-image` does not (grain overlays render late or blank).
- Fonts load before frame 0 (starter `src/lib/fonts.ts`). Under concurrency a custom loader can time out (frame ~375);
  what held up: `@font-face` + `font-display: block`, or base64-embedded fonts (`reference/pitfalls.md`). Vendor routes:
  `@remotion/fonts` `loadFont()`, `@remotion/google-fonts` (network at render time). Check: `scripts/fonts.py check
  <project> --client`; `fonts.py width <font file> "<text>" --size <px>` vs a still (> 3 % off = fallback face).

## 4. House timing in frames (30 fps)
Ozen eases are cubic-beziers (`reference/ozen/craft.md` §3; inline: `easing: Easing.bezier(0.14, 1, 0.24, 0.95)`).
Library curves (`LAND`, `SWIPE`, …) are measured at 60 fps and belong to library transition JSONs. Names collide (house
`whip` ≠ library `WHIP`): keep house eases under a prefix.
```ts
// src/lib/house.ts: Ozen eases (craft.md §3). A project file; the starter's curves.ts stays a library copy.
import {bezier, lerp, linear, prog} from './curves';
export const H = {
  cruise: linear,                               // drift, camera creep, counters, fades
  glide: bezier(0.40, 0.67, 0.76, 1.00),        // everyday lands, blur-ins, pushes
  softInOut: bezier(0.35, 0.06, 0.65, 0.94),    // colour and ground ramps, travel on screen
  softLand: bezier(0.28, 1.00, 0.72, 0.93),     // text rises, panels, scale-ins
  snapSettle: bezier(0.14, 1.00, 0.24, 0.95),   // hero entries, logos, CTA
  whip: bezier(0.28, 0.67, 0.50, 1.00),         // big fast moves landing
  gentleIn: bezier(0.58, 0.00, 0.96, 0.95),     // start of a fade/blur-out, push into a cut
  accelExit: bezier(0.40, 0.00, 0.67, 0.16),    // exits off frame, scale-outs
  crashOut: bezier(0.56, 0.00, 0.71, 0.00),     // exit hitting a hard cut at full speed
  popOver: bezier(0.29, 0.12, 0.29, 1.41),      // late lean to ~1.08: at most once per beat
};
// Value at frame f of a move that starts at frame s, lasts d frames, goes a -> b.
export const mv = (f: number, s: number, d: number, a: number, b: number, c = H.glide) =>
  lerp(a, b, c(prog(f, s, d)));
```
- Durations at 30 fps (medians): move 12 f, scale 11, rotation 10, opacity 6, blur 8, exits 13-14; Ozen big moves ~5 f,
  morphs 15-30 f. Personality sets the range (craft §1): premium 12-24 f, clean tech 8-14, playful 6-10, hype 2-8.
- Stagger: siblings 1-3 f, slightly uneven; words 2-4 f (hook), 4-6 (headline), 8-12 (a voice leads); a group under 0.5 s.
- Holds: ~0.2 s per word, never under 0.45 s once a line is complete; payoff 0.6-1.2 s; 0.3-0.75 s of stillness before
  the climax; end hold 0.6-1.4 s.
- No dead frame: a hold over 3 frames keeps one living thing (1-3 px/f drift, 0.5-1 % scale creep, light moving); the
  starter's 12 px/s grid creep is the pattern. Never an idle breathe/float/pulse loop.
- Default type entrance (`reference/ozen/moves.md` #1), words 3-5 f apart, each through `mv()`: blur 10 → 0 px over
  7 f `H.glide`, rise 4 % of frame height → 0 over 12 f `H.softLand`, opacity 0 → 1 over 5 f `H.cruise` as a helper.
- `reference/intensity.md` quotes speeds in px per 1/60 s at 1080 wide: at 30 fps compare with twice the value per frame.

## 5. Seams
- Plan both sides together (handoff table, `reference/ozen/direction.md` §6): same axis, same direction, matched speed,
  cut mid-motion; one dominant direction per film; 2-3 transition types, repeated.
- Library route: `LibraryTransition` with an approved JSON (only the design board's ids), checked by `preview.py --expect
  <t>=<id>`; at 30 fps its velocity blur per frame doubles (capped at `max_px`): look at the seam frames.
- Carried objects and container morphs (T2, T4) are one component spanning both scenes, driven by ONE progress value;
  two tweens that merely start on the same frame do not read as one move.
- `TransitionSeries` only with a custom presentation whose `presentationProgress` runs through a house ease; never
  `fade()`; `slide()`/`wipe()` only along the film's current. Transition `motionBlur` is a newer API and must match the
  film's blur grammar.
- No 3D-transform transitions (flip, rotate: unreliable renders) and no diagonal `clipPath` wipes (black slivers;
  vendor promo-video). A wipe is a feathered gradient mask painted in B's ground (T7).
- Beat intervals are half-open (`next.from = prev.end`) or overlap by a few frames; a one-frame gap blinks at every seam.

## 6. Formats: one template, a layout per format
Compose 9:16 first ("design the video specifically for portrait"), then re-compose 1:1, 4:5 and 16:9
(`reference/ozen/formats.md` §3): same scenes, a layout per format, never a crop or a `width / 1080` scale of 9:16.
```tsx
// Root.tsx: one registration per format (ids: letters, digits, '-')
const FORMATS = {
  '9x16': {width: 1080, height: 1920}, '4x5': {width: 1080, height: 1350},
  '1x1': {width: 1080, height: 1080}, '16x9': {width: 1920, height: 1080},
} as const;
export type Fmt = keyof typeof FORMATS;
export const RemotionRoot = () => (
  <>
    {(Object.keys(FORMATS) as Fmt[]).map((fmt) => (
      <Composition key={fmt} id={`film-${fmt}`} component={Film} fps={FPS}
        durationInFrames={DURATION_FRAMES} {...FORMATS[fmt]} defaultProps={{fmt}} />
    ))}
  </>
);
// Film.tsx: scenes read positions, sizes and line breaks from the layout
export const LayoutCtx = React.createContext(LAYOUT['9x16']);
export const Film: React.FC<{fmt: Fmt}> = ({fmt}) => (
  <LayoutCtx.Provider value={LAYOUT[fmt]}><Scenes /></LayoutCtx.Provider>
);
```
- `LAYOUT[fmt]` holds the hero box, headline position and size (craft §7: headline 72-110 px at 9:16, 68-100 at 4:5,
  64-96 at 1:1, 76-120 at 16:9; smallest must-read text 34 / 32 / 32 / 40 px), words per line, each photo's subject
  point and the safe box. Vendor minimums (headline 84, supporting 44 px) are not house floors.
- 16:9: claim then proof in sequence, never headline left with the device right; spend the width on camera travel.
  4:5 and 1:1: fewer words per line, bigger product crops, statements a size smaller; recheck holds where lines wrap.
- Safe zones: the starter overlay knows only 9:16 apps. For Ozen, tighten the project's `src/safezones.json` to the
  stricter of starter and Ozen numbers (top / bottom / left / right px): reels 270 / 420 / 80 / 150, tiktok
  260 / 480 / 80 / 160, shorts 260 / 440 / 80 / 140. Other formats: `platform: 'none'` and the Ozen margins (4:5 and
  1:1 at least 60 px per edge; 16:9 96 px sides, 54 px top and bottom, nothing important bottom-right).
- Cover: `npx remotion still src/index.ts film-9x16 out/cover-9x16.jpg --frame=<payoff frame>`, title inside the centre
  1080×1350. Frame 0 is never black or empty.

## 7. Batch variants from data
- One props file per variant: `--props=variants/<id>.json`. Input props shallow-merge over `defaultProps` (a nested
  object replaces the whole default). With a zod `schema`, Remotion 4 only warns on invalid props and renders anyway:
  validate every variant file before the batch.
- Per variant and format, check text width before rendering (`fonts.py width`, or `fitText`/`measureText` from
  `@remotion/layout-utils`), missing glyphs, and every price, date and name against the brief (prices as S$70).
- `calculateMetadata` sets duration, size or props from data or media; `defaultOutName` names `<client>-<video>-<ratio>-v<N>`.
- Many renders: bundle once (`npx remotion bundle --out-dir=<dir>`, field notes) or use the Node APIs `bundle` +
  `selectComposition` + `renderMedia` (`vendor/remotion/remotion-saas/rendering.md`; installs `@remotion/bundler` and
  `@remotion/renderer`). Give each job its own output folder; stop below ~3 GB free disk.

## 8. Captions
- One timing source: Director's words (`transcribe.py`, local provider free; `tighten.py`) in `edit/beats.json`, exported
  as `WORDS` in `beats.ts`. No re-transcribing in Remotion (`@remotion/whisper-webgpu` installs, downloads a model, needs a
  GPU). Clean words first (audio events, zero-length duplicates, quote marks, `…`: field-notes `tools.md`); confirm names.
- Ozen captions: inside the safe zone, two lines at most, 40-48 px on 9:16, the brand's type, in fixed slots so lines do
  not re-centre per word, plus an `.srt` file when voiced (no Director script writes `.srt` yet: build it from `WORDS`).
  Director's default (one heavy word at a time, `captions.py`) is for storytelling and faceless videos; lock the
  caption system in the style lock.
- With `@remotion/captions` (install): map `WORDS` to `Caption` `{text: ' ' + word, startMs, endMs, timestampMs: null,
  confidence: null}`, a leading space per word. Basic Captions element: `npx remotion elements use … --dry-run` first,
  ≥ 4.0.543, network. An `.srt` from the client: `parseSrt()` inside `delayRender` (`import-srt-captions.md`).
- No-Remotion route: render without captions, then `captions.py` PNG frames + ffmpeg overlay (rawcut stays caption-free).

## 9. Audio and voiceover
- Order: script approved → `tts.py` dry run → cost → yes → `--send` → `transcribe.py` → `tighten.py` →
  `beats.py build --fps 30` → picture. Not promo-video's loop of regenerating ElevenLabs takes until they fit the
  animation: every take is a paid call. VO rules: `reference/ozen/sound.md` §4 (words on screen 0-2 f before heard).
- Deliverable sound is mixed outside Remotion: render the picture `--muted`, mix with `scripts/mix.py` (SFX transient on
  the event, ducked bed, -14 LUFS, -1 dBTP, stems), mux with ffmpeg. An `<Audio>` in a `<Sequence>` sounds ~2 frames
  late (AAC priming ≈ 1.3 f at 30 fps, shotcraft S5): use it for Studio preview, or store `latency_frames` in
  `edit/cues.json`.
- When `<Audio>` is used: every SFX `<Sequence>` gets `durationInFrames` = the file length (otherwise dozens of open
  elements and Studio drops the bed); a no-music version removes the track (`null`), never volume 0; versions with and
  without the bed come from one timeline through a prop (shotcraft's `bgm`).
- Vendor remote SFX (`remotion-markup/sfx.md`, meme sounds on remotion.media) are not for client films: local files from
  `sfx_catalog.py`/`sfx_synth.py`, licences in `edit/assets.json`, 3-5 SFX kinds per film (`reference/ozen/sound.md` §3).
- Mux (mix.py matches the length, so no `-shortest`): `ffmpeg -nostdin -i out/film-9x16-v1.mp4 -i edit/mix_v1/mix.wav
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -ar 48000 -movflags +faststart final/<client>-<video>-9x16-v1.mp4`.

## 10. Effects
- Default: CSS transforms, `filter: blur()`, gradients and masks; no install, works on 4.0.535.
- `@remotion/effects` (blur, glow, lightLeak, vignette, halftone, chromaticAberration, …): newer versions, install,
  only on components with an `effects` prop (`Img`, `Video` from `@remotion/media`, `Solid`, `@remotion/shapes`) or
  inside `<HtmlInCanvas>`; WebGL needs `Config.setChromiumOpenGlRenderer('angle')` or `--gl=angle`. House limits: one
  light logic per film (a glow, beam or horizon that changes with the mood), glow only as the brand's light, glitch at
  most 6 f between product and brand (T16), no scanlines or chromatic aberration as decoration.
- Motion blur: ONE grammar per film (craft §12). Options: the starter's velocity-following directional blur; the
  showcase's shutter stack (0.4 f shutter, 4-24 sub-frames, copies at opacity 1/(i+1),
  `library/playbooks/showcase/motion-showvideo/`); vendor `HtmlInCanvasMotionBlur` (newer versions).
- `filter`/`backdrop-filter` inside a CSS-scaled container rasterises at base size and upscales (stair edges past ~1.3×
  zoom): draw such elements in screen coordinates. Sharp text in 3D or zoom: CSS `zoom` (layout-level) instead of
  `transform: scale`, 2× page textures, 4× hero crops (shotcraft Q2, `template/src/aifl/live/PageCam.tsx`).
- SVG filters: `filterUnits="userSpaceOnUse"` with a fixed region (percentage regions erase flat lines) and
  `color-interpolation-filters="sRGB"`. CSS `brightness()` multiplies where ffmpeg `eq` adds: check a grade on one frame.
- `@remotion/rough-notation` marks only where the brief asks; the house hand-drawn ellipse (moves #8) goes on the payoff
  word once. `@remotion/lottie` (with `delayRender`) can host a Skottie-built scene inside a batch template.

## 11. video-shotcraft: product promos from real page captures
**What it is** (`vendor/video-shotcraft/`, Apache-2.0): 124 shot cards in `references/shots/<category>/`, in Chinese:
frontmatter (一句话 one line, 适用 use when, 时长 duration, 能量 energy), then 意图 intent, 动效核心 motion core, 参数表 parameters,
已知坑 known traps (命门 = values that must not drop) and 参考实现 the demo path. **Ink Press** (`template/`) is a finished
36.2 s 1920×1080 @ 30 promo: paper ground #f2eee6, ink type, serif headlines, amber accent, the PageCam 2.5D page camera,
four title cards between feature scenes, a bottom caption bar, warm-white flash cuts, SFX only; Remotion 4.0.484, React 19.
**Not bundled here:** `assets/` (lib components, capture and Freesound scripts), `gallery/`, `workbench/`, `publish/`,
`demos/_fixtures/`, the template's textures and audio. 59 of the 124 cards have their demo TSX here, and those import
the missing fixtures: read them as the tuned parameters, do not expect them to compile.
**In an Ozen film:**
1. Director's gates stay (brief → … → storyboard → animatic); shotcraft's autonomous mode never skips them.
2. Capture real UI only with the client's permission and a yes for the headless browser: 2× full-page screenshots,
   transparent element cutouts, `layout.json` boxes; customer, personal and live data frozen, faked or blurred first.
3. For each must-show feature pick a card by frontmatter, read it whole, keep its 命门/已知坑 values, give each technique
   one hero appearance per film, and re-skin everything in the client's brand (its rule 2 matches the house).
4. Fly-ins land in real layout slots (Q9); text stays sharp in 3D (Q2); no handheld shake (Q3); a glint at most once,
   on the hero, clipped to its radius (Q4); measure rendered text height, not `fontSize` (Q11).
5. Stills of 2-3 frames per shot while building; a fresh-context review against `references/final-review.md`; then §15.
**House overrides:** 9:16 master, not 16:9; Ozen pace (motion in frame 0, something new every ~0.75 s) over a ≥ 3 s
opening arc; no title-card and caption-bar deck structure; a flash cut at most as the film's one 3-4 f dip; few words
over "caption every segment" (C1); the ending is the logo resolving from the motif, not a "group photo" with stage light
and gold dust (Q8); typewriter cards only inside the product's field; neon cards only as the brand's own light. Template
audio licences are partly unverified (`template/public/audio/ATTRIBUTION.md`); its screenshots are another product's.

## 12. Render
```bash
npx remotion compositions src/index.ts                                       # ids, fps, size, frames
npx remotion still  src/index.ts film-9x16 out/qa/s03-f142.png --frame=142   # stills before videos
npx remotion render src/index.ts film-9x16 out/range-v03.mp4 --frames=60-179 --scale=0.5
npx remotion render src/index.ts film-9x16 out/film-9x16-v1.mp4 --muted --props=variants/acme.json
```
- Always pass the composition id. Full renders of long builds only when the user asks (house and vendor agree). Newer
  CLIs render several stills with `--frames=0,30,90 --image-format=png` as zero-padded `element-NN.png`: list the folder.
- Codec: the starter writes h264 yuv420p; raise quality with `--crf`. Ozen master (`reference/ozen/formats.md` §4):
  constant 30 fps, yuv420p, faststart, AAC 48 kHz; confirm with `ffprobe` (an approved Remotion final once came out
  yuvj420p without faststart). Agencies: ProRes 422 HQ through ffmpeg.
- Alpha: `--image-format=png --pixel-format=yuva444p10le --codec=prores --prores-profile=4444` (.mov, for editors) or
  `--image-format=png --pixel-format=yuva420p --codec=vp9` (.webm, for browsers). Embedded transparent clips need
  `<OffthreadVideo transparent>`; Chrome and Studio cannot play ProRes.
- Use Remotion's bundled browser; no `--browser-executable` unless asked. `--concurrency` for CPU-bound scenes;
  `--timeout=180000` (ms) for slow assets; close Studio during long CLI renders (both rarely fit in RAM).
- Long or heavy renders: blocks of `--frames=a-b --muted`, joined with ffmpeg concat `-c copy`, audio muxed once; check
  that each output's mtime changed (a failed re-render can leave the old file looking like success).

## 13. Silent failures (seen in real productions)
- A `director.beats/1` file read by an OLD copy of the starter's `beats.ts` (before this bundle's fix): NaN beats, blank frames (§2).
- Long-GOP, variable-frame-rate or non-faststart sources hang `OffthreadVideo` late in a render ("Request closed"):
  re-encode first: `ffmpeg -i in.mp4 -c:v libx264 -crf 18 -pix_fmt yuv420p -r 30 -vsync cfr -g 15 -movflags +faststart`.
- The legacy `<Video>` can hang `remotion still`: muted `<OffthreadVideo>` plus one audio bed (vendor 4.0.548 uses
  `<Video>` from `@remotion/media`: test a still). Each clip needs its own `<Sequence from premountFor={fps}>`, or it plays
  from frame 0 or flashes black at the cut; trims only offset inside a Sequence; it samples ~1 frame late.
- `delayRender(...) not cleared` or "disk space is low": usually memory (Studio open, parallel renders), not code; look
  further up the log for `EPIPE`/`SIGTERM`.
- Studio re-submits a remembered render when its tab reconnects (queue in localStorage): clear it or use another port.
  Studio caches media by file name: a replaced file needs a new name.
- Composition ids accept letters, digits and `-` only (`no_music` fails); Folder names letters, digits, hyphens.
- `<Loop>` inside a card needs `layout="none"`; `return null` or `display: none` for rows not yet due makes layouts jump
  (use `visibility: hidden`); `em` gaps resolve against 16 px unless the container sets `fontSize`; `tabular-nums` on a
  whole string widens its separators (apply it to the digit spans).
- Anything on its own clock (a GIF outside `@remotion/gif`/`AnimatedImage`, Lottie outside `@remotion/lottie`, three.js
  `useFrame`, CSS animation) differs between Studio and the render.

## 14. Licence
- Remotion is free for individuals and small companies; companies above the free tier need a paid company licence
  (`THIRD_PARTY.md`, `LICENSE.md` §4). Ozen Digital sells videos: before the first client delivery from Remotion the owner
  checks the current terms (licence, FAQ, terms and pricing links in `vendor/remotion/remotion-license/GUIDE.md`) and the
  decision goes into the project log. Never decide it for the user.
- Newer CLIs take `--license-key=<key>` (or `free-license` when eligible) and `--is-production=false` for test renders;
  this reports usage to Remotion. Pass a key only when the owner has one.
- The vendored Remotion skills have no licence file ("private use only", `vendor/remotion/SOURCE.md`): read them, never
  ship them. video-shotcraft (Apache-2.0) and promo-video (MIT) cover code, not their media.

## 15. QA hooks: nothing is shown before these pass
1. Hero frame as a still first, then 2-3 stills per shot (mid-entry, peak, settled), looked at at phone size.
2. After every change, a range preview: `python3 "<skill>/scripts/preview.py" --engine remotion --project
   "<project>/remotion" --composition film-9x16 --from 1.0 --to 3.0 --out "<project>/preview" [--expect 1.4=<id>]`;
   fix every seam WARN. `--out` keeps it in the project (default `<remotion dir>/preview`). preview.py takes seams from
   `t_s`/`frame` and (in this bundle) `start_s`/`start_f` beats; `--seams 1.4,2.2` still works for explicit seam times.
3. Full render → `preview.py --engine video --input <render> --from 0 --to <end>` → `python3 "<skill>/scripts/project.py"
   show <render>` must pass before the render is opened, linked or called ready.
4. `python3 "<skill>/scripts/look.py" <render> --out look --expect <seconds> [--expect-audio]`: quote G0-G3 and the audio
   numbers (`reference/ozen/qa.md`), then judge G1, G4, G5 by eye on `look/sheet.jpg`.
5. `qa.py`, `premium.py`, `sfx_sync.py check … --engine remotion`, `fonts.py check --client`, `lessons.py checklist` as in
   SKILL.md §3; transitions written as data pass `library/tools/check.py`.
6. Every format and batch variant gets its own look.py run and a safe-zone still (`--props='{"showSafeZones":true}'`).

## 16. Go deeper
| Topic | File |
|---|---|
| Router to every vendor topic | `vendor/remotion/remotion-best-practices/GUIDE.md` |
| Markup rules, effects index, media components | `vendor/remotion/remotion-markup/GUIDE.md` |
| `interpolate`, easing, posterize; timing props | `vendor/remotion/remotion-markup/timing.md`, `timing-props.md`, `sequencing.md` |
| `TransitionSeries`, overlays, duration maths | `vendor/remotion/remotion-markup/transitions.md`, `multi-scene-video.md` |
| Compositions, stills, folders; dynamic metadata; zod props; fonts; text fitting | `vendor/remotion/remotion-markup/compositions.md`, `calculate-metadata.md`, `parameters.md`, `local-fonts.md`, `google-fonts.md`, `measuring-text.md` |
| Video, audio, editing timelines, ffmpeg, silence | `vendor/remotion/remotion-markup/embedding-videos.md`, `audio.md`, `video-editing.md`, `ffmpeg.md`, `silence-detection.md` |
| Effects, colour, motion blur, light leaks, HTML in canvas | `vendor/remotion/remotion-markup/effects.md`, `color-correction.md`, `motion-blur.md`, `light-leaks.md`, `html-in-canvas.md` |
| 3D, Lottie, GIFs, maps | `vendor/remotion/remotion-markup/3d.md`, `lottie.md`, `gifs.md`; `vendor/remotion/remotion-maps/GUIDE.md` |
| Studio editability (`Interactive`, `Track`) | `vendor/remotion/remotion-interactivity/GUIDE.md`, `timeline-structure.md` |
| Captions | `vendor/remotion/remotion-captions/GUIDE.md`, `display-captions.md`, `import-srt-captions.md`, `transcribe-captions.md` |
| Render flags, alpha, OpenTimelineIO | `vendor/remotion/remotion-render/GUIDE.md`, `transparent-videos.md`, `opentimeline.md` |
| Server/batch rendering, `<Player>` | `vendor/remotion/remotion-saas/rendering.md`, `player.md` |
| Elements, upgrade, licence, docs lookup, Studio flags, media metadata | `vendor/remotion/remotion-elements/GUIDE.md`, `remotion-upgrade/GUIDE.md`, `remotion-license/GUIDE.md`, `remotion-docs/GUIDE.md`, `remotion-studio/GUIDE.md`, `remotion-multimedia/GUIDE.md` |
| Director starters (general, stickman) | `templates/remotion-starter/README.md`, `src/lib/LibraryTransition.tsx`, `src/lib/curves.ts`, `src/lib/fonts.ts`; `templates/stickman-starter/README.md`, `library/styles/stickman-explainer/rules.md` |
| Approved Remotion showcase (glass UI morph chain, dock, phone CTA) | `library/playbooks/showcase/motion-showvideo/PLAYBOOK.md`, `lessons.md`, `code/motion/msv-motion.ts` |
| Production traps | `library/guides/field-notes/tools.md`, `library/guides/field-notes/hausregeln/werkzeug-fallen.md`, `reference/pitfalls.md` |
| Beats, mix, sync | `reference/beats.md`, `reference/sound.md`, `scripts/beats.py`, `scripts/mix.py`, `scripts/sfx_sync.py` |
| Shotcraft workflow, cards, template, review, aesthetics, sound, beat grid | `vendor/video-shotcraft/GUIDE.md`, `template/TEMPLATE.md`; `vendor/video-shotcraft/references/pipeline.md`, `shots/`, `final-review.md`, `aesthetic-rules.md`, `sound-design.md`, `music-beat-sync.md` |
| Promo structure, VO-to-picture check; porting a Remotion film to HyperFrames | `vendor/promo-video/GUIDE.md`, `promo-patterns.md`, `voiceover.md`; `vendor/hyperframes/skills/remotion-to-hyperframes/GUIDE.md` |
| House look, numbers, seams, review | `reference/ozen/ozen-skill-original.md`, `craft.md`, `transitions.md`, `moves.md`, `formats.md`, `qa.md`; `reference/intensity.md` |
