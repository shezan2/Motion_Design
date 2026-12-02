# Engines: which one, and why

Pick the engine from what the hero moment needs, not from habit. Most films need one engine; a few need a second one for a
single hero shot, joined on a carried-object seam with ffmpeg. Whatever the engine, the craft is the same: the beat sheet,
`edit/beats.json`, the two curve sets (Director's measured curves in `library/runtime/curves.ts|py`, lockable as
`curve:<NAME>`, and Ozen's per-role eases in `reference/ozen/craft.md` §3; same name is not the same curve), the seam law
(`reference/ozen/transitions.md`), and
the same checks on the rendered pixels (`scripts/look.py`, `scripts/preview.py`, `project.py show`).

## Decision table
| Need | First choice | Why | Second choice |
|---|---|---|---|
| Ozen client film: kinetic type, product UI, shapes, photos, 3D planes | **Lottie + Skottie** (`lottie.md`, `reference/ozen/pipeline.md`) | the studio's proven toolkit; deterministic, light, fast parallel scene renders; the scene JSON doubles as a web deliverable | HyperFrames |
| Shaders, real 3D, backdrop blur, CSS filters, web capture, a ready FX block | **HyperFrames** (`hyperframes.md`) | HTML + GSAP rendered frame by frame; 457 registry items (`reference/fx/hyperframes-registry.md`); CLI checks | Director HTML starter |
| An HTML canvas film that must play Director's measured transitions by id | **Director HTML starter** (`templates/html-starter/README.md`) | reads `beats.json`, plays `library/transitions/*.json` on `<canvas id="stage">`, checked by `preview.py --expect`; DOM/SVG GSAP scenes need the shim in `gsap.md` §7 | HyperFrames |
| Many variants from data (20 localised ads, a price list per branch, weekly templates), captions from transcripts | **Remotion** (`remotion.md`) | React components + props, batch rendering; Director's Remotion starter reads `beats.json` | HyperFrames with variables |
| Product promo built from a real web app or page | **Remotion + video-shotcraft** or **HyperFrames + brag** (`remotion.md`, `hyperframes.md`) | real captures beat mock UI | Lottie with captured UI as images |
| 3D hero inside an HTML film (product, UI planes in depth, particle numbers, title sequence) | **three.js / R3F** (`threejs.md`) | real depth, materials, postprocessing; deterministic capture | Blender |
| Real light, materials, physics, product shots, alpha overlays | **Blender** (`reference/blender.md`, `scripts/blender_render.py`) | path-traced light, headless, same curve names | three.js |
| Maths, algorithms, technical diagrams | **Manim** (`manim.md`) | exact geometry and LaTeX; 3Blue1Brown grammar | Lottie / HyperFrames for the brand layer |
| Footage: talking heads, rawcuts, storytelling, faceless, longform → clips | **ffmpeg** via Director scripts (`reference/formats.md`, `video-editing.md`) | transcript-first cutting on word times | video-use / herk-edit-kit techniques |
| Painted, watercolour, collage, Vox-style, generative, named art or film styles | **p5.js / HyperFrames / companions** (`generative-and-painted.md`) | hand-made textures in code; seeded | lemo-opuscar, huashu-art-motion |
| Logo sting or logo resolve | **Lottie** (Ozen toolkit, when available) or **HyperFrames** (`logo-animation.md`) | vector precision; the logo file is never redrawn | Director HTML starter (works offline once Playwright or puppeteer-core is present); After Effects |
| The client needs an `.aep`, or an AE-only effect | **After Effects** via an MCP the user installs (`after-effects.md`) | native project hand-off | Lottie export via Bodymovin |
| Website or app motion, not a video | **GSAP / CSS / Motion / Lottie web** (`web-ui-motion.md`, `gsap.md`) | runs live in the product; reduced motion and 60 fps rules | oil-motion for scroll/pointer frame animation |

## Rules that hold in every engine
- **Deterministic frames.** Every frame is a pure function of its frame number: time = frame / fps, seeded randomness, fixed
  physics steps, fonts and assets loaded before the first captured frame. Wall-clock timers, unseeded `Math.random()`,
  `requestAnimationFrame` state or CSS transitions that run on their own clock make the render differ from the preview.
- **One timing source.** Beat times come from `edit/beats.json`; do not hand-type times into scene code.
- **Format by layout, not by crop.** One set of scenes with a layout per format (9:16 master, 1:1, 4:5, 16:9), safe zones
  from `reference/safezones.json` and `reference/ozen/formats.md`. HyperFrames has no per-format layout switch: approve the
  9:16 master, then make one project per extra ratio, re-composed (`hyperframes.md`).
- **Start from what exists.** A measured library transition (`library/transitions/`), a registry item, a template or a
  showcase playbook block, re-skinned to the brand, beats a blank file.
- **Copy starters, never edit inside the skill folder.** `npm install`, `npx`, `pip`, model downloads and network installs
  happen only after the user's go-ahead.
- **Licences.** Remotion needs a paid company licence above its free tier (see `remotion.md`); fonts, music and stock keep
  their own terms (`reference/assets.md`); vendor code keeps its licence (`vendor/<name>/SOURCE.md`).

## Guides in this folder
| File | Engine |
|---|---|
| `hyperframes.md` | HyperFrames: composition model, CLI, registry, doctrine, captions, cursor, render |
| `remotion.md` | Remotion: Director's starter, best practices, video-shotcraft, captions, render, licence |
| `gsap.md` | GSAP for video (seek-safe) and for the web |
| `web-ui-motion.md` | product/UI micro-interactions, page transitions, scroll and pointer motion, reduced motion |
| `lottie.md` | Lottie/Bodymovin by code, Skottie rendering, the Ozen toolkit, web playback |
| `logo-animation.md` | logo stings and resolves, raster logo to SVG (pixel2motion) |
| `after-effects.md` | AE via MCP, hand-off, expressions, Bodymovin export |
| `threejs.md` | three.js / R3F / WebGPU for film; deterministic capture; when Blender |
| `manim.md` | Manim CE / GL for maths and technical explainers |
| `video-editing.md` | footage: talking heads, rawcuts, short-form, B-roll, captions, grade, SFX pass |
| `generative-and-painted.md` | p5.js, painted, collage, Vox, film-style libraries |
