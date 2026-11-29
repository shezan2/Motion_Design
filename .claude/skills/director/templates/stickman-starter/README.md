# Stickman starter (director)

Remotion template for **stickman explainer videos**: 2D cartoon stick figures standing in a simple 3D world,
painted light from ONE key light (ray-cast per pixel, real cast shadows), a 2.5D camera, and 1–3 word captions.
Format: 1080x1920, 30 fps.

![preview](preview.png)

Copy the folder into your project; never work inside the skill folder.

```bash
cp -R "<skill>/templates/stickman-starter" "<project>/stickman" && cd "<project>/stickman"
npm i                     # pinned: remotion / @remotion/cli 4.0.535, react 18.3.1
npm run studio            # live preview (light buffer runs at half res in Studio, cached per frame)
npm run typecheck         # tsc --noEmit
npx remotion still  src/index.ts StickTemplate out/f060.png --frame=60
npx remotion render src/index.ts StickTemplate out/stick-template.mp4
```

## Compositions
| id | what |
|---|---|
| `StickTemplate` | `src/scenes/Scene01Template.tsx` — 6 s starter scene, heavily commented. Start here. |
| `ExampleGolf1` | `src/examples/scene01.tsx` — full-detail worked example: night shed, one swinging bulb, hammer strike, camera move to a calendar. |
| `ExampleGolf3` | `src/examples/scene03.tsx` — full-detail worked example: outdoor sun, back-view figures, ball flight, depth of field, grain. |

The examples ship **without audio** (their VO/SFX are not included); timings and caption onsets are unchanged.

## Layout
| path | job |
|---|---|
| `src/rig/stick.tsx` | the character rig: `buildStickman({face, pose})` → draw ops in rig units; `drawOps(ctx, ops)` (canvas), `<Stickman/>` (SVG) |
| `src/rig/stick_expr.ts`, `stick_presets.ts` | expressions (`grin`, `smirk`, `smug`, `half`, `hmm`, `squint`, `closed`, `panic`, `ringflat`), `faceAt(frame, keys)` blends between them |
| `src/rig/stick_geo.ts` | pure path helpers (circles, ellipses, bands, smooth curves) |
| `src/rig/office_caption.tsx` | `<Captions f caps/>` — Arial Black 900, white, thick black stroke, baseline y≈1376, one chunk at a time, hard cuts |
| `src/world/world.ts` | camera (`Cam`), vector math, `lightBuffer()` = per-pixel ray cast from one light (boxes, spheres, figure cards as occluders) |
| `src/world/kit.ts` | drawing helpers for flat cartoon surfaces in 3D (`quad`, `boxFaces`, `line3`, `onPlane`) |
| `src/world/outfit.ts`, `figure01.ts` | example outfits (cap, vest, shoes, back views) and a billboard export of the example figure |

Rig units: head centre = (0,0), head radius = 100, +y down. `U = 0.0027` m per unit puts the figure in metres.
The rig ships a man (shirt + tie) and two woman presets (`who: 'auditor' | 'teller'`).

## How to add a scene
1. **One image per sentence.** Each sentence of the VO gets one location / one camera idea. Copy
   `src/scenes/Scene01Template.tsx` to `src/scenes/Scene02.tsx`, register it in `src/Root.tsx`.
2. **Beats → captions.** Fill `BEATS` with `{t: seconds, text: '1–3 words'}` from your transcript (end with `''`).
   Captions are generated from it; key actions to beats with `beat('text')`, not hand-typed frames.
3. **Location.** A few `Box`es in metres (floor, wall, props). Draw them flat in `drawSet`, list them in `BOXES`
   so they receive light and cast shadows.
4. **One key light.** Set `KEY_DIR` (direction the light travels). Every surface, the figure tint and every shadow come
   from it. Keep it on the left unless you also move the head rim (`pose.rim`).
5. **Figure.** Put the head at a world point; feet are world points on `y = 0` projected into rig units every frame,
   so they stay on the ground from every camera angle. Arms: shoulder fixed, key the hand, elbow from IK with measured
   segment lengths. Expressions: `FACES` keys with a short `dur` blend.
6. **Camera.** Two (or more) keys with eased interpolation (`Easing.out(Easing.cubic)` / bezier). No linear keys.
7. Render stills of a few frames and look at them before rendering the video.

## Style bible + rules
The look (palette, framing, light, motion, captions) and the hard rules (common mistakes: light direction, leg
outlines, arm/leg direction, feet on the ground) live in the skill library:

- `<skill>/library/styles/stickman-explainer/design.md`
- `<skill>/library/styles/stickman-explainer/rules.md`

Read both before building a scene.

## Notes
- Captions use the system font Arial Black. On machines without it the fallback is Arial Bold; install the font or
  load your own via `FontFace` if the look matters on a render server.
- Every frame is a pure function of the frame number (no `Math.random`, no `Date`), so stills and renders match.
- The per-pixel light costs ~0.1–0.2 s per frame at full res (360x640 buffer). Renders are CPU-bound; use `--concurrency`.
