# three.js, R3F and WebGPU/TSL for motion-design film

Use three.js to make frames for a client video, not an app: a 3D shot in the house look that renders the same pixels on every run and meets the rest of the film on a seam. Reach for it when a beat needs real depth, light or material (product hero, UI planes in space, a title sequence, particles assembling a real number). Do not use it for realistic rooms, glass and metal close-ups or physics (Blender, §11), or as garnish on a beat that already works in 2D.

Precedence: house rules (`reference/ozen/`, `library/guides/field-notes/hausregeln/3d.md`, `library/negatives/`) beat vendor style defaults; vendor API and render-trap rules always apply (`vendor/threejs/` targets r186). Disagreements are marked **Conflict:**.

## Contents
1. When 3D earns its place · 2. Pick the path · 3. Scene setup for a film · 4. Camera moves · 5. Light and materials · 6. Text in 3D · 7. Postprocessing · 8. Deterministic capture · 9. Motion blur and render paths · 10. Performance · 11. Blender instead · 12. Check before showing · Go deeper

## 1. When 3D earns its place
Earned (write the job in one line in the plan; the delivery note says where 3D sits, L0026):
- **Product hero:** the brand makes a physical thing (device, bottle, card, its extruded mark) and light on its material is the point. One hero object, spent on one event, never on two consecutive beats (motionmaxxing `runtime/README.md` §3D).
- **UI planes in depth:** the product's real screens as planes tilted 8-20°, the camera dollying between them, one card coming forward; a depth-of-field field of labels (Ozen moves 24, 44). Text stays readable at the most tilted frame (reference/ozen/craft.md §9). **Conflict:** HyperFrames `types/3d.md` says product UI is never tilted into 3D; the Ozen look uses 3D UI planes, so house wins and readability decides.
- **Title sequence:** one camera path through one lit set, ending on the line. One steady dolly, no shake, no spins (charlie `title-sequence-3d`). **Conflict:** that skill lands the title lower left and dresses the set in neon signs; house centres the line or anchors it in the world, and the light is the brand's one light.
- **Particle numbers:** a real, sourced number assembled from points (`reference/fx/shaders-and-particles.md` §6).
- **Engine hand-off:** a Blender hero render continues as a code scene in the same camera pose (§11).

Slop, cut it: a logo spinning for no reason, an orbit when the film is not about the object's form, 3D on every beat, chrome on black with bloom, glossy clip-art icons (shield, trophy, rocket), default grey `MeshStandardMaterial`, a small object on a void (motionmaxxing `references/world.md` §5).
Fill the frame: the hero covers 30-50 %, no frame more than 50 % black, a new framing per sentence (hausregeln, L0028/L0071, negative `bild-nicht-gefuellt`). A rejected 3D spot goes back to 2D; that rejection is not a ban on 3D elsewhere in the film (negative `3d-ungefragt-oder-trotz-freiheit-weggelassen`).

## 2. Pick the path
| Need | Path | Clock |
|---|---|---|
| 3D inside a Director HTML film (library transitions, `preview.py --expect`) | plain three.js module in `templates/html-starter`, WebGL canvas drawn into the 2D `#stage` (§3) | `draw(ctx, t)`, t = frame / fps |
| one physical hero object (logo from SVG, extruded word, coin, glass slab, phone, glTF) | motionmaxxing `runtime/hero3d` (`createHero3D` → `renderAt(t)`) | `state(t)` |
| a HyperFrames film or a registry 3D block | three.js drawn in an `hf-seek` listener | `e.detail.time` |
| a Remotion film, data-driven variants, React team | R3F inside `@remotion/three` `<ThreeCanvas>` | `useCurrentFrame()` |
| TSL node materials, compute, WebGPU-only registry blocks | `WebGPURenderer` (falls back to WebGL 2 by itself) | own `uniform()` (§8) |
| real light, glass, physics, a furnished room | Blender (§11) | baked keys |

Prefer `WebGLRenderer` for film work: `ShaderMaterial`, `EffectComposer` and every recipe in `reference/fx/shaders-and-particles.md` run on it; `WebGPURenderer` needs node materials and a `RenderPipeline` instead (vendor `threejs-postprocessing`).
Versions: the vendor guides target r186 (`HDRLoader`, `PCFShadowMap`, `RenderPipeline`, `TextGeometry` `depth`); the Director 3D lab was built on three 0.171 / R3F 9 / drei 10 (`library/guides/3d-product-motion.md` C). Check the installed version before copying an API name.
Installs: hero3d needs three@0.186.0 and opentype.js@1.3.4 restored first (`vendor/motionmaxxing/runtime/hero3d/vendor/RESTORE.md`); the html-starter ships no three.js: add it to the project with the user's go-ahead.

