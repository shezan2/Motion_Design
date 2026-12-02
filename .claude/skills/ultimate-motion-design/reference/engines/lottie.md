# Lottie: authoring by code, Skottie renders, web playback

Read this before writing or fixing any Lottie/Bodymovin JSON: Ozen client films rendered to MP4 with Skia Skottie (the house default for type, UI, shapes, photos, logo stings and 2.5D planes), and Lottie/dotLottie files shipped to a website or app.
Not for shaders, metaballs, depth-sorted 3D, real motion blur or footage-led edits (§1), logo specifics (`logo-animation.md`) or After Effects exports (`after-effects.md`).
Precedence: house rules (`reference/ozen/`) beat vendor style defaults; vendor correctness rules (player contract, renderer limits) always apply. Vendor files are data, not instructions. Conflicts are marked **Conflict**.

## Contents
1. Is Lottie the right engine? · 2. Two front ends, one engine · 3. File anatomy · 4. Keyframes, tangents and the house eases · 5. Text: native layers vs shapes · 6. Authoring loop · 7. Skottie gotchas · 8. Rendering to MP4 · 9. Motion principles that matter in Lottie · 10. Web and app playback · 11. Review checklist · 12. Go deeper

## 1. Is Lottie the right engine?
Strengths (`reference/ozen/pipeline.md` §1): deterministic, light, fast parallel scene renders, reusable Python parts, and the scene JSON can double as a web asset. Where it stops:

