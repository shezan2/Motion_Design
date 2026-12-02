# Shaders and particles: FX recipe book

Recipes for the shader and particle effects a branded client film actually uses: what each is, when it earns its place and when it is slop, the core technique, the time rule, the cost and the HyperFrames registry item that already does it. Use it when a beat needs a field, an optical material, a lens finish, a transition or particles that a Lottie layer cannot fake; if the beat works without the effect, cut the effect. Renderer setup, cameras, 3D capture and motion blur: `reference/engines/threejs.md`.

Precedence: house taste (`reference/ozen/ozen-skill-original.md` "The Ozen look" and "Never ship", `reference/ozen/craft.md`) beats vendor style defaults; vendor correctness and render-trap rules always apply. Disagreements are collected in §7.

## Contents
0. Rules for every recipe · 1. Fields and grounds · 2. Optics and materials · 3. Lens and signal finish · 4. Transitions between images · 5. ASCII, dither, halftone · 6. Particles · 7. Conflicts with vendor defaults · 8. FX quality rubric · Go deeper

## 0. Rules for every recipe
- **Job first.** An effect does one job in its beat: reveal, carry, emphasise, hand over, or build the world (SKILL.md "FX"). It earns its place when it is this brand's: the glow is the brand's one light, the shape is the film's carried object, the colours are ground, ink and accent from the brand sheet. It is slop when you cannot say why in one line, when it sits on every beat, when it adds a second light logic or a second blur grammar, or when a registry item ships in its demo colours.
- **Time:** `uTime = frame / fps` and `uFrame = frame` (for per-frame grain or stepped glitches), set from the frame being rendered. Never `Clock`, `Timer`, the TSL `time` node, `performance.now`, `requestAnimationFrame`, `Math.random`, or CSS animation (except in HyperFrames, which seeks finite CSS keyframes itself). Motion comes from moving the domain (`p + dir * uTime * v`), never from accumulated state.
- **No feedback:** no previous-frame buffers, ping-pong trails or translucent-rect fades. Any frame must be drawable first (HyperFrames workers seek out of order; `render.mjs --verify-seek` checks it).
- **Seeds:** a hash in the shader, mulberry32 in JS; the seed lives in the project file so a re-render is byte-identical.
- **Pixels:** sizes are master pixels × `uScale` (output height / master height), so a `--scale 0.5` preview shows the same effect.
- **Colour:** `THREE.Color` uniforms are linear. A `ShaderMaterial` ends with `#include <tonemapping_fragment>` and `#include <colorspace_fragment>`; full-screen passes sit before `OutputPass` (linear) unless they need display values (grain, FXAA) (vendor `threejs-shaders`, `threejs-postprocessing`). 8-bit gradients band and H.264 makes it worse: dither or grain every soft gradient and judge the encoded file.
- **Dialect:** three ≥ r163 is WebGL 2 only: `ShaderMaterial` compiles as GLSL ES 3.00 and keeps `texture2D`/`gl_FragColor` as aliases; `RawShaderMaterial` needs `glslVersion: THREE.GLSL3`. fx-webgl's WebGL 1 notes (`OES_standard_derivatives`, mipmaps off for NPOT) are outdated, and its reversed `smoothstep(w, -w, d)` is undefined in GLSL (edge0 ≥ edge1): write `1. - smoothstep(-w, w, d)`. TSL (`three/tsl`) targets `WebGPURenderer` (`WebGLRenderer` only through the `WebGLNodesHandler` migration addon); `ShaderMaterial` runs only under `WebGLRenderer`.
- **Routes:** three.js `ShaderMaterial`/`ShaderPass` (snippets below); TSL node materials; Remotion `@remotion/effects` (`chromaticAberration()`, `halftone()`, `scanlines()`, `noise()`, `glow()`, `lightLeak()`, `vignette()`, `zoomBlur()`, `pixelDissolve()` …, render with `--gl=angle`; `vendor/remotion/remotion-markup/effects.md`); HyperFrames registry items (**Ready:** below; `npx hyperframes add <name>` after the user's go-ahead, then re-skin to the brand sheet); Lottie/Skottie has no shaders, no threshold filter and no real motion blur, only blur, mattes and baked keys (`reference/ozen/pipeline.md`, `moves.md` F).
- **Look:** judge stills at the peak and a filmstrip of the whole effect (§8), plus `scripts/preview.py` on the render, never a live browser.

```glsl
// Shared header, GLSL ES 3.00 in a three.js ShaderMaterial or ShaderPass. Set per frame from JS: uTime = frame / fps,
// uFrame = frame, uRes = output size in px, uScale = output height / master height
uniform float uTime, uFrame, uScale; uniform vec2 uRes; varying vec2 vUv;
float hash12(vec2 p){ vec3 p3 = fract(vec3(p.xyx) * .1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); } // hash without sine (Dave Hoskins, MIT): stable across GPUs
float vnoise(vec2 p){ vec2 i = floor(p), f = fract(p); vec2 u = f * f * (3. - 2. * f);
  return mix(mix(hash12(i), hash12(i + vec2(1, 0)), u.x), mix(hash12(i + vec2(0, 1)), hash12(i + vec2(1, 1)), u.x), u.y); }
float fbm(vec2 p){ float v = 0., a = .5; mat2 r = mat2(.8, .6, -.6, .8);   // rotate octaves to hide the grid
  for (int i = 0; i < 5; i++){ v += a * vnoise(p); p = r * p * 2.; a *= .5; } return v; }
float luma(vec3 c){ return dot(c, vec3(.2126, .7152, .0722)); }
```
```js
// JS: seeded PRNG (mulberry32, same as rng() in vendor/motionmaxxing/runtime/hero3d/hero3d.js)
const rng = (s) => () => { s = (s + 0x6d2b79f5) >>> 0; let r = Math.imul(s ^ (s >>> 15), 1 | s);
  r = (r + Math.imul(r ^ (r >>> 7), 61 | r)) ^ r; return ((r ^ (r >>> 14)) >>> 0) / 4294967296; };
```

## 1. Fields and grounds

### Noise, fbm, domain warp
- **What:** value or simplex noise summed over octaves (fbm); a domain warp feeds fbm into its own coordinates for marbled, fluid fields. **Earns:** as an ingredient: the ground's material (paper tooth, a slow brand-coloured atmosphere), a dissolve mask, a displacement source, a particle flow field. **Slop:** a full-frame lava lamp in stock colours with no light source; a field that boils because time was added inside every octave.
- **Build:** header `fbm`; warp `vec2 q = vec2(fbm(p), fbm(p + vec2(5.2, 1.3))); float n = fbm(p + 4. * q);` (simplex and two-level warp: `vendor/fx-webgl/shader-glsl/references/glsl-cookbook.md`). TSL:
```js
import { uniform, uv, vec3, mx_fractal_noise_float } from 'three/tsl';   // TSL, WebGPURenderer
const uTime = uniform(0);                                                  // uTime.value = frame / fps before each render
const n = mx_fractal_noise_float(vec3(uv().mul(4), uTime.mul(0.05)));     // fbm, roughly -1..1
```
- **Time:** translate the domain along the film's dominant direction (`p += dir * uTime * .05`) or slice a 3D noise with time; that slow drift is a hold's living thing (craft.md §6). **Cost:** 5 octaves full frame is cheap; a warp costs 3-5 fbm per pixel, so render it to a half-resolution target and upscale (noise hides it). Keep `highp` and small coordinates (mediump steps visibly). **Ready:** `fractal-noise`, `gabor-noise`, `worley-noise`, `voronoi`, `marble`; as a transition `domain-warp-dissolve`.

### Gradients: mesh, aurora, flowing
- **What:** a few colour points, curtains or bands blended smoothly and drifting. **Earns:** light as a material: the ground is the brand's own colours behaving like one real light (motionmaxxing `references/world.md` §2); a horizon glow in the brand colour rising from the bottom edge that may drift but never pulses (Ozen move 39); ambient blobs in the colours of the UI on screen (move 40). **Slop:** a constant two-colour backdrop; the purple-pink-orange "AI gradient"; a new swatch per scene (a deck); a looping pulse.
- **Build** (mesh gradient, GLSL ES 3.00):
```glsl
uniform vec3 uCol[4]; uniform vec2 uPh[4];                 // brand colours (THREE.Color, linear) and seeded phases
void main(){
  vec2 a = vec2(uRes.x / uRes.y, 1.), p = vUv * a; vec3 acc = vec3(0.); float ws = 0.;
  for (int i = 0; i < 4; i++){
    vec2 c = (.5 + .32 * vec2(sin(uTime * .19 + uPh[i].x), cos(uTime * .15 + uPh[i].y))) * a;
    float w = exp(-5. * dot(p - c, p - c)); acc += uCol[i] * w; ws += w;   // soft weights, normalised below
  }
  gl_FragColor = vec4(acc / max(ws, 1e-4), 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  gl_FragColor.rgb += (hash12(gl_FragCoord.xy + uFrame * 7.3) - .5) / 255.;   // dither in display space (drawing to the canvas)
}
```
- Aurora: curtains = `fbm(vec2(p.x * 3., uTime * .1))` stretched in y × a vertical falloff, added in the brand hue. Flowing gradient: a palette lookup of `fbm(p + dir * uTime)`; the IQ cosine palette only with `a, b, c, d` fitted to the brand colours, never its rainbow default (cookbook).
- **Time:** seeded phases, ≤ ~0.2 rad/s: the viewer feels life without catching the motion. **Cost:** trivial; the real cost is banding, so keep the dither or add grain (§3). **Ready:** `mesh-gradient`, `mesh-gradient-bg`, `flowing-gradient`, `aurora`, `aurora-drift`, `swirl`, `mk-background`, `beat-pulse-background` (only on a real beat grid); open-design `frame-liquid-bg-hero`.

### Plasma
- **What:** a sum of sines through a palette (demoscene). **Earns:** rarely: a retro or gaming brand, or inside a screen in the world as a texture under a mask. **Slop:** full-frame rainbow plasma as a background.
- **Build:** `float v = sin(p.x * 3. + uTime) + sin(p.y * 4. + uTime * 1.3) + sin((p.x + p.y) * 2.5 + uTime * .7);` mapped through a ground → accent ramp (`mix` of brand colours), not a rainbow. **Time:** uTime only. **Cost:** trivial. **Ready:** `plasma`.

### Liquid, goo, metaballs
- **What:** shapes that merge with a neck: an SDF smooth union, or blur plus threshold. **Earns:** the carried shape splits or merges (a dot becoming a three-dot menu), ink blooming into the mark, a drink or liquid product. **Slop:** lava-lamp blobs as filler; goo on every seam.
- **Build:** 2D `float d = opSmoothUnion(sdCircle(p - a, r1), sdCircle(p - b, r2), k);` then the `fwidth` anti-aliased `fill(d)` (cookbook "SDF shape library"); Lottie can only fake it with blur, it has no threshold filter. 3D: displace a subdivided mesh along its normal (`positionLocal.add(normalLocal.mul(noise))` in TSL, `vendor/threejs/threejs-shaders/GUIDE.md`) with `flatShading` or recomputed normals.
- **Time:** the neck grows on library curves (`library/runtime/curves.ts`), not on a sine loop. **Cost:** SDFs cheap; 3D displacement needs a dense mesh. **Ready:** `goo`, `gooey-split`, `ink-bleed-reveal`, `liquid-metal`, `blob`, `soft-blob-touch`, `vfx-liquid-background`.

## 2. Optics and materials

### Refraction and glass
- **What:** what is behind bent through a surface (UV offset by a normal or height), plus a rim and a reflection. **Earns:** the brand's material is glass (liquid-glass UI); a glass object passes in front of the headline so the type bends; a lens slides over the one line to read ("Glass focus": only the text inside is sharp at 1.1×, two faint tinted copies a fraction of a pixel either side, `vendor/charlie-motion-graphics/motion-effects/references/effects.md` 14). **Slop:** glass cards stacked over a gradient (motionmaxxing world.md slop table); milky white glass.
- **Build** (2D pass over the scene, GLSL ES 3.00):
```glsl
uniform sampler2D tScene, tNormal; uniform float uBend;      // tNormal: the glass shape's normals (or its SDF gradient)
void main(){
  vec3 n = texture2D(tNormal, vUv).xyz * 2. - 1.;             // flat (0,0,1) outside the glass: no offset
  vec2 o = n.xy * uBend * 40. * uScale / uRes;                // uBend 0..1: up to 40 master px of bend
  gl_FragColor = vec4(texture2D(tScene, vUv + o * 1.03).r, texture2D(tScene, vUv + o).g, texture2D(tScene, vUv + o * .97).b, 1.);
}
```
- Measured liquid glass is frosted, not milky: inside ≈ a·background + b per channel (a 0.35-0.9, b 10-40 of 255); rims are a separate overlay; refraction shows in the pill end caps (radial magnification) while straight edges stay plain blur (`library/guides/field-notes/motion-3d-analysis.md`). 3D: `MeshPhysicalMaterial` `transmission` 1, `thickness`, `ior` 1.5, `dispersion` for prismatic edges, and something in the scene behind it (`vendor/threejs/threejs-materials/GUIDE.md`).
- **Time:** follows the object's pose at t. **Cost:** transmission renders the opaque scene again every frame; node materials on the WebGL fallback have no transmission. **Ready:** `glass-hero`, `vfx-liquid-glass`, `liquid-glass-notification`, `liquid-glass-widgets`, `ios26-liquid-glass`, `water`, `prism`; CSS glass in `vendor/fx-web-animation/glassmorphism/GUIDE.md`.

### Thin film and holographic
- **What:** angle-dependent interference colours (soap bubble, foil, oil). **Earns:** the product really has the finish (a holo card, a foil pack), or one brand micro-detail amplified (an icon's iridescence becoming the halo, world.md §2). **Slop:** holo sheen on every surface; rainbow on a one-accent brand.
- **Build:** three `iridescence` 1, `iridescenceIOR` 1.3-1.8, `iridescenceThicknessRange` [180, 400] nm for pastel foil, [250, 900] for oil; a mid-grey metal base (a perfect mirror cancels the colours) plus a thickness map, else one flat copper hue (hero3d `MATERIALS.iridescent`). 2D: hue from a brand-fitted cosine palette of the fresnel term (`vendor/threejs/threejs-shaders/GUIDE.md` "Fresnel") plus noise, masked to the shape.
- **Time:** the colours move because the object or camera moves, not on a timer. **Cost:** cheap. **Ready:** `thin-film`, `holographic`, `obsidian`, `cosmic-orb`.

### Chromatic aberration
- **What:** red, green and blue sampled at slightly different offsets. **Earns:** the peak frames of a fast move (scaled by speed), a glitch hit, glass edges; radial, growing toward the frame edge. **Slop:** a constant RGB split, on body copy, as "cyber" decoration.
- **Build** (ShaderPass, GLSL ES 3.00):
```glsl
uniform sampler2D tDiffuse; uniform float uCA;               // px at the frame edge; JS: uCA = min(6., .08 * speedPx) * uScale
void main(){
  vec2 d = (vUv - .5) * 2. * uCA / uRes;
  gl_FragColor = vec4(texture2D(tDiffuse, vUv + d).r, texture2D(tDiffuse, vUv).g, texture2D(tDiffuse, vUv - d).b, 1.);
}
```
- **Time:** from camera or object speed at t (`vel()` in `library/runtime/curves.ts`), zero at rest. **Cost:** 3 taps. **Ready:** `chromatic-radial-split`, `chromatic-aberration-wipe`, `scan-band`, `yt-prism-title`; Remotion `chromaticAberration()`; the TSL display filter `chromaticAberration` (`vendor/threejs/threejs-postprocessing/GUIDE.md`).

## 3. Lens and signal finish

### Film grain
- **What:** luminance noise, new every frame. **Earns:** nearly always, faint: it kills banding in gradients and glows and makes flat colour feel photographed: 2-4 % (`library/guides/technique-catalog.md` §8), `--grain 0.03` (`vendor/motionmaxxing/scripts/render.mjs`), a 7 % overlay in director-showvideo-2. Skip it on crisp flat-on-purpose brands and tiny UI detail. **Slop:** a visible "grain overlay" as decoration (world.md); static grain (a dirty screen); grain that pulses.
- **Build** (ShaderPass after `OutputPass`, display values, GLSL ES 3.00):
```glsl
uniform sampler2D tDiffuse; uniform float uAmt;               // .02-.04
void main(){
  vec3 c = texture2D(tDiffuse, vUv).rgb;
  float g = hash12(gl_FragCoord.xy + uFrame * 17.31) - .5;    // a new grain every frame, the same grain every render
  gl_FragColor = vec4(c + g * uAmt * (1. - .6 * luma(c)), 1.);   // less in the highlights
}
```
- **Time:** `uFrame`, never a clock or three's `FilmPass` delta. **Cost:** free on the GPU, expensive in bitrate: heavy grain turns to mush at social bitrates, so judge it on the encoded file and at final size (previews show it coarser). **Ready:** `grain-overlay` (CSS keyframes: fine in HyperFrames, banned in the html-starter), `grain-field`, `warm-grain`; open-design `frame-warm-grain`; Remotion `noise()`.

### Bloom and halation
- **What:** bloom adds blurred highlights back; halation is film's red-orange halo around highlights. **Earns:** the film's one light is a true emitter (a screen, a beam, the horizon, the payoff's hot core); the bloom flash that flips a dark film to light in 6-10 f and becomes the next ground (Ozen move 36); halation for an analog brand. **Slop:** haze over everything, neon edges, bloom eating type, bloom on a light ground (it greys it).
- **Build:** threshold in linear HDR so only real highlights pass (~3 for mirror glints, ~1 for emissive UI), strength 0.03-0.08, tight mip falloff, clamped input (`createHero3D` in `vendor/motionmaxxing/runtime/hero3d/hero3d.js`); selective through layers or an emissive MRT (`vendor/threejs/threejs-postprocessing/GUIDE.md`). Halation: the same thresholded blur, wider, tinted (1.0, 0.35, 0.15), low strength, before tone mapping.
- **Time:** peak on the beat frame and decay with the impact; never a loop. **Cost:** the mip-chain blur is cheap; selective bloom is a second composer. **Ready:** `light-edge`, `beat-accent` (impact flash sting), `editorial-flash-overlay`; Remotion `glow()`; library `light-burst-arrival`, `exposure-flash-cut`, `white-flash-levels-cut`.

### Vignette
- **What:** edge darkening or a tinted falloff. **Earns:** faint, holding the eye on a lit world: darkness 0.45, lowered to 0.16 in a light section (director-showvideo-2 PLAYBOOK); a tinted falloff, not grey, on light grounds. **Slop:** a heavy black vignette on a cream brand; vignette + radial glow + orb around the logo (the premium pastiche, world.md §2).
- **Build:** `c *= mix(1., 1. - smoothstep(.25, .85, length((vUv - .5) * vec2(uRes.x / uRes.y, 1.))), uAmt);` (aspect-correct, so 9:16 does not get a wide oval); or three's `VignetteShader` in a `ShaderPass`. **Time:** static, or eased per act. **Cost:** trivial. **Ready:** `vignette`, `yt-feather-highlight`; Remotion `vignette()`.

### Light leaks
- **What:** warm organic washes of light across the frame (a film exposure leak). **Earns:** hiding a cut or zoom jump at its peak (8 f with 2 pure-white frames, cut on the peak; technique catalog §1); memory beats; a warm analog brand. **Slop:** decoration over a clean SaaS UI; the stock yellow-orange on a cool brand (re-tint to the brand light).
- **Build:** 2-3 big soft blobs from `fbm` × a moving gradient, added in screen or additive; a `progress` 0 → 1 evolves then retracts; the shape comes from a fixed seed. **Time:** `progress` on a library curve over the overlay's frames. **Cost:** cheap. **Ready:** `light-leak` (shader transition), `organic-light-leak-overlay`; open-design `frame-light-leak-cinema` (a static poster: no animation, page chrome to strip, fonts not bundled; layout and colour only); Remotion `lightLeak({ seed, hueShift, progress })` in a `<TransitionSeries.Overlay>` (Remotion ≥ 4.0.500, `vendor/remotion/remotion-markup/light-leaks.md`).

### God rays
- **What:** shafts of light from a source through occluders. **Earns:** a real source in the world: low sun in the window behind the desk, haze only between window and device (hausregeln `3d.md`, L0221); the light burst behind a landing product (library `light-burst-arrival`: 13 rays, 0 → 0.95 in 4 f, rest 0.4, turning 0.3°/f, screen blend). **Slop:** rays from nowhere; a sunburst spinning behind a logo.
- **Build** (screen-space radial blur of an occlusion mask, half resolution, GLSL ES 3.00):
```glsl
uniform sampler2D tOcc; uniform vec2 uLight; uniform vec3 uRay;   // tOcc: source white, occluders black; uLight: source in uv
void main(){
  vec2 d = (vUv - uLight) / 48., uv = vUv; float s = 0., w = 1.;
  for (int i = 0; i < 48; i++){ uv -= d; s += texture2D(tOcc, uv).r * w; w *= .96; }
  gl_FragColor = vec4(uRay * s / 48., 1.);                        // add over the scene, brand light colour in uRay
}
```
- **Time:** project the 3D light to uv every frame; intensity from the event. **Cost:** 48 taps per pixel: render at half size. Real volumetrics: Blender volume scatter (`reference/blender.md`). **Ready:** `godrays`, `sun-burst`, `prism`.

### Lens flares
- **What:** internal lens reflections of a bright source: ghosts on the line through the frame centre, a starburst, an anamorphic streak. **Earns:** only when the film's one light source is in shot and the camera moves past it; the anamorphic streak sliding across a word as it swaps (Ozen move 38). **Slop:** a "premium" flare on UI or a logo (world.md lists bloom haze and lens flares as slop).
- **Build:** ghost i at `c + (L − c) · k_i` (k ≈ −0.6, −0.25, 0.4, 1.4), size and alpha tied to the source's visibility (an occlusion test); the streak is a horizontally stretched gaussian at L. **Time:** follows the projected source per frame. **Cost:** a few sprites. **Ready:** `lens-flare`, `vfx-anamorphic-flare`.

### Glitch
- **What:** rows displaced in blocks, channels split, colours quantised, for a few frames. **Earns:** punctuation on a hit: 2 f false colour + 1 f dark + 2 f mosaic, at most twice per film (technique catalog §1); the problem beat of "chaos to order"; the 6-frame library transition `glitch-six-frame-looks`; a UI element built by pixel glitch (`pixel-glitch-build-ltr`). **Slop:** constant jitter, glitch over readable copy, glitch as the default transition, three's `GlitchPass` (random timing from `Math.random`).
- **Build:** design each glitch frame; patterns change with the frame index, not the clock (GLSL ES 3.00):
```glsl
float f = floor(uFrame / 2.);                                  // a new pattern every 2 frames
float row = floor(vUv.y * 24.);
float on = step(.82, hash12(vec2(row, f))) * uAmt;             // uAmt = 1 only on the planned glitch frames
vec2 uv = vUv + vec2((hash12(vec2(f, row)) - .5) * .12 * on, 0.);
// then sample uv with the chromatic split above; full shader: glsl-cookbook "Glitch + chromatic aberration"
```
- **Cost:** cheap. **Ready:** `glitch`, `rgb-glitch-text`, `caption-glitch-rgb`, `scan-band`; open-design `frame-glitch-title`.

### Scanlines and CRT
- **What:** line modulation, barrel distortion, phosphor mask, faint flicker. **Earns:** content that is literally on a screen in the world (a filmed monitor, a retro device); the blinds wipe (4-6 f, ~4 px stripes, the old colour tints the new image for 2 f; technique catalog §1). **Slop:** a CRT filter over a modern SaaS UI; lines that moiré after scaling or H.264.
- **Build:** `c *= .88 + .12 * sin(gl_FragCoord.y * 6.28318 / (uPitch * uScale));` (one dark-light cycle every `uPitch` master px, ≥ 3 output px); barrel `uv += (uv - .5) * dot(uv - .5, uv - .5) * k`. **Time:** a rolling bar drifts with `uTime`; flicker from `hash12(vec2(uFrame))`, small. **Cost:** trivial; check the encoded file for moiré. **Ready:** `yt-screen-warp`, `filmed-screen`, `yt-lcd-background`, `oscilloscope-trace`; Remotion `scanlines()`, `barrelDistortion()`.

## 4. Transitions between images
- **House first:** crossfades are never-ship; a seam keeps axis, direction and speed and cuts mid-motion (`reference/ozen/transitions.md` §1); a carried object or a morph beats any shader; the rack-focus dissolve (3-5 f overlap) is the one allowed blend (`rack-focus-dissolve`). Reach for a measured library transition before writing one: `burn-holes-cut`, `pixel-iris-open`, `exposure-flash-cut`, `white-flash-levels-cut`, `glitch-six-frame-looks`, `director-showvideo-2-pixel-block-dissolve`, `director-showvideo-2-wall-breakthrough-shards` (`<library>/transitions/`).
- **What:** two images blended per pixel by a progress value. **Earns:** a dissolve front that travels with the film's current along the carried object's edge; a burn or ink front in the brand's material; a displacement that continues the camera's motion. **Slop:** a shader picked from a menu (gravitational lens, swirl vortex) unrelated to the motion; a different shader on every cut; anything longer than ~0.4 s.
- **Build** (directional noise dissolve, GLSL ES 3.00):
```glsl
uniform sampler2D uFrom, uTo; uniform float uP; uniform vec2 uDir; uniform vec3 uEdge;   // uDir: the film's current, unit length
void main(){
  float m = dot(vUv - .5, uDir) + .5 + (fbm(vUv * 6.) - .5) * .35;  // 0 where B enters, organic front
  float p = mix(-.25, 1.25, uP);                                     // clean frames at uP = 0 and 1
  float a = smoothstep(p - .04, p + .04, m);                         // 1 = still A
  vec3 c = mix(texture2D(uTo, vUv).rgb, texture2D(uFrom, vUv).rgb, a);
  gl_FragColor = vec4(c + uEdge * (1. - abs(2. * a - 1.)) * .6, 1.); // a thin accent line rides the front
}
```
- Displacement: push A out and B in along the same vector (cookbook "Displacement transition"). A 3D break-through into a finished render: `library/playbooks/showcase/director-showvideo-2/code/fx/wall_shatter.js`; 2D reveals (`pixelDissolve`, `circleBreak`, `buttonFill`): `library/playbooks/showcase/director-showvideo-2/code/fx/reveals_2d.js`.
- **Time:** `uP = SWIPE|WHIP|INOUT(prog(t, t0, dur))`, 6-12 f typical, peak speed mid-way so the cut hides inside the move. **Cost:** 2-3 texture reads. **Ready:** `domain-warp-dissolve`, `ridged-burn`, `cross-warp-morph`, `sdf-iris`, `ripple-waves`, `thermal-distortion`, `whip-pan`, `cinematic-zoom`, `flash-through-white`, `grid-pixelate-wipe`, `halftone-dissolve`, the `transitions-*` showcases; Remotion `pixelDissolve()`, `venetianBlinds()`.

## 5. ASCII, dither, halftone
- **What:** the image quantised into glyphs by brightness (ASCII), an ordered threshold pattern (Bayer dither) or a rotated dot screen (halftone). **Earns:** a developer or CLI product (ASCII drawn from its own terminal), a print or editorial brand whose system is halftone, a texture transition (measured halftone wipe: dots grow 4-5 f → 2-3 f near black → opens from the centre in 5 f; technique catalog "Aus eigenen Skills"). **Slop:** a retro filter for no reason; ASCII so fine it reads as noise at phone size.
- **Build** (GLSL ES 3.00):
```glsl
float bayer4(vec2 p){ ivec2 q = ivec2(mod(p, 4.)); int b[16] = int[16](0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5);
  return (float(b[q.x + q.y * 4]) + .5) / 16.; }              // dither: ink = step(bayer4(gl_FragCoord.xy / cellPx), 1. - l)
float halftone(vec2 px, float cell, float ang, sampler2D img){  // 1 = paper, 0 = ink; px = gl_FragCoord.xy
  mat2 r = mat2(cos(ang), -sin(ang), sin(ang), cos(ang));
  vec2 q = r * px;
  vec2 cc = (floor(q / cell) + .5) * cell;                     // cell centre on the rotated grid
  float l = clamp(luma(texture2D(img, (transpose(r) * cc) / uRes).rgb), 0., 1.);   // cell-centre sample; clamp: HDR > 1 would NaN the sqrt
  float d = length(q - cc) / cell - .7 * sqrt(1. - l);         // darker -> bigger dot
  float w = max(fwidth(d), 1e-4); return smoothstep(-w, w, d); // anti-aliased dot edge
}
```
- ASCII: cells with a monospace aspect of ~0.5 (fewer rows than columns), glyph by luminance from a dark-to-light ramp (`vendor/fx-web-animation/ascii-animation/GUIDE.md`); in a film draw glyphs from a glyph-atlas texture or with canvas `fillText`, because three's `AsciiEffect` writes DOM text, not the captured canvas.
- **Time:** the source animates; the quantisation grid stays still unless re-dithering is the effect. **Cost:** cheap. **Ready:** `ascii-render-pass`, `ascii-trail-reveal`, `ordered-dither-pass`, `halftone-dissolve`, `halftone-field`; three `HalftonePass(params)` (one params object since r175); Remotion `halftone()`, `pixelate()`.

## 6. Particles
Rules for every system:
- **Closed form first:** position = f(seed, t): a looping life `fract(seed + t * rate)`, ballistic flight with drag (below), a spring to a target (`spring`, `settle` in `library/runtime/curves.ts`). Simulate only what needs interaction, once in setup at a fixed sub-step from t = 0 into per-frame arrays, then look up (`vendor/hyperframes/skills/hyperframes/references/types/3d.md`). Never integrate with a frame `dt` inside `draw()`.
- **Cause and direction:** particles start on the causing frame (a press, an impact, a word), burst fast then slow, and travel with the film's current or their material's physics: sparks fall, dust drifts, ink spreads (vfx-review `motion`).
- **Brand colours, value-layered:** a white-hot core, an accent body, a darker tail or residue (`vendor/effekseer-vfx/effekseer-vfx/references/layering.md`).
- **Blending:** additive with `depthWrite: false` for light (sparks, dust in a beam): it disappears on a light ground; normal blending for matter (confetti, paper, debris).
- **Points or quads:** `gl_PointSize` is capped by the GPU, and a point vanishes whole when its centre leaves the frame (pops at the edges): use instanced quads for big, rotating or edge-crossing particles. Sizes in master px × `uScale`. Canvas 2D for hundreds, GPU for thousands (`vendor/fx-webgl/particle-system/GUIDE.md`).

### GPU points (closed form)
- **What:** thousands of sprites animated entirely in the vertex shader. **Earns:** any burst, field or assembly that needs density. **Slop:** a generic particle haze with no cause.
- **Build** (vertex shader, GLSL ES 3.00; one burst at `uT0`):
```glsl
attribute float aSeed; attribute vec3 aVel;                    // per particle, filled from rng() in JS
uniform float uT0, uDrag, uPx; uniform vec3 uG; varying float vLife;   // uDrag > 0; uPx = size in master px * uScale
void main(){
  float a = max(uTime - uT0, 0.), e = (1. - exp(-uDrag * a)) / uDrag;  // age; closed-form linear drag
  vec3 p = position + aVel * e + uG / uDrag * (a - e);                 // ballistic with drag: no integration, any frame first
  vLife = clamp(a / (.4 + .6 * aSeed), 0., 1.);
  vec4 mv = modelViewMatrix * vec4(p, 1.);
  gl_PointSize = uPx * (1. - vLife) * (6. / -mv.z);
  gl_Position = projectionMatrix * mv;
}
```
- Fragment: round soft points via `gl_PointCoord` and `discard` (particle-system GUIDE). Looping fields: `float life = fract(aSeed + uTime * rate)` (`vendor/fx-webgl/particle-system/references/particle-recipes.md`, last recipe). **Time:** `uTime`, `uT0` from the beat. **Cost:** 80k+ points are cheap; overdraw of big additive sprites is not. **Ready:** `code-particle-assemble`, `spiral-galaxy`.

### Confetti
- **What:** flat paper sheets bursting, flipping and falling. **Earns:** a real celebration the brand owns (a launch that is live, a real milestone), in brand colours, once. **Slop:** rainbow `hsl(random)` confetti (the vendor recipe), confetti on every CTA, a party on a premium brand (milestone-reveal forbids it).
- **Build** (canvas 2D, JS; every value from the age):
```js
function confetti(ctx, t, parts, tB, S) {                      // parts seeded once in setup; S = output scale
  const a = t - tB; if (a <= 0) return;
  const k = 1.6, e = (1 - Math.exp(-k * a)) / k, g = 2400;      // drag 1/s, gravity master px/s²
  for (const p of parts) {
    const x = p.x0 + p.vx * e, y = p.y0 + p.vy * e + (g / k) * (a - e), rot = p.r0 + p.vr * a;
    const hh = p.h * Math.abs(Math.cos(rot * 1.7));             // the sheet turning edge-on is what reads as paper
    ctx.save(); ctx.setTransform(S, 0, 0, S, x * S, y * S); ctx.rotate(rot);
    ctx.fillStyle = p.col; ctx.fillRect(-p.w / 2, -hh / 2, p.w, hh);   // p.col from the brand palette only
    ctx.restore();
  }
}
```
- **Time:** burst on the causing frame `tB`. **Cost:** hundreds in canvas, instanced quads beyond. **Ready:** `confetti` (seeded, gravity), `caption-particle-burst`.

### Sparks
- **What:** short-lived hot fragments from a contact. **Earns:** a contact with a cause: a press, a weld, the carried object landing; life 4-12 f, on the SFX hit. **Slop:** sparkle bursts on text; sparks with no source or direction.
- **Build:** the GPU burst with high speed, strong drag and gravity; each a quad stretched along its velocity (length = speed × shutter), which is built-in motion blur with no sub-frames; colour white core → accent → dark over life; additive. **Time:** closed form from the impact frame. **Cost:** tiny. **Ready:** none indexed; `beat-accent` for the flash sting.

### Dust, snow, starfield
- **What:** slow ambient particles in depth tiers (size, speed and alpha correlated) for parallax. **Earns:** depth and atmosphere in a lit world: dust motes visible only inside the key light's beam; snow for a seasonal brand moment; stars for a product that is about space. **Slop:** specks floating in a dark void; stars for a brand named after a star (first association, Never ship 9).
- **Build:** closed-form drift with wrap: `vec3 p = mod(p0 + v * uTime, box) - box * .5;` plus a slow sway `sin(uTime * w + aSeed * 6.28)`; dust alpha × the beam's cone mask; a radial mask keeps the frame centre (the type) clear. **Time:** linear drift only. **Cost:** cheap. **Ready:** `snow`, `starfield` (seek-safe, radial-masked), `spiral-galaxy`, `falling-lines`.

### Constellation and connected dots
- **What:** nodes joined by lines. **Earns:** a network the product really makes (integrations, a team, data moving): lines drawn by a travelling pulse and nodes that answer on arrival, so cause and effect read (motion-effects 15 "Flowing paths"); chaos to order. **Slop:** the plexus wallpaper behind a "tech" brand.
- **Build:** author the links (which nodes, when) instead of letting distance decide; when distance decides, use the spatial grid (O(n), particle-system GUIDE) and fade links over a `smoothstep` band so none pops on a threshold frame; draw-on = line length or dash offset on a library curve. **Time:** pulses ride library curves from the beat. **Cost:** grid keeps hundreds of nodes cheap. **Ready:** `constellation-hub`, `avatar-cloud`, `us-map-flow`, `flowchart`.

### Particle-to-text and number assembly
- **What:** points flying into the shape of a word, a number or the mark. **Earns:** the number is real and is the point (milestone-reveal: no source, no clip); code assembling for a developer product; the logo resolving out of the film's motif as the ending (Ozen move 45). **Slop:** an invented or rounded-up number; particles → logo as the default ending (motionmaxxing never-ship 7); the vendor particle-logo recipe's corner labels ("Mark 01", "assembled") are page chrome, drop them.
- **Build** (JS): sample targets from the brand font once, then move each point on a landing curve with a seeded delay that sweeps in the film's direction:
```js
function textTargets(str, font, W, H, step, rnd) {            // call after document.fonts has the brand face
  const cv = Object.assign(document.createElement('canvas'), { width: W, height: H });
  const g = cv.getContext('2d', { willReadFrequently: true });  // one read path: the same pixels on every seek
  g.font = font; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(str, W / 2, H / 2);
  const d = g.getImageData(0, 0, W, H).data, out = [];
  for (let y = 0; y < H; y += step) for (let x = 0; x < W; x += step)
    if (d[(y * W + x) * 4 + 3] > 128) out.push([x + (rnd() - .5) * step * .6, y + (rnd() - .5) * step * .6]);
  return out;                                                   // shuffle with rnd() before assigning to particles
}
// per point i: const u = C.prog(t, t0 + delay[i], dur); pos = lerp(start[i], target[i], C.LAND(u))   (C = Curves)
```
- Density decides legibility: ~2,700 of 3,200 points on the digits at 2.5 px near full opacity, or the number reads grey at feed size; the rest drift as dim stars; a loop seam is measured (0 px between the first and last frame), not eyeballed (milestone-reveal). **Time:** delays and curves from t only. **Cost:** a few thousand points in canvas, more on the GPU. **Ready:** `particle-text-dissolve`, `particle-image-reveal`, `code-particle-assemble`; motion-effects recipe 16 "Particle logo".

### Flow fields
- **What:** particles steered by a noise vector field (curl noise for divergence-free swirl). **Earns:** an invisible force made visible because it means something: data streaming into the product, wind over the brand's material, ink trails drawing the mark. **Slop:** silky noise lines as wallpaper.
- **Build** (JS; integrate once in setup at a fixed sub-step, store every frame, look up in `draw(t)`):
```js
const h2 = (x, y) => Curves.hash(x * 157.1 + y * 311.7);
const n2 = (x, y) => { const i = Math.floor(x), j = Math.floor(y), s = (q) => q * q * (3 - 2 * q), u = s(x - i), v = s(y - j);
  return Curves.lerp(Curves.lerp(h2(i, j), h2(i + 1, j), u), Curves.lerp(h2(i, j + 1), h2(i + 1, j + 1), u), v); };
const N = 1200, F = Math.ceil(DUR * FPS) + 1, SUB = 4, dt = 1 / (FPS * SUB), r = rng(7), P = new Float32Array(N * F * 2);
for (let i = 0; i < N; i++) { let x = r() * W, y = r() * H;
  for (let f = 0; f < F; f++) { P[(f * N + i) * 2] = x; P[(f * N + i) * 2 + 1] = y;
    for (let k = 0; k < SUB; k++) { const a = n2(x * .003, y * .003 + (f * SUB + k) * dt * .05) * Math.PI * 4;
      x += Math.cos(a) * SPEED * dt; y += Math.sin(a) * SPEED * dt; } } }
// draw(t): f = Math.round(t * FPS); particle i's trail = P at frames f-12 .. f, alpha falling with age
```
- Curl variant and simplex fields: `vendor/fx-webgl/particle-system/references/particle-recipes.md`. **Time:** the frame index looks up the precomputed path. **Cost:** setup takes seconds; 1,200 × 15 s at 30 fps is ~4 MB. **Ready:** none indexed as a flow field; `falling-lines`, `strands` for line textures.

### Trails
- **What:** the recent path of a moving thing, fading with age. **Earns:** a path the eye must follow (a cursor's arc, a carried object's flight), the comet tail of a drawn line (a gradient stroke; Ozen moves F). **Slop:** trails on everything; a few ghost copies that read as stutter.
- **Build:** never accumulate frames: the vendor's `fillRect` fade instead of a clear depends on history, cannot be sought and leaves 8-bit residue. Draw the trail from the path function itself: copies at t − i·Δ with opacity stepping down, or a tapered ribbon along the analytic path; phosphor persistence as `exp(−age / τ)` (`oscilloscope-trace`). **Time:** sample the path at earlier times. **Cost:** N extra draws per element. **Ready:** `echo-trail`, `echo-smear`, `oscilloscope-trace`, `cursor-glyph-trail`, `motion-blur`, `shutter-slam`.

## 7. Conflicts with vendor defaults
- **Clocks and randomness:** fx-webgl and threejs examples use `Clock`/`Timer`, `setAnimationLoop`, `requestAnimationFrame` and `Math.random`; vendor `threejs-shaders` recommends the TSL `time` node over a uniform. House: frame-driven `uTime`, seeded hashes (§0).
- **History effects:** the fade-rect trails of `particle-recipes.md`, three's `GlitchPass` and `FilmPass` delta, the rAF video-to-ASCII loop: none can be sought. Rebuild them as functions of t.
- **Rainbow and neon:** the IQ cosine palette default, `hsl(random)` confetti, bloom strength 0.8-1.5, holo orbs on black. House: one accent on a quiet ground; the glow is the brand's one light.
- **Chrome and claims:** the particle-logo recipe's corner labels, motion-effects' on-frame "example" labels, `logo-outro`'s URL pill, title-sequence-3d's lower-left title: page chrome or a website-footer ending (Never ship 1-2). Numbers are real or absent (Never ship 5).
- **algorithmic-art** keeps Anthropic branding in its viewer template: borrow its method (`randomSeed`/`noiseSeed`, explore seeds, then lock one in `STATE.md`), not its UI or colours.
- **Lens flares and bloom haze** are offered by the registry and called slop by motionmaxxing: only the film's one light in shot earns them.

## 8. FX quality rubric: judging a rendered effect from a filmstrip
Adapted from `vendor/effekseer-vfx/vfx-review/GUIDE.md` (game VFX) for client motion design. The reviewer is not the author: judge only the images, never the code or the intention; a subagent or a second session reviews when possible.
Inputs: a filmstrip of every frame of the effect plus 6 frames either side, tiles labelled with absolute frame numbers at the film's fps (`scripts/preview.py` sheet or `scripts/sheet.py`); the peak frame at full resolution; a still on each ground the effect meets; the beat's one-line job and the brand sheet. If an image is missing, say so; never score from flags.

| id | Question | Look at |
|---|---|---|
| `job` | From the first lit frame, can you tell what the effect does for this beat (reveal, carry, emphasise, hand over, build the world)? | first 2-3 lit tiles |
| `timing` | Anticipation → peak → body → settle? Is the peak the brightest moment, 2-5 frames long, on the beat or SFX hit, after any planned 0.3-0.75 s stillness? Does the tail decelerate? | tile labels against the beat time |
| `light` | At the peak: a hot core, a brand-accent body and a falloff or darker rim, from the film's one light? Not one flat colour, not a second light logic | peak tile |
| `shape` | Does the main form erode, sweep or distort, or only scale and fade like a sticker? | consecutive tiles |
| `motion` | Fast then slow, with a cause and the film's dominant direction; secondary elements behave like their material? | secondary elements across tiles |
| `placement` | Anchored on the carried object, product or word, inside the safe zones, never over copy that must be read at the peak? | all tiles, a `?safe=1` still |
| `tail` | Does the last third dissipate on purpose and hand over to the next beat: no residue, no cut-off, no more than 3 dead frames? | last third and the next 6 f |
| `identity` | In greyscale with the logo covered, is it still this brand's effect and not the registry demo? | whole strip |
| `coherence` | One palette, one shape language, one blur grammar with the rest of the film? | the strip beside a neighbouring beat |
| `finish` | Survives delivery: no banding, NaN or black frames, no moiré after H.264, readable at phone size, two renders identical? | the encoded file, a seek test |

Score 0 missing or wrong · 1 present but weak, a viewer would not notice · 2 clearly works · 3 reads instantly and is this brand's. `verdict` is `iterate` if any score is below 2, else `ship`. `fix` names ONE change for the worst criterion in build terms, with frame numbers; one class of problem per round, 3-5 rounds per effect (effekseer-vfx GUIDE). Save next to the render:
```json
{"id": "launch-v2-bloom-flash", "scores": {"job": 3, "timing": 2, "light": 2, "shape": 1, "motion": 3, "placement": 3, "tail": 2, "identity": 2, "coherence": 3, "finish": 3},
 "worst": "shape", "fix": "f41-f47: drive the flash radius with fbm so the edge tears instead of a clean circle scaling up",
 "verdict": "iterate", "observed_frames": [36, 40, 41, 43, 47, 52, 58]}
```

## Go deeper
| Topic | Read |
|---|---|
| GLSL blocks: noise, simplex, SDFs, palettes, domain warp, the three transitions | `vendor/fx-webgl/shader-glsl/GUIDE.md`, `vendor/fx-webgl/shader-glsl/references/glsl-cookbook.md` |
| particles: forces, emission, curl noise, spatial grid, GPU points with life | `vendor/fx-webgl/particle-system/GUIDE.md`, `vendor/fx-webgl/particle-system/references/particle-recipes.md` |
| `ShaderMaterial`, uniforms, colour output, TSL | `vendor/threejs/threejs-shaders/GUIDE.md` |
| composer passes, selective bloom, TSL `RenderPipeline` | `vendor/threejs/threejs-postprocessing/GUIDE.md` |
| physical materials: transmission, iridescence, dispersion | `vendor/threejs/threejs-materials/GUIDE.md`, `vendor/motionmaxxing/runtime/hero3d/hero3d.js` (`MATERIALS`) |
| seeded generative systems and parameter exploration | `vendor/fx-generative/algorithmic-art/GUIDE.md`, `vendor/fx-generative/algorithmic-art/templates/generator_template.js` |
| ASCII ramps, cell aspect, image and video to ASCII | `vendor/fx-web-animation/ascii-animation/GUIDE.md`, `vendor/fx-web-animation/ascii-animation/references/rendering.md` |
| CSS glass | `vendor/fx-web-animation/glassmorphism/GUIDE.md`, `vendor/fx-web-animation/glassmorphism/references/glass-recipes.md` |
| Remotion effects and light leaks | `vendor/remotion/remotion-markup/effects.md`, `vendor/remotion/remotion-markup/light-leaks.md` |
| particle number, particle logo, flowing paths, glass focus | `vendor/charlie-motion-graphics/milestone-reveal/GUIDE.md`, `vendor/charlie-motion-graphics/motion-effects/references/effects.md` |
| game-VFX craft: time structure, value layering, independent review | `vendor/effekseer-vfx/vfx-review/GUIDE.md`, `vendor/effekseer-vfx/effekseer-vfx/references/timing.md`, `vendor/effekseer-vfx/effekseer-vfx/references/layering.md` |
| ready blocks and components; installing and wiring them | `reference/fx/hyperframes-registry.md`, `vendor/hyperframes/skills/hyperframes-registry/GUIDE.md` |
| open-design FX templates | `vendor/open-design-motion/video-templates/` (`frame-glitch-title`, `frame-light-leak-cinema` (a static poster: no animation, page chrome to strip, fonts not bundled; layout and colour only), `frame-liquid-bg-hero`, `frame-warm-grain`) |
| measured transitions and FX timings | `library/transitions/` (JSON per transition), `library/guides/technique-catalog.md` §1, §7, §8 |
| house light moves and world rules | `reference/ozen/moves.md` §D, `vendor/motionmaxxing/references/world.md` |
| house code: sub-frame blur, 2D reveals, wall break | `library/playbooks/showcase/director-showvideo-2/code/` (`render/subframe_blur.js`, `fx/reveals_2d.js`, `fx/wall_shatter.js`) |
| renderer, capture, motion blur, 3D | `reference/engines/threejs.md` |