## 3. Scene setup for a film
- The size is the output, not the window: `setPixelRatio(1)`, `setSize(W, H, false)`, no resize handler, no controls, never `devicePixelRatio` (hero3d pins it). In the html-starter `env.width/height` already include `?scale`, so previews draw fewer pixels; pixel-sized things (points, lines, blur radii) multiply by `env.scale`.
- Keep `#stage` a 2D canvas: render WebGL into an offscreen canvas with `preserveDrawingBuffer: true` and `drawImage` it, so `render.mjs` readback, `--verify-seek` and 2D type on top keep working (house pattern: `library/playbooks/showcase/director-showcase/code/html/vox3d.js`, `index_3d.html`).
- Ground: tinted dark or the brand's light ground, never #000 or #FFF (reference/blender.md; technique catalog §8). For HTML type and grounds under or over the 3D, use `alpha: true` and `setClearColor(0x000000, 0)`.
- Lens: set `aspect`, then `camera.setFocalLength(mm)`: 15-18 mm room or low angle, 50 mm hero, 60-70 mm macro (3d-product-motion B); 25-35° FOV for products (motionmaxxing world.md §5). Keep `near/far` tight for depth precision.
- Re-frame every format, never crop: camera keys per aspect; check the last frame of every move at 9:16 for words cut at the edge (reference/blender.md).
- Block the scene first with ONE light and guides (horizon, boxes, light arrow, shadow direction), style after (hausregeln L0068).

```js
// scene3d.js, <script type="module"> after lib/runtime.js; importmap {"three": "./lib/three.module.js"} (local copy, no CDN at render)
import * as THREE from 'three';
const C = Curves; let R, scene, cam, gl;
async function setup(env) {
  gl = document.createElement('canvas');
  R = new THREE.WebGLRenderer({ canvas: gl, antialias: true, preserveDrawingBuffer: true });
  R.setPixelRatio(1); R.setSize(env.width, env.height, false);
  R.toneMapping = THREE.NeutralToneMapping;                  // the brand hex stays the brand hex (§5)
  scene = new THREE.Scene(); scene.background = new THREE.Color('#15120f');
  cam = new THREE.PerspectiveCamera(30, env.width / env.height, 0.1, 60);
  // build meshes; await every texture, HDR, glTF and font here (loadAsync)
  await R.compileAsync(scene, cam); R.render(scene, cam);    // compile and draw the throwaway first frame in setup
}
function draw(ctx, t) {                                      // a pure function of t
  pose(t);                                                   // set EVERY animated value from t (§4, §8)
  R.render(scene, cam);
  ctx.drawImage(gl, 0, 0, ctx.canvas.width, ctx.canvas.height);
}
Director.scene({ setup, draw });
```

## 4. Camera moves that match the house craft
| Move | Value | Source |
|---|---|---|
| push / pull | ×1.46 median over 18 f; slow creeps linear | reference/ozen/craft.md §9 |
| whip | 7-8 f, peak speed early on arrival, the leaving half accelerates into the cut, blur along travel | craft.md §9 |
| whip between UI stations | 4 f easeInOut, 6-12 f per station | 3d-product-motion B |
| dive whole → macro | 6 f, dolly ×6, roll −20…−30°, 50 → 70 mm | 3d-product-motion B |
| hold | 1-3 px/frame drift or 1.16× scale over a long hold; > 0.5 diff/frame while 3D type holds | craft.md §6, hausregeln L0234 |
| object arriving from depth (the object moves, the camera rests) | z −28…−60 → 0, 16-24 f easeOutQuint, 1.5-2 turns, settle 0.2-0.45 rad ω10-11 ζ0.38-0.4 | 3d-product-motion B |

