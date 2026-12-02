# Generative and painted looks

Hand-made and generative looks made in code: seeded p5.js art (flow fields, particles), painted, watercolour and pencil
animation, GIF loops, paper-collage and Vox-style explainers, and the code-made film-style libraries (lemo-opuscar,
huashu-art-motion). Use them when the brief names a texture or an art, print or documentary style, or a beat needs organic,
hand-made motion. Not for crisp brand type, UI or logos (Lottie, HyperFrames) or photoreal shots (Blender, Higgsfield):
brand words, prices and CTAs stay in the brand's real font on top.
Short paths: `ozen/` = `reference/ozen/`, `hausregeln/` = `library/guides/field-notes/hausregeln/` (L-numbers are lesson
ids), field notes = `library/guides/field-notes/`, p5-paint = `vendor/hyperframes-community/p5-paint-animation/`.

## Contents
1. Pick the route · 2. Determinism: frame-accurate or it breaks · 3. p5.js generative art · 4. Painted, watercolour,
pencil · 5. GIF loops · 6. Collage and Vox-style explainers · 7. Film-style libraries · 8. Fitting it into the film ·
9. Go deeper

## 1. Pick the route
| Look | Route | Runs on | Installs and costs (ask first) | Commercial |
|---|---|---|---|---|
| Seeded generative art: flow fields, particles, noise, packing | `vendor/fx-generative/algorithmic-art`, ported into a seek page (§3) | p5.js or plain canvas | p5 from a CDN or npm; the starter's `npm install` | yes (Apache-2.0) |
| Handwriting that writes itself, photo → painting, clip → living painting | p5-paint (§4) | p5 2.3.2 (LGPL-2.1), p5.brush 2.2.1, puppeteer 25.9.0 | `sh scripts/setup.sh` = `npm ci` + a Chrome for Testing download | yes |
| Watercolour cartoon character short | companion `claude-animation-base` | p5.js + p5.brush | install, then `npm install` in the project copy; a GPU helps | yes, never its Clawd character |
| GIF loop (sticker, email, cover, Slack) | MP4 master → ffmpeg palette, or `vendor/fx-generative/gif-creator` (§5) | ffmpeg, or PIL + imageio | `pip install pillow imageio numpy` | yes |
| Paper-collage / halftone B-roll for one spoken line | companion `gbro-collage-broll` | Gemini first/last-frame animation | paid per video; expects an image generator | yes |
| Vox-style "why is X everywhere", 60–90 s | `vendor/hyperframes-community/vox-explainer` (also companion `vox-explainer`) | HyperFrames | Node 22+, `npx` downloads the pinned HyperFrames; TTS/ASR APIs | yes (Apache-2.0) |
| Vox-style 30–60 s, one HTML file, on twos | `vendor/charlie-motion-graphics/vox-explainer` | any renderer that steps `window.seek(t)` | HyperFrames export (install: ask) | yes |
| Vox-style vertical with multiplane depth | companion `vox-editorial` | ffmpeg | Higgsfield credits; Kokoro free or ElevenLabs paid | yes, keep its NOTICE |
| Vox-style generated end to end from a topic | companion `vox-director` | ffmpeg | Atlas Cloud images, motion and voice: paid | yes |
| A film in a named art, print or documentary style | companion `lemo-opuscar` (§7) | its renderer (Node, Chromium, Python) | clones its library from `main`; npm, venv, voice and music tiers | films yes; docs CC BY-NC |
| Art styles or explainer grammars (Kurzgesagt, Vox, whiteboard, 3b1b, finance chart) | `vendor/huashu-art-motion` (§7) | its Playwright engine | uv, Playwright Chromium; optional paid voice and images | yes (MIT) |
Companions: `companions.py show <name>` → say who made it and its licence → `install <name>` (dry run) → the user's yes →
`--yes`. Load it with the Skill tool and follow its gates; this skill's safety rules and Director's gates still apply.

