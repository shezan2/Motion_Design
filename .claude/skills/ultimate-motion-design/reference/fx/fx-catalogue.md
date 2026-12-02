# FX catalogue: which effect, when, and the fastest way to build it

The master list for "this beat needs an effect". 88 effects in 12 groups. Each entry: what it is, when it earns its place
and when it is slop (house taste), the fastest route per engine, key numbers, and render gotchas. Read **How to choose**
once per film, then jump to the effect. Looks for a whole film (palettes, type, frame styles) are in
`reference/fx/style-libraries.md`; shader and particle code in `reference/fx/shaders-and-particles.md`.

**Precedence.** House rules (`reference/ozen/*`, Director's `library/negatives/` and `library/guides/field-notes/`, the
user's lessons) beat vendor style defaults; vendor correctness rules (render traps, seam mechanics) always apply.
Disagreements are marked **Conflict:** inline.

**Legend**
- **HF** `name`: HyperFrames registry item, `npx hyperframes add <name>` (index and wiring: `reference/fx/hyperframes-registry.md`;
  ask before any network install). Restyle it to the brand sheet; it is a starting point, not a look.
- **Lib** `id`: Director measured transition `library/transitions/<id>.json` (curve, duration, blur, SFX offset, code link).
  **(A)** = approved by the user; the rest are untested or rebuilt: check with `scripts/preview.py --expect T=<id>`.
- **OD** `name`: open-design template `vendor/open-design-motion/video-templates/<name>/` (HyperFrames HTML in `source/`).
- **VS** `cat/name`: video-shotcraft shot card `vendor/video-shotcraft/references/shots/<cat>/<name>.md` (Remotion; Chinese).
- **neg** `id`: rejected version with the reason, `library/negatives/<id>/case.json` (German).
- **Ozen move N / seam TN**: `reference/ozen/moves.md` / `reference/ozen/transitions.md`. **MM** = motionmaxxing
  `vendor/motionmaxxing/references/`. **R** = `reference/fx/shaders-and-particles.md` (GLSL/TSL and particle recipes:
  §1 fields and grounds, §2 optics and glass, §3 lens and signal finish, §4 image transitions, §5 ASCII/dither/halftone, §6 particles).
- **Lottie**: feasibility in Ozen's default Skottie toolkit (`reference/ozen/pipeline.md`): yes / fake (approximation) / no.
- **AE**: native After Effects effects (`reference/engines/after-effects.md`). Other engines: `reference/engines/*.md`.
- Short names: technique catalogue = `library/guides/technique-catalog.md`; premium-checks = `library/guides/premium-checks.md`;
  `hausregeln/<file>` = `library/guides/field-notes/hausregeln/<file>` (house rules from real corrections, German);
  cut-the-curve = `vendor/hyperframes/house-skills/cut-the-curve/GUIDE.md`; open-design catalog =
  `vendor/open-design-motion/design-templates/hyperframes/references/transitions/catalog.md`; charlie effect NN =
  `vendor/charlie-motion-graphics/motion-effects/references/effects.md`; huashu = `vendor/huashu-art-motion/` (Chinese).
- Frames (f) at 30 fps, px at 1080 wide unless noted. "start:" = a starting value, not measured in this skill's sources.

## Contents
- [How to choose an effect](#how-to-choose-an-effect)
1. [Light and glow](#1-light-and-glow): glow as material · bloom flash · light sweep · god rays · lens flare / anamorphic · light leak · neon edge light · spotlight
2. [Film and lens](#2-film-and-lens): grain · halation · vignette · rack focus / DOF · motion blur · chromatic aberration · letterbox · camera shake · whip pan · zoom blur · speed ramp · freeze frame
3. [Glitch and digital](#3-glitch-and-digital): RGB split · block glitch · datamosh-style smear · scanlines / CRT · pixel mosaic · ASCII · dither
4. [Texture and print](#4-texture-and-print): halftone · duotone · paper / collage · risograph · posterize · stop-motion / boil
5. [Type FX](#5-type-fx): word stagger · blur-rise · keyword swap · phrase replacement · scramble · mask reveal · kinetic stretch · 3D extrude · path text · handwriting draw-on · typing in the product field · slam / big word land
6. [Transitions and seams](#6-transitions-and-seams): cut on velocity peak · swipe · carried object / match cut · container morph · zoom-through · push-through-Z · iris / shape wipe · effect becomes the scene · rack-focus blur cut · flash / glitch bridge · feathered wipe / occlusion · convergence
7. [3D and camera](#7-3d-and-camera): camera creep · push-in / pull-back · dolly zoom · orbit · parallax / multiplane · UI planes in depth · product turntable / flip · exploded view · fly-in from depth
8. [Particles and simulation](#8-particles-and-simulation): particles to logo / number · confetti · sparks · dust / motes · snow · starfield · constellation · shatter
9. [Liquid and morph](#9-liquid-and-morph): goo / metaball / gooey split · liquid glass · soft blob / mesh ground · shape morph
10. [UI FX](#10-ui-fx): cursor with press physics · glassmorphism · notification cascade · counter inside UI · streaming answer
11. [Data FX](#11-data-fx): bar race / bar grow · line draw · hero number / gauge
12. [Audio-reactive](#12-audio-reactive): beat-synced accents · amplitude-driven ground

## How to choose an effect

**1. Name the beat's job first, then the family.** Every beat buys one belief (`reference/ozen/ozen-skill-original.md`).

| The beat's job | Reach for | Not this |
|---|---|---|
| Hook: frame 0 already carries the idea | camera rush / oversize land (§7, §5), focus pull with brackets (§2), a light reveal (§1) | an empty typographic build-up longer than ~1 s |
| Claim in words | blur-rise, keyword swap, mask reveal, phrase replacement (§5) | a headline typed letter by letter |
| Problem as noise | notification pile-up, glyph chaos, crowded UI (§10, §6 convergence setup) | stock "stress" imagery |
| Proof: the product doing it | cursor press, container morph, typing in the product's field, counters, push into the detail (§10, §6, §7) | a small card on a void, generic web-component UI |
| Turn: problem to product | convergence, zoom-through, effect becomes the ground (§6) | a crossfade or a white flash |
| Seam between beats | cut on the velocity peak plus a carried object (§6) | a new transition at every seam |
| Payoff: the one word or number | one light sweep, a slam, the count landing, the film's one spring (§1, §5, §11) | flash + particles + shake at once |
| Sign-off | the logo resolves from the motif (convergence, morph, particles, scramble); hold 0.6-1.4 s | logo + tagline + button + URL footer |
| A hold that must stay alive | creep, light moving, a caret, a counter ticking (§7, §1) | looping pulse, float or breathe |

**2. One light logic and one blur grammar per film.** Light: one source with a direction (a glow, beam or horizon in the
brand colour) that changes with the mood; a glow belongs to an event or a source; never the same floor glow under every
scene. Blur: focus blur (defocus entrances, rack focus) fits every film; for motion choose ONE of crisp steps, per-element
directional smear, or render-time shutter blur (MM `motion.md` §4). Never stack shutter on smear, never shutter on an
on-twos film. Type never gets a directional blur filter (defocus only); when the film uses a real shutter, type blurs with
everything else (neg `director-showvideo-2-text-ohne-blur`).

**3. Dose by video type** (`reference/intensity.md`; the reference video's measured numbers win when there is one).

| Level | Ozen jobs | Effect ceiling |
|---|---|---|
| 1 Calm | premium/calm brands (finance, property, clinics), corporate body | creeps, mask and text reveals, rack focus; blur ≤3 px; overshoot 0-3.5 %; no flashes |
| 2 Clear | SaaS / app explainer body | + land, pop-in, morph 0.6-1.1 s; blur ≤6 px; overshoot ≤8 % |
| 3 Lively | social default, kinetic-type reels, explainer hooks | + push, swipe 0.4-0.75 s, punch-zoom; blur ≤18 px, velocity-following |
| 4 Punchy | launch films, promos and ads, hook reels | + whip (~0.37 s), zoom-through (0.57-0.73 s); flashes at chapter borders only; ≤27 px swipe/zoom blur |
| 5 Maximal | first 2 s of a hook, logo stings and teasers | chains of zoom-throughs, camera rush 1.3 → 1.0 in ~20 f |

The camera never overshoots at any level; effect and SFX events stay ≤2 per second (neg `sfx-zu-dicht-slop`). Ozen's
motion personalities (`reference/ozen/craft.md` §1) map to levels: premium/calm 1, clean tech 2-3, playful 3, hype 4.
Drop at most one level per 10 s, after the hook; go one level up only at structure points.

**4. The cover-the-logo test (tropes are earned, not banned).** Cover the logo: if a competitor's logo fits, the effect is
decoration. Say in one line why it is this brand's: the carried shape is the brand's (logo part, the product's control),
the glow is the brand's one light, the typing happens in the product's own field, the number is real and is the offer, the
texture is the brand's material. If you cannot, cut it. **Conflict:** MM's never-ship #7 bans dots-to-logo, transformation
chains, circle wipes and typed headlines as defaults; Ozen allows them when earned. Ozen wins; the test above is the gate.

**5. Budgets per film.** 2-3 transition types, repeated (shared-element morphs don't count); a signature transition
repeats ≥3×; visible overshoot on at most 1 move in 8 and one visible spring; pure white flash ≤1; glitch ≤2 hits of ≤6 f;
flashes, burns and glitches only at chapter borders; no crossfades between scenes (the rack-focus blur cut is the one
dissolve); no idle loops; one hero per frame.
**Conflict (overshoot):** neg `landung-ohne-nachfedern` asks every landing to overshoot 3-8 %, the Director house motion
rule 1-3 % (ζ≈0.76-0.8), HyperFrames allows `back.out(1.4-1.7)` on entries. For Ozen films: an invisible settle ≤1.5-3 %
(ζ≈0.8, neg `motion-showvideo-bounce-zu-stark`) is fine on UI landings; anything visibly springy obeys 1 in 8.

**6. Engine routing.** Ozen's default is Lottie/Skottie: shapes, masks, trim paths, Gaussian blur, drop shadow and 3D planes
render; no shaders, no threshold/metaball filter, no depth sorting, no real motion blur; grain goes on in ffmpeg. "Lottie no"
effects go to HTML/GSAP or HyperFrames (`reference/engines/hyperframes.md`, `reference/engines/gsap.md`), three.js
(`reference/engines/threejs.md`) or Blender (`reference/blender.md`), joined to the Lottie film on a carried-object seam;
post effects (grain, shutter `tmix`, grade) in ffmpeg (`reference/engines/video-editing.md`). Every effect is a pure
function of time: seeded randomness, no CSS transitions, no `Math.random()`, no `Date.now()`, or parallel renders disagree.

## 1. Light and glow

- **Glow as material** — the brand's one light: horizon glow from the bottom edge, halo behind the hero, rim on an edge.
  - Earns: the film's single light logic, in the brand colour, tied to a source or event (Ozen moves 39, 40). Slop: the same floor glow under every scene (Ozen QA tell); glow on every element; a looping pulse; bloom haze on the product name ("pasted-in template title", MM taste).
  - Route: Lottie yes (radial gradient or 60-120 px blurred shape) · HF `aurora-drift`, `mesh-gradient-bg`, `light-edge` · Lib `icon-disc-linear-grow-halo`, `light-burst-arrival` · three.js selective bloom (`vendor/threejs/threejs-postprocessing/GUIDE.md`) · AE Glow · R.
  - Numbers: a second colour only as glow ≥80 px blur (`library/guides/motion-library.md`); drift 1-3 px/f or 0.5-1 % scale creep; drifts, never pulses on a loop (Ozen 39); white glow only on white type, coloured lines get a dark shadow (`reference/style-menu.md`).
  - Gotchas: dark gradients band, add 2-4 % grain; oversize the glow layer so it never clips at the frame edge; no white/additive glow over dark figures (field-notes `hausregeln/figuren-2d.md`). **Conflict:** text-to-lottie's `soft-glow` and herk's Kallaway style pulse the halo; Ozen and HF motion-doctrine ban idle pulses.
- **Bloom flash** — a radial bloom grows from a point to fill the frame and becomes the next ground (dark to light).
  - Earns: an act flip with a cause: the bloom comes from the click, the dot or the product (Ozen move 36, seam T3). Slop: a white flash hiding a weak cut; more than one pure-white moment per film.
  - Route: Lottie yes (radial-gradient circle scaling) · HF `flash-through-white`, `transitions-light` · Lib `color-flood-radial` (A), `director-showvideo-2-circle-breakthrough` (A), `exposure-flash-cut` · MM `transitions.md` T3.
  - Numbers: full frame in 6-10 f (Ozen 36); bead grows ×1.5-2.2 per 0.05 s, ~17× total (MM T3); accent flashes peak ≤0.5 opacity, e.g. 0.42 → 0.12 → 0 in 4 f (neg `weissblitz-zu-hart`); pure white max 1× per film.
  - Gotchas: overexposure via `filter: brightness()` or a tone curve on the scene, not a white overlay (`vendor/open-design-motion/design-templates/hyperframes/references/transitions/catalog.md`); paint the HTML stage opaque or seams flash white (`vendor/hyperframes/house-skills/seam-craft/GUIDE.md`).
- **Light sweep / shine** — one soft band of light crosses a surface once: logo edge, card glass, type face.
  - Earns: once, on the thing the idea is about, often the logo hold (Ozen move 45 "a sweep of light"). Slop: sweeps on every card; a sweep as the only life in a long hold; chrome sheen on a flat brand.
  - Route: Lottie yes (masked gradient band; `glass-sweep` / `metal-sheen` in `vendor/text-to-lottie/references/recipe-visual-effects.md`) · HF `light-sweep-pass`, `shimmer-sweep`, `text-shimmer`, `gloss-sweep` · VS `effects/light-play-moves`, `effects/spotlight-sweep-moves` · AE CC Light Sweep.
  - Numbers: 30-75 f, linear or near-linear (Lottie recipe); start: band 20-30 % of the object's width; a wide flash over the whole object at once reads as a glitch (MM `world.md`).
  - Gotchas: mask the band to the object (unmasked over the ground it reads as a template); keep it under the text's contrast so type stays readable.
- **God rays / light burst** — soft rays fan out behind an arriving hero.
  - Earns: a reward for an arrival (product lands, logo resolves) in a product or 3D film (`library/guides/3d-product-motion.md` law 3). Slop: rays behind every title; a spinning sunburst backdrop; "divine light" on a SaaS UI.
  - Route: Lottie fake (ray shapes + blur; check screen blend on a Skottie still) · Lib `light-burst-arrival` · HF `godrays`, `sun-burst`, `prism` · 2D `LightBurst` over the render (`library/guides/3d-product-motion.md`) · AE CC Light Rays, CC Light Burst 2.5.
  - Numbers: 13 rays, width 3-10 px, length 0.55-1 × 620 px at 1920, 0 → 0.95 in 4 f, rest 0.4, rotate 0.3°/f, screen blend, blur 6 (Lib `light-burst-arrival`).
  - Gotchas: rays originate at the hero, not the frame centre; on light grounds skip or darken; the HF shader blocks are 2 s WebGPU loops that need a GPU-capable headless render.
- **Lens flare / anamorphic streak** — a thin horizontal streak slides across a word or blooms on a light source.
  - Earns: a word swap (Ozen move 38, Ava AI reel) or a real light source in frame. Slop: flares as garnish (MM `world.md` slop 3D); CSS flare shapes that read as shapes.
  - Route: Lottie fake (thin bright ellipse + blur, add/screen blend: verify) · HF `vfx-anamorphic-flare`, `lens-flare`, `vfx-text-cursor` (cursor light trail + chromatic rays) · OD `vfx-text-cursor` · AE Lens Flare.
  - Numbers: start: streak 0.6-1.0 W long, 4-12 px core with a wide soft halo, crossing in 8-15 f on the swap frame.
  - Gotchas: open-design's catalog lists CSS lens flare as "don't use" (a visible shape, not optical): use a shader or just the streak; Skottie and browser blend modes differ, still-check; the flare tracks its source.
- **Light leak** — warm film-burn light washes in from an edge, often with a cut inside its peak.
  - Earns: memory beats, cinematic or documentary openers, hiding a zoom jump (technique catalogue "Light leak"). Slop: on a clean-tech SaaS film; a leak with no cut or reason; a visible leak shape.
  - Route: Lottie fake (large blurred gradient shapes) · HF `light-leak`, `organic-light-leak-overlay` · OD `frame-light-leak-cinema` (a static poster: no animation, page chrome to strip, fonts not bundled; layout and colour only) · Lib `blinds-light-transition` (stripe variant).
  - Numbers: 8 f with 2 pure-white frames hiding a zoom jump; ring version luma 57 → 83 → 129 → 195 → 171 → 144 → 83 → 38, cut on the peak (`library/guides/technique-catalog.md`).
  - Gotchas: leak layers bigger than the frame (≥2400 px at 1920) so no edge shows (open-design catalog); warm leaks fight a cool brand palette, tint them.
- **Neon / edge light** — light travels a border, path or connector (comet line, tracing beam).
  - Earns: a path that means flow, one input feeding several channels (charlie effect 15), a line drawing the next container (Ozen move 28). Slop: neon rims on every card; cyan/magenta neon (huashu calls blue-purple neon AI slop).
  - Route: Lottie yes (trim paths, gradient stroke for the tail) · HF `tracing-beam`, `lt-neon-border`, `light-edge` · `vendor/charlie-motion-graphics/motion-effects/references/effects.md` (15 Flowing paths) · VS `effects/glow-flyline-moves`.
  - Numbers: trim start lags the end by 20-30 % (Ozen 28); pulses ~1 s per connector, 0.14 s apart, nodes answer with a ring on arrival (charlie 15).
  - Gotchas: thin glowing strokes alias at 1080, keep a ≥3 px core; the line is drawn by the pulse, never switched on.
- **Spotlight / feathered focus** — everything dims except a feathered hole on the target.
  - Earns: proof beats in dense UI: make people read the one row that matters (charlie effect 14 Glass focus). Slop: a black spotlight on a sparse frame; moving the hole without moving the camera.
  - Route: Lottie yes (inverted feathered mask) · HF `yt-feather-highlight`, `spotlight-card`, `ui-focus-zoom` · AE mask feather + Levels.
  - Numbers: start: surround dims to 35-60 % luminance; glide the hole 12-20 f on `INOUT`; a glass lens magnifies ≤1.12 (field-notes `hausregeln/motion.md`).
  - Gotchas: a tight feather reads as a vignette bug; pair a small push-in with a moderate hole instead of a giant one.

## 2. Film and lens

- **Film grain** — fine temporal noise over the whole frame.
  - Earns: kills banding in gradients and glows, makes flat colour feel photographed (MM `world.md`); warm, editorial, cinematic looks. Slop: heavy grain on a crisp flat brand; grain over small UI text; a grain level that changes between scenes.
  - Route: Lottie no, ffmpeg per segment `noise=c0s=5:c0f=t+u` (Ozen pipeline) · HF `grain-overlay`, `grain-field` · OD `frame-warm-grain` · MM render `--grain 0.03` · AE Add Grain.
  - Numbers: 2-4 % (`library/guides/premium-checks.md` D); one level for the whole film.
  - Gotchas: temporal grain costs bitrate, encode at CRF ≤18 or it turns to blocks; three.js `FilmPass` animates from the composer's delta, drive it from frame time instead.
- **Halation / highlight bloom** — highlights bleed a soft, often warm glow, like film.
  - Earns: one cinematic film; product renders with real light sources. Slop: on UI and text (smears letterforms); whole-frame haze.
  - Route: Lottie no · three.js `UnrealBloomPass` with a high threshold (`vendor/threejs/threejs-postprocessing/GUIDE.md`, Selective Bloom) · build: see `reference/fx/shaders-and-particles.md` §3 Bloom and halation (threshold → blur → tinted screen add) · ffmpeg approximation: `lutrgb` threshold + `gblur` + screen blend · AE Glow (threshold high).
  - Numbers: start: threshold ≥0.85 luminance, radius 10-30 px, low strength (MM: "bloom only on true light sources, low strength, high threshold").
  - Gotchas: `addPass` resizes the bloom pass and undoes a half-resolution trick; end the chain with `OutputPass` or tone mapping is applied unevenly (three.js common mistakes).
- **Vignette** — edges darken toward a lit centre.
  - Earns: dark and 3D worlds with a lit centre (centre:corner 1.4-2.3:1, premium-checks C); flashbacks (strong vignette + blurred edges, field-notes `hausregeln/formate.md`). Slop: a hard-edged ring; one global filter on everything.
  - Route: Lottie yes (radial gradient overlay, `parts4.soft_vignette`) · HF `vignette` · ffmpeg `vignette` · three.js `VignetteShader` · AE Lumetri Color (Vignette) or a feathered mask.
  - Numbers: smoothstep falloff over ≥ half the frame width + blur σ≈70 px at 1440 wide (field-notes `hausregeln/design-farbe-layout.md`).
  - Gotchas: in 9:16 it darkens the UI safe zones; keep corners above luma 8 (no frame >1 s with >60 % of pixels below 8).
- **Rack focus / depth of field** — focus travels from one plane to another.
  - Earns: the hook for anything visual (Ozen move 41, focus pull with brackets); a headline over UI: blur the UI, not the type (MM R4.5); floating labels at three depths (Ozen 44). Slop: everything soft all the time; DOF on text that must be read.
  - Route: Lottie yes (animate Gaussian blur per layer) · HF `rack-focus` (real bokeh), `focus-rack`, `focus-swap`, `focus-blur-resolve` · Lib `rack-focus-dissolve`, `caption-block-drop-defocus` · three.js DOF pass · AE Camera Lens Blur.
  - Numbers: subject 20-55 px → 0 (Ozen 41); background 0.7 → 5.5 → 10 → 11 px over ~0.7 s, cap ~11 px, readable backdrop ~4 px, pull back 4 → 0 over ~0.46 s (MM R4.5); ~1.06 lens-breathing scale sells optics (`vendor/hyperframes/house-skills/cut-the-curve/GUIDE.md` §5).
  - Gotchas: never blur + opacity in one tween on one element (headless compositing bug); never blur a `<video>` directly, wrap it (cut-the-curve); big CSS blurs are slow in headless Chrome.
- **Motion blur (shutter or smear)** — moving things blur by their own speed.
  - Earns: any fast move above ~15-20 px/f (field-notes `hausregeln/motion.md`); choose one grammar: shutter (sub-frames, blurs everything including type), per-element directional smear, or crisp steps. Slop: blur on slow moves; smear stacked on shutter; a blur filter left on after landing.
  - Route: Lottie fake (Gaussian blur along one axis on the moving layer during the move, or render sub-frames and `tmix`) · HF `motion-blur`, `shutter-slam`, `echo-smear` · Lib `camera-whip-3d-motion-blur` (A), `drop-settle-directional-blur` (A), `swipe-pair-directional-blur` (A) · Director: 240 fps + ffmpeg `tmix` → 30 fps · MM `render.mjs --shutter 180 --subframes 8` · AE Pixel Motion Blur, Directional Blur.
  - Numbers: smear 0.5-1× of that frame's displacement, under 0.15 W; word arrival 8-30 px, whip 3 → 65 px, whip-out 100-140 px (MM R4.2); shutter 180° with 8 sub-frames for finals, 4 for drafts (MM R4.8); 12 sub-frames, 360° shutter on short camera moves (house rule).
  - Gotchas: 8-bit canvas accumulation bands, average in float; 4 sub-frames leave double outlines; cap smear per element so neighbours don't run together; type is sharp within 3-4 f of landing; on swipes only light directional blur (neg `blur-bei-swipe-matschig`).
- **Chromatic aberration / colour fringe** — RGB channels split at the edges for a few frames.
  - Earns: the first word or the hero arriving at speed (MM R4.3), a crash-in logo, a whip peak; tech brands. Slop: permanent fringe; fringe on body text; on every cut.
  - Route: Lottie fake (offset tinted duplicates; verify blend) · HF `chromatic-aberration-wipe`, `chromatic-radial-split`, `scan-band`, `yt-prism-title` · ffmpeg `rgbashift`, `chromashift` · GLSL channel offset (`vendor/fx-webgl/shader-glsl/GUIDE.md`, Glitch).
  - Numbers: cyan −/+10 px, yellow +10/−5 px on the first word only, peak 1-4 f, gone by ≤9 f; crash-in fringe ~15 px decaying in ~5 f (MM R4.3).
  - Gotchas: RGB overlays at normal blend ~35 % opacity, not multiply (invisible on dark grounds) (open-design catalog); fringes under ~6 px vanish on phones.
- **Letterbox / aspect mask** — black bars or a cinema crop.
  - Earns: a cinematic insert or chapter card inside a 16:9 film (OD `frame-light-leak-cinema` (a static poster: no animation, page chrome to strip, fonts not bundled; layout and colour only)). Slop: letterboxing a 9:16 master (Shezan: compose portrait first, `reference/ozen/taste.md`); bars that come and go without a story reason.
  - Route: Lottie yes (two shape bars) · OD `frame-light-leak-cinema` (a static poster: no animation, page chrome to strip, fonts not bundled; layout and colour only) · ffmpeg `pad` / `drawbox`.
  - Numbers: 2.39:1 inside 1920×1080 = bars of ~138 px; start: animate in 8-12 f on `INOUT`, and count it as one of the film's transitions.
  - Gotchas: captions and CTA stay inside the open area and the platform safe zones (`reference/safezones.json`).
- **Camera shake / impact shake** — a short decaying jolt on impact.
  - Earns: a slam or a physical hit (Lib `skill-showreel-strike-shake-fade` (A) on "not"; headline landing shake). Slop: constant handheld wobble on a UI film; shake on every beat; shaking layers separately (the camera moves as one group, Ozen craft 9).
  - Route: Lottie yes (baked keys on the camera or a null) · HF `camera-shake` (nine measured profiles, seek-safe), `headline-slam`, `char-slam-explode` · AE wiggle expression baked.
  - Numbers: a 3-f landing shake (HF `headline-slam`); stage kick +0.5-2.5 % in 1.5 f, decay τ≈4.5 f (technique catalogue); start: handheld 2-6 px.
  - Gotchas: smooth measured or handheld poses before reuse (Gauss σ≈4 f, neg `motion-showvideo-handy-wackelt`); shake at speed strobes without sub-frame blur.
- **Whip pan** — a fast pan with the content swap hidden inside the blur.
  - Earns: moving between regions of one UI or two worlds on one ground (Ozen move 43, MM T13); level 4. Slop: whips as the default seam in a calm film; a whip that stops, then a new move starts.
  - Route: Lottie yes (move + directional blur) · HF `whip-pan-cut`, `whip-pan`, `cut-the-curve` · Lib `director-showcase-vertical-whip-down` (A), `camera-whip-3d-motion-blur` (A), `whip-pan-exit-left`, `ui-station-whip`, `card-whip-empty-frames` · AE Directional Blur.
  - Numbers: 7-8 f, peak speed early on arrival, the leaving half accelerates into the cut (Ozen craft 9); median 8 f, peak ~13 % W per frame at t≈0.25 (MM T13); card whip 5 f out, 4 empty frames, 12 f back in at −8° (technique catalogue).
  - Gotchas: big camera whips get deep, low-passed whooshes, not bright UI whooshes (neg `director-showcase-whoosh-zu-hell`); check the last 4 frames before a whip for stray light at the edge (neg `what-if-sonnenfleck-am-swipe-rand`).
- **Zoom blur / radial** — radial blur from the centre during a dive or a fly-in.
  - Earns: depth moves: a dive into a screen, a fly-in from the vanishing point; a camera flight onto an object needs zoom blur at the edges (neg `what-if-flug-ohne-randblur`). Slop: zoom blur on a static title; full-frame strength on text-scale seams.
  - Route: Lottie fake (stacked scaled low-alpha copies) · HF `cinematic-zoom` · Lib `macro-zoom-out-log`, `fly-in-depth-tumble`, `zoom-through-ui-element` · PostFX zoom blur (`library/guides/3d-product-motion.md`) · AE CC Radial Fast Blur, Radial Blur (Zoom).
  - Numbers: b = ln(s_max/s_min), fading to 0 in 12 f (technique catalogue); centre stays sharp; peak 10 px for text-scale, 18-20 px for full-frame surfaces (cut-the-curve).
  - Gotchas: radial streak stacks (64-96 copies for a crash-in) are expensive; keep the focal point exactly on the zoom anchor.
- **Speed ramp / time remap** — playback speeds up or slows inside one move.
  - Earns: music-led promos and montages; fitting an approved animation to a shorter VO without retiming it (Lib `skill-showreel-hook-time-warp` (A)). Slop: slow-motion on code-built motion that could simply be retimed; ramps that break word sync.
  - Route: footage via ffmpeg `setpts` (+ `minterpolate` for slow motion, check artefacts) · code: remap the time variable · HF `beat-freeze-cut` · VS `rhythm/speed-ramp-freeze` · AE Time Remapping, Timewarp.
  - Numbers: a ~2 s window with a smoothstep offset (Lib `skill-showreel-hook-time-warp`); after a freeze, thaw with smootherstep over ~22 f (VS card).
  - Gotchas: every tool that places SFX on picture events must invert the same time map (the Lib entry's rule); keep warps away from lip and word sync.
- **Freeze frame / bullet time** — time almost stops on a hit while the camera keeps moving.
  - Earns: one reveal (an object bursts on a word; a product splits into parts); a cinemagraph hold. Slop: a dead freeze where the camera stops too (a dead frame).
  - Route: Lottie yes (hold keys, keep camera keys) · Lib `director-showvideo-2-bullet-time-freeze` (A) · HF `beat-freeze-cut`, `freeze-frame-dressing`, `cinemagraph`.
  - Numbers: scene time tw = FZ + (1 − e^(−3.5·dt))/3.5 + 0.02·dt while the camera orbits (yaw −0.62 over 1.76 s) (Lib entry); freeze hold ≥45 f (VS `rhythm/speed-ramp-freeze`).
  - Gotchas: **Conflict:** the VS card signals the pause with a "PAUSED" timecode and viewfinder corners: page chrome, banned by Ozen never-ship #1; signal it with sound or one soft flash.

## 3. Glitch and digital

- **RGB split glitch** — channel-offset copies jitter for a few frames.
  - Earns: tech, security or developer brands at a UI-to-brand bridge (seam T16). Slop: a glitch pass over the whole frame; glitch as the default seam (neg `pixel-mosaik-statt-wischschwenk`).
  - Route: Lottie fake (offset tinted layers, stepped) · HF `rgb-glitch-text`, `caption-glitch-rgb`, `glitch` · Lib `glitch-six-frame-looks` · OD `frame-glitch-title` · VS `typography/glitch-cycle`.
  - Numbers: max 2× per video: 2 f false colour + 1 f dark + 2 f mosaic of ~120 px blocks (technique catalogue); the 6-f look chain shows each look for exactly 1 frame (Lib entry).
  - Gotchas: never interpolate glitch looks; at 60 fps double the frames instead of inventing in-betweens.
- **Localized block glitch** — a few static rectangles over part of the frame bridge a hard cut.
  - Earns: product to sign-off when glitch is on-brand, with A's last object and B's mark matched in size (MM T16). Slop: full-frame scanline glitch; blocks on every cut.
  - Route: Lottie yes (stepped shape layers, seeded re-randomising) · Lib `pixel-glitch-build-ltr` (a CTA built from blocks) · MM `transitions.md` T16.
  - Numbers: 6 frames, one rectangle per 2 frames, ~0.08-0.39 W, the hard cut inside the middle rectangle (MM T16); block glitch 14×8 blocks, 25-30 % density, 2 f (technique catalogue).
  - Gotchas: seed every random value (renders seek and run in parallel workers).
- **Datamosh-style smear** — pixels of A keep flowing with B's motion, a broken-codec bleed.
  - Earns: hype montages and music edits where "broken" is the brand (the BLACKBOX-type reel, `reference/ozen/reference-reels.md` 2.6). Slop: on SaaS explainers; over UI that must be read.
  - Route: no registry item, no Lottie · build: see `reference/fx/shaders-and-particles.md` §4 (displacement transition) and §6 Trails (a buffer displaced by a flow or frame-difference map, rebuilt as a function of t) · approximations: HF `slit-scan-reveal`, `echo-trail`; ffmpeg `tblend`, `lagfun` for ghost trails.
  - Numbers: start: 4-12 f per hit, one or two per film.
  - Gotchas: real datamosh (dropped I-frames) depends on the codec and differs between encoders; build it as a shader so renders repeat.
- **Scanlines / CRT / filmed screen** — lines, sub-pixels or curvature make footage read as playing on a display.
  - Earns: retro, hardware or developer stories; a screen that lives inside the world. Slop: CRT on a modern SaaS UI; scanlines that moiré at phone size.
  - Route: Lottie yes (repeater stripes; moiré-prone) · HF `yt-screen-warp`, `filmed-screen`, `yt-lcd-background`, `oscilloscope-trace` · Lib `blinds-light-transition` · AE Venetian Blinds (transition variant).
  - Numbers: blinds or scanline transition 4-6 f with ~4 px stripes, the old colour tinting the new image for 2 f (technique catalogue); start: line pitch ≥3 px at delivery size.
  - Gotchas: test at the final size after H.264 (thin lines beat with scaling and compression).
- **Pixel mosaic / block dissolve** — the image dissolves into, or resolves from, hard cells.
  - Earns: a brand with a pixel, dot or grid texture; field to logo or number (MM T10, seam T10). Slop: mosaic as a stand-in for a move (neg `pixel-mosaik-statt-wischschwenk`); opacity fades disguised as pixels.
  - Route: Lottie fake (baked stepped mask grid; the content is not truly pixelated) · HF `grid-pixelate-wipe`, `wordmark-tiles` · Lib `director-showvideo-2-pixel-block-dissolve` (A), `pixel-iris-open`, `pixel-iris-close` · ffmpeg `pixelize` · AE Mosaic, Block Dissolve.
  - Numbers: cells 1.5-2.5 % W, coverage 90 → 60 → 35 → 10 → 0 % over ~0.33 s from the bottom (MM R10.1); pixel iris grid 24×14, opening t^1.15 over 22-24 f, closing ease-in 26 f (`library/guides/3d-product-motion.md`).
  - Gotchas: the code-lab pixel iris only masks; render the content at low resolution for a real mosaic.
- **ASCII render** — the scene redrawn as glyphs from a brightness ramp.
  - Earns: developer tools, terminals, code brands; a texture-to-logo resolve. Slop: on non-tech brands; ASCII over faces.
  - Route: Lottie no (bake) · HF `ascii-render-pass`, `ascii-trail-reveal` · `vendor/fx-web-animation/ascii-animation/GUIDE.md`.
  - Numbers: a number resolving left to right through 12-15 px squares and ASCII to real glyphs (MM T10, M945); start: cells 8-14 px at 1080 so the shape still reads.
  - Gotchas: the HF pass rasterises its source once at mount, so moving content needs per-frame sampling; load the mono font before frame 0.
- **Dither / 1-bit** — ordered (Bayer) dithering quantises an image to two tones.
  - Earns: print, retro or halftone brands; a mascot or product drawn as a dithered plate (`vendor/open-design-motion/examples/motion-product-promo/GUIDE.md`). Slop: on photos of people.
  - Route: Lottie no (bake the asset, as Ozen's `make_assets_v4.py` does) · HF `ordered-dither-pass` · three.js `RenderPixelatedPass` for pixel art.
  - Numbers: draw at quarter resolution, then dither, one pass per layer (open-design example).
  - Gotchas: dithering per frame at full resolution shimmers; dither each asset once or lock the matrix to screen space.

## 4. Texture and print

- **Halftone** — dots sized by tone.
  - Earns: editorial collage and print brands; a halftone wipe as a signature seam. Slop: halftone on everything; dots so fine they moiré.
  - Route: Lottie fake (dot-grid shapes or a baked asset) · HF `halftone-dissolve`, `halftone-field` · three.js `HalftonePass` · companions `gbro-collage-broll`, `vox-editorial` (`companions.json`).
  - Numbers: halftone wipe: dots grow 4-5 f → near-black 2-3 f → opens from the centre in 5 f (technique catalogue); start: 45° screen, pitch ≥6 px at 1080.
  - Gotchas: `new HalftonePass(params)`: the width/height arguments were removed in r175 (three.js common mistakes).
- **Duotone / grade split** — an image mapped to two brand colours, or a flat-vs-graded split.
  - Earns: client photos made on-brand (Ozen `make_assets_v4.py` bakes duotones); grey to colour as a retention hinge (technique catalogue §8). Slop: off-brand colour pairs; a duotone that loses faces.
  - Route: Lottie yes (bake the image) · HF `grade-split-reveal` · ffmpeg `lutrgb`, `curves`, `colorchannelmixer` (bake) · AE Tritone, Colorama.
  - Numbers: shadows to the brand ink, highlights to the ground; act 1 desaturated, colour returns with the product.
  - Gotchas: 8-bit two-tone gradients band, add grain.
- **Paper / collage / torn paper** — cut-outs, torn edges, tape, paper grain, multiplane depth.
  - Earns: editorial, history and research explainers; a brand with a print identity. Slop: stock-engraving collage on a SaaS demo; invented "archive" material shown as real.
  - Route: Lottie yes (images + masks) · HF `paper-collage-reveal`, `torn-paper-rip`, `freeze-frame-dressing`, `hw-scribble-transition` · companions `vox-editorial`, `vox-explainer`, `gbro-collage-broll` · huashu grammar y2 (`vendor/huashu-art-motion/references/动画语法/y2_vox.md`).
  - Numbers: stepped cadence (`steps(6)` / on twos), camera pushes into shallow depth, one signature colour shape per beat (`vendor/herk-edit-kit/style-library/01-vox-explainer/DESIGN.md`).
  - Gotchas: archive images need licences; the reading text sits on the top layer, drawn last (huashu y2).
- **Risograph misregistration** — two ink plates split, shake and snap back into register.
  - Earns: paper and ink brands, as the print-world version of an RGB glitch hit; 1-2× per film. Slop: on glossy tech brands.
  - Route: Lottie yes (two tinted copies, multiply: verify) · VS `effects/riso-print-hits`, `transition/print-texture-transitions`.
  - Numbers: offset = A·cos(2πt/18)·e^(−t/60), A ≈ 20/8 px in opposite directions on a 300 px title, then a hard snap to zero with a 4-f 1.03 → 1 pulse; ±5 px is invisible, start at 16 px per plate (VS card).
  - Gotchas: multiply, not screen (screen reads as RGB glitch); keep the background in register.
- **Posterize / stepped tone** — fewer tone levels, flat graphic bands.
  - Earns: graphic poster brands; footage turned into a flat plate behind type. Slop: on skin.
  - Route: Lottie no (bake) · ffmpeg `elbg`, or `lutrgb` quantising · AE Posterize · build: `floor(c * levels) / levels` in a fragment pass (setup rules in `reference/fx/shaders-and-particles.md` §0).
  - Numbers: start: 4-6 levels per channel.
  - Gotchas: levels flicker between frames on moving footage; posterize the plate once or smooth temporally.
- **Stop-motion / on twos / boil** — poses hold 2 frames; drawn lines re-pose every few frames.
  - Earns: hand-made, playful, collage and whiteboard brands. Slop: mixed clocks by accident; shutter blur on a twos film.
  - Route: Lottie yes (hold keyframes) · HF `stop-motion-cadence`, `hw-boil` · MM `motion.md` §5 (frame clocks) · AE Posterize Time.
  - Numbers: quantise `f = floor(frame/2)*2`; drawn layer at 12 fps on a 24/30 fps world while camera, type and cursor stay smooth (MM R5.1-R5.2); start: boil every 2-4 frames.
  - Gotchas: one clock per moment; no shutter blur on stepped films (MM R4.8).

## 5. Type FX

- **Word stagger (split text)** — words or letters enter one after another.
  - Earns: every headline, at speech rhythm. Slop: letter-by-letter typing of headlines; one ease for everything; staggers longer than 0.5 s.
  - Route: Lottie yes (layer per word) · HF `per-word-rise`, `text-stagger`, `staggered-fade-up`, `bottom-up-letters` · Lib `word-blur-in-stagger`, `char-rise-damped-spring` · `vendor/fx-kinetic-type/kinetic-typography/GUIDE.md`.
  - Numbers: whole words 2-4 f in a fast hook, 4-6 f in a headline, 8-12 f when a voice leads; letters 0.6-1.8 f; whole group under ~0.5 s (Ozen craft 4).
  - Gotchas: lay out the final line first so nothing re-centres; load the font file before frame 0 (neg `markenschrift-faellt-still-zurueck`).
- **Blur-rise (the house default)** — each word rises a little while resolving from blur.
  - Earns: the default Ozen type entrance (move 1). Slop: on every element of every scene; directional motion blur on type instead of defocus.
  - Route: Lottie yes (`parts4.gblur`, `with_fx`) · HF `soft-blur-in`, `focus-blur-resolve`, `blur-in` · Lib `word-rise-blur` (A), `what-if-wort-steigt-deblur` (A), `blur-rise-word`, `blur-rise-words`, `defocus-word-reveal`.
  - Numbers: blur 8-12 px → 0 over 7 f (`glide`), rise 0.03-0.05 H over 12 f (`softLand`), opacity a 4-6 f helper (Ozen 1); Lib `blur-rise-word`: 36 px rise, opacity in 3 f, blur 13 → 0 in 6 f; words land 2-4 f before the voice.
  - Gotchas: sharpness peaks on the landing frame; blur and opacity in separate tweens in headless Chrome.
- **Keyword swap in a fixed slot** — the fixed words hold; only the keyword rolls or blur-swaps.
  - Earns: triads and closing lines ("One place to Imagine / Build / Discover", Ozen move 2). Slop: a sentence that re-centres on every swap.
  - Route: Lottie yes (track matte `td: 1` / `tt: 1`) · HF `kinetic-type-swap`, `line-swap`, `text-state-swap`, `ticker-takeover`, `slot-machine-roll`.
  - Numbers: 0.6-1.0 s per keyword, the last one gets the full stop and a longer hold; slot width = the longest keyword (Ozen 2).
  - Gotchas: measure the longest word in the real font first; Skottie cannot switch variable-font axes, cut static instances.
- **Hard phrase replacement / text match cut** — a line becomes another in one frame or mid-move.
  - Earns: rhythm and state change (Ozen move 3, seam T19); question to answer. Slop: fade-out/fade-in headlines.
  - Route: Lottie yes · HF `text-match-cut`, `type-match-cut`, `strikethrough-replace`, `caret-swap` · Lib `word-fall-match-swap`, `skill-showreel-strike-shake-fade` (A).
  - Numbers: 1-f replacement; clip sweep through the glyphs in 5 f, accelerating; two soft masks with the erase front ~0.1 s ahead (MM T8, T19).
  - Gotchas: keep the anchor (left edge or centre) fixed; "Not X, not Y, just Z" stays pure type with an accent strike-through (field-notes `hausregeln/text-captions.md`).
- **Scramble / decode** — glyphs cycle through random characters and lock left to right.
  - Earns: tech brands, logo reveals, numbers (Ozen move 9). Slop: matrix rain; scrambling long sentences.
  - Route: Lottie yes (keyed text documents) · HF `scramble-reveal`, `matrix-decode`, `caption-matrix-decode`, `split-flap-board`.
  - Numbers: one glyph change every 2 f, 10-20 f total (Ozen 9); numbers get 6 f of random characters before the value (technique catalogue).
  - Gotchas: fixed glyph slots or monospace, or the word jitters; seeded randomness.
- **Mask / clip reveal (type as a window)** — type revealed by a moving clip edge, or artwork showing only inside the letters.
  - Earns: campaign names, wordmarks, launch headlines (charlie effect 09 Masked type). Slop: texture inside the letters as a reflex (MM never-ship #7); fades where a mask should be.
  - Route: Lottie yes (track mattes) · HF `svg-mask-reveal`, `caption-clip-wipe`, `colorama-wipe`, `texture-mask-text`, `caption-texture` · Lib `wordmark-clip-reveal-overdamped` (A), `chip-iris-reveal-stagger` (A) · VS `opening/text-as-mask` · AE track matte.
  - Numbers: the fill edge rises over ~1.35 s with a marker line showing the motion (charlie 09); clip sweep 5 f (MM T8).
  - Gotchas: feather mask edges 1-2 px against aliasing; in Lottie the matte sits directly above its target.
- **Kinetic stretch / variable-font flex** — letters stretch on a locked baseline, or the weight/width axes flex.
  - Earns: event, webinar and podcast title cards; one emphasis beat (charlie effect 10 Elastic type). Slop: on running text; squashing a brand wordmark (text-to-lottie `recipe-logo.md`).
  - Route: Lottie fake (scale per glyph; no variable axes) · HF `variable-font-flex`, `weight-wave`, `variable-axis-type` · Lib `pill-stretch-tilt`, `pill-stretch-in-tilt-wobble`.
  - Numbers: the middle letter peaks at ~1.3 s, the outer letters finish by 2.2 s, width 100 → 62 (charlie 10).
  - Gotchas: load the variable font as a file and check its licence allows embedding.
- **3D extruded type** — beveled letters in real space, light running across the bevels.
  - Earns: a physical idea: the name is the product or the brand makes objects. Slop: frontal extruded text inside a 3D world (neg `what-if-text-extrudiert-frontal`: use flat, angled planes); chrome type with flat faces.
  - Route: Lottie no · HF `extruded-logo`, `code-3d-extrude` · three.js text geometry (`vendor/threejs/threejs-geometry/GUIDE.md`) · Blender (`reference/blender.md`) · AE 3D extrusion (`reference/engines/after-effects.md`).
  - Numbers: narrow FOV 25-35°; bend the shading normals so each face carries a band of environment (MM `world.md`).
  - Gotchas: without an environment map it is grey CG plastic; 2D type pasted into a continuous 3D world fails too (neg `2d-text-in-3d-welt`).
- **Text on a path / words around an object** — words follow a curve, or stand tilted around a hero.
  - Earns: words around a product or a speaker; a route or line story. Slop: words parked axis-parallel beside an object (neg `director-showcase-woerter-achsparallel-daneben`).
  - Route: Lottie fake (bake per-glyph transforms; verify text-on-path in Skottie first) · HF `hw-path-text`, `offset-path-traveler`, `arc-motion-path` · Lib `director-showcase-words-around-object` (A), `what-if-woerter-um-datei-3d` · `vendor/hyperframes-community/camera-3d-captions/GUIDE.md`.
  - Numbers: each word tilted 3-8° with its own angle and sign, partly overlapping the object (field-notes `hausregeln/text-captions.md`); words on a ~600 px circle turning 30-40° in 2 s (technique catalogue).
  - Gotchas: kerning breaks on tight curves; the front side reads left to right.
- **Handwriting / stroke draw-on** — a pen path writes a word, an ellipse, an underline or a strike.
  - Earns: one payoff word circled (Ozen move 8); whiteboard explainers; signatures. Slop: a script font wiped on (house rule: draw it as a pen path); scribbles everywhere.
  - Route: Lottie yes (trim paths) · HF `hw-write-title`, `hw-callout-circle`, `hw-underline`, `marker-highlight`, `whiteboard-ink`, `svg-stroke-trace`, `stitched-text-draw` · Lib `ellipse-ring-draw-on`, `strike-through-draw`, `outline-trim-draw-on` · `vendor/fx-web-animation/svg-animation/GUIDE.md` · AE Trim Paths, Write-on.
  - Numbers: ellipse 12-18 f, passing its start point (Ozen 8); trim 0/27/45/56/67/74/85/91/95/97/99/100 % over 18 f; script ~1 glyph/f, last letters slower (1.0 → 5.5 f per letter) (technique catalogue).
  - Gotchas: one pen at a time, slower in curves, a pause on each pen lift (`hausregeln/text-captions.md`); strokes thicken when zoomed unless non-scaling.
- **Typing in the product's own field** — characters appear in the product's real input, with a caret.
  - Earns: prompt, search and chat products, inside their own field only (Ozen move 11, never-ship #7). Slop: a headline typed letter by letter on an empty ground (the loudest AI tell).
  - Route: Lottie yes (keyed text, `parts4` keyed text) · HF `typed-prompt`, `streaming-text`, `typing-indicator`, `typewriter`, `cursor-text-select` · Lib `typed-char-drop-accent` (A), `director-showcase-typed-follow-swipe` (A).
  - Numbers: bursts of 3-4 characters per frame with irregular pauses, caret blinking every 0.5 s, the cursor parks on send, cut before the release (Ozen 11); an editor types ~70 characters/s (technique catalogue).
  - Gotchas: untyped characters take no space (don't render them at opacity 0); the caret only blinks in pauses; a camera following the typing keeps one target and one curve (neg `what-if-kamera-wippt-zielwechsel`).
- **Slam / big word land / tracking collapse** — a heavy word lands from oversize, or wide tracking closes in.
  - Earns: the payoff word, the name or the number arriving from oversize (MM law 7: logos crash in from ~3.5×). Slop: a slam on every line; growing from zero.
  - Route: Lottie yes · HF `headline-slam`, `char-slam-explode`, `tracking-in`, `logo-sting` · Lib `big-word-land-shrink`, `end-card-deblur-scale-down`, `headline-anton-defocus-land`.
  - Numbers: hero word 2.8× → 1× in 0.32 s expo-out from 30 px blur (Lib `big-word-land-shrink`); tracking +40-60 % closing in ~10 f (technique catalogue).
  - Gotchas: pair it with a low hit, not a bright UI pop (same logic as neg `director-showcase-whoosh-zu-hell`); the oversized first frames still respect the safe zones for anything that must be read.

## 6. Transitions and seams

- **Cut on the velocity peak (cut the curve)** — A accelerates into the cut; B continues the same vector and lands.
  - Earns: the default seam (seam T1; HF house skill cut-the-curve). Slop: cutting on a settled frame; B starting from rest.
  - Route: Lottie yes · HF `cut-the-curve` · Lib `motion-showvideo-swipe-exp-cut-at-peak` (A), `cut-on-velocity-peak`, `velocity-matched-exit`, `push-in-whip-cut-on-peak` · `vendor/hyperframes/house-skills/cut-the-curve/GUIDE.md`.
  - Numbers: partial travel ~12 % of the frame (~230 px at 1920), exit `power4.in` 0.2-0.4 s, entry `power4.out` ≥ exit, exit fade done at 25-30 % of travel, entry ignites at 0.35 opacity (cut-the-curve §3); zoom steps 0.05 → 5.6 %/f, cut on the peak (Lib `cut-on-velocity-peak`).
  - Gotchas: an opaque stage behind the wrappers, or summed opacity <1 flashes white (seam-craft); any edit to the first or last second of either scene reopens the seam.
- **Swipe (premium, not a full-frame wipe)** — the old scene drifts away accelerating, a hard cut at peak speed, the new scene takes over the speed and brakes.
  - Earns: "next" in the film's current direction (left by default, `reference/ozen/transitions.md`). Slop: two slides wiping full frame (neg `motion-showvideo-swipe-vollbild-wisch`); heavy blur on swipes.
  - Route: Lottie yes · Lib `motion-showvideo-swipe-exp-cut-at-peak` (A), `swipe-pair-directional-blur` (A), `swipe-card-hang-settle` (A), `swipe-left-then-up` (A), `swipe-fade-vertical` (A) · HF `directional-wipe`, `page-slide`.
  - Numbers: out ×1.22 per frame, only ~200 px at 1920, cut at ~45 px/f with blur, in at ~55 px/f braking ×0.83/f over ~17 f (~300 px) (`hausregeln/motion.md`); the outgoing layer stays opaque until its last ~5 f (neg `motion-showvideo-swipe-frueh-ausgeblendet`).
  - Gotchas: cover the edges with overscan or a slight scale; the camera already runs in the swipe direction before it.
- **Carried-object handoff / match cut** — the same object at the same position, pose and speed on both sides of the cut.
  - Earns: almost every Ozen seam (move 27 dot carrier, seam T2): a cursor mid-path, a dot, a card, a word. Slop: a "carrier" pinned at one coordinate for three or more shots (MM never-ship #9); the brand name's first association as the carrier (Ozen never-ship #9).
  - Route: Lottie yes · HF `match-cut`, `text-match-cut` · Lib `skill-showreel-drag-folder-into-terminal` (A), `director-showvideo-2-engine-handoff-hermite` (A), `hero-shape-carrier`, `badge-flip-dock`, `what-if-maus-packt-datei`, `axis-jump-double-cut`.
  - Numbers: position within ~0.02 of the frame, same scale, colour and velocity; B starts mid-motion; write A's last 6 f and B's first 6 f together (MM R1.1).
  - Gotchas: across engines, export the camera pose and keep ~60 % residual speed at the handoff (`hausregeln/motion.md`).
- **Container morph** — a bar, pill or button inflates into the next card or layout.
  - Earns: the best seam for UI films (Ozen move 15, seam T4). Slop: a morph that stops halfway; content stretching with its container.
  - Route: Lottie yes (size and radius tween, content separate) · HF `card-resize`, `modal-morph`, `morph-swap`, `menu-morph` · Lib `morph-button-to-file-icon` (A), `motion-showvideo-notif-to-spotlight-morph` (A), `motion-showvideo-searchbar-to-claude-composer` (A), `pill-collapse-to-dot` (A), `squash-to-line-container-rise` (A), `video-card-to-pill` · charlie effects 01-03.
  - Numbers: size and radius over 12-18 f, content lands 4-6 f after the container settles (Ozen 15); snaps 4-6 f; a card growing to full frame takes ≥0.6 s on a log scale (neg `what-if-karten-zoom-zu-kurz`).
  - Gotchas: rebuild UI as vectors (screenshots blur in the morph, neg `hochskalierter-screenshot-statt-vektor`); in HTML morph by transform, not width/height tweens (HF `modal-morph`).
- **Zoom-through / dive** — the camera falls into a detail (icon, screen, ring, letter) whose inside is the next scene.
  - Earns: problem to product or brand to product, spent once (Ozen move 37 ring fly-through; MM T11). Slop: a slow zoom-through; a zoom that brakes or stops at the end (negs `director-showcase-zoom-through-zu-langsam`, `director-showcase-zoom-bleibt-stehen`).
  - Route: Lottie yes (camera/scale + blur) · HF `zoom-through-transition`, `parallax-device-dive`, `cinematic-zoom` · Lib `director-showcase-monitor-zoom-through` (A), `suck-into-button` (A), `collapse-dot-becomes-screen` (A), `motion-showvideo-icon-dive-rings` (A), `pill-zoom-through-34x`, `zoom-through-ui-element`, `what-if-zoom-durch-stempel-ins-weiss`.
  - Numbers: 13-24 f, per-frame factor peaking ~1.25 (×7.6 in 24 f) (technique catalogue); ~0.4 s with peak speed on the seam; ×21.9 in 0.53 s at a constant octave rate (MM T11).
  - Gotchas: interpolate scale in log space; the zoom ends WITH speed and B takes it over; motion blur only on the last 2-3 f.
- **Push-through-Z (and the inverse)** — A rushes at the camera and blurs out while B comes from behind; the mirror for arrivals.
  - Earns: going deeper into the same thought (push) or a payoff landing (pull). Slop: mismatched signs (a shrinking exit answered by a grow-from-small entry), the most common seam error.
  - Route: Lottie yes · Lib `push-through-z-card-to-word` (A), `push-through-z-room-to-paper` (A), `zoom-fade-depth-stagger` (A), `swipe-zoom-diagonal` (A) · HF `shared-axis-z` · cut-the-curve §1-2.
  - Numbers: exit 1 → 1.2, blur 0 → 10 px, 0.2 s `power3.in`; entry 0.75 → 1, 10 → 0 px, 0.5 s `expo.out`; inverse 1 → 0.8 / 1.25 → 1 (cut-the-curve); old 1 → 2.4 + blur 0 → 20, new 0.7 → 1 + blur 14 → 0 over 8-16 f (technique catalogue).
  - Gotchas: text-scale peak blur 10 px, full-frame 18-20 px; blur the wrapper, never the children; never both texts visible at once.
- **Iris / circle / shape wipe** — a circle or brand shape opens from a point to reveal B.
  - Earns: the shape comes from the film: the dot, the button, the lens, the logo's own shape (MM R3.2.5). Slop: a generic circle wipe between every beat (MM never-ship #7); star irises (broken polygon interpolation, open-design catalog).
  - Route: Lottie yes (mask) · HF `iris-reveal`, `sdf-iris`, `transitions-radial`, `transitions-mechanical` · Lib `motion-showvideo-lens-iris-to-page` (A), `chip-iris-reveal-stagger` (A), `circle-wipe-dot-morph`, `ring-wipe-linear`, `ring-wipe-from-chest` · VS `transition/circle-match-iris` · AE Iris Wipe.
  - Numbers: dot to circle, radius 72 → 105 → 194 → 377 → 569 → 663 → 718 → 756 → 784 → 799 px in 10 f, biggest growth at f3-4; ring wipe ~85 px/f linear with a 2-3 px bright contour (technique catalogue).
  - Gotchas: the final radius must reach the farthest corner (~1100 px from the centre at 1920×1080); no white contour on marker circles (neg `markierungskreis-mit-weissem-rand`).
- **Effect becomes the scene (ground flip)** — a burst, band, wash or growing bead fills the frame and is B's ground.
  - Earns: dark/light act changes with a cause (seams T3, T15; MM R3.1). Slop: fade to white or black; five flat swatch grounds in 20 s.
  - Route: Lottie yes · Lib `color-flood-radial` (A), `director-showvideo-2-button-fill-spring` (A), `director-showvideo-2-floor-spring-up` (A), `drag-in-pill-radial-flood` · HF `transitions-light` · MM T3, T5, T15.
  - Numbers: a 4-f grey dip hides a theme flip (30 % → 65 % → one flat #7D7D7D frame → veil) (MM T5); an sRGB ground ramp over 0.5-0.7 s timed to what is leaving (MM T15).
  - Gotchas: Lib `flood-wipe-radial-quadout` is a rejected version kept as a warning, don't reuse it; HF `fade-through` is a crossfade, single objects only.
- **Rack-focus blur cut (the one dissolve)** — A blurs out, B arrives from the same blur, 3-5 f overlap.
  - Earns: calm editorial or poster sequences; a same-surface state swap at most once per ~8 s (cut-the-curve §5). Slop: any other crossfade between scenes (Ozen never-ship #3).
  - Route: Lottie yes · Lib `rack-focus-dissolve`, `blur-ramp-glue-cut`, `blur-cut-scale-settle` · HF `focus-rack`, `transitions-blur`.
  - Numbers: old 0 → 14 px + fade, new 14 → 0, overlap 3-5 f, heavy 30-40 px (Lib `rack-focus-dissolve`); swap at peak blur ≥6 px (peak 8-12, max 16-18), `power2` eases, ~1.06 scale (cut-the-curve).
  - Gotchas: the outgoing side stays fully opaque until the cut; never on captions or during a hold.
- **Flash / glitch bridge cut** — the cut hides inside an exposure flash, a 6-f glitch or a burn.
  - Earns: chapter borders only; one act change on an audio hit (a burn: exactly once per video, `library/guides/3d-product-motion.md` law 5). Slop: flashes on every cut; pure white more than once.
  - Route: Lottie yes (flat fills, stepped) · Lib `exposure-flash-cut`, `white-flash-levels-cut`, `punch-in-exposure-flash`, `burn-holes-cut`, `glitch-six-frame-looks` · HF `editorial-flash-overlay`, `beat-accent`, `ridged-burn` · VS `transition/white-flash-logo-simplify-cut`.
  - Numbers: levels flash, luma 109 → 251 → 237 → 204 → 120 over 4 f with a 1-f attack (Lib `white-flash-levels-cut`); exposure gain 2.05 → 1 in 5 f with blur 6 → 0 (Lib `punch-in-exposure-flash`); burn: 3 f of the old scene in two holes, 1 empty frame, 2 f of the new one, orange rim #FF9A2E (Lib `burn-holes-cut`).
  - Gotchas: flashes are multiplicative gain, not a white overlay; in HTML hide scene 1 with `tl.set` at the burn end, never `onComplete` (open-design catalog).
- **Feathered wipe / occlusion** — a soft band in B's ground crosses the cut, or a rising card covers A.
  - Earns: two content-heavy scenes meeting (MM T7, T17; seams T7, T17). Slop: generic hard-edged wipe bars; a wipe colour that belongs to neither scene.
  - Route: Lottie yes · Lib `staggered-slide-off-feather-wipe`, `split-panels-slide-behind-speaker`, `page-push-wipe-expo` · HF `directional-wipe`, `transitions-cover`, `curtain-reveal` · VS `transition/wipe-transitions`, `transition/bottom-push-stack-wipe` · AE Linear Wipe, Gradient Wipe.
  - Numbers: feather 0.31-0.42 of the wiped axis, 0.56-0.6 s, starting 0.1-0.2 s before the voice line ends, the next hero starting 0.1-0.12 s before it completes (MM R7.1); a rising card covers 62 % of its travel in the first 0.13 s, no overshoot (MM T17).
  - Gotchas: text under the wipe stays sharp and still; change wipe direction only for a reason (the film's current).
- **Convergence** — many things (glyphs, lines, notifications) accelerate into one point that becomes B.
  - Earns: chaos to order, problem to brand: "the problem literally becomes the brand" (Ozen move 30, seam T21). Slop: converging into a generic sparkle.
  - Route: Lottie yes (baked paths) · HF `overwhelm-surround`, `radial-surround`, `particle-text-dissolve` · Lib `skill-showreel-notes-into-counter-roll-zero` (A), `exit-by-subtraction-hero`.
  - Numbers: start: ease-in toward the point, fastest in the last 4-6 f; the point becomes a brand-colour square that stretches into a logo part within ~10-20 f (Zapier reel, `reference/ozen/reference-reels.md` 2.8).
  - Gotchas: the point sits exactly where B's first object will be.

## 7. 3D and camera

- **Camera creep (living base layer)** — a slow, constant push or pull under every scene.
  - Earns: level 1-2 films, so no frame is dead (`reference/intensity.md`); 3D worlds. Slop: a 2 s ease-in-out zoom that parks; creep that stops on holds.
  - Route: Lottie yes · Lib `camera-creep-base-layer` (A), `th-pull-out-linear` (A) · HF `drift-hold`, `push-in`.
  - Numbers: 0.3-2 %/s linear or 12-30 px/s; an accent move every 10-15 s (technique catalogue).
  - Gotchas: moves and creep are one formula from frame 0, never move, then zoom, then an appended creep (`hausregeln/motion.md`).
- **Push-in / punch / pull-back reveal** — the camera pushes into the detail that matters, or snaps back to show the whole.
  - Earns: proof (Ozen move 42, push 1.3-2× into the button over 10-22 f); payoff (seam T12 pull-back). Slop: every shot pushing in (huashu: ~48 push-ins in 102 s, "not smooth at all"); camera overshoot.
  - Route: Lottie yes · Lib `punch-on-word-creep` (A), `th-punch-creep` (A), `punch-staircase-hard-reset` (A), `opener-zoom-two-stage` (A), `motion-showvideo-camera-push-residual-creep` (A), `hook-camera-rush`, `zoom-out-reveal-5x` · HF `pull-back-reveal`, `ui-focus-zoom`, `cursor-zoom-follow`, `yt-camera-move`.
  - Numbers: push median ~1.46× over 18 f; reveal snap: one frame to 0.56-0.77× of the old scale, then a 0.3-0.6 s tail (Ozen craft 9); talking-head punch ×1.03-1.15 in 6-15 f; zoom in fast (~9 f ease-out), out slow and linear (`hausregeln/motion.md`).
  - Gotchas: the zoom anchor is the real target (eye line, button), never copied from another project (neg `zoom-anker-nicht-auf-augenlinie`); camera moves start at once, never with a pronounced ease-in (neg `kamera-faehrt-mit-ease-in-an`).
- **Dolly zoom** — the camera tracks in while the field of view widens (or the reverse): subject constant, background warps.
  - Earns: one realisation beat in a cinematic film. Slop: on UI; more than once.
  - Route: Lottie fake (scale background and foreground in opposite directions) · HF `camera-dolly-zoom` · three.js (fov + position) · Blender.
  - Numbers: start: FOV 25° ↔ 50° over 30-60 f on `INOUT`, subject size within ±2 %.
  - Gotchas: needs real depth layers; on one flat plate it reads as a scaling glitch.
- **Orbit** — the camera arcs around a subject or a frozen moment.
  - Earns: showing form (a product, a 3D world); landing on a key line (Lib `director-showvideo-2-orbit-land-on-line` (A)). Slop: orbiting when the film is not about the object's form; multi-axis spins (neg `3d-kamera-dreht-auf-mehreren-achsen`).
  - Route: Lottie fake (camera around 3D planes, no depth sorting) · HF `three-orbiting-cards`, `orbit-card`, `frost-sequence-camera-orbit` · Lib `director-showvideo-2-orbit-land-on-line` (A), `director-showcase-orbit-dive-lcd` (A).
  - Numbers: log-distance blend, a sideways arc, a flat landing (pitch ~0.05), the target fully in frame afterwards (`hausregeln/motion.md`).
  - Gotchas: one axis per intent; Skottie draws in layer order, so stack planes back to front.
- **Parallax / multiplane** — layers at different depths travel on one curve over different distances.
  - Earns: collage and editorial depth; a flat list made spatial (Ozen 44); vertical explainers (companion `vox-editorial`). Slop: a different curve per layer (reads as separate tweens).
  - Route: Lottie yes · Lib `parallax-pan-3-layer` · HF `scroll-camera-story`, `parallax-zoom`, `parallax-unzoom`, `caption-parallax-layers`, `camera-rig-depth-stack`.
  - Numbers: 3 layers ×1.00 / ×1.43 / ×1.74-1.81 on one bezier, deeper layers starting 0.24 / 0.88 f later (Lib entry, technique catalogue).
  - Gotchas: oversize the plates for the travel so no edge shows (neg `director-showvideo-2-dunkler-rand`).
- **UI planes in depth / 3D card fan** — cards tilt 8-20° in perspective with soft shadows while the camera dollies.
  - Earns: SaaS films with several screens; "the layers of the stack" (charlie effect 13 Perspective shift; Ozen move 24). Slop: generic glossy cards; tilts that make the text unreadable.
  - Route: Lottie yes (camera + 3D planes, `parts4.Plane`) · HF `ui-3d-reveal`, `tilt-card`, `split-tilt-cards`, `camera-rig-depth-stack`, `multi-device-splay`, `filmed-screen` · Lib `motion-showvideo-player-flip-to-glass-card` (A), `cards-fly-in-rotated`, `glass-tile-fly-in-rotate-settle`.
  - Numbers: tilt 8-20°, text readable at the most tilted moment (Ozen craft 9); a tilted scroll plane rotateY 10-15° with per-row focus 0 → 6-10 px (technique catalogue).
  - Gotchas: no depth sorting in Skottie; in CSS 3D at >1.3× zoom, draw filtered and backdrop-blurred elements in screen space (neg `motion-showvideo-regler-pixelig-im-zoom`).
- **Product turntable / flip** — the product turns 360°, or flips to change what its screen shows.
  - Earns: a physical product; a content swap hidden while the back faces the camera (Lib `product-flip-360`). Slop: a logo spinning for no reason; default grey material.
  - Route: Lottie no (image sequence only) · HF `product-turntable`, `vfx-iphone-device`, `ios26-liquid-glass`, `macos-tahoe-liquid-glass` · Lib `product-flip-360`, `flip-to-face-whip-out` · Blender (`reference/blender.md`).
  - Numbers: 360° about Y in 10 f ease-in-out, the content swapping at 60 %; 50 mm hero, 60-70 mm macro (`library/guides/3d-product-motion.md` B).
  - Gotchas: screens are self-lit with no specular spot (`toneMapped={false}`, law 9); screen texture at 2× resolution, filling the display without letterbox (neg `what-if-bildschirm-letterbox`).
- **Exploded view** — parts or layers separate along an axis with labels, then reassemble.
  - Earns: architecture and system diagrams, hardware teardowns, "what's inside". Slop: exploding a logo; labels flying past without reading time.
  - Route: Lottie fake (2.5D planes) · HF `exploded-stack` · lemo-opuscar "Exploded Teardown" style (`reference/fx/style-libraries.md`) · Blender.
  - Numbers: layers separate back to front, a beat apart, all on one vanishing point (charlie 13); each label holds 0.2 s per word with a 0.45 s floor (Ozen craft 6).
  - Gotchas: one shared vanishing point, or the depth reads wrong.
- **Fly-in from depth** — the hero arrives from the vanishing point, tumbling and braking, then settles.
  - Earns: product heroes, the arrival rewarded with a light burst, satellites or a hit (`library/guides/3d-product-motion.md` law 3). Slop: growing from zero with no depth cue.
  - Route: Lottie fake (scale + rotation + faked zoom blur) · Lib `motion-showvideo-phone-pnp-flyin` (A), `fly-in-depth-tumble`, `satellite-spring-pop` · three.js / Blender.
  - Numbers: z −28…−60 → 0 over 16-24 f `easeOutQuint`, 1.5-2 turns, after-swing 0.2-0.45 rad at ω 10-11, ζ 0.38-0.4 (3d-product-motion B).
  - Gotchas: the focus distance follows the object during the flight or it arrives soft.

## 8. Particles and simulation

- **Particles to logo / number** — a scattered field converges into the mark or the real number.
  - Earns: the sign-off, when the particles are the film's own motif and the number is real (charlie effect 16, `vendor/charlie-motion-graphics/milestone-reveal/GUIDE.md`). Slop: a generic sparkle swarm into a logo on near-black.
  - Route: Lottie fake (≤~100 baked dots) · HF `particle-text-dissolve`, `particle-image-reveal`, `code-particle-assemble` · R · AE CC Particle World.
  - Numbers: flights staggered over ~1.1 s on gentle arcs with short trails, the last landing at the end of the move; the dots sit on a grid inside the mark's real shape (charlie 16).
  - Gotchas: sample targets from the real logo; seeded scatter so every render matches; end on the crisp vector logo, not the dots; drop charlie's corner labels ("Mark 01", "assembled"), they are page chrome.
- **Confetti / celebration burst** — seeded paper pieces burst, tumble and fall with drag.
  - Earns: a real success moment in the product (payment done, launch live). Slop: confetti on a B2B claim; for an invented milestone.
  - Route: Lottie fake (bake ≤60 pieces) · HF `confetti` (seeded, deterministic), `caption-particle-burst` · `vendor/fx-webgl/particle-system/references/particle-recipes.md` (Confetti burst).
  - Numbers: bursts 20-45 f of quick expansion then the fall (text-to-lottie recipe); air drag ×0.99 per step and a spin per piece (particle recipe); brand colours only.
  - Gotchas: the vendor recipe uses `Math.random()` and frame-to-frame integration, so it is not seek-safe; use a closed-form position(t) with a seeded PRNG.
- **Sparks / impact burst** — short-lived bright particles from an impact point.
  - Earns: physical hits (a stamp, a slam, a part locking in), additive on dark grounds. Slop: sparks on every pop; sparks on light grounds.
  - Route: Lottie fake (small baked shapes) · HF `beat-accent` · `vendor/fx-webgl/particle-system/GUIDE.md` (short-life burst, additive, fast fade) · `vendor/effekseer-vfx/effekseer-vfx/GUIDE.md` (game-grade hits) · AE CC Particle World.
  - Numbers: start: life 6-12 f, fast fade, one burst per event.
  - Gotchas: things born from a flash fly out of its point in one arc, never pop in (`hausregeln/motion.md`).
- **Dust / motes / ambient field** — slow particles drifting in light.
  - Earns: a lit 3D or cinematic world (light shafts, a warm studio), extra depth. Slop: ambient particles in UI scenes; "generic particle systems" as decoration (open-design audio-reactive list).
  - Route: Lottie fake (a few baked dots) · `vendor/fx-webgl/particle-system/GUIDE.md` (flow field, curl noise) · `vendor/fx-generative/algorithmic-art/GUIDE.md` · R.
  - Numbers: start: 20-80 motes, 0.5-2 px/f, 1-4 px, defocused by depth.
  - Gotchas: seeded noise; grain plus motes dirties the frame, pick one.
- **Snow / weather** — falling flakes with depth.
  - Earns: seasonal campaigns; a place and mood the brand owns. Slop: snow with no seasonal reason.
  - Route: Lottie fake · HF `snow` (seek-safe, radial-masked) · particle recipes (Snow).
  - Numbers: size, speed and opacity correlated per flake for depth; keep the frame centre clear (HF `snow`).
  - Gotchas: white flakes over white text kill legibility, mask the text zone.
- **Starfield / galaxy** — layered stars that twinkle and drift.
  - Earns: scale and space stories (huashu grammar y1 Kurzgesagt); a night sky that belongs to the brand. Slop: deep-purple starry grounds (huashu: "very AI slop"); stars as filler.
  - Route: Lottie fake · HF `starfield`, `spiral-galaxy`, `nebula`.
  - Numbers: three size tiers in two parallax layers (HF `starfield`); start: twinkle periods ≥1 s.
  - Gotchas: 1-px stars flicker after H.264; use ≥2 px.
- **Constellation / network** — nodes linked by lines within a radius; links draw in.
  - Earns: integrations, a community, a system (Ozen moves 18, 32). Slop: a decorative plexus background.
  - Route: Lottie yes (trim paths) · HF `constellation-hub`, `avatar-cloud`, `locked-nucleus-orbit` · particle recipes (Connected-dot constellation) · OD `frame-takram-organic`.
  - Numbers: connectors draw in 6 f each (Ozen 18); nodes light up in narration order (HF `constellation-hub`).
  - Gotchas: O(n²) linking, use the recipe's spatial grid; real integrations only.
- **Shatter / break-apart** — a surface breaks into shards that fly or fall.
  - Earns: a wall broken through by the next world (Lib `director-showvideo-2-wall-breakthrough-shards` (A)); a headline collapsing on "no". Slop: shattering the client's logo; shards on every exit.
  - Route: Lottie fake (pre-cut shapes) · HF `vfx-shatter`, `glass-shard-title`, `char-slam-explode`, `transitions-destruction` · Lib `director-showvideo-2-rigid-body-topple` (A), `headline-letters-fall` · AE Shatter, CC Pixel Polly.
  - Numbers: 336 shards (12 rings × 16 + core) carrying their wall piece; the impact point is where the object appears in B (Lib entry).
  - Gotchas: project B's first frame onto the wall from the end pose, unlit, no colour transform; physical events need real foley, not UI sounds (neg `director-showvideo-2-wandbruch-ui-sounds`).

## 9. Liquid and morph

- **Goo / metaball / gooey split** — blobs merge through a liquid neck; a dot splits into three.
  - Earns: soft consumer brands; a dot splitting into a menu; blobs that sharpen into the logo (Ozen move 35). Slop: goo on a precise B2B brand; goo text for every word.
  - Route: Lottie fake (3-4 circles blurred 60-120 px, the logo arriving from 60 → 0 px blur; Ozen 35) · HF `goo`, `gooey-split`, `morph-text`, `ink-bleed-reveal` · SVG blur + alpha threshold (`feColorMatrix`) in HTML · AE Gaussian Blur + Simple Choker.
  - Numbers: start: the classic SVG goo threshold (alpha row `0 0 0 18 -7`); the neck forms and breaks over 6-10 f.
  - Gotchas: Skottie has no threshold filter, so real goo is HTML or shader only; thresholded edges alias without a small final blur.
- **Liquid glass** — a refractive glass object or lens that bends what is behind it.
  - Earns: Apple-adjacent product UI; a lens gliding between targets (`library/playbooks/showcase/motion-showvideo/`). Slop: transparent "magnifier" glass (neg `motion-showvideo-glas-zu-durchsichtig`); glass on a flat ground with nothing to refract.
  - Route: Lottie no · HF `vfx-liquid-glass`, `ios26-liquid-glass`, `liquid-glass-notification`, `liquid-glass-widgets`, `macos-tahoe-liquid-glass`, `glass-hero` · Lib `motion-showvideo-notif-to-spotlight-morph` (A), `motion-showvideo-lens-glide-two-edges` (A) · `vendor/fx-web-animation/glassmorphism/GUIDE.md` (SVG refraction).
  - Numbers: lens stretch ≤12 %, magnification ≤1.12; front edge 10 → 90 % in ~4 f, back edge ~2.5 f later, width ≤1.4× (`hausregeln/motion.md`).
  - Gotchas: html-in-canvas and WebGPU blocks need a GPU-capable render; Apple UI and devices are trademarks: a setting for the client's own app, never the subject.
- **Soft blob / mesh-gradient ground** — slow blurred colour fields, or a displaced liquid plate, as the ground.
  - Earns: ambient colour sampled from the UI on screen (Ozen move 40); openers. Slop: a constant two-colour gradient backdrop; blue-purple gradients (huashu gates them as AI slop).
  - Route: Lottie yes (blurred circles) · HF `mesh-gradient`, `mesh-gradient-bg`, `blob`, `soft-blob-touch`, `mk-background`, `aurora-drift`, `vfx-liquid-background`, `swirl`, `flowing-gradient` · OD `frame-liquid-bg-hero` · AE Fractal Noise + Turbulent Displace.
  - Numbers: blobs blurred 60-120 px (Ozen 35), drifting ≤1-3 px/f, colours from the brand or the UI on screen.
  - Gotchas: gradients band, add grain; the HF shader backgrounds are 2 s loops, extend and retime them.
- **Shape / vertex morph** — one shape becomes the next (ring → star → sparkle → pill).
  - Earns: carrier chains and icon state changes (Ozen move 27, seam T23). Slop: a transformation chain as a reflex (MM never-ship #7); mismatched vertex counts that crumple.
  - Route: Lottie yes (matching vertex counts) · HF `facet-morph`, `icon-morph-beat`, `morph-swap`, `icon-swap` · Lib `rec-dot-grows-viewfinder` (A), `dot-to-bubble-morph`, `widget-morph-to-large` · `vendor/fx-web-animation/svg-animation/GUIDE.md` · Manim `Transform` (`vendor/manim/manim-composer/GUIDE.md`).
  - Numbers: snap 4-6 f plus a blur-in (technique catalogue); shape parameters (radius, colour) never overshoot (neg `landung-ohne-nachfedern`).
  - Gotchas: Lottie path morphs need compatible vertex structures, otherwise use masks or replacements (`vendor/text-to-lottie/references/motion-taste.md`).

## 10. UI FX

- **Cursor with press physics** — an oversized cursor arcs in, parks, squashes on the press; the target answers a frame later.
  - Earns: every product-demo action (Ozen move 25, craft 10). Slop: straight diagonal paths (neg `cursor-fahrt-schnurgerade`); click ripples (Ozen).
  - Route: Lottie yes (`parts4.cursor(keys, presses)`) · HF `oversized-cursor`, `press-ripple`, `dart-cursor`, `magnetic-cursor`, `agent-cursor`, `touch-indicator`, `toggle-flip` · Lib `cursor-arc-glide` (A), `click-press-squash` (A), `click-hover-press-release`, `button-press-collapse-to-dot` · `vendor/hyperframes/house-skills/oversized-cursor/GUIDE.md`.
  - Numbers: enters at 2-5× size, shrinking as it travels; parks 4-8 f before acting; press 2-3 f (cursor ~0.8×, button 0.63-0.80× of its depth); the target answers 1 f later; cut before the release when the press ends the beat (Ozen craft 10); squash 12 % on a sine arc (Lib `click-press-squash`).
  - Gotchas: **Conflict:** the Director house rule adds an accent flash, an outward ring and a ~4 % camera punch on clicks, and HF `press-ripple` draws rings; Ozen bans ripples and circles. Ozen client films follow Ozen. Arc with minimum-jerk speed.
- **Glassmorphism (frosted card)** — translucent blurred panels with a lit rim over a busy backdrop.
  - Earns: the brand's UI is glassy, or cards float over photos or video. Slop: glass on a flat colour (nothing to frost); clear glass with white text.
  - Route: Lottie fake (a blurred copy of the backdrop inside the card's mask) · HF `liquid-glass-notification`, `liquid-glass-widgets`, `spotlight-card` · Lib `glass-tag-pop`, `glass-tile-icon-pop` · `vendor/fx-web-animation/glassmorphism/GUIDE.md`.
  - Numbers: house milk glass: backdrop blur 30, saturate 1.4, 66-78 % white, dark text #111 (`hausregeln/design-farbe-layout.md`); a 1 px rim brighter than the fill; noise ≤0.06 against banding (vendor guide).
  - Gotchas: **Conflict:** the vendor default (12 % white, 16 px blur) is the clear glass the house rejected. `backdrop-filter` re-blurs every frame and nested glass costs quadratically; CSS transitions and `@starting-style` are not seek-safe, drive the timeline.
- **Notification cascade / pile-up** — banners land one after another and stack, faster and faster.
  - Earns: "too many inputs" problem beats; real notifications from the client's product. Slop: invented app names and messages; generic cards.
  - Route: Lottie yes · HF `notification-cascade`, `notification-stack`, `notification-pileup`, `native-notification-pop`, `macos-notification`, `scroll-feed`.
  - Numbers: each arrives at scale 0.75 → 1 in ~0.12 s from the sender's corner (HF `chat-message`); gaps shrink through the cascade, e.g. 0.05 s × 0.84 per step (cut-the-curve §4).
  - Gotchas: OS chrome must be real to be believed (`hausregeln/design-farbe-layout.md`), but Apple and Meta UI and icons are trademarks: show them only as the setting for the client's own app, never as the subject.
- **Counter inside UI** — digits step every frame with shrinking steps and land on the real value.
  - Earns: real numbers that are the offer (Ozen moves 20, 33; craft 11). Slop: invented stats; a big number centred over a small label (stat slide).
  - Route: Lottie yes (keyed text) · HF `count-up`, `number-wheel`, `slot-machine-roll`, `number-pop-in`, `apple-money-count` · Lib `skill-showreel-notes-into-counter-roll-zero` (A).
  - Numbers: 7-23 f, or tied to an on-screen cause; a soft tick every 3rd-4th value (Ozen); odometer ~3 f per digit with vertical blur (technique catalogue).
  - Gotchas: fixed digit slots (tabular figures) or the line jitters; a round value for a claim, an exact one for data (S$70.00).
- **Streaming answer / typing indicator** — an AI answer arrives in uneven token bursts. (Typing a prompt: §5.)
  - Earns: AI products, in their own real chat surface. Slop: even per-character ticking; look-alikes of other AI brands.
  - Route: Lottie yes · HF `streaming-text`, `typing-indicator`, `ai-chat-reveal`, `chat-thread`, `chat-message`.
  - Numbers: words land grey and ink to full colour in uneven bursts (HF `streaming-text`); a thinking dot before the first token.
  - Gotchas: HF `chatgpt-exchange` and `claude-exchange` imitate other companies' products; never ship them in client work.

## 11. Data FX

- **Bar race / bar grow** — bars grow from zero by the real data; ranked bars overtake each other.
  - Earns: real rankings over time; growth claims with real numbers. Slop: invented data; bars not starting at zero.
  - Route: Lottie yes · HF `bar-chart-race`, `animated-bar-chart`, `data-chart`, `chart-story` · OD `frame-data-rollup`, `frame-pentagram-stat`, `frame-data-chart-nyt` · huashu grammar t3 (`vendor/huashu-art-motion/references/动画语法/t3_finance_chart.md`).
  - Numbers: each bar grows when the voice names it; figures roll 0 → target in sync; one accent colour for the hero bar, the rest grey (huashu t3).
  - Gotchas: numbers are real or absent in a delivered film (Ozen never-ship #5); charlie's on-frame "example" label is for drafts only, in a delivery it is page chrome; axis rescales stay monotonic.
- **Line draw / chart build** — axes first, then the data draws on, then one annotation.
  - Earns: trends, before/after. Slop: everything at frame 0; decorative sparklines.
  - Route: Lottie yes (trim paths) · HF `mk-line-graph`, `chart-story`, `decline-chart`, `nyt-graph` · OD `frame-nyt-graph`, `frame-data-chart-nyt` · charlie effect 05 Chart morph, `vendor/charlie-motion-graphics/animated-chart/GUIDE.md`.
  - Numbers: structure → data → annotation; hold ≥0.5 s after the number lands (huashu grammar rules).
  - Gotchas: values stay exactly as given; units and source on the chart.
- **Hero number / gauge** — one big real number counts to its value; a ring or gauge fills with it.
  - Earns: one number that is the point, big, with its unit (MM `taste/edits.md`, Numbers). Slop: tickers with tiny labels; several numbers per frame.
  - Route: Lottie yes · HF `count-up`, `mk-progress-stat`, `conic-progress-ring`, `mk-usage-arc`, `star-rating-fill` · Ozen move 33 ring counter · OD `frame-pentagram-stat`.
  - Numbers: ease-out with 90 % reached at 55 % of the time, e.g. 0 → 450,000 in 76 f (technique catalogue); a single number holds 0.5-1.2 s (Ozen craft 6).
  - Gotchas: labels ≥24 px; the count lands on the frame the voice says the number (huashu).

## 12. Audio-reactive

- **Beat-synced accents** — hits, flashes, scale pulses and cuts placed on the music grid.
  - Earns: music-led promos; one accent per musical event with the SFX transient 2-3 f before the visual. Slop: a hit on every frame; white strobes on beats; equaliser bars (open-design: never add).
  - Route: Lottie yes (keys from the beat list) · HF `beat-accent`, `beat-freeze-cut`, `beat-timeline` · VS `rhythm/beat-cut-moves` · Director `edit/beats.json` (`reference/beats.md`).
  - Numbers: ≤2 effects per second (neg `sfx-zu-dicht-slop`); type pulses 3-6 % scale, non-text 10-30 % (`vendor/open-design-motion/design-templates/hyperframes/references/audio-reactive.md`); cuts on a constant 10-f grid for music-led runs (MM R3.2.3).
  - Gotchas: pre-extract audio data, no Web Audio at render time; cues within ±1 f (`scripts/sfx_sync.py`).
- **Amplitude-driven ground / glow** — bass swells the warmth, treble sharpens the contrast.
  - Earns: a living ground in music pieces; a live waveform for a voice product (VS `interaction/voice-waveform-live`). Slop: abstract pulsing orbs, rainbow cycling, spectrum analysers.
  - Route: Lottie yes if baked per frame · HF `beat-pulse-background`, `waveform` (audio products only) · open-design `audio-reactive.md`.
  - Numbers: bass → scale or glow, treble → contrast, overall → lift; text swings ≤3-6 %; sample every frame (a loop of `tl.call`, not one tween).
  - Gotchas: put `textShadow` on active words only (a container shadow draws a glow box); normalise each band across the track.
