# HyperFrames registry: FX and motion index

457 ready-made HyperFrames items (blocks = a scene with its own timeline, components = a snippet merged into your scene), indexed from the registry at github.com/heygen-com/hyperframes (Apache-2.0, fetched 2026-12-01). The code is NOT bundled here: install the one you need into a HyperFrames project, then restyle it to the brand (it becomes ordinary editable source).

```bash
npx hyperframes catalog --query "<what the beat should do, in English>" --json   # search (local, offline after first manifest)
npx hyperframes add <name> --json                                                # install; prints files + mount snippet
```
Wiring and variables: `vendor/hyperframes/skills/hyperframes-registry/GUIDE.md`. Ask before any network install; never send HyperFrames usage notes or search-miss feedback without the user's yes.

**Use rule (house):** an item is a starting point, not a look. Re-skin it in the brand sheet (ground/ink/accent, fonts), cut it to the beat's job, and keep one light logic and one blur grammar per film. If you can't say in one line why this effect belongs to this brand and this beat, don't use it.

Search this file with grep (e.g. `grep -i 'glitch\|chromatic' reference/fx/hyperframes-registry.md`).

## Contents
- [Transitions and seams](#transitions) (74)
- [Captions and lower thirds](#captions) (30)
- [VFX, light and glitch](#vfx) (64)
- [Shader backgrounds and textures (WebGL / WebGPU)](#shaders) (46)
- [Typography, titles and text effects](#type) (67)
- [3D, camera, depth and parallax](#3d) (26)
- [Product UI, cursors, chat and social mock-ups](#ui) (61)
- [Data, charts and maps](#data) (19)
- [Code and developer](#code) (9)
- [Carousels, galleries and image treatments](#gallery) (10)
- [Overlays, annotation and highlights](#overlay) (1)
- [Other motion primitives and showcases](#other) (50)

<a id="transitions"></a>
## Transitions and seams

- **beat-freeze-cut** (block · 6s, 1920x1080): A beat-driven speed ramp, freeze-frame hit, and hard-cut sequence for music-led promos and montages. · `transition` `music` `beat-driven` `freeze-frame`
- **chromatic-radial-split** (block · 4s, 1920x1080): Shader transition with chromatic aberration radial split · `transition` `shader`
- **cinematic-zoom** (block · 4s, 1920x1080): Shader transition with dramatic zoom blur · `transition` `shader`
- **code-slice-hero** (block · 8s, 1920x1080): A tiled headline surface flips cell by cell under a sweeping depth field to reveal the rear headline. · `3d-motion` `transition` `typography` `tiles` `flip`
- **cross-warp-morph** (block · 4s, 1920x1080): Shader transition with cross-warped morphing · `transition` `shader`
- **domain-warp-dissolve** (block · 4s, 1920x1080): Shader transition with fractal noise domain warping · `transition` `shader`
- **editorial-flash-overlay** (block · 4s, 1920x1080): Finite neutral-warm light layers for a seek-safe camera-flash cut or social reveal · `flash` `editorial` `social` `light` `transition`
- **flash-through-white** (block · 4s, 1920x1080): Shader transition with white flash crossfade · `transition` `shader`
- **glitch** (block · 4s, 1920x1080): Shader transition with digital glitch artifacts · `transition` `shader`
- **gravitational-lens** (block · 4s, 1920x1080): Shader transition with gravitational lensing distortion · `transition` `shader`
- **hw-scribble-transition** (block · 2.2s, 1920x1080): Overlay transition: scribble bands accumulate to cover the frame with a solid backstop, the host cuts beneath, and the scribble clears · `handwritten` `transition` `wipe`
- **light-leak** (block · 4s, 1920x1080): Shader transition with cinematic light leak overlay · `transition` `shader`
- **mk-clone-wall-transition** (block · 2.4s, 1920x1080): Overlay transition: a tiled word wall covers the frame, inverts via difference blending, and clears — hard-cut the content beneath while covered · `transition` `typography` `wipe`
- **organic-light-leak-overlay** (block · 4s, 1920x1080): Finite CSS light-leak overlay for memory beats and motivated transitions · `light-leak` `film` `memory` `transition` `overlay`
- **ridged-burn** (block · 4s, 1920x1080): Shader transition with ridged turbulence burn effect · `transition` `shader`
- **ripple-waves** (block · 4s, 1920x1080): Shader transition with concentric ripple wave distortion · `transition` `shader`
- **sdf-iris** (block · 4s, 1920x1080): Shader transition with signed distance field iris reveal · `transition` `shader`
- **swirl-vortex** (block · 4s, 1920x1080): Shader transition with swirling vortex distortion · `transition` `shader`
- **thermal-distortion** (block · 4s, 1920x1080): Shader transition with heat haze thermal distortion · `transition` `shader`
- **transitions-3d** (block · 11s, 1920x1080): Showcase of 3D perspective flip and rotate transitions · `transition`
- **transitions-blur** (block · 20s, 1920x1080): Showcase of blur-based transitions between scenes · `transition`
- **transitions-cover** (block · 21s, 1920x1080): Showcase of cover/uncover slide transitions · `transition`
- **transitions-destruction** (block · 14s, 1920x1080): Showcase of destructive break-apart transitions · `transition`
- **transitions-dissolve** (block · 24s, 1920x1080): Showcase of dissolve and fade transitions · `transition` `crossfade`
- **transitions-distortion** (block · 21s, 1920x1080): Showcase of warp and distortion transitions · `transition`
- **transitions-grid** (block · 11s, 1920x1080): Showcase of grid-based tile transitions · `transition`
- **transitions-light** (block · 21s, 1920x1080): Showcase of light-based glow and flash transitions · `transition`
- **transitions-mechanical** (block · 15s, 1920x1080): Showcase of mechanical shutter and iris transitions · `transition`
- **transitions-other** (block · 20s, 1920x1080): Showcase of miscellaneous creative transitions · `transition`
- **transitions-push** (block · 24s, 1920x1080): Showcase of push and slide transitions · `transition`
- **transitions-radial** (block · 20s, 1920x1080): Showcase of radial wipe and reveal transitions · `transition`
- **transitions-scale** (block · 15s, 1920x1080): Showcase of scale and zoom transitions · `transition`
- **whip-pan** (block · 4s, 1920x1080): Shader transition simulating a fast camera whip pan · `transition` `shader`
- **avatar-group-hover** (component): A distance-falloff avatar group lift with bouncy hover return · `video-primitive` `transition-primitive` `transitions-dev-port` `avatar` `hover`
- **badge-pop** (component): A transitions.dev-inspired notification badge pop with elastic scale and count reveal · `video-primitive` `transition-primitive` `transitions-dev-port` `badge` `microinteraction`
- **before-after-wipe** (component): Two full-bleed content slots compare before and after states as a persistent divider wipes the after layer over the before layer and rests at a configurable split.… · `prop` `ui-props` `compare` `comparison` `split-screen`
- **caption-clip-wipe** (component): Left-to-right clip-path wipe reveal per word · `captions` `caption-style` `wipe` `clip-path` `reveal`
- **card-resize** (component): A transitions.dev-inspired card resize primitive that expands a compact card into a detail panel · `video-primitive` `transition-primitive` `transitions-dev-port` `card` `layout`
- **chromatic-aberration-wipe** (component): A fast slide wipe with RGB channel split on peak frames. · `video-primitive` `transition-primitive`
- **colorama-wipe** (component): Headline reveal through a feathered, leaning wipe front that is blurred and colour-mapped as it passes, then settles to clean type and wipes off again — the After… · `text` `reveal` `wipe` `colorama` `gradient`
- **comparison-split** (component): Two full-bleed panels compare before and after states as a persistent divider wipes the vivid after layer over the muted before layer and rests at a configurable split. · `prop` `ui-props` `compare` `holdable` `before-after`
- **curtain-reveal** (component): Two pleated stage curtains gather outward from center, the way real velvet bunches at the tieback, revealing the stage underneath. A static pelmet frames the top; a… · `curtain` `stage reveal` `transition`
- **cut-the-curve** (component): A velocity-matched directional hard cut: the outgoing subject accelerates with power4.in, swaps at peak velocity, and the incoming subject continues in the same… · `transition` `directional-cut` `velocity-match` `whip` `bridge`
- **directional-wipe** (component): A directional scene push that slides one panel over another. · `transition-primitive`
- **fade-through** (component): A calm transition primitive that fades one layer out, passes through a wash, and reveals the next layer · `transition` `fade` `crossfade` `scene`
- **grid-pixelate-wipe** (component): Transition effect where the screen dissolves into a grid of squares that fade out with staggered timing — use between scenes · `transition` `wipe` `grid` `pixelate`
- **halftone-dissolve** (component): Scene A dissolves into scene B through a growing halftone dot field: accent ink dots pop onto a fixed grid smallest-first, each opens into a window onto B, until the… · `transition` `texture` `halftone` `dissolve`
- **icon-swap** (component): A scale-and-blur icon swap primitive for toolbar and action state changes · `video-primitive` `transition-primitive` `transitions-dev-port` `icon` `swap`
- **input-feedback** (component): A transitions.dev-inspired input feedback primitive with shake, clear affordance, and success state · `transition-primitive` `transitions-dev-port` `input` `feedback`
- **iris-reveal** (component): A circle clip-path opens from an authored origin revealing state B over state A in one confident pass, then holds on B. Classic register dims and desaturates the before… · `transition` `iris` `circle-reveal` `clip-path` `bridge`
- **match-cut** (component): A circle accelerates into a hard single-frame scene swap, matches the incoming circle exactly, and continues into a smaller resting pose. · `transition` `match-cut` `hard-cut` `continuity`
- **menu-morph** (component): A transitions.dev-inspired hamburger and plus-menu morph primitive for compact action menus · `video-primitive` `transition-primitive` `transitions-dev-port` `menu` `morph`
- **micro-transitions** (component): A transitions.dev-inspired pack of badge, dropdown, modal, tabs, tooltip, and success-check micro transitions · `transition-primitive` `transitions-dev-port` `ui` `transition` `microinteraction`
- **morph-swap** (component): Two slotted siblings stacked at one shared center: A holds, then condenses or reshapes into B on a shared 50% 50% transform origin. Condense shrink-fades A exactly as B… · `transition` `morph` `swap` `condense` `reshape`
- **number-pop-in** (component): A transitions.dev-inspired digit pop-in with blur, lift, and staggered value reveal · `video-primitive` `transition-primitive` `transitions-dev-port` `number` `pop`
- **ordered-dither-pass** (component): Bayer-matrix ordered dithering quantizes a slotted scene (rasterized once at mount): the image emerges from pure 2-tone noise to clean, or dissolves the reverse.… · `experiment` `texture` `dither` `transition` `quantize`
- **page-slide** (component): A transitions.dev-inspired page slide primitive with outgoing and incoming panels · `video-primitive` `transition-primitive` `transitions-dev-port` `page` `slide`
- **panel-reveal** (component): A panel reveal primitive with height expansion and content fade · `transition-primitive` `transitions-dev-port` `panel` `reveal`
- **paper-collage-reveal** (component): A scrapbook patchwork of torn paper scraps, each with its own texture and tilt, flutters away in a staggered scatter to reveal the content underneath. · `collage` `scrapbook` `torn paper` `reveal` `transition`
- **parallax-device-dive** (component): A canonical phone rises into view before the camera pushes through its screen and layered app UI expands to fill the frame. · `camera` `device` `phone` `parallax` `transition`
- **parallax-unzoom** (component): Reveal transition — focus card scales down from full frame as siblings parallax in to form a grid (reverse of parallax-zoom) · `transition` `reveal` `unzoom` `parallax` `grid`
- **parallax-zoom** (component): Center card scales up to fill the frame while siblings parallax outward — inspired by the eBay Playbook hero transition · `transition` `zoom` `parallax` `grid` `hero`
- **rubber-band-bumper** (component): An outgoing panel pulls against increasing resistance, holds at tension, then snaps past an edge with overshoot as the incoming panel settles behind it. · `transition` `rubber-band` `resistance` `overshoot`
- **skeleton-reveal** (component): A skeleton loader transition that pulses, then cross-fades into content · `video-primitive` `transition-primitive` `transitions-dev-port` `skeleton` `reveal`
- **success-check** (component): A success check primitive with ring pop, path draw, and subtle rotate blur · `video-primitive` `transition-primitive` `transitions-dev-port` `success` `check`
- **tabs-slide-indicator** (component): A pill indicator transition that slides between active tabs · `transition-primitive` `transitions-dev-port` `tabs` `indicator`
- **text-match-cut** (component): One line of text becomes another mid-move: both ride a single 85 % easy-ease curve and hard-swap at the speed peak, as scale, tracking, or a same-direction slide. · `transition` `typography` `match-cut` `hard-cut` `continuity`
- **text-stagger** (component): A transitions.dev-inspired text stagger primitive with enter, shimmer, and exit-ready words · `video-primitive` `transition-primitive` `transitions-dev-port` `text` `stagger`
- **text-state-swap** (component): A text state swap primitive with outgoing blur and incoming lift · `video-primitive` `transition-primitive` `transitions-dev-port` `text` `swap`
- **tilt-card** (component): A transitions.dev-inspired tilt card primitive with depth layers and hover-style parallax · `video-primitive` `transition-primitive` `transitions-dev-port` `card` `tilt`
- **torn-paper-rip** (component): A fibrous paper tear runs across the frame: the torn sheet shows its white paper core along the edge and lifts away on a soft shadow, leaving the next scene standing. · `torn paper` `paper rip` `paper tear` `transition` `texture`
- **type-match-cut** (component): A headline splits vertically around an incoming panel, which grows from the negative space and takes the frame as the words exit through opposite edges. · `transition` `typography` `match-cut` `continuity`
- **whip-pan-cut** (component): A full-frame whip pan: scene A whips off laterally with capped directional motion blur while scene B enters in the same direction at matched velocity, on a speed-ramp… · `transition` `whip-pan` `motion-blur` `velocity-match` `speed-ramp`
- **zoom-through-transition** (component): A transition that zooms through a focal card into the next scene. · `transition-primitive`

<a id="captions"></a>
## Captions and lower thirds

- **lower-third-bild** (block · 8s, 1920x1080): News-style lower third with tight-fit text boxes: white headline bar with red drop-shadow, red sub-line with white drop-shadow. · `broadcast` `lower-third` `news` `overlay`
- **lt-accent-underline** (block · 4.8s, 1920x1080): Cardless lower third for footage overlay: name rises, an accent rule draws left-to-right, role fades in; text-shadowed for legibility · `lower-third` `overlay` `podcast` `interview` `minimal`
- **lt-bold-block** (block · 4.8s, 1920x1080): High-energy podcast lower third: solid dark block wipes in, uppercase name slams up, accent tag pops · `lower-third` `overlay` `podcast` `interview` `bold`
- **lt-clean-bar** (block · 4.8s, 1920x1080): Minimal white-card lower third for podcasts/interviews: accent tab, name + role, clip-wipe entrance · `lower-third` `overlay` `podcast` `interview`
- **lt-color-block** (block · 4.8s, 1920x1080): High-energy lower third: bold accent-color block slides in with overshoot, condensed name + mono role · `lower-third` `overlay` `podcast` `interview` `bold`
- **lt-dark-card** (block · 4.8s, 1920x1080): Charcoal card lower third for bright footage: name, drawn accent underline, role; slide-up entrance · `lower-third` `overlay` `podcast` `interview` `dark`
- **lt-kicker-name** (block · 4.8s, 1920x1080): Cardless lower third with an accent eyebrow/kicker tag, heavy name, and a drawn baseline; for footage · `lower-third` `overlay` `podcast` `interview` `bold`
- **lt-mask-reveal** (block · 4.8s, 1920x1080): Cardless lower third: an accent sweep crosses and clip-path-reveals a heavy name, role fades up; for footage · `lower-third` `overlay` `podcast` `interview` `bold`
- **lt-neon-border** (block · 4.8s, 1920x1080): Two arcs of light travel the edge of a rounded panel and snap corner to corner, trailing a soft three-layer bloom. A lower third for a name and role. · `lower-third` `glow` `loop` `video-primitive`
- **lt-side-rule** (block · 4.8s, 1920x1080): Cardless lower third with a vertical accent bar; condensed display name + mono role, text-shadowed for footage · `lower-third` `overlay` `podcast` `interview` `minimal`
- **lt-soft-pill** (block · 4.8s, 1920x1080): Rounded white pill lower third for podcasts/interviews: status dot, name + role, scale-pop entrance · `lower-third` `overlay` `podcast` `interview` `minimal`
- **lt-stack-bars** (block · 4.8s, 1920x1080): Two stacked bars: a dark name bar wipes from the left, an accent role bar wipes from the right · `lower-third` `overlay` `podcast` `interview` `bold`
- **mk-callout-highlight** (block · 8s, 1920x1080): A sentence whose word-by-word emphasis is driven by a single scalar — tween it to sync the highlight with a voiceover · `typography` `karaoke` `captions` `minimal`
- **news-ticker** (block · 7s, 1920x1080): Premium broadcast-style lower-third ticker with live label, headline ribbon, and scrolling news crawl. · `lower-third` `overlay` `news` `ticker`
- **caption-blend-difference** (component): Auto-inverting text using mix-blend-mode: difference — flips between white and black per-pixel against the background · `text` `text-effect` `effect` `blend-mode` `contrast`
- **caption-camera-follow** (component): One sentence written across a world far larger than the frame. Each word is sized against everything already written, so the block grows geometrically and the camera… · `captions` `caption-style` `camera` `typography` `portrait`
- **caption-editorial-emphasis** (component): Dual-font system with dramatic size contrast for emphasis words · `captions` `caption-style` `editorial` `typography` `emphasis`
- **caption-emoji-pop** (component): Emoji integration with stroked text and horizontal squeeze entrance · `captions` `caption-style` `emoji` `social`
- **caption-glitch-rgb** (component): RGB chromatic aberration with CRT scanline overlay · `captions` `caption-style` `glitch` `cyber` `tech`
- **caption-gradient-fill** (component): Gradient-clipped text with elastic bounce entrance · `captions` `caption-style` `gradient` `colorful`
- **caption-highlight** (component): Red background sweep behind each active word, TikTok-style · `captions` `caption-style` `highlight` `social` `tiktok`
- **caption-kinetic-slam** (component): Full-screen single-word display with alternating entrance directions · `captions` `caption-style` `kinetic` `typography` `slam`
- **caption-matrix-decode** (component): Character scramble animation before text reveal · `captions` `caption-style` `matrix` `scramble` `decode`
- **caption-neon-accent** (component): Multi-color neon glow accents with wiggle drift animation · `captions` `caption-style` `neon` `glow` `accent`
- **caption-neon-glow** (component): Cyan and magenta neon glow with keyword accent colors · `captions` `caption-style` `neon` `glow` `gaming`
- **caption-parallax-layers** (component): Behind-subject 3D text layering with vertical stretch effect · `captions` `caption-style` `parallax` `3d` `depth`
- **caption-particle-burst** (component): Keyword words trigger colored particle explosions · `captions` `caption-style` `particles` `burst` `effects`
- **caption-pill-karaoke** (component): Pill-shaped container with per-word karaoke color highlight · `captions` `caption-style` `karaoke` `pill`
- **caption-texture** (component): Flowing texture mask over large uppercase text — ships with 6 textures (lava, marble, metal, wood, concrete, rock), configurable via the texture variable · `captions` `caption-style` `texture` `mask`
- **caption-weight-shift** (component): Elegant font-weight transition between caption lines · `captions` `caption-style` `minimal` `typography`

<a id="vfx"></a>
## VFX, light and glitch

- **aurora** (block · 2s, 1920x1080): Green and violet aurora curtains ripple across a night sky. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `background` `light` `aurora`
- **cinemagraph** (block · 10s, 1920x1080): A still photograph with one living region: the frame is frozen while a single feathered window keeps moving - here, steam rising over a cup - drawn from the seek time… · `effect` `cinemagraph` `photo` `loop` `freeze-frame`
- **code-particle-assemble** (block · 8s, 1920x1080): Thousands of GPU points scatter through space and fly to the exact glyph pixels of the code, resolving into readable syntax-highlighted text — a particle system, not a… · `code` `code-animation` `particles` `gpu` `webgl`
- **frost-sequence-camera-orbit** (block · 22.5s, 1920x1080): An orbiting camera follows an ice logo as it breaks apart, reforms into two text moments, and fades. · `3d-motion` `ice` `frost` `camera-orbit` `logo`
- **godrays** (block · 2s, 1920x1080): Rays of light fan out from a corner and drift across a deep blue field. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `background` `light` `rays`
- **goo** (block · 2s, 1920x1080): A glossy green liquid ball whose surface bulges and ripples like wet goo, centred on black. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `liquid` `3d` `organic`
- **gooey-split** (block · 4.7s, 1920x1080): A dot splits into a three-dot menu with a gooey metaball neck, spins into a swirl mark under directional shutter motion blur, then breaks back into three dots and… · `effect` `gooey` `metaball` `motion-blur` `morph`
- **heatmap** (block · 2s, 1920x1080): Thermal colours flow through a glowing orb, on black. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `object` `heat` `thermal`
- **hologram** (block · 2s, 1920x1080): A pale blue holographic orb with scan rings and flicker, on black. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `object` `hologram` `sci-fi`
- **lens-flare** (block · 2s, 1920x1080): A camera lens flare: a bright star burst and a faint rainbow halo that slowly shimmer on black. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `background` `light` `flare`
- **light-edge** (block · 2s, 1920x1080): Purple and cyan light races around the edge of an orb on black. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `object` `light` `glow`
- **nebula** (block · 2s, 1920x1080): A small world of pink and blue gas swirls inside a sphere on black. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `object` `space` `nebula`
- **prism** (block · 2s, 1920x1080): A white beam of light splits into a slowly turning rainbow. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `background` `light` `prism`
- **sine-wave** (block · 2s, 1920x1080): A glowing white sine wave travels across a black frame. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `background` `wave` `line`
- **snow** (block · 6s, 1920x1080): Seek-safe falling-snow overlay: sparse or dense flakes drift down with size, speed and opacity correlated per flake for depth, radial-masked so the frame center stays… · `snow` `snowfall` `winter` `weather` `overlay`
- **spiral-galaxy** (block · 10s, 1920x1080): A spiral galaxy seen from outside, turning with real differential rotation: inner stars orbit faster than outer ones, so the arms wind up over the shot instead of… · `hero` `space` `particles` `webgl` `background`
- **starfield** (block · 6s, 1920x1080): Seek-safe night-sky overlay: sparse or dense stars in three size tiers that twinkle and drift in two parallax layers, radial-masked to keep the frame center clear · `starfield` `night-sky` `stars` `twinkle` `sky`
- **strands** (block · 2s, 1920x1080): Thin ribbons of pink and blue light weave across a black field. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `background` `light` `lines`
- **sun-burst** (block · 2s, 1920x1080): Cream and black rays fan out from the centre and slowly turn. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `background` `light` `rays`
- **vfx-anamorphic-flare** (block · 10s, 1920x1080): A drifting field of bright points, each one throwing the long horizontal blue-violet streak a real anamorphic cinema lens produces. Built from the measured filter… · `vfx` `background` `optical` `canvas`
- **vfx-iphone-device** (block · 15s, 1920x1080): Real GLTF iPhone 15 Pro Max and MacBook Pro models with live HTML-in-Canvas screen content, morphing glass lens, product review camera choreography, and 360° turntable. · `html-in-canvas` `3d` `device` `iphone` `macbook`
- **vfx-liquid-background** (block · 12s, 1920x1080): Organic liquid simulation with vertex displacement on a subdivided plane. HTML content floats above rippling fluid surface with real-time wave dynamics. · `html-in-canvas` `liquid` `webgl` `displacement` `background`
- **vfx-liquid-glass** (block · 20s, 1920x1080): VFX composition block · `html-in-canvas` `webgl`
- **vfx-magnetic** (block · 15s, 1920x1080): VFX composition block · `html-in-canvas` `webgl`
- **vfx-portal** (block · 10s, 1920x1080): VFX composition block · `html-in-canvas` `webgl`
- **vfx-shatter** (block · 12s, 1920x1080): VFX composition block · `html-in-canvas` `webgl`
- **vfx-text-cursor** (block · 8s, 1920x1080): Dramatic text reveal with cursor glow, chromatic shadow rays, and directional lighting on a black stage. Canvas-based shader post-processing with spectral color edges. · `html-in-canvas` `text` `shader` `cursor` `chromatic`
- **wireframe-portal-title** (block · 8s, 1920x1080): A wireframe portal bursts open, the title comes through, then its letters swap into a second phrase. · `3d-motion` `title-card` `wireframe` `portal` `burst`
- **yt-prism-title** (block · 6s, 1920x1080): Display title on a transparent root: blur-focus entrance, red/blue fringe that settles then breathes, perspective bow, slow scale drift · `typography` `title-card` `creator`
- **avatar-cloud** (component): Lettermark avatars populate a loose elliptical cloud while fine SVG links draw between the community and its central proof label. · `effects` `avatars` `community` `network` `social-proof`
- **beat-accent** (component): A single music-hit sting: impact flash, micro scale-pulse on the subject, immediate decay. · `effects` `burst` `sting` `emphasize` `impact`
- **camera-shake** (component): Procedural handheld, telephoto and rig camera shake for any wrapper: nine measured profiles with per-lens projection, closed-form and seek-safe · `camera` `shake` `handheld` `effect` `cinematic`
- **confetti** (component): A deterministic celebration burst with seeded particles and gravity. · `effect`
- **dart-cursor** (component): A bold outlined arrowhead that dives in from camera depth, flies nose-first with motion blur along its path, squashes on two clicks, and whips out of frame. · `cursor` `pointer` `click` `motion-blur` `depth`
- **echo-smear** (component): Distance-adaptive streak — records each element's real trajectory (position, rotation, scale, opacity), then trails time-offset copies behind it in proportion to its… · `effect` `smear` `echo` `motion-blur` `velocity`
- **extended-keyframe** (component): The never-fully-lands arrival: an element covers most of its move in the first fifth of the duration and creeps the rest to the last frame, exits along its arrival… · `motion` `ease` `arrival` `kinetic-type` `text`
- **filmed-screen** (component): Your scene, filmed off a screen: perspective, depth of field that follows an element you name, LED sub-pixels and per-shot colour grades. Shots glide into each other,… · `filmed` `screen` `monitor` `led` `camera`
- **focus-swap** (component): Moves attention between two side-by-side cards as one recedes with scale, blur, and dimming while the other advances to full focus. · `effect` `ui-props` `focus` `blur` `attention`
- **grain-field** (component): A clearly visible accent-tinted dot field drifts over a subtle luminance gradient in an exact ambient loop. · `background` `grain` `dots` `texture` `ambient`
- **grain-overlay** (component): Animated film grain texture overlay using CSS keyframes — adds warmth and analog character to any composition · `texture` `grain` `overlay` `film`
- **hw-boil** (component): Hand-drawn jitter that re-poses every N frames, as seek-safe helpers: pose derives from quantized timeline time through a seeded hash; includes the shared onUpdate… · `handwritten` `effect` `annotation`
- **light-sweep-pass** (component): A traveling key light re-shades a slotted scene: a soft diagonal gradient band crosses the frame once while every per-element highlight and shadow shifts in lockstep… · `overlay` `light` `sweep` `slots`
- **mesh-gradient-bg** (component): A render-safe mesh gradient using animated radial layers. · `effect`
- **motion-blur** (component): After Effects-style motion blur — integrates each element over a shutter window (shutter angle, phase, samples per frame) by sampling the GSAP timeline at sub-frame… · `effect` `motion-blur` `shutter` `after-effects` `velocity`
- **outline-draw** (component): A rounded outline that proves a callout by drawing clockwise as a hollow conic-gradient border with a clean closure. · `effects` `outline` `border` `mask` `proof`
- **overwhelm-surround** (component): Tasks, tabs, pings, and notification bubbles accelerate inward around a calm central subject, turning overload into visible spatial pressure. · `effects` `agitate` `overwhelm` `pressure` `notifications`
- **particle-image-reveal** (component): A seeded deterministic particle field converges and settles while a slotted image reveals beneath it, the trail thinning until the image holds clean. · `intros-reveals` `particles` `reveal` `canvas`
- **particle-text-dissolve** (component): Text assembles from a seeded particle cloud (or dissolves into it): per-particle targets sampled once from the rendered text bitmap at mount, table-driven particles,… · `text-effects` `particles` `canvas` `experiment`
- **rgb-glitch-text** (component): RGB-offset text copies jitter briefly for a controlled glitch window. · `typography`
- **scan-band** (component): A diagonal distortion band sweeps once across a clean wordmark, revealing clipped red and cyan offsets only inside the moving band. · `typography` `scan` `chromatic` `distortion` `wordmark`
- **scroll-feed** (component): A loop-friendly column of varied skeleton post cards scrolls upward with subtle motion trails and an agitated pace. · `effects` `scroll` `feed` `loop` `agitation`
- **shimmer-sweep** (component): Animated light sweep across text or elements using a CSS gradient mask — ideal for AI accents and premium reveals · `text` `shimmer` `highlight` `effect`
- **shutter-slam** (component): One word thrown through six single-property beats under integrated shutter blur — two translate slams, a scale punch, then a full turn about each axis — on the measured… · `effect` `motion-blur` `shutter` `after-effects` `slam`
- **soft-blob-touch** (component): A granular soft blob idles with slow internal drift; a scripted touch dot decel-arrives, the blob deforms toward it with an attraction bulge, then recovers with a… · `product-demo` `material` `blob` `touch` `grain`
- **spotlight-card** (component): A card with a scripted cursor spotlight and lit border. · `effect`
- **spring-pop** (component): A badge pops in from a visible near-rest scale, overshoots full size once, and settles cleanly. · `effects` `spring` `overshoot` `pop` `reveal`
- **stagger-cascade** (component): A responsive grid of tile cards that fades and travels into place with an evenly spaced per-item GSAP stagger. The ordered cascade is the only visual mechanic. · `effects` `grid` `stagger` `entrance` `exhibit`
- **svg-mask-reveal** (component): A soft token-colored sweep reveals media only through an editable SVG wordmark mask. · `effect` `svg` `mask` `wordmark` `reveal`
- **texture-mask-text** (component): CSS luminance masks that cut holes through letterforms - 66 pre-built texture masks from ambientCG PBR color maps · `text` `text-effect` `effect` `texture` `mask`
- **vignette** (component): Cinematic radial vignette overlay using a pure-CSS gradient — darkens the edges to pull focus toward the center · `vignette` `overlay` `cinematic` `effect`
- **warm-grain** (example · 10s, 1920x1080): Cream aesthetic with grain texture
- **yt-camera-move** (component): Dynamic zoom, slide, and 3D tilt-pan helpers for any wrapper (video, include, card) with cubic-easing defaults and an edge-defocus pulse overlay · `camera` `zoom` `effect` `creator`
- **yt-feather-highlight** (component): Dims the frame except a feathered ellipse; the hole's position and size are CSS variables, so helpers glide the spotlight between targets · `highlight` `spotlight` `effect` `overlay`
- **yt-screen-warp** (component): Grid, scanline, vignette, and sheen overlay plus a 3D-warp wrapper class that makes footage read as if playing on a physical display · `effect` `overlay` `texture`

<a id="shaders"></a>
## Shader backgrounds and textures (WebGL / WebGPU)

- **blob** (block · 2s, 1920x1080): A soft coral and pink blob with a warm highlight slowly changes shape on black. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `background` `abstract` `organic`
- **chrome-orb** (block · 2s, 1920x1080): A mirror-chrome orb reflects a bright studio light, on black. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `object` `chrome` `metal`
- **code-3d-extrude** (block · 8s, 1920x1080): Syntax-highlighted code on a lit, beveled 3D slab that rotates through real space and settles to a readable rest — true WebGL depth and lighting, not a 2D transform. · `code` `code-animation` `3d` `webgl` `developer`
- **code-shader-dissolve** (block · 7s, 1920x1080): The code compiles into existence: a GPU fragment shader resolves it out of seeded noise with a chromatic dissolve front and edge glow, then holds crisp. · `code` `code-animation` `shader` `webgl` `developer`
- **color-wheel** (block · 2s, 1920x1080): A wide gradient slides slowly through the colours of the rainbow. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `background` `gradient` `rainbow`
- **cosmic-orb** (block · 10s, 1920x1080): An iridescent soap-bubble planet: a slowly spinning sphere of nebula bands, dust lanes and twinkling stars wrapped in a refracting glass limb with chromatic aberration… · `webgl` `shader` `background` `3d`
- **exploded-stack** (block · 5s, 1920x1080): Isometric layer plates explode apart with a label beside each layer, hold, then collapse back into one stack. Built for architecture and system diagrams. · `3d-object` `three-js` `webgl` `isometric` `exploded-view`
- **extruded-logo** (block · 5s, 1920x1080): Beveled 3D letters flip up one by one, the word swings so light runs across the bevels, then settles for a readable hold. Chrome, gold or matte. · `3d-object` `three-js` `webgl` `logo` `text`
- **falling-lines** (block · 2s, 1920x1080): White lines fall down the frame at varied speeds, each fading into a trail. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `background` `texture` `lines`
- **flowing-gradient** (block · 2s, 1920x1080): Bands of orange and violet flow across the frame in a smooth gradient. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `background` `gradient` `color`
- **fractal-noise** (block · 2s, 1920x1080): Soft grey fractal noise drifts across the frame like slow clouds. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `background` `noise` `texture`
- **frost** (block · 2s, 1920x1080): A frozen blue orb with frost creeping in from its edge, on black. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `orb` `ice` `frost`
- **gabor-noise** (block · 2s, 1920x1080): Grey streaky noise drifts across the frame like a moving fingerprint. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `background` `texture` `noise`
- **gallery-tunnel** (block · 12s, 1920x1080): An infinite corridor of panels: a square tunnel receding to a vanishing point, its floor, ceiling and walls tiled with saturated colour slabs and caller-supplied images… · `webgl` `3d` `background` `depth` `loop`
- **glass-hero** (block · 5s, 1920x1080): A solid glass object rises in front of a giant headline and keeps turning, so the type bends and splits into colour through it. · `3d-object` `three-js` `webgl` `glass` `refraction`
- **halftone-field** (block · 10s, 1920x1080): A full-bleed halftone light field: a grid of dots whose size and colour track a slow flowing simplex-noise field, so broad bands of light sweep across a mostly-black… · `webgl` `shader` `background` `texture` `halftone`
- **holographic** (block · 2s, 1920x1080): An iridescent foil orb with a shifting rainbow sheen, centred on black. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `holographic` `iridescent` `rainbow`
- **ios26-liquid-glass** (block · 15s, 1920x1080): 3D iPhone with a normal iOS 26 home screen, liquid glass app icons, shader wallpaper, dock, and fluid glass notifications that drop from the status area onto a GLTF… · `liquid-glass-html-in-canvas` `webgpu` `3d` `iphone` `ios26`
- **liquid-glass-notification** (block · 8s, 1920x1080): Frosted glass notification cards floating over an aurora shader background · `html-in-canvas` `liquid-glass-html-in-canvas` `webgpu`
- **liquid-glass-widgets** (block · 8s, 1920x1080): Frosted glass stat cards, showcase panel and pill chips over an aurora shader background · `html-in-canvas` `liquid-glass-html-in-canvas` `webgpu`
- **liquid-metal** (block · 2s, 1920x1080): A chrome sphere ripples and flows like molten metal on black. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `object` `metal` `chrome`
- **marble** (block · 2s, 1920x1080): Ink-dark veins wind through white in a marbled pattern that slowly shifts. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `background` `marble` `texture`
- **mesh-gradient** (block · 2s, 1920x1080): Soft coral, orange and violet fields blend and drift in a mesh gradient. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `background` `gradient` `color`
- **mk-background** (block · 10s, 1920x1080): Procedural soft-blob gradient backdrop in a minimalist presentation style: two radial blobs drifting over a base color, with an animatable rounded-card bar mask and… · `background` `gradient` `minimal` `professional` `presentation`
- **obsidian** (block · 2s, 1920x1080): A dark glass orb catches pink and cyan iridescent light on black. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `object` `glass` `iridescent`
- **plasma** (block · 2s, 1920x1080): Deep violet plasma folds and churns across the whole frame. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `background` `texture` `plasma`
- **plastic** (block · 2s, 1920x1080): A glossy white plastic orb with soft studio reflections, on black. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `object` `plastic` `material`
- **product-turntable** (block · 6s, 1920x1080): A product turns a full revolution on a studio plinth in a seamless loop. Drop in a GLB or glTF model, or keep the built-in drink can with your own label. · `3d-object` `three-js` `webgl` `product` `turntable`
- **rack-focus** (block · 6s, 1920x1080): A focus pull with real aperture bokeh: the focal plane travels from a near subject to a far one, so one resolves as the other blows into hard-edged polygon discs that… · `webgl` `shader` `camera` `depth` `cinematic`
- **ripples** (block · 2s, 1920x1080): Concentric rings ripple outward from the centre, white on black. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `background` `texture` `rings`
- **spiral** (block · 2s, 1920x1080): A bold black and white spiral turns in the frame. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `background` `pattern` `spiral`
- **stripes** (block · 2s, 1920x1080): Bold black and white diagonal stripes slide across the frame. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `background` `pattern` `stripes`
- **swirl** (block · 2s, 1920x1080): Orange and blue color fields swirl and flow into each other across the whole frame. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `background` `gradient` `flow`
- **thin-film** (block · 2s, 1920x1080): An orb's rim shimmers with soap-bubble iridescence on black. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `object` `iridescent` `bubble`
- **voronoi** (block · 2s, 1920x1080): Magenta cells with glowing blue centres shift and reshape across the frame. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `background` `pattern` `cells`
- **water** (block · 2s, 1920x1080): A sphere of wind-rippled water reflecting a blue sky, on black. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `orb` `water` `material`
- **waveform** (block · 2s, 1920x1080): Equalizer bars in a blue to pink gradient pulse across the middle of the frame, like an audio visualizer. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `audio` `music` `visualizer`
- **worley-noise** (block · 2s, 1920x1080): A field of drifting cells, light at their centres and dark at their edges. A WebGPU shader from the Shaders library (shaders.com, MIT). · `webgpu` `webgpu-shader` `background` `texture` `noise`
- **yt-lcd-background** (block · 10s, 1920x1080): Textured paper board: scanlines with slow drift, optional pixel grid, static grain, and display text with a blur-focus entrance and chromatic-fringe title · `background` `texture` `creator`
- **ascii-render-pass** (component): A slotted scene renders as live ASCII: a canvas samples the source's luminance grid (rasterized once at mount) and draws glyphs from a density ramp charset; resolution… · `experiment` `texture` `ascii` `quantize`
- **aurora-drift** (component): Three soft accent-derived aurora fields drift in an exact ambient loop over a deep base and faint vignette. · `background` `aurora` `gradient` `ambient` `loopable`
- **beat-pulse-background** (component): An accent-derived backdrop pulses its glow intensity and saturation on a deterministic, supplied beat grid. · `background` `beat` `pulse` `rhythmic` `reactive`
- **dynamic-grid** (component): A responsive animated grid background driven by CSS variables for SaaS, code, and data scenes · `video-primitive` `background` `grid` `ui`
- **ink-bleed-reveal** (component): Liquid ink blooms through paper under a gooey blur-plus-threshold filter, merges, then contracts as a crisp slotted mark resolves beneath it, with static seeded paper… · `texture` `reveal` `gooey` `svg-filter` `experiment`
- **path-traced-3d** (example · 6s, 1920x1080): Three.js scene with a fast raster preview and an opt-in path-traced export · `3d` `three-js` `path-tracing` `webgl`
- **three-orbiting-cards** (component): A Three.js-powered orbit scene driven by a paused GSAP timeline for deterministic renders. · `video-primitive` `three-js` `webgl`

<a id="type"></a>
## Typography, titles and text effects

- **apple-money-count** (block · 5s, 1920x1080): Apple-style finance counter that counts from $0 to $10,000, flashes green, and bursts money icons with sound. · `finance` `kinetic` `youtube` `sfx`
- **canopy-part-title** (block · 12s, 1920x1080): Leaves sweep through the frame and part to reveal the headline. · `3d-motion` `title-card` `leaves` `organic` `depth-of-field`
- **carousel-text-circle-1** (block · 5s, 1920x1080): A headline mask-reveals word by word while a circle carousel converges from off-frame and threads the line, collapses to centre, hard-cuts to a second line that arrives… · `carousel` `title-card` `kinetic-text` `images` `circle`
- **carousel-text-circle-2** (block · 5s, 1920x1080): A headline mask-reveals word by word while a circle carousel converges from off-frame and threads the line, collapses to centre, hard-cuts to a second line that arrives… · `carousel` `title-card` `kinetic-text` `images` `circle`
- **carousel-text-circle-3** (block · 5s, 1920x1080): A headline mask-reveals word by word while a circle carousel converges from off-frame and threads the line, collapses to centre, hard-cuts to a second line that arrives… · `carousel` `title-card` `kinetic-text` `images` `circle`
- **carousel-text-circle-4** (block · 5s, 1920x1080): A headline mask-reveals word by word while a circle carousel converges from off-frame and threads the line, collapses to centre, hard-cuts to a second line that arrives… · `carousel` `title-card` `kinetic-text` `images` `circle`
- **carousel-text-circle-5** (block · 5s, 1920x1080): A headline mask-reveals word by word while a circle carousel converges from off-frame and threads the line, collapses to centre, hard-cuts to a second line that arrives… · `carousel` `title-card` `kinetic-text` `images` `circle`
- **glass-shard-title** (block · 12.16s, 1920x1080): Glass shards fly in through fog and tile themselves into the headline. · `3d-motion` `title-card` `glass` `voronoi` `shards`
- **hw-frame** (block · 8s, 1920x1080): Media in a hand-drawn border with corner doodles and a handwritten caption; the unit tilts slightly and boils (images inside the block; keep live footage in the host) · `handwritten` `frame` `media`
- **hw-path-text** (block · 6s, 1920x1080): Handwriting flowing along any SVG path with a per-character reveal; the path is the only geometry input · `handwritten` `typography` `path` `overlay`
- **hw-pipeline** (block · 7s, 1920x1080): Wobbled boxes with handwritten labels joined by curved connectors, drawing on in sequence from a node list · `handwritten` `diagram` `data-viz` `overlay`
- **hw-text-cloud** (block · 6s, 1920x1080): Hand-drawn speech bubble with a positionable tail: outline draws on, paper fill fades in, handwritten text types per character; boils · `handwritten` `speech-bubble` `overlay`
- **hw-title** (block · 6s, 1920x1080): Handwritten display text with a scalar-driven word-by-word highlight sweep and a seeded squiggle underline sized to the text; boils · `handwritten` `typography` `title-card` `overlay`
- **hw-write-title** (block · 6s, 1920x1080): True glyph write-on: filled Caveat letterforms revealed by baked per-glyph centerline strokes traced in real stroke order with a curvature-adaptive pen-velocity ease… · `handwritten` `typography` `title-card` `write-on` `overlay`
- **logo-outro** (block · 6s, 1920x1080): Cinematic logo reveal with piece-by-piece assembly, glow bloom, tagline fade-in, and URL pill · `branding` `outro` `logo`
- **north-korea-locked-down** (block · 7s, 1920x1080): Realistic map zoom into North Korea with a red scribble circle, locked-down pop-up label, and reddish editorial wash. · `map` `annotation` `youtube` `kinetic`
- **split-flap-board** (block · 3.5s, 1920x1080): Solari-style departure board: every cell walks its drum forward through the intervening characters of a fixed alphabet until it lands on its target, so the text… · `text` `kinetic` `mechanical` `split-flap` `solari`
- **weight-wave** (block · 6s, 1920x1080): A crest of thickness travels along a headline: each character swells from light to black and leans forward as the wave passes, driven by the wght and slnt variable-font… · `typography` `kinetic-type` `title` `variable-font` `text`
- **yt-logo-intro** (block · 6s, 1920x1080): Logo stamp pops on a lined board, a kicker line gives way to the title with an accent arrow chip; seeded line distortion · `logo` `intro` `creator`
- **ascii-trail-reveal** (component): An authored S-curve sweeps through a deterministic ASCII grid, flipping cells away to reveal a labeled panel. · `intro` `reveal` `ascii` `trail` `grid`
- **blur-out-up** (component): Words arrive clean and depart upward with increasing blur for airy exits. · `typography`
- **bottom-up-letters** (component): Splits text into letters and reveals each glyph from below with deterministic staggered timing · `text` `letters` `reveal`
- **caret-swap** (component): A gradient caret expands over one phrase, collapses to the left, then types its replacement with a blinking caret. · `text-effects` `typography` `swap` `typewriter` `remocn-port`
- **char-slam-explode** (component): Headline glyphs hold in a deterministic scatter, then reassemble with an overshooting slam and a three-frame landing shake. · `typography` `text-treatment` `scatter` `slam` `impact`
- **cursor-text-select** (component): An arrow turns into an I-beam over a document, drags a selection across a phrase character by character, raises a format toolbar, turns back into an arrow and clicks… · `cursor` `text` `selection` `editor` `toolbar`
- **facet-morph** (component): A faceted low-poly mass of 36 triangles continuously reshapes between three authored silhouettes (blob, mark, badge) with per-facet flat shading that recomputes as the… · `intro` `morph` `low-poly` `svg`
- **focus-blur-resolve** (component): A premium focus pull from heavy blur to crisp text, then a soft blur-out exit. · `typography`
- **headline-slam** (component): A heavyweight headline scales down into frame, lands with a deterministic three-frame shake, holds with subtle drift, and whips upward on exit. · `typography` `headline` `slam` `impact` `exit`
- **hw-arrow** (component): Wobbled draw-on arrow with straight, gentle, and swoop curve poses, a four-way stroke texture matrix (plain/soft/sharp/spray), and a travel-aligned head-arrival stretch… · `handwritten` `annotation` `arrow` `overlay`
- **hw-box-label** (component): Wobbled rounded rectangle draws on — across the authored stroke matrix (plain/soft/sharp/spray) — or drops in and lands with a volume-true contact squash and bouncy… · `handwritten` `annotation` `overlay`
- **hw-callout-circle** (component): Wobbled ellipse draws around a target with optional scribble fill and curved connector; the handwritten label pops in WITH momentum and the drawn shapes absorb the… · `handwritten` `annotation` `callout` `overlay`
- **hw-underline** (component): Hand-drawn squiggle underline, double-pass strikethrough, and bracket marks that draw on · `handwritten` `annotation` `text-treatment`
- **inline-highlight** (component): A clean marker-style inline highlight that animates behind text using a CSS scale variable · `text` `highlight` `caption`
- **kinetic-center-build** (component): Words enter from the right and push the growing phrase left until the final line locks centered. · `text-effects` `kinetic-type` `reveal` `remocn-port`
- **kinetic-type-swap** (component): A held sentence keeps its fixed text in place while one widest-word masked slot rolls through alternatives and settles on the final option. · `text-effects` `kinetic-type` `word-swap` `reveal`
- **line-by-line-slide** (component): Each line enters from the left with staggered slide and exits to the right. · `typography`
- **line-swap** (component): A masked full-line beat replacement: line A holds center then exits up through an overflow-hidden mask as line B enters bottom-up on the same beat, with an optional… · `text-effects` `swap` `beat`
- **locked-nucleus-orbit** (component): A fixed center nucleus anchors deterministic satellite orbits that settle into a composed lockup. · `intro` `reveal` `orbit` `lockup`
- **logo-brand-close** (component): A display-scale wordmark cascades letter by letter into a centered lockup, the accent brand period lands last, an optional tagline and wide-tracked mono URL settle… · `typography` `brand` `logo` `end-card` `close`
- **logo-sting** (component): A wordmark slams into its final scale, fires one accent ring and one white impact frame, then holds completely still. · `brand` `logo` `sting` `impact` `reveal`
- **marker-checklist-card** (component): A hand-lettered paper card: marker headline with an underline and a drawn ellipse around one word, then three checklist rows whose checks draw themselves on -… · `handwritten` `checklist` `paper` `marker`
- **marker-highlight** (component): Display text settles in, then one hand-drawn marker stroke (highlight, circle, underline, or scribble) draws over the emphasized word on cue. · `typography` `emphasis` `marker`
- **matrix-decode** (component): Random scramble resolves left-to-right into the target text. · `typography`
- **mk-emphasis-type** (component): Oversized low-contrast background word drifting slowly behind the subject — typography as texture · `typography` `text-treatment` `minimal`
- **morph-text** (component): Gooey text morph — cycles through an editable word list using SVG threshold + GSAP-driven blur for a fluid, satisfying transition effect · `text` `text-effect` `typography` `morph` `gooey`
- **per-word-crossfade** (component): Words gently fade into place with a short vertical drift for calm keynote rhythm. · `typography`
- **per-word-rise** (component): Words or characters rise into place in a controlled blur-to-sharp cascade, settle softly on landing, and hold still until the cut (optional fade or up exit). · `text-effects` `typography` `stagger` `reveal`
- **perspective-marquee** (component): A 3D tilted marquee with depth feel as items roll toward the horizon. · `typography`
- **scramble-reveal** (component): A deterministic hacker-style text reveal that cycles fixed glyph rows and locks the target string from left to right. · `text-effects` `scramble` `reveal`
- **shared-axis-y** (component): Per-word vertical shared-axis transition for sharp editorial swaps. · `typography`
- **shared-axis-z** (component): Scale-based shared-axis transition for focus shifts and context depth. · `typography`
- **slot-machine-roll** (component): A vertical reel scrolls characters from one value to another. · `video-primitive` `typography`
- **soft-blur-in** (component): A soft opacity, blur, and lift reveal for headlines, captions, and product UI callouts · `text` `reveal` `blur`
- **staggered-fade-up** (component): Words fade in and slide up one after another with configurable delay. · `video-primitive` `typography`
- **strikethrough-replace** (component): Draw a strike line across old text, then reveal the replacement. · `typography`
- **svg-stroke-trace** (component): An authored SVG path draws from its measured length, holds with subtle drift, and optionally fills when the path is closed. · `intro` `reveal` `svg` `stroke` `line-draw`
- **text-shimmer** (component): A static headline receives one clean specular gradient sweep through its glyphs, then returns to its ordinary text color. · `text-effects` `shimmer` `specular` `emphasis`
- **ticker-takeover** (component): A mono ticker rolls through options, locks on a final word with an accent flash, and promotes it into a full-frame headline. · `typography` `ticker` `slot-machine` `headline` `reveal`
- **titlecard-calm** (component): A restrained title card where a mono kicker and generous grotesque headline fade upward, drift almost imperceptibly, and exit cleanly. · `typography` `title-card` `calm` `orient`
- **titlecard-lockup** (component): The calm breather titlecard: an optional mono kicker fades up, the wordmark settles dead-center with one restrained move, a hairline rule draws left to right, a mono… · `typography` `title-card` `lockup` `breather` `orient`
- **top-down-letters** (component): Letters descend from above in a pronounced staircase with zero blur. · `video-primitive` `typography`
- **tracking-in** (component): A precise letter-spacing reveal for premium headings and interface labels · `text` `reveal` `typography`
- **typewriter** (component): Character-by-character text reveal with a deterministic blinking cursor. · `video-primitive` `typography`
- **variable-axis-type** (component): A locked one-line headline whose weight or width axis morphs into a decisive emphasis beat. · `typography` `variable-font` `kinetic-type` `axis` `emphasize`
- **vox-annotate** (component): The Vox-style annotate gesture: a keyword in a held sentence gets a hand-drawn marker while a thin connector draws up to a mono callout label, all as one choreographed… · `typography` `annotation` `marker`
- **whiteboard-ink** (component): A whiteboard sketch draws one measured stroke at a time while a pen nib follows the active tip. Preset sketches (bulb, flow, rocket) or your own multi-stroke SVG paths… · `intro` `reveal` `svg` `whiteboard` `line-draw`
- **wordmark-tiles** (component): A wordmark resolves from deterministic color noise into correctly cropped glyph tiles through a spatially modulated GSAP wave. · `typography` `wordmark` `tiles` `raster` `reveal`

<a id="3d"></a>
## 3D, camera, depth and parallax

- **app-showcase** (block · 5.5s, 1920x1080): Fitness app product showcase with three floating smartphone screens · `app` `3d`
- **camcorder-hud** (block · 4s, 1920x1080): Responsive REC, battery, editable date placeholder, and timeline-driven counter overlay for creator-camera and camcorder treatments · `camcorder` `camera` `recording` `hud` `overlay`
- **camera-dolly-zoom** (block · 4s, 1920x1080): Camera tracks toward or away from the subject while the field of view changes the opposite way, so the subject holds its frame size while the background collapses… · `camera` `depth` `3d` `cinematic`
- **carousel-orbit-1** (block · 6s, 1920x1080): Image cards on a spinning 3D Fibonacci sphere, billboarded to the camera, sized by camera distance (Orbit style 1); 24 image slots. · `carousel` `gallery` `images` `orbit` `3d`
- **carousel-orbit-2** (block · 6s, 1920x1080): Image cards on a spinning 3D Fibonacci sphere, billboarded to the camera, sized by camera distance (Orbit style 2); 24 image slots. · `carousel` `gallery` `images` `orbit` `3d`
- **carousel-orbit-3** (block · 6s, 1920x1080): Image cards on a spinning 3D Fibonacci sphere, billboarded to the camera, sized by camera distance (Orbit style 3); 24 image slots. · `carousel` `gallery` `images` `orbit` `3d`
- **carousel-orbit-4** (block · 6s, 1920x1080): Image cards on a spinning 3D Fibonacci sphere, billboarded to the camera, sized by camera distance (Orbit style 4); 24 image slots. · `carousel` `gallery` `images` `orbit` `3d`
- **carousel-orbit-5** (block · 6s, 1920x1080): Image cards on a spinning 3D Fibonacci sphere, billboarded to the camera, sized by camera distance (Orbit style 5); 24 image slots. · `carousel` `gallery` `images` `orbit` `3d`
- **carousel-vision-1** (block · 6s, 1920x1080): A ring of large image cards tilted into a row under a 3D camera, each card turning toward the centre (Vision style 1); 12 image slots. · `carousel` `gallery` `images` `vision` `3d`
- **carousel-vision-2** (block · 6s, 1920x1080): A ring of large image cards tilted into a row under a 3D camera, each card turning toward the centre (Vision style 2); 12 image slots. · `carousel` `gallery` `images` `vision` `3d`
- **carousel-vision-3** (block · 6s, 1920x1080): A ring of large image cards tilted into a row under a 3D camera, each card turning toward the centre (Vision style 3); 12 image slots. · `carousel` `gallery` `images` `vision` `3d`
- **carousel-vision-4** (block · 6s, 1920x1080): A ring of large image cards tilted into a row under a 3D camera, each card turning toward the centre (Vision style 4); 12 image slots. · `carousel` `gallery` `images` `vision` `3d`
- **carousel-vision-5** (block · 6s, 1920x1080): A ring of large image cards tilted into a row under a 3D camera, each card turning toward the centre (Vision style 5); 12 image slots. · `carousel` `gallery` `images` `vision` `3d`
- **cuboid-carousel** (block · 6.67s, 1920x1080): A chain of bevelled cuboids rides a travelling wave as a content carousel. · `3d-motion` `carousel` `cards` `travelling-wave` `pbr`
- **macos-tahoe-liquid-glass** (block · 15s, 1920x1080): 3D MacBook with a macOS Tahoe-style desktop, glass menu bar, Finder window, dock, and cinematic device camera move. · `html-in-canvas` `3d` `macos` `tahoe` `gltf`
- **orbit-card** (block · 10s, 1920x1080): A single feature card orbits a dot sphere on approved Blender camera motion. · `3d-motion` `cards` `feature-reveal` `dots` `orbit`
- **ui-3d-reveal** (block · 13s, 1920x1080): Perspective 3D reveal animation for UI elements · `3d` `reveal`
- **camera-scan-gate** (component): A camera and QR recognition moment with a viewfinder sweep, bracket lock, confirmation pulse, and verified next beat. · `prop` `ui-props` `camera` `qr` `scan`
- **cursor-zoom-follow** (component): Screen-recording auto-zoom: the camera pushes in toward each upcoming click, trails the cursor on a smooth spring, marks every click with a press and a ring, then eases… · `cursor` `camera` `zoom` `screen-recording` `click`
- **drift-hold** (component): A centered content card stays subtly alive through loop-exact rotation, scale breathing, and a slow light sweep. · `camera` `ambient` `drift` `hold` `loopable`
- **focus-rack** (component): Focus shifts once between two cards at different apparent depths through synchronized blur, dimming, scale, and parallax. · `camera` `focus` `focus-rack` `depth` `parallax`
- **pan-stations** (component): A lateral camera move across a continuous row of labeled feature stations, with a steady dwell at each stop before the next pan. · `camera` `pan` `stations` `features` `exhibit`
- **pull-back-reveal** (component): A tight stat detail holds, then one decelerating camera pull-back reveals the headline and supporting cards that recontextualize it. · `camera` `pull-back` `reveal` `recontextualize`
- **push-in** (component): A centered headline gains focus through one slow, continuous camera push and a gentle fade out. · `camera` `push-in` `focus` `emphasize` `holdable`
- **scroll-camera-story** (component): A compressed forced-scroll cinematic pass: a tall scene of slotted sections travels past the camera top to bottom, depth layers parallax at different rates, each… · `camera` `scroll` `parallax` `story` `sections`
- **ui-focus-zoom** (component): A full app surface establishes with one settle, then the camera zooms and pans to an anchored region on its cue and holds the zoomed state, with an optional soft focus… · `camera` `product-demo` `zoom` `focus` `pan`

<a id="ui"></a>
## Product UI, cursors, chat and social mock-ups

- **ai-answer-rank** (block · 9s, 1080x1080): Is your brand in the AI answer? A question types into a chat card, the assistant answers with a ranked list of three picks, then re-ranks: the promoted brand slides… · `mock-ui` `ai` `chat` `ranking` `list`
- **ai-chat-reveal** (block · 19.3333s, 1080x1920): A question is typed on a rising keyboard, sent, and answered by an AI that streams its reply word by word on a measured token rhythm - thinking dot, uneven bursts,… · `mock-ui` `ai` `chat` `vertical` `ad-template`
- **chatgpt-exchange** (block · 14.9s, 1080x1920): A portrait ChatGPT-style exchange types and sends a prompt, streams an answer, assembles a comparison table, and scrolls back through the result · `mock-ui` `ai` `chat` `vertical` `ad-template`
- **claude-exchange** (block · 21.4s, 1080x1920): A portrait Claude-style exchange types a prompt, works through search and reasoning steps, then streams a detailed answer with citations and actions · `mock-ui` `ai` `chat` `vertical` `ad-template`
- **freeze-frame-dressing** (block · 4s, 1920x1080): Timeline-driven paper, tape, and flash dressing for a freeze-frame or background-removed subject · `freeze-frame` `cutout` `scrapbook` `paper` `social`
- **instagram-follow** (block · 4.5s, 1080x1920): Animated Instagram follow overlay with profile card and follow button · `social` `overlay` `instagram`
- **macos-notification** (block · 5s, 1920x1080): Animated macOS-style notification banner with app icon and message · `social` `overlay` `notification`
- **message-thread-reveal** (block · 25.7667s, 1080x1920): A full text conversation plays out on a phone - bubbles popping in, typing indicators, a shared link card, emoji, delivered receipts - with the whole thread scrolling… · `mock-ui` `chat` `vertical` `ad-template`
- **notes-reveal** (block · 24.85s, 1080x1920): A personal note is typed character by character in a notes app - caret riding every letter, the page scrolling up on measured settle curves as each line lands - then… · `mock-ui` `notes` `typing` `vertical` `ad-template`
- **notification-cascade** (block · 14s, 1080x1920): Phone notifications land one after another and stack up the screen, each banner pushing the pile down as it arrives, before the whole stack lifts away into a closing card · `mock-ui` `notification` `vertical` `ad-template`
- **reddit-post** (block · 5s, 1920x1080): Animated Reddit post card overlay with upvotes and comments · `social` `overlay` `reddit`
- **share-sheet-carousel** (block · 7.2333s, 1080x1920): A share sheet springs up from the bottom of the phone and cycles previews inside its card on a fast cut rhythm while the blurred ground swaps behind it, ending on an… · `mock-ui` `share-sheet` `vertical` `ad-template`
- **slack-notification-ad** (block · 12s, 1080x1920): A portrait lock screen fills with escalating Slack video requests before HeyGen delivers the payoff · `mock-ui` `notification` `vertical` `ad-template`
- **spotify-card** (block · 5s, 1080x1920): Animated Spotify now-playing card with album art and progress bar · `social` `overlay` `spotify`
- **thread-message-stack** (block · 8s, 1920x1080): A source-owned editable conversation stack with arbitrary incoming and outgoing messages · `social` `conversation` `messages`
- **tiktok-follow** (block · 4.5s, 1080x1920): Animated TikTok follow overlay with profile card and follow button · `social` `overlay` `tiktok`
- **vpn-youtube-spot** (block · 7s, 1920x1080): Snappy Apple-style YouTube insert showing a phone finding and installing a friendly VPN app with sound effects. · `app` `youtube` `sfx`
- **x-post** (block · 5s, 1920x1080): Animated X/Twitter post card overlay with engagement metrics · `social` `overlay` `twitter`
- **yt-comment-card** (block · 8s, 1920x1080): Social comments typing on over footage: avatar pop, username and time, per-character typewriter, likes row; image avatars or initials chips · `social` `comments` `creator` `overlay`
- **yt-lower-third** (block · 4.5s, 1920x1080): Animated YouTube subscribe lower third with avatar and channel info · `social` `overlay` `youtube`
- **agent-cursor** (component): An AI agent operating a UI: a cursor with an accent name label that types out each step, clicks each target with a small ring, and ends on a check. · `cursor` `agent` `ai` `status` `click`
- **browser-device-stage** (component): A generic app surface in token-native device chrome (browser, window, or phone). The screen is a slot for caller img/video/HTML with a token-styled skeleton default;… · `stage` `product-demo` `device` `browser` `phone`
- **chat-message** (component): One message arrives on the measured entry - scale 0.75, 0.12s, growing from its sender's corner. The type is an enum switched like marker-highlight's style: a received… · `video-primitive` `chat` `mock-ui` `message`
- **chat-thread** (component): The measured conversation as one mountable scene at full fidelity: status bar, back badge, avatar and name pill, bubbles with real iMessage tails, a Delivered receipt,… · `chat` `mock-ui` `conversation` `vertical`
- **code-terminal-run** (component): A token-chrome terminal panel runs one command: the prompt line types deterministically behind an integer-cycle caret, executes after a beat, and output lines print one… · `product-demo` `terminal` `typing`
- **cta-close** (component): A display-scale action line lands per word and fills the frame with air, one generous CTA capsule pops beneath it with a single overshoot, and the finished close holds… · `ui-props` `cta` `end-card` `close` `ask`
- **cta-lockup** (component): A canonical closing lockup that reveals an action line, pops in an accent CTA capsule, settles supporting microcopy, and holds with confidence. · `ui-props` `cta` `end-card` `lockup` `ask`
- **cursor-annotate** (component): A marker pen glides onto the frame and hand-draws a loose loop, an underline, or an arrow around a region, the ink laid exactly under its nib, then lifts and leaves. · `cursor` `pen` `annotation` `draw-on` `highlight`
- **cursor-context-menu** (component): A cursor right-clicks a file, a context menu blooms from its tip, the hover highlight tracks the item under it, and the chosen action plays out: duplicate, rename, move… · `cursor` `menu` `right-click` `desktop` `files`
- **cursor-drag-drop** (component): A cursor grabs a task card, lifts and tilts it into its motion, carries it in lockstep to an empty column, drops it with a small settle, and the list closes the gap… · `cursor` `drag` `drop` `kanban` `product-demo`
- **cursor-glyph-trail** (component): A tutorial cursor path: on a settings screen the arrow clicks through three steps, leaving a dotted trail spaced evenly by distance and a numbered marker at each click;… · `cursor` `demonstrate` `trail` `tutorial` `steps`
- **cursor-marquee-select** (component): A cursor drags a selection rectangle across a photo grid; each tile rings and pops a check the frame the rectangle touches it, while a pill counts the selection up. · `cursor` `select` `marquee` `grid` `product-demo`
- **device-frame-stage** (component): A phone or tablet mockup staged as a physical scene prop with a screen slot for arbitrary reconstructed UI, rising onto the stage, settling, and holding an idle float · `prop` `device` `mobile` `tablet` `ui-props`
- **gesture-tap** (component): A contact circle taps a mobile pill button, releases it into a new labeled accent state, and lifts away. · `gesture` `tap` `interaction` `ui-props`
- **icon-morph-beat** (component): An icon morphs between authored state silhouettes, shifts to an accent color, and marks completion with one restrained pulse. · `product-demo` `icon` `morph` `state-change` `completion`
- **magnetic-cursor** (component): A soft dot pointer glides across an editor toolbar, is pulled into each button and morphs into its rounded hover plate while the icon leans toward it, presses one, and… · `cursor` `pointer` `hover` `morph` `toolbar`
- **multiplayer-cursors** (component): Labeled collaborator cursors with token-derived colors and soft glows drift from spread positions into a shared center zone, proving live multiplayer presence. · `cursor` `pointer` `multiplayer` `collaboration` `presence`
- **native-notification-pop** (component): One system-faithful notification banner (iOS or macOS) drops in over any scene on an accurate interruptible spring: fast arrival, soft overshoot, settled mass, backdrop… · `product-demo` `overlay` `notification` `spring`
- **notes-typing** (component): The notes-app confession as a mountable scene: a bold title, then body lines typed character by character on the measured human keystroke rhythm, the caret riding every… · `notes` `typing` `mock-ui` `vertical`
- **notification-pileup** (component): Mobile notification cards arrive faster and faster, each new alert pushing the existing stack downward into a dense, anxious tower. · `notification` `mobile` `ui-props` `overload` `pileup`
- **notification-stack** (component): 1 to 5 token notification cards slide-settle into a vertical stack on cues, newest on top; one card grows slightly and brightens as the focus while the rest dim by… · `product-demo` `notification` `stack` `stagger`
- **offset-path-traveler** (component): A slotted traveler follows an authored path with tangent rotation, curved entry, and curved exit. · `product-demo` `path` `traveler` `auto-rotate`
- **oversized-cursor** (component): The look-here pointer for a video: the macOS arrow at 3.5x its normal size lands its tip on one control, clicks it on, settles just below it so the result stays in… · `cursor` `actor` `pointer` `interaction`
- **press-ripple** (component): A cursor decel-arrives from off-stage, lands slightly off-center on a caller-positioned target, compresses with it in lockstep, releases with two small click rings… · `cursor` `product-demo` `press` `ripple` `payoff`
- **pull-to-refresh** (component): A mobile list pulls through nonlinear rubber-band resistance, arms at a threshold, commits to a bounded loading indicator, then snaps exactly back to rest. · `pointer` `pointers` `mobile` `gesture` `interaction`
- **screen-flow-carousel** (component): Two to five app screens ride a horizontal rail: one primary at center, neighbors receded, advancing on cues with a velocity-matched throw and a smooth long-tail catch… · `product-demo` `feature-tour` `carousel` `rail` `slot`
- **segmentation-flood** (component): Machine-vision read of a slotted subject: translucent accent segmentation masks flood on in quantized scanline steps, each region gets a thin bracket and mono label… · `product-demo` `ai` `hud` `canvas` `experiment`
- **sheet-spring-up** (component): A bottom sheet rushes up from below the frame on a real spring sampled frame by frame from reference footage, overshooting its resting place and settling back without… · `video-primitive` `sheet` `spring` `mock-ui` `overlay`
- **spring-stack-shuffle** (component): A stack of 3 to 5 slotted cards reshuffles on cues: the back card throws over the top and lands at the front with real mass, the rest compress and resettle; cues that… · `product-demo` `physics` `stack` `interruptible-spring`
- **state-chip-rail** (component): A rail of mono status chips advances a seek-safe data-state snap machine on a cue schedule: active chip ink on surface, done chips dim, pending chips hollow, optional… · `product-demo` `state-machine` `status` `chips` `rail`
- **sticky-mock-swap** (component): A pinned product mock cross-fades through accent-tinted feature states while matching captions rise, hold, and exit beside it. · `product-demo` `sticky` `mock` `crossfade` `feature-tour`
- **store-badge-lockup** (component): Settles a short headline above equal-size App Store and Google Play badges as a token-driven mobile end-card call to action. · `prop` `ui-props` `mobile` `store-badges` `cta`
- **streaming-text** (component): Words arrive the way an AI answer streams - in uneven bursts on a measured token rhythm, each word landing grey and inking to full colour - rather than the even tick of… · `video-primitive` `text-effect` `ai` `chat`
- **telemetry-hud** (component): Quiet mono debug-HUD readouts frame a slotted subject: corner brackets draw on, label:value lines tick their values on cues, one readout emphasized in accent. The… · `product-demo` `hud` `telemetry`
- **testimonial-card** (component): Reveals a customer quote at reading pace, then settles its avatar, author name, and handle beneath as a clean proof beat. · `prop` `ui-props` `testimonial` `social-proof` `quote`
- **toggle-flip** (component): An oversized UI toggle switch that flips with real physicality: thumb overshoot, track color crossfade, and a soft press-compress before release. The reference prop of… · `prop` `ui-props` `toggle` `interaction` `reference-prop`
- **touch-indicator** (component): A translucent contact-circle gesture actor for mobile UI scenes: it touches the glass on the frame the host target responds, then lifts. Tap or swipe, picked by variable. · `cursor` `mobile` `gesture` `touch` `pointer`
- **tracing-beam** (component): A glowing dash follows one SVG path through three UI elements, lifting and brightening each element in sequence. · `product-demo` `attention` `beam` `path` `spotlight`
- **typed-prompt** (component): A prompt line types itself in chunked human cadence behind a deterministic blinking caret, with optional backspace-and-retype correction of the final word. · `product-demo` `typing` `prompt`
- **typing-indicator** (component): The three-dot chat bubble that says someone is writing: it pops in at the thread's edge exactly as messaging apps do, holds while the reply is coming, and vanishes when… · `video-primitive` `chat` `mock-ui` `overlay`
- **vector-editor-rig** (component): A dark design-tool app chrome with a live vector pen path, sequential anchor points, bezier handles, a selection frame, and theme-driven blue accents. · `prop` `ui-props` `demonstrate` `vector` `design-tool`

<a id="data"></a>
## Data, charts and maps

- **bar-chart-race** (block · 12s, 1920x1080): Ranked bars grow and overtake each other as a time series advances, with the axis rescaling as values climb and the accent handing over to whoever leads · `data` `chart` `statistics` `ranking`
- **data-chart** (block · 15s, 1920x1080): Animated bar + line chart with staggered reveal, NYT-style typography, and value labels · `data` `chart` `statistics`
- **mk-line-graph** (block · 7s, 1920x1080): One or two SVG series draw on with dots popping and value labels riding the draw front; dim baseline axis, x-labels, color-dot legend · `data-viz` `chart` `graph` `minimal`
- **nyc-paris-flight** (block · 6s, 1920x1080): Apple-style realistic map animation with a plane flying from New York to Paris, marker circle, landing pop, and sound effects. · `travel` `map` `youtube` `sfx`
- **oscilloscope-trace** (block · 6s, 1920x1080): CRT oscilloscope beam sweeping a waveform across a 10x8 graticule, with closed-form phosphor persistence: the tail decays as exp(-age/tau) and brightens where the beam… · `instrument` `data` `retro`
- **spain-map** (block · 12s, 1920x1080): Animated Spain choropleth by autonomous community with staggered reveals and gradient legend — D3 conic conformal projection · `data` `map` `geography` `spain` `europe`
- **us-map** (block · 12s, 1920x1080): Animated US choropleth map with staggered state reveals, value labels, and gradient legend — pure inline SVG with GSAP · `data` `map` `geography` `usa` `choropleth`
- **us-map-bubble** (block · 12s, 1920x1080): Animated US bubble map with proportional city markers, value callouts, and connection lines — composable with us-map · `data` `map` `geography` `usa` `bubble`
- **us-map-flow** (block · 12s, 1920x1080): Animated connection arcs between US cities over a base map — composable origin-destination flow visualization · `data` `map` `geography` `usa` `flow`
- **us-map-hex** (block · 10s, 1920x1080): Animated hexagonal tile grid map — each state as an equal-weight hex with data fill and abbreviation label · `data` `map` `geography` `usa` `hexgrid`
- **week-in-merges** (block · 16s, 1080x1350): Each author's avatar bounces across their row at a speed set by how many pull requests they merged · `data` `chart` `ranking` `leaderboard`
- **world-map** (block · 14s, 1920x1080): Animated world choropleth with country-by-country reveal, tooltip labels, and rotating globe inset — D3 Natural Earth projection · `data` `map` `geography` `world` `choropleth`
- **animated-bar-chart** (component): A compact data card with deterministic bar growth and value callouts. · `data`
- **chart-story** (component): One chart builds from data in reading order and lands the exact supplied values: staggered bars, a left-to-right line with area fill, a sweeping donut, or filling… · `proof` `stats` `chart` `bars` `line`
- **conic-progress-ring** (component): A token-driven conic progress ring whose angular fill and center count settle together from one registered percentage. · `data` `progress` `ring` `conic-gradient` `prove`
- **decline-chart** (component): A metric line draws downward as its value counts down and the ambient background darkens in lockstep. · `data` `chart` `decline` `metric` `problem`
- **logo-wall** (component): A trusted-by wall of placeholder lettermark logos that fades and scales into place with a deterministic per-cell stagger. · `data` `logos` `social-proof` `stagger` `prove`
- **number-wheel** (component): A rolling digit counter primitive for metrics, prices, counts, and scoreboards · `video-primitive` `number` `counter` `data`
- **star-rating-fill** (component): A token-driven star row whose colored layer sweeps to a rating, preserves the fractional final star, and can count the value in sync. · `data` `rating` `stars` `fractional` `fill`

<a id="code"></a>
## Code and developer

- **code-diff** (block · 6s, 1920x1080): An edit shown as a colored diff — removed lines collapse in red, added lines expand in green. · `code` `code-animation` `diff` `developer`
- **code-highlight** (block · 5s, 1920x1080): A highlight band sweeps across a target line while the surrounding context dims — draws the eye to one line. · `code` `code-animation` `highlight` `developer`
- **code-morph** (block · 7s, 1920x1080): One snippet transforms into another — tokens glide between positions, leavers fade out, enterers fade in. Shiki Magic Move re-driven as a paused GSAP timeline. · `code` `code-animation` `morph` `refactor` `developer`
- **code-scroll** (block · 6s, 1920x1080): The camera scrolls a long file to bring a target line to center and spotlights it — for walking through real modules. · `code` `code-animation` `scroll` `developer`
- **code-snippet-apple-terminal-pro** (block · 12s, 1920x1080): Apple Terminal Pro profile: black background with grey text and lime green cursor, per-character typing animation of a shell session. · `code` `developer` `terminal` `apple` `apple-terminal`
- **code-snippet-dark-2026** (block · 11s, 1920x1080): VS Code workbench with per-character typing animation in the Dark 2026 theme. Full editor chrome with activity bar, sidebar, tabs, terminal, and status bar. · `code` `developer` `vscode`
- **code-snippet-dark-modern** (block · 11s, 1920x1080): VS Code workbench with per-character typing animation in the Dark Modern theme. Full editor chrome with activity bar, sidebar, tabs, terminal, and status bar. · `code` `developer` `vscode`
- **code-typing** (block · 5s, 1920x1080): Token-streamed typing reveal with a caret that tracks the frontier — deterministic, no CSS animation. · `code` `code-animation` `typing` `developer`
- **terminal-simulator** (component): A terminal window types commands and streams log output. · `code-animation`

<a id="gallery"></a>
## Carousels, galleries and image treatments

- **carousel-circle-1** (block · 6s, 1920x1080): Image cards ride a circle with a size gradient by depth angle, sweeping in fast-slow-fast swings (Circle style 1); 12 image slots. · `carousel` `gallery` `images` `circle`
- **carousel-circle-2** (block · 6s, 1920x1080): Image cards ride a circle with a size gradient by depth angle, sweeping in fast-slow-fast swings (Circle style 2); 12 image slots. · `carousel` `gallery` `images` `circle`
- **carousel-circle-3** (block · 6s, 1920x1080): Image cards ride a circle with a size gradient by depth angle, sweeping in fast-slow-fast swings (Circle style 3); 12 image slots. · `carousel` `gallery` `images` `circle`
- **carousel-circle-4** (block · 6s, 1920x1080): Image cards ride a circle with a size gradient by depth angle, sweeping in fast-slow-fast swings (Circle style 4); 12 image slots. · `carousel` `gallery` `images` `circle`
- **carousel-circle-5** (block · 6s, 1920x1080): Image cards ride a circle with a size gradient by depth angle, sweeping in fast-slow-fast swings (Circle style 5); 12 image slots. · `carousel` `gallery` `images` `circle`
- **carousel-path-1** (block · 6s, 1920x1080): Image cards ride an open bezier path (arc, V, diagonal, wave, S-curve) with depth scaling and tangent rotation (Path style 1); 24 image slots. · `carousel` `gallery` `images` `path`
- **carousel-path-2** (block · 6s, 1920x1080): Image cards ride an open bezier path (arc, V, diagonal, wave, S-curve) with depth scaling and tangent rotation (Path style 2); 12 image slots. · `carousel` `gallery` `images` `path`
- **carousel-path-3** (block · 6s, 1920x1080): Image cards ride an open bezier path (arc, V, diagonal, wave, S-curve) with depth scaling and tangent rotation (Path style 3); 12 image slots. · `carousel` `gallery` `images` `path`
- **carousel-path-4** (block · 6s, 1920x1080): Image cards ride an open bezier path (arc, V, diagonal, wave, S-curve) with depth scaling and tangent rotation (Path style 4); 24 image slots. · `carousel` `gallery` `images` `path`
- **carousel-path-5** (block · 6s, 1920x1080): Image cards ride an open bezier path (arc, V, diagonal, wave, S-curve) with depth scaling and tangent rotation (Path style 5); 24 image slots. · `carousel` `gallery` `images` `path`

<a id="overlay"></a>
## Overlays, annotation and highlights

- **yt-circle-pointer** (component): Draw-on annotation ellipse around a target plus a countdown chip that pulses each tick · `annotation` `countdown` `overlay`

<a id="other"></a>
## Other motion primitives and showcases

- **blue-sweater-intro-video** (block · 12s, 1920x1080): Warm AI creator intro sequence that resolves into an X follow card for @_blue_sweater_. · `ai` `creator` `sfx`
- **flowchart** (block · 12s, 1920x1080): Animated decision tree with SVG connectors, sticky-note nodes, cursor interaction, and typing correction · `diagram` `flowchart` `interactive`
- **flowchart-vertical** (block · 12s, 1440x2560): Portrait animated decision tree with SVG connectors, sticky-note nodes, cursor interaction, and typing correction · `diagram` `flowchart` `interactive` `portrait`
- **heygen-avatar-promo-card** (block · 10s, 1080x1920): A portrait HeyGen offer card pairs a moving avatar mosaic with bold promotional typography and a branded callout · `avatar` `promotion` `vertical`
- **lottie-character-walk** (block · 7.5s, 1920x1080): A jointed flat character walks in on planted feet, stops and points at a card; the body acting is a Lottie file and the stage is GSAP. · `character` `character-animation` `mascot` `walk-cycle` `gesture`
- **mk-placeholder-grid** (block · 8s, 1920x1080): N-up rounded-corner media grid (2-up, 3-up, 4-up, 3x2, hero plus two): per-cell inside-scale framing, staggered box-in entrance, slow settle · `placeholder` `media` `grid` `minimal`
- **mk-progress-stat** (block · 7s, 1920x1080): Big-numeral statistic with count-up, label, thin progress track filling to value/max, and caption; light and dark schemes · `data-viz` `stat` `minimal`
- **mk-specs-list** (block · 8s, 1920x1080): Left-aligned specs/traits checklist over footage or a board: rows slide in staggered with an accent underline sweep; light and dark schemes · `data-viz` `list` `minimal` `professional`
- **yt-vertical-fill** (block · 8s, 1920x1080): Portrait media filling a widescreen frame via blurred-scale, mirror, or copy side fills; grid texture and foreground contrast lift (images inside the block; keep live… · `placeholder` `vertical` `media`
- **arc-motion-path** (component): A GSAP MotionPath primitive that flies a callout along a curved arc with autorotation. · `video-primitive` `motionpath` `gsap-plugin`
- **beat-timeline** (component): A paused master-timeline orchestration spine that pins titled beat rows to evenly spaced named labels. Each row enters on its label, holds with the sequence, then exits… · `orchestration` `transitions` `sequencing` `bridge` `timeline`
- **blur-in** (component): An Operator Black word-level content reveal that resolves its own text from controlled blur · `video-primitive` `blur-in` `text-effect`
- **camera-rig-depth-stack** (component): A 3D camera-rig-style card stack with depth, parallax, and focus shift. · `advanced-motion`
- **constellation-hub** (component): Feature nodes brighten in narration order as real-length SVG connectors draw outward from a fixed central hub, then settle into one lockup. · `feature-tour` `hub` `nodes` `connector` `reveal`
- **count-up** (component): A token-native stat counter that eases between values, counting up or down, and lands with a restrained scale pulse. · `proof` `stats` `counter` `number` `countdown`
- **decision-tree** (example · 10s, 1920x1080): Animated flowchart with branching paths
- **echo-trail** (component): A moving element renders with N ghosted copies of itself at t minus i times delta, opacity stepped down per ghost; one traversal, echoes collapsing into the settled… · `demonstrate` `trail` `onion-skin` `ghosts`
- **gloss-sweep** (component): A card lands with a restrained slam, catches one diagonal specular gloss, and holds perfectly still. · `celebration` `gloss` `card` `badge` `payoff`
- **grade-split-reveal** (component): The same picture twice, one flat and one finished, with a hard edge sweeping between them. It stops in the middle long enough to compare, then commits and the graded… · `color-grading` `media` `compare` `reveal` `grade`
- **grid-card-assemble** (component): N capability cards (thin-line icon that draws on, mono label, optional muted body) stagger-assemble into a grid or vertical list with a fade plus short slide into slot,… · `layout` `grid` `list` `stagger` `assemble`
- **keyframe-scrub-stack** (component): A keyframe-sequenced stack of cards with offset timing and easing presets. · `advanced-motion` `anime-inspired`
- **kinetic-type** (example · 15s, 1920x1080): Bold kinetic typography promo
- **mk-usage-arc** (component): Thin circular gauge that draws on while its percentage counts up; one helper call drives both · `data-viz` `gauge` `minimal`
- **modal-morph** (component): A small card expands into a full panel, shared-element style: both layouts measured once at mount, the container morphs by transform only (never width/height tweens)… · `structure` `flip` `shared-element` `modal` `experiment`
- **multi-device-splay** (component): Phone, tablet, and desktop product mockups fan from a centered stack into a proud splayed arrangement with a subtle idle float. · `device` `phone` `tablet` `desktop` `splay`
- **nyt-graph** (example · 15s, 1920x1080): Animated data chart in print editorial style
- **onboarding-stepper-flow** (component): A composed onboarding flow with milestone rail, active step card, and next-action button · `ui-flow` `onboarding` `stepper`
- **pendulum-swing** (component): Content hangs from a fixed pivot and swings into rest with gravity-damped oscillation, like a hanging sign settling on its hook. · `physics` `swing` `settle` `reveal`
- **physical-exit** (component): A card exits with physical momentum in toss, drop, or slide mode, carrying acceleration and rotation through the final offscreen pose without fading. · `exit` `momentum` `toss` `drop` `slide`
- **play-mode** (example · 10s, 1920x1080): Playful elastic animations
- **product-promo** (example · 20s, 1920x1080): Multi-scene product showcase with SVG assets
- **radial-surround** (component): Labeled hairline chips assemble around a centered subject on an elliptical ring, then optionally converge inward with a subtle edge dim. The center never moves:… · `problem-setup` `radial` `ring` `surround` `converge`
- **separator** (component): A one-pixel structural separator with horizontal and vertical variants plus a seek-safe progress reveal · `video-primitive` `separator` `layout`
- **settings-toggle-flow** (component): A composed settings flow with preference rows, toggle switches, and active-state feedback · `ui-flow` `settings` `toggle`
- **signup-flow** (component): A composed signup flow with social action, email field, password field, and submit button · `ui-flow` `signup` `form`
- **slit-scan-reveal** (component): The frame's rows sample an authored subject at offset times: a canvas painter draws row slices of one pure position function evaluated at t minus offset(row), smearing… · `time` `slit-scan` `canvas` `experiment`
- **social-proof-card** (component): The app-store close as one mountable scene: wordmark, five stars, a proof line, three feature icons and a CTA capsule build in a quiet stagger and hold - measured from… · `social-proof` `end-card` `cta` `vertical`
- **split-tilt-cards** (component): Two equal-weight cards arrive from opposite wings with mirrored rotateY book-open tilts under one shared perspective, pill badges spring-pop at each inner edge, and the… · `layout` `compare` `holdable` `book-open` `tilt`
- **stagger-lattice** (component): A staggered grid reveal inspired by Anime.js v4 stagger utilities, implemented with GSAP for HyperFrames. · `advanced-motion` `anime-inspired`
- **stitched-text-draw** (component): Text drawn as thread stitches: a single-stroke display alphabet draws via attribute-driven dashoffset with stitch-tuned dash patterns, seeded angle jitter, needle-hole… · `experiment` `type` `craft` `stitch`
- **stop-motion-cadence** (component): The stepped-time law as a demo primitive: one driver quantizes timeline time to floor(t * fps) / fps and feeds ALL motion; four token paper-cut shapes throw-and-land… · `time-law` `stop-motion` `stepped` `boil` `experiment`
- **svg-line-draw-loader** (component): An Anime.js-style path drawing loader implemented as a seekable GSAP stroke timeline. · `video-primitive` `advanced-motion` `anime-inspired`
- **swipe-rail** (component): A contact circle leads a horizontal card rail through a fast drag, momentum carry, and settled snap to the next card. · `interaction` `gesture` `swipe` `cards` `rail`
- **swiss-grid** (example · 10s, 1920x1080): Structured grid layout
- **testimonial-proof-card** (component): A quote card whose testimonial reveals per-line through a soft mask, with an avatar disc (initials default, image slot), mono name and role, an optional company text… · `proof` `testimonial` `quote` `social-proof`
- **trust-strip** (component): A monochrome trust row of wide-tracked mono wordmarks that fade in with an opacity-only left-to-right stagger, then hold dead still. · `proof` `trust` `logo-strip` `wordmarks`
- **variable-font-flex** (component): A word lands while its variable-font weight and width axes flex from hairline-condensed to black-wide with per-character stagger; font-size eases inversely so the… · `experiment` `type` `variable-font`
- **velocity-throw-snap** (component): A five-shot rail whips past on a fast decaying curve, then overshoots and snaps the selected hero shot exactly to center. · `feature-tour` `rail` `velocity` `throw` `snap`
- **vignelli** (example · 10s, 1080x1920): Bold typography with red accents
- **x-follow-card** (component): A social follow card with avatar, handle, and follower motion. · `social-overlay`