## 2. Determinism: frame-accurate or it breaks
Every route renders offline, frame by frame. A frame must be a pure function of its index, or the render differs from the
preview and a re-render of one scene no longer joins the rest.
- **Time = frame / fps.** No `millis()`, `deltaTime`, `Date.now()`, `performance.now()`, `requestAnimationFrame` state,
  CSS animations or `setTimeout` in anything captured. p5's `frameCount` is only a clock when every frame renders once, in order.
- **Seed everything:** p5 `randomSeed(seed)` and `noiseSeed(seed)` (algorithmic-art); `Math.random` replaced by a seeded
  generator (p5-paint's harness does it with `--seed`; Director's HTML starter offers `Curves.hash` / `noise1`); Python
  `random.seed`, `numpy.random.default_rng(seed)`. Lock the chosen seed with `project.py lock-style`.
- **Per-element randomness from a hash, not a shared stream:** `hash(cell, pass, seed)`. With one sequential stream, a
  stroke skipped this frame shifts every later stroke and the whole painting reshuffles
  (`vendor/huashu-art-motion/references/18-媒介层与角色入画.md`).
- **History** (trails, particle physics, accumulation buffers, a lagging camera): bake it once at load, stepping 0 →
  duration at a fixed dt (Barty: 1/240 s), store per frame and let `seek(t)` read it; or render strictly in order from
  frame 0 in one process and never seek (p5-paint's harness advances its paint generator `--spf` strokes per frame).
  Accumulate in float: 8-bit accumulation bands (`hausregeln/motion.md` §5).
- **Loops:** `seek(t)` reads `t % duration`; start a simulation in the state the loop begins in; draw effects that straddle
  the seam at both ends (Barty explainers, "page contract").
- **Stepped motion is style, not stutter,** when it comes from the frame: `floor(t * 12) / 12`. On twos = 12 fps on 24p or
  15 fps on 30p (12 fps inside 30p gives an uneven 2/3 cadence). Vox: elements step at 12 fps over a smooth camera
  (`stepEase`, a pure function of progress); painted motion at 12 fps duplicated onto 24/30 (p5-paint); rubber hose 12 fps,
  shadow puppet 10 fps (huashu).
- **Boil without flicker:** reseeding the whole frame at 8 fps reads as flicker (huashu measured frame differences of
  18–20, more than a transition). Keep stroke positions fixed and move the direction field continuously; boil only line
  art or one motif region; p5-paint's video repaint locks its stroke lattice on frame 1.
- **Fonts and images load before the first captured frame:** embed fonts as base64 `@font-face` and fail loudly when one is
  missing (Barty explainers; `templates/html-starter/lib/runtime.js`; L0036).
- **Prove it:** render one time twice and compare canvas pixels, not encoded files (x264 drifts; p5-paint gotchas):
  `node render.mjs ... --verify-seek` in Director's HTML starter (middle → first → middle frame); huashu's `qa.py` reports it.
```js
// seek(t) page: seeded, history baked once, every frame a pure function of t
const FPS = 30, DUR = 6, SEED = 7, DT = 1 / 240, N = 600;
const hash = (i, k) => { const x = Math.sin(i * 127.1 + k * 311.7 + SEED * 74.7) * 43758.5453; return x - Math.floor(x); };
const P = Array.from({ length: N }, (_, i) => ({ x: hash(i, 1) * 1080, y: hash(i, 2) * 1920 }));
const field = (x, y, t) => Math.sin(x * 0.004 + t * 0.6) + Math.cos(y * 0.003 - t * 0.4);   // continuous in t
const TRACK = [];                                        // bake once: one snapshot per output frame
for (let f = 0, s = 0; f <= DUR * FPS; f++) {
  for (; s * DT < f / FPS; s++) for (const p of P) {
    const a = field(p.x, p.y, s * DT) * Math.PI;
    p.x += Math.cos(a) * 90 * DT; p.y += Math.sin(a) * 90 * DT;
  }
  TRACK.push(P.map(p => [p.x, p.y]));
}
function seek(t, ctx) {                                  // same t, same pixels, in any order
  const pts = TRACK[Math.min(TRACK.length - 1, Math.round(t * FPS))];
  ctx.clearRect(0, 0, 1080, 1920);
  for (const [x, y] of pts) ctx.fillRect(x, y, 2, 2);
}
```

## 3. p5.js generative art
- **Vendor flow** (algorithmic-art): write an "algorithmic philosophy" (4–6 paragraphs), then an interactive viewer from
  `vendor/fx-generative/algorithmic-art/templates/viewer.html` with seed navigation (prev, next, random, jump), parameter
  sliders and a PNG download. Use the viewer to explore with the user; once a seed and parameters are chosen, port the
  algorithm into the film's seek page (Director HTML starter: `<canvas id="stage">`, `window.__director`; or HyperFrames)
  and lock both values.
- The viewer's fixed Anthropic-branded chrome (Poppins/Lora UI, sidebar) is the tool, never the film. The art takes the
  brand palette (3–6 hex). Original algorithms only; never imitate a living artist's signature work.
- **Earn its place** (house FX rule): build the world (a brand ground that lives: a drifting field, grain), carry (particles
  converge into the logo or the product's shape: convergence T21, chaos to order, `ozen/transitions.md`), reveal, or show
  real data (one particle per real record, never invented quantities).
- **Composition:** one hero; density with calm zones; generous negative space where type will sit; judge on a still at
  phone size.
- **Motion:** the field evolves continuously; particles enter with a role curve and settle; a convergence seam hands over
  its speed (`hausregeln/motion.md` §3); the camera never overshoots.
- **Performance:** thousands of particles with trails at 1080×1920 are offline-only; draw glows and gradients once to an
  offscreen canvas and move that (Barty speed note); keep the page exactly at output size.
- **Render:** Director HTML starter (`node render.mjs --out out/x.mp4 --fps 30`, range checks with
  `preview.py --engine html --project <dir> --from A --to B`) or HyperFrames when registry FX sit around it.

## 4. Painted, watercolour, pencil
Three flows of p5-paint, run from its `scripts/` after `sh scripts/setup.sh` (yes first), outputs to absolute project paths:
| Input | Flow | Core command | Dials |
|---|---|---|---|
| A phrase | A: write-on, pen-tracked | `node render-anim.mjs sketches/handwriting.anim.js out.mp4 --size 1600x900 --fps 24 --seed 7 --hold 12 --inject 'PHRASE="...";SIZE=170'` | `SIZE`, `INK`, `BRUSH` ("2B", "crayon", "charcoal"), `PAPER=1` |
| A photo | B: repaint; paint-on film | `node render-anim.mjs sketches/repaint.anim.js out.mp4 --size 720x900 --seed 3 --image photo.jpg --fps 14 --hold 40 --inject 'STYLE=0;DETAIL=3;SUBJECT="0.5,0.5,0.44,0.55"'` | `STYLE` 0 pastel / 1 gouache / 2 charcoal, `DETAIL` 1–5, `LOOSE`, `SAT` |
| A clip or Live Photo | C: living painting | `node render-video.mjs clip.mov out.mp4 --size 720x900 --fps 12 --seed 7 --inject "STYLE=0;DETAIL=2"` | `WORLD=1` (pans only), `MASKED=1` with matted frames |
- Not for crisp or brand-accurate text, photoreal output, clips over ~10 s (5–20 s per frame) or live pages.
- **Duration is emergent:** frames = strokes ÷ `--spf` + `--hold`, seconds = frames ÷ `--fps`. Measure the output, then
  fit the beat with `--spf` or a retime in ffmpeg; never frame-blend a 12 fps painting. Word sync (recipe A2): start each
  word's strokes at its time in `edit/beats.json`.
- **Camera in post:** crop along `out.track.json` (pen position per frame) with exponential lag (gain 0.1–0.15) and y locked
  to the text baseline, never the pen tip; flow B prints a `subject-done` frame for a zoompan pull-out (cosine ease over
  ~28 frames, upscale 2× lanczos first).
- **Inputs:** crop to the subject first (face size is destiny; 4:5 or 9:16); grade dark sources with gamma only
  (`eq=gamma=1.2`): saturation boosts turn shadow noise into teal paint; Live Photos: the paired `.mov`, motion measured,
  only the calm window painted, ping-pong for a loop.
- **Gotchas** (`vendor/hyperframes-community/p5-paint-animation/references/gotchas.md`): p5 2.x has no `preload()` (await
  `loadImage` in an async `setup`); `brush.scaleBrushes()` once per page; integer pixel indices; one stroke = one
  `brush.spline()` (split strokes bead); the first frame is painted twice; even dimensions for x264; the `.mov` path can
  drop alpha (check one frame's alpha share).
- **House:** handwriting is a pen path, one pen at a time, never a script font (`hausregeln/text-captions.md` L0148, L0187):
  flow A fits; check a 15-step contact sheet. Drawn figures follow `hausregeln/figuren-2d.md`.
- **Character shorts:** companion claude-animation-base (watercolour fills, boiling ink, brush-wipe transitions, headless
  renderer with sheets). Its sample character Clawd is Anthropic's trademark: private tests only; build an own character.

## 5. GIF loops
- **Brand loops:** build the loop in the film's engine (`t % duration`, seam effects drawn at both ends), render lossless
  frames, then one palette pass (charlie loop-cover):
```bash
ffmpeg -y -framerate 20 -i frames/%04d.png -filter_complex \
  "split[a][b];[a]palettegen=max_colors=128:stats_mode=full[p];[b][p]paletteuse=dither=none" -loop 0 loop.gif
```
  One global palette avoids frame-to-frame palette flicker; `dither=none` keeps flat brand colours clean (gradients may
  need a dither).
- **Timing:** GIF delays are stored in hundredths of a second: use 10, 20, 25 or 50 fps. 30 fps (33.3 ms) is rounded and
  drifts; very short delays are slowed down by browsers.
- **Frame 1 is the cover:** rotate the loop so frame 1 shows the finished picture (inboxes and link previews show it).
  Measure the seam: last vs first frame ≈ an ordinary frame-to-frame difference (loop-cover targets at 896×640, 180 frames,
  20 fps: seam 0.0–0.3, excursion 0.7–2.8, 0.6–2.3 MB). Some upload tools turn a GIF into a PNG: check the link.
- **gif-creator** (Slack-tuned): emoji 128×128 under 3 s, message 480×480, 10–30 fps, 48–128 colours; `GIFBuilder`
  (PIL frames → imageio), `validate_gif` / `is_slack_ready`, `vendor/fx-generative/gif-creator/core/easing.py` (skip its
  bounce and elastic).
- Ozen offers web extras on request, not by default (`ozen/formats.md` §4); a GIF is one of them.

## 6. Collage and Vox-style explainers
- **Shared grammar:** the argument on a desk of real material, the camera an investigator's eye; elements step at 12 fps
  over a smooth camera; torn paper, halftone, grain, one marker colour, a recurring carrier (vox-explainer's yellow circle).
  Real artifacts (public-domain archives such as Wikimedia Commons and the Library of Congress, screenshots, filings);
  shapes that imitate an artifact read as slop. Every on-screen fact has a source; "looks like", not "is"; never Vox's logo
  or a hint of affiliation.
- **vox-explainer** (hyperframes-community), 60–90 s:
  - Topic mode (its plain-sight filter guides ideas, never refuses a chosen topic) or source mode (the user's documents
    and links: mine the on-ramp, tension, turn, mechanism and receipts; one storyline; beats the source can't fill are cut).
  - Spine: FAMILIAR 15 % → DIG (person + date) 5 % → STORY 15 % → ARTIFACT 10 % → MECHANISM the viewer verifies 20 % →
    SECOND WIND 15 % → THESIS in the circle 10 % → CLOSE mirrors the open 10 %.
  - Technique floor, declared in the beat map: ≥ 1 zoom-isolation swap, ≥ 1 inverse zoom-through on a payoff, ≥ 2
    drive-pasts, ≥ 1 background-dropped cutout, ≥ 1 newsprint layering, the circle reveal; static cards ≤ ⅓ of beats; no
    two consecutive beats with the same layout or treatment. A push into a photo continues as a background dropout or a
    full-frame hold with callouts, never a cut to something unrelated.
  - Gates: lint 0 errors; zoom-isolation seams aligned on rendered frames (carrier centres ≤ ~30 px, size ≤ ~10 %);
    largest gap between authored events ≤ 3 s per beat; one keyframe per beat looked at.
  - Asks first: any TTS or transcription API (provider, data, cost); `npx hyperframes tts` (local Kokoro) is the free voice.
- **charlie vox-explainer**, 30–60 s: ask for the question, sourced facts, colours and size, then wait; 8–14 shots, one
  sentence each, the last ≤ 5 words; shot types kinetic statement, paper cards, before/after, label call-out, counter,
  grid; stepped on twos at 24 fps, no typewriter, no glow, no bounce; captured frames checked against the fact list.
- **huashu y2 Vox:** parameterised clips from a JSON spec (`render.py --spec`), smooth camera, elements at 12 fps.
- **Companions:** vox-editorial (vertical, multiplane depth, kinetic editorial type), vox-director (generated end to end:
  paid), gbro-collage-broll (one collage B-roll per spoken line: paid). herk's
  `vendor/herk-edit-kit/style-library/01-vox-explainer/DESIGN.md` describes a Vox card look (its cards are not bundled).
- **House over vendor:**
  - vox-explainer's LOOK GATE forbids inheriting brand tokens (measured ink `#1a1a1a`, yellow `#FFE619`, process blue
    `#66CFFF`, Archivo Black); Ozen's look grows from the client's brand sheet. For client work ask once: the Vox grammar in
    the brand's skin, or the editorial palette as an explicit choice; then `lock-style`.
  - Its dead-time sweep flags stills over 3 s; Ozen allows no hold over 3 frames without a living element
    (`ozen/craft.md` §6): the house threshold wins. Grain, boil and gate weave are grade, not life
    (`vendor/hyperframes-community/vox-explainer/references/motion-continuity.md`).
  - charlie's "write a score in code" conflicts with L0052: recorded CC0 kits and a licensed bed
    (`reference/engines/video-editing.md` §10).
  - One visual register: re-screen photoreal PNGs into the halftone, sticker keylines off via alpha erosion (field notes
    `craft.md`, "Graphics").

## 7. Film-style libraries
### lemo-opuscar
- A library of ~66 code-rendered film styles (`companions.json`): impasto oil, watercolour brush, ukiyo-e, satellite
  briefing, exploded teardown, 1920s newsreel, map explainer, LiDAR survey, data physicalisation and more, with a director
  workflow, renderer, Kokoro voice and synthesised music (`pluck.py`).
- `vendor/lemo-opuscar/scripts/setup.sh` (read it; run only after a yes):
  - No argument: finds the library (`$LEMO_OPUSCAR_HOME`, else the clone you stand in, else `~/lemo-opuscar`). First run:
    shallow, sparse `git clone` of `https://github.com/lemomo-ai/lemo-opuscar.git`, branch `main` (guides, `core/` tools,
    every `STYLE.md`; demo sources, gallery and posters left out). Later runs fetch and `reset --hard` to the newest `main`:
    unpinned, and edits inside that clone are lost (own styles live in `~/lemo-my-styles/`). It lists missing tools (git,
    Node 20+, ffmpeg 7+, Python 3.11+ or uv) and prints `LIB=<path>`.
  - `deps`: `npm install` in the library, Playwright `chromium-headless-shell`, a `.venv` with `requirements.txt`;
    `deps voice` adds TTS packages and the Kokoro model (`tools/fetch.sh voice`); `deps music` adds numba for `pluck.py`.
  - `demo <slug>`: one style's demo source and poster, for reference after the treatment is written (Edit & Documentary
    styles before it). Styles marked ✦ also need an image generator the user provides.
- Then read `$LIB/AGENTS.md` and follow it (Start → style or own style → one round of questions → `TREATMENT.md` →
  production) and deliver what `$LIB/DIRECTOR.md` §11 lists; the project folder sits where the user started; tools run from
  `$LIB` with the project's absolute path. Log the library commit (`git -C "$LIB" rev-parse HEAD`): `main` moves.
- Licence (`vendor/lemo-opuscar/LICENSE`, `REUSE.toml`): code MIT; every Markdown file (each `STYLE.md`, and
  `vendor/lemo-opuscar/GUIDE.md`) CC BY-NC 4.0 plus a permission to follow and adapt them for your own films, client films
  included, and to ship them inside that film's project files, but not to redistribute them or build them into a product.
  Films you make are yours, no credit needed. Reusing a demo film or still needs the CC BY 4.0 credit "Lemo-Opuscar by
  Lemomo (LemoLab)" + link; six demo narration tracks, Clawd and third-party marks carry no licence.

### huashu-art-motion (Chinese docs; summary)
- Art and explainer animation in code: 36 implemented styles plus 17 research recipes, 9 explainer grammars, a voice-led
  film engine with framing checks; people come from AI-generated frames composited in code.
- **Styles** (`vendor/huashu-art-motion/references/风格配方/INDEX.md`, each rated ★–★★★ with its known weakness). Material
  layers that sit on any subject: Van Gogh flow-field strokes (★★★, the benchmark), impressionism, Seurat, Ghibli
  watercolour, ink wash, Lichtenstein pop, 8-bit, vaporwave, Shinkai light, Rembrandt (★, redo), cubism, Matisse cut-outs,
  contemporary flat, constructivism, Bauhaus, Pompeii mosaic, early ray-traced CGI. Era specimens for speedruns and
  time-travel films: cave, Egyptian tomb, Greek black-figure, Gothic illumination, Renaissance sfumato, Mucha, Klimt,
  Munch, Dunhuang, Kusama, Dalí, Hopper, Kirby, Monet, Haring, 1930s rubber hose. Research cards 38–55 scored under 80:
  not production. The sample films all share one room composition: recompose for the subject.
- **Grammars** (`vendor/huashu-art-motion/references/09-视频动画语法.md` §2): a mechanism → t1 3Blue1Brown or y1 Kurzgesagt;
  news or history with sources → y2 Vox; a personal story → y4 storytime; lists and key lines → y5 kinetic type; product
  or tutorial → t2 keynote UI; numbers and trends → t3 finance chart; step-by-step reasoning → y3 whiteboard; plus y6
  presenter explainer. Eight render as exact-length clips from a JSON spec (`render.py --spec`, ≤ 8 s per clip).
- **Workflow** (its "rail" for other models): shot table (`vendor/huashu-art-motion/references/镜头表模板.md`) with the
  style locked first (one style, one palette of 3–6 hex, no blue-purple, a character rule) → `scripts/storyboard_lint.py`
  until no red → one clip per shot at one size and fps (default 1920×1080@30; set 1080×1920 for the Ozen master) →
  concat → its own `scripts/qa.py` (not Director's) → an independent reviewer → `scripts/deliver.py` (red: fast-motion
  frames under 3.5 %, ≥ 0.3 s of near-empty frames mid-film, blue-purple frames ≥ 30 %). Director's gates run as well.
- **Its director's rules, translated:** don't move the camera while the picture moves itself or the viewer reads; slow
  pushes, trucks and pull-outs for transitions, a fast push or slam only for reveals, turns, key numbers and jokes; push
  in, then come back out (never three push-ins in a row: the author rejected 48 push-ins in 102 s as "not smooth at all");
  not one rhythm for every shot ("like a PPT"); in art styles the painting is always alive (one main action and 2 looping
  motifs per act); real material is the main picture, code explains and frames it; one style and palette to the last frame
  (people and props in the same brush); no blue-purple gradients, purple starfields or neon ("AI slop"); a new direction
  = three options with different compositions.
- **Six failure modes:** page-flip PPT (header, page numbers, bullet fades, one camera move, a quote-card ending); copying
  the demo; no concrete object; dead background or empty frame; painting in code what real material shows; the obvious
  AI look (blue-purple, a style collage, code-drawn chibi people and robots, coins with faces).
- **Installs and calls** (each needs a yes): uv, ffmpeg, Playwright Chromium (`uv run --with playwright playwright install
  chromium`); voice = existing audio, the macOS system voice or a paid Volcano Engine clone; images through the host's
  tools with explicit flags (`--allow-paid-api`, `--allow-reference-upload`); settings in `~/.config/huashu/media.json`.
  Skip its 30-day `git ls-remote` version check: the vendored copy is not a git clone.
- **House notes:** its "long stills are fine in explainers" yields to Ozen's living-frame rule in client films; flat-cartoon
  cards 37 (Rick and Morty) and 52 (South Park) imitate living IP: keep them out of client work; never reuse its sample
  characters, compositions or demo assets.

## 8. Fitting it into the film
- Style frame first: one still at delivery size, judged at phone size before animating; a new style direction gets three
  options with different compositions (huashu's hard gate, Director's two designs).
- The usual loop: `preview.py --engine html --project <dir>` for seek pages or `--engine video --input <render>` for vendor
  renders, range by range; `project.py show` before anyone sees it; `look.py`, `qa.py`.
- Seams: the painting performs the transition (brush wipe, paint-on, a carried object, a zoom-isolation swap), never a
  crossfade; joining engines uses a carried-object seam (`ozen/pipeline.md` §1, `hausregeln/motion.md` §3).
- Every archive image, CC or public-domain file and generated element goes into `edit/assets.json` with source and
  licence; `assets.py credits` for CC BY lines.
- Sound: painted and collage films get the same measured pass (`reference/engines/video-editing.md` §10).

## 9. Go deeper
| Topic | File |
|---|---|
| Engine choice, determinism rules for every engine | `reference/engines/README.md` |
| Canvas or p5 inside HyperFrames (`hf-seek`), three.js depth for collage | `reference/engines/hyperframes.md` (§14 determinism), `reference/engines/threejs.md` |
| Generative p5.js art, seed viewer | `vendor/fx-generative/algorithmic-art/GUIDE.md`, `templates/viewer.html`, `templates/generator_template.js` |
| Painted flows, recipes, failure modes | `vendor/hyperframes-community/p5-paint-animation/GUIDE.md`, `references/flows.md`, `references/gotchas.md` |
| GIF builder, Slack limits | `vendor/fx-generative/gif-creator/GUIDE.md`, `core/gif_builder.py` |
| Seamless looping cover GIF, seam measurement | `vendor/charlie-motion-graphics/loop-cover/GUIDE.md` |
| Vox collage explainer (HyperFrames): script, layout, motion, seam gate | `vendor/hyperframes-community/vox-explainer/GUIDE.md`, `references/vox-collage-motion.md`, `references/motion-continuity.md`, `references/seam-gate.md` |
| Vox explainer in one HTML file | `vendor/charlie-motion-graphics/vox-explainer/GUIDE.md` |
| seek(t) page contract, baking history, embedded fonts | `vendor/barty-motion-graphics/explainer-default/GUIDE.md` ("How the page must be built") |
| Director HTML starter (seeded helpers, `--verify-seek`) | `templates/html-starter/README.md` |
| lemo-opuscar setup and licences | `vendor/lemo-opuscar/GUIDE.md`, `scripts/setup.sh`, `LICENSE`, `REUSE.toml` |
| huashu styles, grammars, camera language (Chinese) | `vendor/huashu-art-motion/GUIDE.md`, `references/风格配方/INDEX.md`, `references/09-视频动画语法.md`, `references/镜头语言.md`, `references/04-纯代码绘制.md` |
| Companion skills (collage, watercolour, Vox, lemo) | `companions.json`, `THIRD_PARTY.md`, `templates/companions/claude-animation-base/SKILL.md.tmpl` |
| Motion, seams, blur, handwriting, drawn figures | `library/guides/field-notes/hausregeln/motion.md`, `library/guides/field-notes/hausregeln/text-captions.md`, `library/guides/field-notes/hausregeln/figuren-2d.md` |
| Craft numbers, transitions, formats | `reference/ozen/craft.md`, `reference/ozen/transitions.md`, `reference/ozen/formats.md` |