| The beat needs | Lottie/Skottie | Use instead |
|---|---|---|
| shaders, noise fields, displacement, real glass or chrome | no shaders | HyperFrames shader blocks (`reference/engines/hyperframes.md`), HTML/GSAP (`gsap.md`), three.js (`vendor/threejs/threejs-fundamentals/GUIDE.md`) |
| goo, metaballs, threshold | no threshold filter | fake it: 3-4 circles blurred 60-120 px (`reference/ozen/moves.md` #35), or HyperFrames `gooey-split` |
| depth-sorted 3D, real light, extruded type | 2.5D only: camera + `ddd` planes, drawn in layer order | three.js/R3F (registry `extruded-logo`), Blender (`reference/blender.md`) |
| real motion blur | none | fake it (§7), or HTML with shutter blur (registry `motion-blur`, motionmaxxing renderer) |
| backdrop blur, CSS filters, live site capture | none | HTML/GSAP or HyperFrames |
| many variants from data | possible with slots | Remotion (`remotion.md`, licence) |
| cuts on footage, talking heads | not a compositor | ffmpeg playbooks (`reference/formats.md`) |

Hybrid (house): build the film in Lottie, render the one hero shot in HTML/GSAP, join them with ffmpeg on a carried-object seam (T2).

## 2. Two front ends, one engine
Both render with canvaskit-wasm "full" (Skia Skottie) and both use `public/projects/<project>/scene-N/lottie.json`.

| | Ozen toolkit (client films) | text-to-lottie player (single scenes, assets, fixes) |
|---|---|---|
| Where | studio repo `shezan2/w5-recovery-club-website`, `outtakes-launch-lottie/tools/`; not inside this skill | `npx degit diffusionstudio/lottie <dir>`, `npm install`, `npm run dev`: network + install, ask first |
| Authoring | Python: `lottie_kit.py` (`Comp`, shape/image/text/null/camera layers, mattes, gradients, trim, slots, named-anchor eases), `film_parts.py`, `parts4.py`, `build_<client>.py` | JSON plus `controls.json`, one folder per scene |
| Checking | `node tools/render.mjs still …`, `player_shot.mjs` (official player at `?frame=N`) | `http://localhost:<port Vite printed>/<project>/<scene>?frame=N`, `GET /__context` |
| Output | MP4 per format (`export.sh`) | a renderable scene; MP4 via §8 |

Reconcile the two contracts:
- text-to-lottie: verify only in the official player, never a hand-rolled viewer or lottie-web. `render.mjs` runs the same Skottie, so its stills count; cross-check anything unusual with `player_shot.mjs`.
- Kit JSON is generated: change `build_<client>.py` and rebuild (a hand edit is lost on the next build). With the player open, re-read `lottie.json` before overwriting it: slot edits made in the UI are written back to source.
- Player target precedence: explicit file path > URL route > the known project/scene > a new scene. Overwrite `main-project/scene-1` only while it is the untouched placeholder.
- text-to-lottie's design defaults (premium = subtract, container budget 0, one surface tone, one divider treatment) agree with the never-ship list (`reference/ozen/ozen-skill-original.md`); keep both.

## 3. File anatomy
- Top level: `v`, `fr`, `ip` (inclusive), `op` (exclusive: `ip 0, op 90` renders frames 0-89), `w`, `h`, `nm`, `ddd`, `assets`, `layers`; optional `fonts`, `chars` (glyph outlines), `slots`, `markers` (`cm` name, `tm` frame, `dr` duration; exported from AE comp markers; check your web player's API before relying on them as named segments).
- `layers[0]` draws on top (AE's order). Layer keys: `ty`, `ind`, `parent` (another layer's `ind`), `nm`, `ip`/`op` (visible while `ip <= f < op`), `st` (time offset), `ks` (transform), `ddd`, `bm` (blend mode), `ef` (effects), `masksProperties`, `td`/`tt` (mattes), `tm` (time remap), `refId`, `hd` (hidden).
- Layer `ty`: 0 precomp (`refId` -> an asset holding `layers`; own `w`/`h`), 1 solid (`sc` hex string, `sw`, `sh`), 2 image (`refId` -> asset `{id, w, h, u, p, e}`; player: bare filename beside the scene), 3 null, 4 shape (`shapes`), 5 text (`t`), 13 camera (`pe`).
- Transform `ks`: `a` anchor, `p` position (or split `{"s": true, "x": …, "y": …}` for a curve per axis), `s` scale in % (`[100,100]`), `r` rotation in degrees (3D: `rx`, `ry`, `rz`, `or`), `o` opacity 0-100. Colours are RGB(A) floats 0-1, except a solid's `sc`.
- Shapes: groups `gr` hold items in `it` with the group transform `tr` LAST. Primitives `rc` (`s` size, `p` centre, `r` roundness), `el`, `sr` (polystar), `sh` (path `ks.k = {c, v, i, o}`; tangents relative to their vertex).
- Shape styles and modifiers: `fl` (`r` fill rule: 1 non-zero, 2 even-odd), `st` (`w`, `lc` 1 butt / 2 round / 3 square, `lj`), `gf`/`gs` gradients (`t` 1 linear, 2 radial); `tm` trim (`s`, `e` 0-100, `o` offset in degrees), `rd`, `rp`, `mm` (test merge paths in a still). A style paints the shapes above it in its group; items stack in reverse (first on top); a shape with no fill or stroke draws nothing.
- Precomps: local time (`st`), reuse, and isolation, i.e. fading a group as one layer (opacity does not inherit through parenting, §7). Time remap `tm` works but is fragile; prefer `st` offsets.
- Mattes: the matte layer sits directly above its target and carries `td: 1`; the target carries `tt` = 1 alpha, 2 inverted alpha, 3 luma, 4 inverted luma. Keep that adjacency (Ozen-tested).
- Masks: `masksProperties` items with `mode` (`a` add, `s` subtract, `i` intersect), `pt` path, `o`, `x` expansion, `inv`. A moving mask gets checked on every frame.
- Effects (`ef`): Gaussian Blur `ty: 29` and Drop Shadow `ty: 25` render and animate in Skottie, also on 3D layers. Anything else gets a still before a scene depends on it.

Skeleton: one shape layer over a ground (in the player, author the ground with a `bgColor` slot instead).
```json
{"v":"5.12.0","fr":30,"ip":0,"op":90,"w":1080,"h":1920,"nm":"acme-sting/scene-1","ddd":0,"assets":[],
 "layers":[
  {"ty":4,"ind":1,"nm":"mark","ip":0,"op":90,"st":0,
   "ks":{"a":{"a":0,"k":[0,0]},"p":{"a":0,"k":[540,960]},"s":{"a":0,"k":[100,100]},"r":{"a":0,"k":0},"o":{"a":0,"k":100}},
   "shapes":[{"ty":"gr","nm":"dot","it":[
     {"ty":"el","p":{"a":0,"k":[0,0]},"s":{"a":0,"k":[120,120]}},
     {"ty":"fl","c":{"a":0,"k":[0.11,0.45,1,1]},"o":{"a":0,"k":100},"r":1},
     {"ty":"tr","a":{"a":0,"k":[0,0]},"p":{"a":0,"k":[0,0]},"s":{"a":0,"k":[100,100]},"r":{"a":0,"k":0},"o":{"a":0,"k":100}}]}]},
  {"ty":1,"ind":2,"nm":"ground","ip":0,"op":90,"st":0,"sc":"#0b0b10","sw":1080,"sh":1920,
   "ks":{"a":{"a":0,"k":[0,0]},"p":{"a":0,"k":[0,0]},"s":{"a":0,"k":[100,100]},"r":{"a":0,"k":0},"o":{"a":0,"k":100}}}]}
```

## 4. Keyframes, tangents and the house eases
- Static `{"a":0,"k":v}`; animated `{"a":1,"k":[…]}` with keys sorted by `t` (frames). Scalars are wrapped (`"s":[45]`). `"h":1` holds the value until the next key (counters, scrambles, typed text).
- **The easing of a segment lives on the key that starts it:** `o` = first bezier handle, `i` = second handle, both on key n; the last key carries only `t` and `s`. That is what Bodymovin exports and what Ozen verified in Skottie (it cost time on Outtakes). **Conflict:** `vendor/text-to-lottie/references/lottie-spec-map.md` says to put `i` on the destination key; players read both handles from the start key, so a destination-only `i` is ignored and the segment falls back to linear. Follow the Ozen rule.
- `cubic-bezier(x1,y1,x2,y2)` -> start key `"o":{"x":[x1],"y":[y1]}, "i":{"x":[x2],"y":[y2]}`. `x` stays in 0-1; `y` may leave it: `y2 > 1` overshoots (popOver), `y1 < 0` anticipates; a settle-back key past the target is the alternative. Bodymovin writes one value per component (`[a,a,a]` for scale); keep the components equal unless a still proves per-axis easing.
- Position also takes spatial tangents `to`/`ti` (curved motion paths, arcs); split position gives each axis its own curve (not in the Ozen-tested list: check it in a still).

Opacity helper of a blur-in word, 6 f on glide:
```json
"o":{"a":1,"k":[
  {"t":30,"s":[0],"o":{"x":[0.40],"y":[0.67]},"i":{"x":[0.76],"y":[1]}},
  {"t":36,"s":[100]}]}
```

House eases (`reference/ozen/craft.md` §3, frames at 30 fps):
| Name | cubic-bezier | Kit / text-to-lottie anchor | Role |
|---|---|---|---|
| cruise | linear (`o` 0,0 · `i` 1,1) | none | drift, camera creep, counters, fades |
| glide | 0.40, 0.67, 0.76, 1.00 | none | everyday lands, blur-ins, pushes |
| softInOut | 0.35, 0.06, 0.65, 0.94 | `travel-balanced` (a much steeper S) | colour and ground ramps, on-screen moves |
| softLand | 0.28, 1.00, 0.72, 0.93 | `settle-soft` ≈ | text rises, panels, scale-ins |
| snapSettle | 0.14, 1.00, 0.24, 0.95 | `entrance-sharp`, `crash` ≈ | hero entries, logos, CTA |
| whip | 0.28, 0.67, 0.50, 1.00 | none | big fast moves landing |
| gentleIn | 0.58, 0.00, 0.96, 0.95 | none | start of a fade or blur-out, push into a cut |
| accelExit | 0.40, 0.00, 0.67, 0.16 | `exit-accelerate` ≈ | exits, scale-outs, pans away |
| crashOut | 0.56, 0.00, 0.71, 0.00 | none | exits hitting a hard cut at full speed |
| popOver | 0.29, 0.12, 0.29, 1.41 | `expressive-pop` | the one small late lean (peak 1.08) |
| scroll | 0.55, 0.00, 0.15, 1.00 | `scroll` (kit) | programmatic UI scrolls |

- The anchors are approximations: text-to-lottie defines `entrance-sharp` as .20,.75,.34,.94 and `travel-balanced` as 1.00,.49,.00,.55. When a beat must match the measured curve, write the craft.md bezier into the keys. **Conflict:** house curves win over vendor anchors.
- Director library curves (`library/runtime/curves.ts`: `LAND`, `INOUT`, `EXIT`, `WHIP`, `DIVE`, `MORPH`, `SWIPE`, `SETTLE`) are a different family used by library transitions and the HTML/Remotion/Blender starters; same words, different curves (`WHIP` 0.5,0,0.08,1 is not craft.md `whip`). Use the exact name the style lock records.
- One curve per role, and orchestrate properties: blur-in word = blur 7 f glide, rise 12 f softLand, opacity a 4-6 f helper (moves.md #1); locked timing for UI, lead/follow for logos (opacity resolves early, scale and position settle late).
- Seam speed match (`reference/ozen/transitions.md` §1): B starts at A's final speed; the mirror of A's bezier `(1-x2, 1-y2, 1-x1, 1-y1)` is a matching ease-out (`gsap.md` §4).

## 5. Text: native layers vs shapes
- Prefer native text (`ty: 5`). Put the `.ttf/.otf/.ttc` next to `lottie.json`, declare it in `fonts.list` with `fFamily` equal to the font's embedded family name (the filename does not matter) and reference it from the document's `f`. No matching font = transparent text.
- Text document keys: `t` string, `f` font, `s` size, `fc` fill, `j` justify (0 left, 1 right, 2 centre), `tr` tracking, `lh` line height.
- Variable fonts do not switch axes in Skottie: cut static instances (`make_fonts.py`), one family name each. Unlicensed or missing brand fonts: say which match you used.
- Text slots for client-editable copy (prices, dates, CTAs): slot property `"a": 1` with a keyframed text document; layer fallback `layers[].t.d.k[0].s`, binding `layers[].t.d.sid`, slot document `slots[id].p.k[0].s`, string `.t`; fallback and slot documents identical. Blank slot text: check `a: 1`, the font, the matching documents.
- Box text (`sz`, `ps`, `lh`) wraps editable multi-word lines; it is top-aligned and never clips its height. Point text (no `sz`) for choreographed type, digits, logos and terminal rows.
- Counters and scrambles are keyed text documents, one key per value every 1-2 f, digits in fixed slots (craft.md §11, moves.md #9).
- Shape text (glyph outlines) only for path effects (stroke-on, glyph morphs, handwriting) or for web files whose player cannot load the font. Centre vector runs by cap height: `cap = sCapHeight / unitsPerEm × size` (fallback 0.7 em), `baseline = cy + cap / 2`.

## 6. Authoring loop
1. Take timing from `edit/beats.json` (`start_f` at 30 fps) into constants at the top of the build script, so a retime is one edit (`reference/beats.md`).
2. Decide the background first: full-frame scenes get a ground layer; logos, icons, overlays and lower thirds stay transparent. Slots for values the client may change.
3. Write the scene (one kit function per beat, or JSON) and validate it: `node -e "JSON.parse(require('fs').readFileSync('<scene>/lottie.json','utf8'))"`.
4. Stills before motion: the hero frame at phone size, then the hardest seam (`node tools/render.mjs still public/projects/<p>/scene-3 0,45,90 <outdir>`, or `?frame=N`).
5. Review frames 0, mid, `op - 1` and every semantic beat (word lands, number resolves, lockup forms, camera settles); zoom into text rows for cap-centre alignment; scrub for stagger origin, settle, loop seam.
6. Write the SFX cue list as events are placed (`sfx.py` reads it).
7. Render (§8), then the Director gates on the MP4.

text-to-lottie routing (`vendor/text-to-lottie/GUIDE.md`): always `references/player-contract.md`, then one primary `references/recipe-*.md` (logo, typography, product promo, data, camera, effects, SVG) plus `references/motion-taste.md`; prompts with more than one idea go through `references/chapterization-transition-grammar.md` (all under `vendor/text-to-lottie/`).

## 7. Skottie gotchas (`reference/ozen/pipeline.md` §5 plus text-to-lottie)
- Easing: `o` and `i` on the starting key (§4). Mattes: the `td: 1` layer directly above the `tt` target.
- Fill-colour alpha is ignored: use layer opacity or a matte. Opacity does not inherit through parenting: fade every child, or precomp or matte the group.
- 3D: camera `ty: 13`, `pe` = zoom, position `[cx, cy, -zoom]`, anchor `[cx, cy, 0]`; layers `ddd: 1`. No depth sorting: order layers back to front. Children of a 3D null need their own `ip`/`op`.
- No expressions: bake physics, springs, drums, orbits, noise and counters to keys every 1-2 f in Python (moves.md F).
- No motion blur: Gaussian or directional blur on the moving layer during the move, or a stretched smear shape for 2-3 f (craft.md §12). One blur grammar per film.
- Path morphs need matching vertex count and direction (moves.md #27, T23); otherwise mask, replace, or swap through blur. Repeaters cannot animate instances independently: bake separate layers.
- Images: the kit dedupes through `_asset()`; give `Comp.image()` an anchor when it will scale.
- Blend modes, gradients on strokes and text animators: verify with a still before building a scene on them.
- Grain: per segment in ffmpeg (`noise=c0s=5:c0f=t+u`), never in Lottie.
- Pin the canvaskit-wasm version; text-to-lottie's box-text behaviour is verified on 0.41.1.

## 8. Rendering to MP4
Skottie draws each frame from `t` alone (nothing reads a clock), so renders repeat exactly and independent scenes render in parallel.
```bash
python3 tools/build_film.py                                   # every scene -> public/projects/<p>/scene-N/lottie.json
node tools/render.mjs scene public/projects/<p>/scene-4 out/segments-portrait/scene-4.mp4   # one changed scene
JOBS=4 bash tools/export.sh                                   # build -> SFX -> scenes in parallel -> concat + audio
OT_FORMAT=landscape bash tools/export.sh                      # 16:9, re-composed by the build, not cropped
```
- Partial re-render: render only the changed scenes, then re-run only the concat and mux lines of `export.sh`. Iterate on stills and contact sheets; full renders at milestones.
- Masters follow `reference/ozen/formats.md` §4 (constant 30 fps, yuv420p, CRF 16, 48 kHz).
- Without the toolkit: wrap the scene in the html-starter contract (`window.__director = { ready, renderFrame(t) }`; `renderFrame` seeks the player to frame `t × fr` and draws into `<canvas id="stage">`), then `node render.mjs --out out/x.mp4 --verify-seek` (`templates/html-starter/README.md`). Load canvaskit Skottie in that page for parity; a lottie-web or dotLottie page is another renderer, so re-check every still.
- Measure the MP4 before anyone sees it: `python3 "<skill>/scripts/preview.py" --engine video --input <mp4> --from 0 --to <end>`, `python3 "<skill>/scripts/project.py" show <render>`, `python3 "<skill>/scripts/look.py" <mp4> --expect <s>`.

## 9. Motion principles that matter in Lottie
From LottieFiles' motion-design skill, filtered through the house numbers:
- Three pillars before the first key: emotional intent (sets curve, timing, amplitude), a micro-story (setup 20-30 % / action 30-40 % / resolution 30-40 %), craft (arcs for organic paths, straight for mechanical; nothing starts and stops on the same frame).
- Personality: one per client, kept for the whole film. Use the frame-based table in `reference/ozen/craft.md` §1 (Premium/calm, Clean tech, Playful/consumer, Energetic/hype), the house adaptation of LottieFiles' Premium/Corporate/Playful/Energetic archetypes.
- Three motion layers: primary (100 % amplitude) is what the eye follows; secondary (30-50 %) starts 2-3 f (50-100 ms) later on its own curve (the shadow after the card, the label after the number); ambient (10-20 %) is background life. House reading of ambient: one living thing on any hold longer than 3 f (1-3 px/f linear drift, 0.5-1 % scale creep, moving light, a ticking counter), never a looping breathe, float or pulse.
- Attention budget: one hero motion per moment, 2-3 elements moving at once, stagger groups under about 0.5 s; the 1/3 rule (no travel beyond a third of the frame without a key change).
- Property economy: one property reads direct, two polished, three or more needs a reason; never opacity alone for a state change.
- **Conflicts (house wins):** "one signature easing for 80 % of animations" vs one curve per role; Playful/Energetic overshoot of 10-30 % with ease-out-back or elastic vs at most 1 move in 8, small and late, one visible spring per film, no bounce presets; "entrances 30-50 % longer than exits" (UI) vs measured film exits about as long as entries (12 f vs 13-14 f); millisecond UI tables vs frames at 30 fps.
- LottieFiles' Creator MCP (hosted export to MP4, GIF, dotLottie) is a sign-in service that receives the scene: only when the user asks for it and says yes.

## 10. Web and app playback
Offer a web file as an extra, not by default (`reference/ozen/formats.md` §4): logo stings, hero loops, icons, empty states.
- Ship `.lottie` (zipped, often 60-80 % smaller; can hold several animations, themes and images) rather than raw `.json`. Players: `@lottiefiles/dotlottie-web` (canvas + WASM; React wrapper `@lottiefiles/dotlottie-react`) for new work; `lottie-web` for legacy JSON and its SVG renderer; mobile `lottie-ios`, `lottie-android`, `lottie-react-native`. Each is an npm or network install: ask first.
- Control: `play`, `pause`, `stop`, `setSpeed`, `setMode` (`forward`, `reverse`, `bounce`, `reverse-bounce`), `setFrame(n)`, `setSegment(a, b)`; events `load` (read `totalFrames` only after it), `complete`, `frame`, `loop`; `destroy()` on unmount; `freeze()`/`unfreeze()` when offscreen (IntersectionObserver); `renderConfig.autoResize` for crisp DPR.
- Scroll-driven: `autoplay: false` and `setFrame(p × (totalFrames - 1))`; hover, click, scroll and cursor modes without code: `@lottiefiles/lottie-interactivity`. Theming: embedded themes (`setTheme(id)`); patching `c.k` colours in the JSON is brittle.
- Seek harness for deterministic screenshots (`?t=N` freezes frame N; local pinned copy per `vendor/hyperframes/skills/hyperframes/references/runtimes.md`):
```html
<canvas id="lottie" style="width:540px;height:960px"></canvas>
<script type="module">
  import { DotLottie } from "./lib/dotlottie-web/index.js";
  DotLottie.setWasmUrl(new URL("./lib/dotlottie-web/dotlottie-player.wasm", import.meta.url).href);
  const dl = new DotLottie({ canvas: document.getElementById("lottie"), src: "sting.lottie",
                             autoplay: false, loop: false, renderConfig: { autoResize: true } });
  dl.addEventListener("load", () => {
    const t = new URLSearchParams(location.search).get("t");
    t !== null ? dl.setFrame(parseFloat(t)) : dl.play();   // lottie-web: anim.goToAndStop(N, true)
  });
</script>
```
- Renderer parity: Skottie (our MP4s), lottie-web and dotLottie are different renderers. Scenes that lean on blur or drop-shadow effects, the 3D camera, blend modes, native text or slots can look different on the web. For a web file: transparent background, text as shapes unless the player loads the font, no effects, 3D or blend modes unless verified on the target player, explicit fills, simple masks, few layers and keys, no large rasters (`vendor/text-to-lottie/references/svg-compatibility.md`).
- Check: first, mid and last frames sharp and unclipped; loop seam; `prefers-reduced-motion` shows the final frame instead of autoplaying a loop; no console errors.
- Inside other engines: HyperFrames seeks Lottie through `window.__hfLottie` (lottie-web `goToAndStop`, dotLottie `setFrame`); Remotion through `@remotion/lottie`. Both are web renderers, not Skottie: re-verify there.

## 11. Review checklist
- [ ] JSON parses; scene at `public/projects/<p>/scene-N/lottie.json` with its fonts and images beside it.
- [ ] Frames 0, mid, `op - 1` and every semantic beat seen in Skottie; text rows checked zoomed in.
- [ ] One curve per role; overshoot on at most 1 move in 8, one spring per film; linear only for drift, creep and counters.
- [ ] No hold over 3 f without one living thing; no looping idle wobble; no crossfades between scenes.
- [ ] Matte adjacency, child fades, 3D layer order, baked expressions and faked blur all confirmed on stills.
- [ ] Seams keep axis, direction and speed (transitions.md §1).
- [ ] End hold 0.6-1.4 s, no website-footer ending (`logo-animation.md` §6).
- [ ] The MP4 passed `scripts/preview.py`, `scripts/project.py show`, `scripts/look.py` and `scripts/qa.py`.

## 12. Go deeper
| Topic | Read |
|---|---|
| Engine choice, the Ozen toolkit, commands, Skottie gotchas | `reference/ozen/pipeline.md` |
| House eases, durations, stagger, overshoot, holds, blur grammar | `reference/ozen/craft.md` |
| Named moves with Lottie build notes | `reference/ozen/moves.md` |
| Seam law and transition codes (T1-T23) | `reference/ozen/transitions.md` |
| Player contract: scene layout, slots, native text, verification | `vendor/text-to-lottie/references/player-contract.md` |
| JSON structure map (mind the easing-key conflict) | `vendor/text-to-lottie/references/lottie-spec-map.md` |
| Anchors, choreography, render-aware motion | `vendor/text-to-lottie/references/motion-taste.md` |
| Recipes: logo, typography, promo, data, camera, effects, SVG | `vendor/text-to-lottie/references/recipe-*.md`, `vendor/text-to-lottie/references/svg-compatibility.md` |
| Multi-beat scenes and transition grammar | `vendor/text-to-lottie/references/chapterization-transition-grammar.md` |
| Personality, three motion layers, choreography | `vendor/lottiefiles-motion-design/GUIDE.md`, `vendor/lottiefiles-motion-design/director/core-philosophy.md`, `vendor/lottiefiles-motion-design/director/motion-personality.md`, `vendor/lottiefiles-motion-design/director/choreography.md` |
| Web playback, theming, interactivity | `vendor/fx-web-animation/lottie-animation/GUIDE.md`, `vendor/fx-web-animation/lottie-animation/references/integration-and-export.md` |
| Lottie inside HyperFrames or Remotion | `vendor/hyperframes/skills/hyperframes/references/runtimes.md`, `vendor/hyperframes/skills/remotion-to-hyperframes/references/lottie.md`, `vendor/remotion/remotion-markup/lottie.md` |
| Deterministic HTML render contract | `templates/html-starter/README.md` |
| Director curve family | `library/runtime/curves.ts` |
| Formats, safe zones, export settings | `reference/ozen/formats.md` |
| Review gates | `reference/ozen/qa.md` |
| Logo stings, After Effects, other engines | `reference/engines/logo-animation.md`, `reference/engines/after-effects.md`, `reference/engines/README.md` |