- One carrier of motion at a time: the camera moves and the object rests, or the object moves and the camera rests, never both at full strength (3d-product-motion A2). Move the camera as one rig.
- One rotation axis per intention: a `lookAt` target that also slides sideways adds yaw to a tilt (negative `3d-kamera-dreht-auf-mehreren-achsen`). No target switch inside a move: one curve, one speed hump (negative `what-if-kamera-wippt-zielwechsel`).
- One dominant direction per film, left by default; reverse it only for a cause (reference/ozen/transitions.md §1).
- Start promptly, land decelerating: ≥ 10 % of the travel by frame 6 (negative `kamera-faehrt-mit-ease-in-an`), never a spring as the camera curve (`settle` in `library/runtime/curves.ts`: objects only). `INOUT` (0.45, 0, 0.15, 1) clears the 6-frame check for moves up to ~30 f and is smooth at both ends; `easeInOutCubic` fails it beyond ~20 f. Longer moves: `LAND`, glide, or distance in log space (`logZoomInto`, `zoom2DContinue` in `library/playbooks/showcase/director-showvideo-2/code/camera/camera_paths.js`).
- **Conflict (overshoot):** SKILL.md and reference/blender.md: the camera never overshoots; negative `director-showcase-kamera-starr-ohne-nachfedern` asked for 2-3 % after the run-out. Default none; add ≤ 2-3 % only after the run-out when a landing reads robotic, and count it in the 1-in-8 overshoot budget.
- No idle motion: no orbit loop, floating, handheld shake or wobble while waiting (craft.md §6). A hold keeps one linear creep; a scene that has finished entering gets story or a cut.
- Never brake to 0 at a scene or engine seam: hand over position and velocity (`handoff`, `continueYaw`, `coastPos` in camera_paths.js; lessons L0085). Before a swipe the camera already moves that way (L0088); after a dive it stays on the same axis (L0087). Into a 3D screen: arc to frontal, then straight in while braking to ≤ 0.5 log-zoom/s, continue as a 2D creep (L0099).

```js
const look = new THREE.Vector3(0, 0.25, 0);                        // fixed target: no yaw sneaking into a push
function poseCamera(t) {
  const push = C.INOUT(C.prog(t, 1.20, 0.60));                     // 18 f push, smooth at both ends
  const z = C.lerp(9.0, 6.2, push) - 0.035 * Math.max(0, t - 1.8); // then a linear creep, never a loop
  cam.position.set(0, 0.35, z); cam.lookAt(look);
}
```

## 5. Light and materials for product shots
- The environment is the light: metal and glass show their surroundings; without an env map everything is grey CG plastic (motionmaxxing world.md §5). Studio env = dark field plus a few bright cards; flat faces reflect what is behind the camera, so put the structure there (hero3d `studioScene`). HDR files: `HDRLoader` (r180+, `RGBELoader` before), `mapping = THREE.EquirectangularReflectionMapping`, `scene.environment`, dim with `scene.environmentIntensity` (not `envMapIntensity`).
- One key with a direction, a rim to separate the silhouette, falloff, a contact shadow (a `ShadowMaterial` ground, or drei `ContactShadows`, WebGL only). Turn the environment, not the object, so highlights travel (HyperFrames `types/3d.md`). A sweep is one narrow (~4°) softbox baked into the env per frame, tilted ~0.35 rad, crossing once on the one thing the idea is about (hero3d `sweep`); a wide flash over the whole object reads as a glitch.
- The light is the film's one light logic: the brand colour as rim, horizon or sweep, never a second unrelated glow (reference/ozen/ozen-skill-original.md, "The Ozen look").
- Materials (hero3d `MATERIALS` are good starting values): brand plastic = brand colour, roughness ~0.32, clearcoat 1; satin = metalness 0.25, roughness 0.38, sheen; chrome = metalness 1, roughness 0.07 on a contrasty env; glass = `transmission` 1, `thickness`, `ior` 1.5 and something behind it to refract; iridescence = mid-grey metal base (a perfect mirror cancels it) plus a thickness map, else one flat copper hue. `MeshStandardMaterial` defaults are the plastic-CG look.
- Screens are self-lit: `MeshBasicMaterial`, `toneMapped: false`, no specular spot on UI (3d-product-motion A9); texture at 2× (≥ 1 texel per output pixel at the closest framing), image to the bezel, cover-glass reflection ≤ 0.01, focus follows so close-up text stays sharp (hausregeln L0218).
- Clay or build-up looks need tonal separation: room shell darker than objects, #8E8E92 against #E2E2E2 (3d-product-motion A10).
- Tone mapping: `NeutralToneMapping` (Khronos PBR Neutral) keeps brand colours; AgX desaturated a bright product (field notes `motion-3d-analysis.md`); ACES or AgX only for dramatic dark chrome. **R3F turns on ACES by default** (`flat` = none). A `ShaderMaterial` ends with `#include <tonemapping_fragment>` and `#include <colorspace_fragment>`; a `VideoTexture` sampled in one needs `sRGBTransferEOTF` (vendor `threejs-shaders`).
- Traps: glossy metal under low light gives white streaks (roughness ≥ 0.45, env ~0.5); one NaN pixel turns the frame black through bloom, so clamp divisions (HyperFrames `types/3d.md`); `PCFShadowMap` (PCFSoft is deprecated since r182) with a tight shadow camera.

## 6. Text in 3D (house rules, ranked)
1. In a continuous 3D world type belongs to the world, never a flat 2D overlay pasted over a lit scene; 2D type only in a deliberate 2D/3D combination on a clearly separate layer (negative `2d-text-in-3d-welt`).
2. Script words are flat type planes anchored at an angle on a surface of the set (wall, table edge), yaw/pitch ≠ 0, not extruded and not square to the camera, and the camera keeps moving while they hold (hausregeln L0234). **Conflict:** the older negative and the director-showcase `text3d.js` used extruded, lit words (L0027); L0234 replaced that. Extrusion stays for a word or mark that IS the hero object (hero3d `extrudedText`/`logo`, registry `extruded-logo`), lit through its bevels.
3. Words around an object: each tilted 3-8° with a different sign and partly over the object, never axis-parallel beside it (negative `director-showcase-woerter-achsparallel-daneben`); never a block top left (L0075).
4. Type that appears during a fast arrival gets its own soft entry (~0.75 s easeOutCubic, opacity and blur ~0.45 s) and is anchored to the world only once the camera calms (L0092). Text is fully readable 0.12 s before its spoken word (L0096).
5. Phone-size floors (craft.md §7) hold at the most tilted, most distant frame; the hero word lands straight (reference/blender.md).
- Type plane: draw with the brand font on a 2D canvas at ≥ 2× its largest on-screen size, `CanvasTexture`, `colorSpace = THREE.SRGBColorSpace`, `anisotropy = 8` (vox3d.js). Draw only after the font has loaded (the html-starter's `runtime.js` stops the render on a missing font; Remotion: `delayRender`).
- Extruded: `TTFLoader` → `Font` → `TextGeometry` with `depth` (renamed from `height` in r163) and a bevel (text3d.js); hero3d needs static TTF/OTF, convert woff2 or variable fonts with `runtime/hero3d/tools/fontconv.py`.
- drei `<Text>` (troika SDF) suspends until its font loads and is not WebGPU-safe.

## 7. Postprocessing with restraint
Chain (WebGL): `RenderPass` → SSAO → DOF → bloom → `SMAAPass` → `OutputPass` (tone mapping and sRGB, once) → a display-space grain pass only after it. The composer loses the canvas MSAA: pass it a `WebGLRenderTarget` with `type: THREE.HalfFloatType, samples: 4` (hero3d `msaa`). WebGPU: TSL nodes on a `RenderPipeline`; `bloom()` returns only the glow (add it to the scene colour), `dof()` returns the finished image (vendor `threejs-postprocessing`).

| Effect | Earns its place when | Start from |
|---|---|---|
| Bloom | a true emitter is the film's one light (screen, beam, horizon, the payoff's hot core) | threshold in linear HDR (~3 for mirror glints), strength 0.03-0.08, above ~0.15 the frame fogs; clamp the bloom input; selective via layers or an emissive MRT (hero3d, vendor) |
| DOF | one rack focus tells the eye where to look; macro sharp on ONE element | `BokehPass` `focus` = camera-to-subject distance, carried through fly-ins; aperture ~0.0015, maxblur ~0.006 (hero3d; 3d-product-motion C) |
| AO | objects touching (keys, cards on a desk) need grounding | subtle SSAO/GTAO; for one object a `ShadowMaterial` ground is cheaper and cleaner |
| Tone mapping | always exactly one | Neutral, exposure ~1 |
| Grain, vignette | film finish; grain kills banding | grain 2-4 % (7 % overlay in director-showvideo-2), vignette ~0.45, lighter on light grounds |

**Conflict:** vendor examples default to heavy bloom (`UnrealBloomPass` strength 1.5 in the threejs quick start, 0.8 in fx-webgl, neon signs in title-sequence-3d). House: the glow is the brand's one light; bloom only on true sources, low and with a high threshold; bloom haze and lens flares sold as premium are slop (motionmaxxing world.md).
Determinism traps: `GlitchPass` calls `Math.random()` every frame, never use it in a film (seeded glitch: shaders-and-particles §3). `FilmPass` accumulates the composer's delta and `composer.render()` without an argument reads its own clock: drive grain from the frame number. `renderer.setEffects()` hands FilmPass a NaN time.

## 8. Deterministic frame capture
Every frame is a pure function of t = frame / fps. Render the middle frame, the first, then the middle again: identical pixels or it is not done (`node render.mjs --out out/check.mp4 --to 1 --scale 0.25 --verify-seek --force`; HyperFrames `npx hyperframes snapshot --at 4,0,4 --no-end`).
- **No clocks:** no `Clock`, `Timer`, `performance.now`, `Date`, `setAnimationLoop`, `requestAnimationFrame`, R3F `useFrame` or `state.clock`, `MathUtils.damp` or lerp-toward-target loops; use closed forms (`x = goal + (x0 − goal)·e^(−λ(t − t0))`). **Conflict:** vendor `threejs-shaders` and `threejs-animation` say to use the TSL `time` node instead of a uniform; `time`, `deltaTime` and the default `oscSine()` follow the renderer's clock, so a film uses its own uniform:
```js
import { uniform, uv, vec3, mix, color, clamp, mx_fractal_noise_float } from 'three/tsl';
const uTime = uniform(0);                                           // per frame: uTime.value = frame / fps
mat.colorNode = mix(color(0x15120f), color(0xff5a1f),               // MeshBasicNodeMaterial from 'three/webgpu'
  clamp(mx_fractal_noise_float(vec3(uv().mul(3), uTime.mul(0.1))).mul(0.5).add(0.5), 0, 1));
```
- **Reset, then pose:** every animated transform, light, uniform and visibility is set from t on every call; nothing accumulates (hero3d `renderAt` contract). glTF clips: `mixer.setTime(t)` (absolute), never `mixer.update(dt)`.
- **Seeded randomness:** mulberry32 (`rng(seed)` in hero3d.js) or `Curves.hash`, in setup too. Distributed renders seed `Math.random` while building: three's uuids come from it and set the order a path tracer sorts lights and meshes in (HyperFrames `path-tracing.md`).
- **Physics and simulations:** run once in setup at a fixed sub-step from t = 0 into per-frame arrays, then look up (HyperFrames `types/3d.md`); closed-form ballistics where they suffice (`placeShards` in `library/playbooks/showcase/director-showvideo-2/code/fx/wall_shatter.js`); toppling objects as Blender rigid bodies (L0077).
- **No feedback:** no previous-frame textures, ping-pong trails or skipped clears; render recursion instead (vox3d.js renders the room into its own screen N times).
- **Wait in setup for everything:** textures, HDR, glTF (`loadAsync`), fonts, `await renderer.compileAsync(scene, camera)`, then one throwaway render (plus a one-pixel readback on software GL): the first frame a renderer draws differs (HyperFrames `path-tracing.md`). Ship assets locally: drei `Environment` presets download their HDR and `useGLTF`'s Draco decoder comes from a gstatic URL. HyperFrames: a `window.__hf.buildReady["<key>"]` promise; Remotion: `delayRender`.
- **Video on a 3D screen:** an extracted image sequence picked by frame (director-showvideo-2 played its Game Boy render as a JPG sequence), never a playing `<video>`.
- **One GPU mode per film:** GPU and SwiftShader output differ (~38 dB PSNR); never re-render one beat on another machine or mode (motionmaxxing `runtime/README.md`). motionmaxxing's `render.mjs` launches Chrome with `--enable-unsafe-swiftshader --ignore-gpu-blocklist`; the html-starter's does not, so make setup throw when no WebGL context exists instead of rendering black.
- R3F outside Remotion: `frameloop="never"` and call `advance(t)` once per frame, t in seconds (vendor `threejs-react-three-fiber`).

```js
// motionmaxxing hero3d: one hero object, every value absolute, everything reset before state(t) runs
import { createHero3D, key } from './runtime/hero3d/hero3d.js';
const hero = await createHero3D(canvas, { width: 1080, height: 1920, envMap: 'studio', toneMapping: 'neutral',
  objects: [{ id: 'mark', kind: 'logo', svg: MARK_D, material: 'brandPlastic', color: '#FF5A1F' }],
  ground: { y: -1.2, opacity: 0.4 }, camera: { fov: 30, position: [0, 0.3, 9], target: [0, 0, 0] },
  state: (t) => ({ objects: { mark: { rotation: key(t, [[0, [0.6, -1.7, 0.2]], [0.8, [0.05, -0.3, 0], 'quartOut']]) } },
                   sweep: key(t, [[1.1, 0], [1.7, 1, 'smooth']]) }) });
hero.renderAt(frame / 30);                     // via M.hero3d in a motionmaxxing film, or from your own seek handler
```

## 9. Motion blur and render-to-MP4 paths
| Path | Render | 3D specifics |
|---|---|---|
| Director html-starter | `node render.mjs --out out/x.mp4 [--from --to --fps --scale --audio]`; ranges checked with `python3 scripts/preview.py --engine html --project . --from A --to B` | WebGL drawn into `#stage` (§3); `--verify-seek` |
| HyperFrames | `npx hyperframes render` (`--browser-gpu` for the host GPU, `--workers`, `--format png-sequence` for RGBA) | draw in `hf-seek`; async GPU work via `e.detail.waitUntil(promise)`; workers seek out of order (`vendor/hyperframes/skills/hyperframes/references/runtimes.md`, `vendor/hyperframes/skills/hyperframes-cli/references/preview-render.md`) |
| motionmaxxing | `node vendor/motionmaxxing/scripts/render.mjs film.html out.mp4 [--shutter 180 --subframes 8] [--grain 0.03]` | `--scale` does not shrink the WebGL draw: render hero ranges with `--from/--to`, look with `--still` |
| Remotion | `npx remotion render … --gl=angle` (or `Config.setChromiumOpenGlRenderer('angle')`) | `<ThreeCanvas width height>` from `@remotion/three` (not in the starter: `npx remotion add @remotion/three` after the user's go-ahead); animate only from `useCurrentFrame()`, `useFrame()` is forbidden; `<Sequence layout="none">` inside the canvas (`vendor/remotion/remotion-markup/3d.md`) |
| Blender | `python3 scripts/blender_render.py …` | §11 |

```tsx
// Remotion: the pose is a function of the frame; no useFrame, no clock (curves: templates/remotion-starter/src/lib/curves.ts)
import React from 'react';
import { ThreeCanvas } from '@remotion/three';
import { useCurrentFrame, useVideoConfig } from 'remotion';
import { INOUT, lerp, prog } from './lib/curves';
export const Hero: React.FC = () => {
  const frame = useCurrentFrame(); const { fps, width, height } = useVideoConfig();
  const u = INOUT(prog(frame / fps, 0.4, 0.6));
  return (
    <ThreeCanvas width={width} height={height}>
      <ambientLight intensity={0.3} /><directionalLight position={[-5, 6, 5]} intensity={2} />
      <mesh rotation={[0, lerp(-1.2, -0.2, u), 0]} position={[0, 0, lerp(-6, 0, u)]}>
        <boxGeometry args={[1.6, 1, 0.2]} /><meshPhysicalMaterial color="#ff5a1f" roughness={0.32} clearcoat={1} />
      </mesh>
    </ThreeCanvas>
  );
};
```

One blur grammar per film: shutter blur OR directional smear OR crisp steps, never stacked (craft.md §12, motionmaxxing world.md §5).
- **In the page (house):** wrap the 3D draw in `blurred()` from `library/playbooks/showcase/director-showvideo-2/code/render/subframe_blur.js`: `blurred(ctx, t, env, (c, ts) => { pose(ts); R.render(scene, cam); c.drawImage(gl, 0, 0); }, { nb, shutter })`. Camera moves nb 5-6 at shutter 0.5-0.6; a full-speed swipe nb 24 at 1.0; quiet passages nb 1. The 2D canvas averages in 8 bit and bands at high nb (L0053): for large nb accumulate sub-frames in a `HalfFloatType` render target instead.
- **Whole render oversampled:** 120 fps, then `ffmpeg … tmix=frames=4 …` down to 30 fps (director-showvideo-2 PLAYBOOK step 6), or `library/playbooks/showcase/director-showvideo-2/code/render/render_mb.sh` (P passes at 240 fps, 4P averaged = 180° shutter) for the fastest ranges; motionmaxxing `--shutter 180 --subframes 8`.
- **Sub-frame count:** copy spacing = speed × shutter / N; ~10 px spacing read as stripes (field notes), so N ≥ speed (px/frame) × shutter / 2. 8 is motionmaxxing's floor; the house nb 5-6 ran on top of the 120 fps + tmix 4 render above.
- **Shutter phase:** `blurred()` samples backwards from t; clamp sub-frame times to the current shot, or the first frame after a hard cut ghosts the old shot (motionmaxxing's shutter opens at t for this reason).
- **Strength:** UI and screen motion blurs weakly (0.1-0.15 × px/frame; shutter 0.5-0.55 for cards and lines, 1.0 only for small fast objects); blur only the fast part of a move, never the landing (field notes).
- **Conflict (type):** the technique catalog says text never gets motion blur, only a continuous smear of ≥ 20 sub-samples; lessons L0090 say the blur of a move applies to type too. Together: type moving with the world blurs with it, with ≥ 20 sub-samples so it reads as a smear, never as stacked copies.
- **From velocity:** sample the pose at t ± half a frame (`vel()` in `library/runtime/curves.ts`): rotation → directional blur, dolly → zoom blur (3d-product-motion C).

## 10. Performance: render, not realtime
- A render has a wall-clock budget, not a frame budget: identical pixels beat fps. Measured: hero scene with MSAA ~11 fps at 1080p on an Apple GPU, ~7 fps with bloom and DOF, SwiftShader slower; path tracing ~75× raster (motionmaxxing `runtime/README.md`, HyperFrames `path-tracing.md`).
- Switch realtime adaptivity off: no `AdaptiveDpr`, `PerformanceMonitor`, `regress`, `frameloop="demand"`, no LOD or `Detailed` switching that pops during a move.
- Iterate on stills and short ranges at half size; full-resolution renders of 3D only when the user says so (SKILL.md §4).
- Compile in setup and keep compiled settings fixed: toggling `transparent`, `side`, map slots, the light count or `castShadow` mid-film recompiles inside a seek.
- Fill rate rules: transmission renders the scene again, every shadow light adds a depth pass, every composer pass a full-screen draw. Shadow maps 1024-2048 with tight frustums; freeze static shadows (`light.shadow.autoUpdate = false; light.shadow.needsUpdate = true`).
- Many copies: `InstancedMesh`; thousands of particles: animate in the vertex shader (shaders-and-particles §6). In long films dispose geometry, materials, textures and render targets between scenes, or the context can be lost mid-render (`vendor/fx-webgl/threejs-animation/references/resource-disposal.md`).

## 11. When to use Blender instead
| Need | Engine |
|---|---|
| realistic scene: real models, a furnished room, soft shadows, GI, glass, metal, translucency | Blender Eevee or Cycles (L0076) |
| objects that fall, topple or collide; cloth, fluids, Geometry Nodes | Blender, rigid body pushed kinematically, then free fall (L0077) |
| 3D frame-exact inside an HTML or Remotion timeline, stylized looks, quick edits | three.js |
| both | Blender hero with `--alpha` (ProRes 4444) composited into the code film, or a seam hand-off |
- Loop (reference/blender.md): copy `templates/blender-starter/scene.py` to `<project>/edit/3d/`; look check `python3 scripts/blender_render.py scene.py <out> --still N --res 540x960 --samples 8`; motion check at half resolution, then `preview.py --engine video --input <out>/render.mp4 --from A --to B`; final only on the user's word. The helpers bake library curves as one linear key per frame, so motion matches the code film.
- Hand-off Blender → code: export the camera relative to the screen; the next scene starts in exactly that pose with the same velocity (`handoff` in camera_paths.js); colour-match the tone mapping over ~1 s (hausregeln L0080).
- Into a finished render: project its background plate from the end pose onto the wall, unlit and `NoColorSpace`, so the last frames match pixel for pixel (median 1.7/255; L0093, `projectedMaterial` in wall_shatter.js). The same wall can break into shards that carry their piece of the plate as the render runs behind them (`buildShards`/`placeShards`).
- One look across engines: Khronos PBR Neutral in Blender, `NeutralToneMapping` in three.js. Blender 5 removed `Action.fcurves` (field notes).

## 12. Check before anyone sees a 3D shot
- Determinism: `--verify-seek` (or the 4,0,4 snapshot) identical; the GPU mode used is written in `STATE.md`.
- Stills at the peak of every 3D beat, looked at phone size: hero 30-50 % of the frame, no frame over 50 % black, type above the floors at its most tilted frame (hausregeln "Bild füllen").
- One light: light and shadow sides of every object point one way, cast shadows exist, edges share vanishing points (hausregeln L0068).
- `preview.py` on the range: no velocity jump or stop at a seam, no camera-overshoot finding.
- Every object checked in image space for showing up too early or too late (a module stood in frame 35 frames before its entrance: field notes); nothing parked off stage peeks into a corner.
- Screens: no specular spot, text sharp in the closest frame; the brand accent sampled on a flat-lit area still reads as the brand hex.
- Blur: one grammar, no stripes of copies, no ghost of the previous shot on the first frame after a cut.
- The delivery note says where 3D sits and what is real versus rebuilt or illustrative (L0026; Never ship 5).

## Go deeper
| Topic | Read |
|---|---|
| renderer, scene, cameras, cleanup, WebGPU init | `vendor/threejs/threejs-fundamentals/GUIDE.md` |
| keyframe clips, `AnimationMixer`, TSL oscillators | `vendor/threejs/threejs-animation/GUIDE.md` |
| `TextGeometry`, instancing, `BufferGeometry` | `vendor/threejs/threejs-geometry/GUIDE.md` |
| physical materials: transmission, iridescence, sheen | `vendor/threejs/threejs-materials/GUIDE.md` |
| light units, shadows, IBL | `vendor/threejs/threejs-lighting/GUIDE.md` |
| colour spaces, canvas and video textures, render targets | `vendor/threejs/threejs-textures/GUIDE.md` |
| glTF, Draco/meshopt/KTX2, HDR; compressing models | `vendor/threejs/threejs-loaders/GUIDE.md`, `vendor/threejs/threejs-asset-pipeline/GUIDE.md` |
| `ShaderMaterial`, TSL node materials | `vendor/threejs/threejs-shaders/GUIDE.md` |
| composer, selective bloom, DOF, AO, `RenderPipeline` | `vendor/threejs/threejs-postprocessing/GUIDE.md` |
| R3F, drei, WebGPU in fiber | `vendor/threejs/threejs-react-three-fiber/GUIDE.md` |
| draw calls, fill rate, compile stalls | `vendor/threejs/threejs-performance/GUIDE.md` |
| raycasting and controls (realtime only) | `vendor/threejs/threejs-interaction/GUIDE.md` |
| seek-safe hero object, materials, env sweep, bloom clamp | `vendor/motionmaxxing/runtime/hero3d/hero3d.js`, `vendor/motionmaxxing/runtime/README.md` (§3D), `vendor/motionmaxxing/references/world.md`, `vendor/motionmaxxing/examples/3d-hero/index.html` |
| clips, instancing, disposal, seek harness | `vendor/fx-webgl/threejs-animation/` (`GUIDE.md`, `references/`) |
| HyperFrames 3D, seek protocol, path tracing, render flags | `vendor/hyperframes/skills/hyperframes/references/` (`types/3d.md`, `runtimes.md`, `path-tracing.md`); `vendor/hyperframes/skills/hyperframes-cli/references/preview-render.md` |
| Remotion + R3F | `vendor/remotion/remotion-markup/3d.md` |
| title sequence, particle number | `vendor/charlie-motion-graphics/title-sequence-3d/GUIDE.md`, `vendor/charlie-motion-graphics/milestone-reveal/GUIDE.md` |
| house 3D numbers and rules | `library/guides/3d-product-motion.md`, `library/guides/breakdowns/`, `library/guides/field-notes/motion-3d-analysis.md`, `library/guides/field-notes/hausregeln/3d.md`, `library/negatives/INDEX.md` |
| house code: three.js in the html-starter, 3D words | `library/playbooks/showcase/director-showcase/code/html/` (`vox3d.js`, `text3d.js`, `index_3d.html`) |
| house code: camera hand-offs, wall break, sub-frame blur | `library/playbooks/showcase/director-showvideo-2/` (`PLAYBOOK.md`, `lessons.md`, `code/camera/camera_paths.js`, `code/fx/wall_shatter.js`, `code/render/subframe_blur.js`, `code/render/render_mb.sh`) |
| ready 3D blocks (`extruded-logo`, `product-turntable`, `glass-hero`, `rack-focus`, `camera-dolly-zoom`, `path-traced-3d`, `three-orbiting-cards`) | `reference/fx/hyperframes-registry.md` |
| shader and particle recipes | `reference/fx/shaders-and-particles.md` |
| Blender | `reference/blender.md`, `scripts/blender_render.py`, `templates/blender-starter/scene.py` |
