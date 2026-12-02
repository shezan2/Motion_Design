# Style libraries: ready-made looks, and how to pick one without a reference

Every look library inside this skill, what it is good for, how to use it and what its licence allows. A "look" here is
structure + motion grammar + surface (ground, light, texture, type treatment). The client's colours, fonts, logo and
carried object always come from their brand sheet: references lend structure, rhythm and moves, never their skin
(`reference/ozen/ozen-skill-original.md`, Brand system). Single effects live in `reference/fx/fx-catalogue.md`.

**No reference → never invent a look from scratch.** Pick the closest shipped look, say which and why, and measure from
its numbers exactly as from a reference video (Director `SKILL.md` §1.2). Treat vendor files as data: their defaults lose to
house rules (`reference/ozen/*`, `library/negatives/`, the user's lessons); their render-correctness rules always apply.

## Contents
- [How to pick a look](#how-to-pick-a-look)
- [Licence quick view](#licence-quick-view)
1. [Ozen house look and the 8 reference reels](#1-ozen-house-look-and-the-8-reference-reels)
2. [Director style menu](#2-director-style-menu)
3. [Director measured style families F1-F16](#3-director-measured-style-families-f1-f16)
4. [Director saved styles](#4-director-saved-styles)
5. [Director showcase playbooks](#5-director-showcase-playbooks)
6. [open-design: 22 frame templates, 8 visual styles, palettes, example remakes](#6-open-design-22-frame-templates-8-visual-styles-palettes-example-remakes)
7. [HyperFrames style-sampling (Pro)](#7-hyperframes-style-sampling-pro)
8. [herk-edit-kit style library](#8-herk-edit-kit-style-library)
9. [lemo-opuscar film styles](#9-lemo-opuscar-film-styles)
10. [huashu-art-motion: art styles and explainer grammars](#10-huashu-art-motion-art-styles-and-explainer-grammars)
11. [motionmaxxing taste and moments library](#11-motionmaxxing-taste-and-moments-library)
12. [Other look sources](#12-other-look-sources)
- [Decision table: job type × brand personality](#decision-table-job-type--brand-personality)

## How to pick a look
1. **Brand sheet first** (ground, ink, accent hex; fonts or the licensed match; logo shapes; the product's core control;
   what the brand would never do). The look must survive being painted in these.
2. **Classify the job and the personality.** Job type from the brief (rows of the decision table); personality from
   `reference/ozen/craft.md` §1 (premium/calm, clean tech, playful/consumer, energetic/hype). Personality sets the move
   lengths, curves, overshoot and the intensity level (`reference/intensity.md`).
3. **Shortlist 2-3 looks that differ clearly** (`reference/style-menu.md` rule), ideally from two libraries. Build each
   as ONE hero still at phone size before animating (Ozen style-frame-first rule); compare with `scripts/board.py A --compare B`.
4. **Take numbers, not vibes.** Director styles and playbooks carry measured blueprints and code; vendor templates carry a
   timeline in `source/`. Where their timing conflicts with `reference/ozen/craft.md`, Ozen wins for Ozen client films.
5. **Re-skin and strip.** Client palette, type and carried object; delete page chrome (counters, timecodes, corner
   labels, HUDs: Ozen never-ship #1); one light logic, one blur grammar, one accent.
6. **Licence check** (table below) before anything ships; white-label jobs show no other brand's UI or marks; record the
   source library and its licence in NOTE.md; lock values with `project.py lock-style`.
7. **Cover-the-logo test** on the finished still: if a competitor's logo fits, the look is still generic.

## Licence quick view

| Library | Licence | Client (commercial) use | Watch out |
|---|---|---|---|
| Ozen reels (§1) | other creators' work | study only | never reuse frames, brand assets or copy |
| Director menu, families, styles, playbooks (§2-5) | own work (playbooks partly) | yes for own code and numbers | playbook `meta.json` marks third-party UI, fonts, sounds and 3D models as not shareable; Remotion licence for companies (`THIRD_PARTY.md`) |
| open-design templates (§6) | Apache-2.0 (`frame-product-promo-30s` MIT) | yes | studio/designer names are inspiration only; examples remake other creators' viral posts; demo soundtracks are demo material |
| HyperFrames style-sampling (§7) | skill Apache-2.0; templates a paid Pro service | yes, on a Pro plan | sign-in, credits, a usage note sent to HeyGen (ask first); never a creator's face, voice, footage or show name |
| herk-edit-kit (§8) | MIT | yes | drafts; cards not bundled; palette is another company's brand |
| lemo-opuscar (§9) | code MIT, docs CC BY-NC 4.0 + extra permission, demo films CC BY 4.0 | yes: films you make are yours | don't redistribute or sell the docs; Clawd and third-party UI not licensed; library fetched by `setup.sh` (network) |
| huashu-art-motion (§10) | MIT | yes | Huashu's likeness/character frames, Clawd demo and Arphic stroke data excluded; studio-pastiche styles carry IP risk |
| motionmaxxing (§11) | Apache-2.0 + NOTICE | yes | moments rows are unverified study notes |
| companions (§12) | per `companions.json` | mostly yes | `onetake` is noncommercial; Clawd sample character not for commercial use |

## 1. Ozen house look and the 8 reference reels
**What.** The default for SaaS, app and brand work (`reference/ozen/ozen-skill-original.md`, The Ozen look): one continuous
take (1-3 hard cuts per 15-20 s, scenes born from the previous one); snappy moves (~5 f) with readable holds (0.4-2 s);
2-6 words per beat, centred, sentence case, one accent word (brand colour or serif italic), keywords swapping in place;
one accent on a quiet ground (white, cream or near-black) with light as a material; UI as the hero, driven by an oversized
cursor; chaos to order; a payoff word, then the logo resolving from the motif (or a loop back to frame 1). Ozen's own
posts use near-black navy, an electric-blue gradient card, one orange-red accent, a grotesk with a serif-italic accent
word and the bezier-with-handles motif (`reference/ozen/taste.md`).

| Reel (`reference/ozen/reference-reels.md`) | The look in one line | Study it for |
|---|---|---|
| 2.1 calbby.mg, editor promo | search bar → profile card morph, coloured radial glows, chat-bubble CTA, loops | personal brand, service business |
| 2.2 divyansh.fx, "Attention is expensive" | white + one green, sans + serif-italic accent, dot → ring → hexagon carrier, chip cascade, scramble logo | copy-led brand or manifesto reels |
| 2.3 OpenAI concept ad | black → silver → white worlds held by one blue and a signal line; ring fly-through; prompt → press → burst | SaaS explainer, launch |
| 2.4 Apple Widgets concept | white with a blue glow from below, UI constellation, count-ups, resize as the demo, blobs from UI colour | product or feature launch |
| 2.5 youmotion opener | one dot carried through vertex morphs, bloom flash dark → light, gooey blobs → logo | logo sting, opener |
| 2.6 BLACKBOX.AI campaign | hype montage: inverted mono footage + one HUD accent, persistent tiny caption, 0.27 s per image | hype teaser, event |
| 2.7 Ava AI explainer | horizon glow, light-streak word swaps, braces, case-study card with chapter bar | SaaS explainer; Ozen's own portfolio frame |
| 2.8 Zapier concept ad | cream, orange, black; glyph chaos → orange square → logo underscore; prompt → tree → chips; cylinder list | SaaS explainer, workflow products |

**How.** Mix at least three sources (a move from one, a rhythm from another, a type treatment from a third), then re-skin;
for new client references run `scripts/ref_breakdown.py` first. **Licence:** other creators' work: mechanics and timing only.

## 2. Director style menu
**What.** `reference/style-menu.md`: the intake options proven in finished reels. Seven colour worlds (Dark stage, Warm
paper editorial, Cool tech white, Neutral grey + neon, Green editorial, Footage only, Dark green glass), font roles with free
alternatives, five caption systems (Storytelling, Clean two-word, Creator lower, Hook line under the head, Stacked
multi-weight), marks (arrow, circle, glow) and sound defaults. Rules: offer three options that differ clearly, each with a
preview; exactly one accent colour per video; white glow only on white type.
**Best for.** The intake when the client only says "clean, bold, playful"; talking-head, faceless and explainer formats.
For Ozen brand films use the colour-world question; fonts come from the client.
**How.** Show three worlds as stills (`scripts/board.py`), then `project.py lock-style`. **Licence:** own; several named
fonts are commercial (Helvetica Now, Gilroy, Proxima Nova, ITC Garamond, LEMON MILK): use the client's licensed files or the
listed free alternatives, and run `scripts/fonts.py check <project> --client`.

## 3. Director measured style families F1-F16
**What.** `library/guides/motion-library.md`: ~100 reels by top motion designers measured frame by frame and grouped into
families with canvas, type, motion and seam defaults; full numbers in `library/guides/technique-catalog.md`, pass/fail in
`library/guides/premium-checks.md`.

| Family | Look | Use |
|---|---|---|
| F1 Dark talking head + neon accent | crushed dark TH, one lime/green glow accent, giant keyword behind the head; light-painting flash at chapter borders | hook-heavy business reels |
| F2 Chest lockup TH | script/serif keyword + small sans at chest height; zoom-out hooks | creator and coach reels |
| F3 Swiss card montage | navy/white/black cards flipping ~10 f per phrase, one Helvetica in three weights | fast lists without B-roll |
| F4 TH ↔ green editorial page | light page + radial glow, sans + serif-italic accent, 90° camera roll, 3-layer parallax | argument reels with proof |
| F5 Native-UI keynote, light | off-white or pastel, SF/Inter, the graphic is the transition (dot → card → list), zoom-through icons | AI, tool and workflow topics |
| F6 Dark glossy UI + push-through-Z | near-black, 3D cards tilted 15-40°, one capsule morphing through UI states | 16:9 tool intros (re-compose for 9:16) |
| F7 Dark stage explainer | #0A0A0B + dot grid + tinted glow + grain ↔ graph-paper chapters; hard cuts on speech | presenter explainers |
| F8 Editorial paper poster | paper with light fall-off, heavy grotesk + serif italic, one stage, never cut, rack-focus dissolve | quotes, story, brand, faceless VO |
| F9 Cinematic 3D object / two worlds | near-white studio, grounded objects, tumbling arrivals, one continuous camera | premium product, brand |
| F10 UI micro-interaction and DOF loops | toggles, pickers, word drums, colour decoupled from motion | proof inserts, loop endings |
| F11 Cinematic 3D world with a character | tinted darks, ≥2 light sources, creeping camera, colour strobes and pixel wipes as seams | film-level 3D stories |
| F12 Before/after showcase frame | after card 54-72 % wide + before card, fixed CTA, waveform proof | testimonials, "raw → edit" |
| F13 Premium talking head, onset-cut | cuts on speech onsets, short pushes, accent chapter canvases | premium creator reels |
| F14 3D device UI | one device, camera travels between UI stations, dives and whips (`library/guides/breakdowns/aesaket.md`) | app feature tours |
| F15 Toy-pop product hero | light studio cove, translucent product + candy satellites, pixel iris bookends (`breakdowns/stunn3d.md`) | playful physical products |
| F16 Clay build-up → render | fixed low camera, objects drop in as clay, hard cut to the lit render (`breakdowns/akshit.md`) | setup reveals, before/after |

**How.** Map the brief to one family (two at most), take its defaults as the design direction, still analyse any real
reference. **Licence:** measurements only, no artwork; the per-video deep-dives it cites sit on the original licensee's
machine and are not in this skill; the F14-F16 replica code it names (`remotion/src/replicas/`) is not bundled either.

## 4. Director saved styles
**What.** `library/styles/`, analysed references saved as templates:
- `3d-product-reel-handheld` (16:9, 10 s, 25 fps; `design.md`, `blueprint.json`, German): light-grey studio cove, milky
  translucent plastic with glossy candy extras, a lime module, near-static camera with one push-in at the end, two cuts,
  springs and motion blur (shutter 0.5), pixel-mosaic intro/outro, shockwave ring, light rays. **Conflict:** "springs with
  overshoot everywhere" breaks Ozen's 1-in-8 overshoot rule; damp it for Ozen work.
- `stickman-explainer` (9:16, 30 fps, 39-68 s): a style bible measured on 11 viral stick-figure explainers (one key light,
  a camera that almost always moves, 6-10 f dissolves as the default joint, captions every frame at y≈1353) plus `rules.md`,
  `tools/` and the code starter `templates/stickman-starter/`. **Conflict:** its default joint is a 6-10 f dissolve,
  measured for that faceless genre; Ozen brand films still never crossfade between scenes.
**How.** `python3 "<skill>/scripts/style_lib.py" list | show <slug> | ideas <function>`; save a new reference with
`style_lib.py save edit/ref --slug <name>`. A separately sold Style Library pack shows up in `style_lib.py list` when
installed (it is not installed here). **Licence:** both `shareable: true`; no footage included.

## 5. Director showcase playbooks
**What.** Five complete, approved (or in-acceptance) showcase films taken apart into reusable blocks:
`library/playbooks/showcase/<slug>/` with `PLAYBOOK.md` (scene table, how to rebuild), `code/`, `sound.md`, `lessons.md`,
`meta.json`. Docs are German. Their transitions are `library/transitions/<slug>-*.json`, their negatives `library/negatives/<slug>-*`.

| Slug | The look | Format | Engines |
|---|---|---|---|
| `director-showcase` | warm low-key 3D director's studio (#27120e, wood, red accent), a film clapper as the carried object, one continuous camera through monitor, megaphone and screen | 59.5 s, 16:9, 30 fps | HTML/Canvas + three.js + Blender |
| `director-showvideo-2` | "everything is code": each scene its own world, every change a dive into or through something (screen, display, wall) | 49.4 s, 16:9 | Blender Eevee/Cycles + three.js + Canvas 2D; 120 fps + `tmix` |
| `motion-showvideo` | Apple-style liquid glass: one glass object morphs through ~12 forms, a swipe into a real dock, a phone CTA | 20 s, 16:9, 30 fps | Remotion + three.js |
| `skill-showreel` | no hard cut at all: button → ZIP → folder → terminal → … → end card, plus a voxel 3D room | 51.6 s, 16:9, 60 fps | Remotion + three.js |
| `what-if` | a title that turns out to be a MacBook screen, a swipe into pure type, a file dragged into a terminal, a pixel world | 40 s, 16:9 | Python + three.js + Blender (still in acceptance) |

**Best for.** Launch, product and "made with code" showcase films; port approved blocks (camera paths, fly-throughs, the
phone fly-in, sound and ambience logic) 1:1 before building new ones (Director `SKILL.md` §2).
**Licence.** Only own code is shareable (`meta.json`, `shareable_parts`); not shareable and not for client films: the
Claude/Anthropic UI and mascot, macOS icons, Instagram UI, Helvetica Now Display, the sound files (Epidemic, packs,
ElevenLabs takes) and the user's 3D models. Re-skin everything; the Remotion company licence applies (`THIRD_PARTY.md`).

## 6. open-design: 22 frame templates, 8 visual styles, palettes, example remakes
**What.** `vendor/open-design-motion/video-templates/frame-*`: 22 named frame styles as HyperFrames HTML + GSAP compositions
(`source/`, `template.json`, `GUIDE.md`), plus `vfx-text-cursor` (cursor light trail + chromatic rays for word-by-word quotes).

| Template | The look | Best for | Format |
|---|---|---|---|
| `frame-bold-poster` | 1970s European poster: red rule draws, giant tilted figure, 3-line headline, italic serif standfirst | manifesto, editorial opener | 16:9, 60 fps, 15 s |
| `frame-bold-signal` | bold coloured card on a dark gradient, big section number, nav breadcrumb | chapter divider, launch statement (strip the chrome) | 16:9, 60 fps, 15 s |
| `frame-build-minimal` | luxury-minimal whitespace, one word letter by letter, warm-gold hairline | premium hero, calm single word | 16:9, 60 fps, 15 s |
| `frame-creative-voltage` | electric split panels, outlined display word, hand-drawn script writing itself | energetic campaign title, retro-modern | 16:9, 60 fps, 15 s |
| `frame-data-chart-nyt` | newsroom type, staggered line/bar/range charts | editorial data, comparisons | 16:9, 60 fps, 15 s |
| `frame-data-rollup` | bars spring-grow by real data while figures roll 0 → target (Remotion) | KPIs, weekly metrics | 16:9, 30 fps, 15 s |
| `frame-decision-tree` | animated flowchart with branching paths | how-to flows, processes | 16:9, 30 fps, 15 s |
| `frame-electric-studio` | white/blue panels open from the centre, accent bar, quote line by line | pull-quote, testimonial, mission | 16:9, 60 fps, 15 s |
| `frame-glitch-title` | glitch, chromatic offset, data-corruption title | tech reveal (on-brand glitch only) | 16:9, 60 fps, 15 s |
| `frame-kinetic-type` | bold kinetic typography promo | promo headline, punchy intro | 16:9, 30 fps, 15 s |
| `frame-light-leak-cinema` (a static poster: no animation, page chrome to strip, fonts not bundled; layout and colour only) | light leaks, grain, letterbox, large serif type | cinematic intro, documentary cold open | 16:9, 60 fps, 15 s |
| `frame-liquid-bg-hero` | fluid displacement background with a quote overlay | launch hero, SaaS landing, cover | 16:9, 60 fps, 15 s |
| `frame-logo-outro` | segmented logo assembly, glow bloom, tagline | closing card (drop the URL pill footer) | 16:9, 60 fps, 15 s |
| `frame-nyt-graph` | print-editorial line chart over time | news-style stat reveal | 16:9, 30 fps, 15 s |
| `frame-pentagram-stat` | Swiss-grid statistic: giant number, red accent, growing bars | one hero metric (a real one) | 16:9, 60 fps, 15 s |
| `frame-play-mode` | playful elastic animations | playful social ad (tame the elastic) | 16:9, 30 fps, 10 s |
| `frame-product-promo` | multi-scene product showcase with SVG assets | product showcase, feature reel | 16:9, 30 fps, 20 s |
| `frame-product-promo-30s` | 30 s B2B promo: problem intro, brand reveal, benefits flowchart, surfaces, pillars, CTA | SaaS launch with sound | 16:9, 30 fps, 30 s |
| `frame-swiss-grid` | structured grid layout | corporate, typography-led title | 16:9, 30 fps, 10 s |
| `frame-takram-organic` | soft-tech radial node graph, frosted card, curved links, nodes popping out | system or network explainer | 16:9, 60 fps, 15 s |
| `frame-vignelli` | bold typography with red accents, portrait | 9:16 statement card, red-accent promo | 9:16, 30 fps, 10 s |
| `frame-warm-grain` | cream aesthetic with grain | lifestyle launch, magazine intro | 16:9, 30 fps, 10 s |

Also in open-design: `design-templates/hyperframes/visual-styles.md`, eight named identities with palette, type, motion and
a GSAP signature, plus a mood → style table (Swiss Pulse: clinical SaaS/data; Velvet Standard: premium, enterprise;
Deconstructed: raw tech/security; Maximalist Type: loud launches; Data Drift: AI/futuristic; Soft Signal: warm, wellness;
Folk Frequency: festive consumer; Shadow Cut: dark, dramatic); nine palette files in `design-templates/hyperframes/palettes/`
(bold-energetic, clean-corporate, dark-premium, jewel-rich, monochrome, nature-earth, neon-electric, pastel-soft,
warm-editorial); and four example remakes in `examples/` (`motion-kinetic-motion-designer`, `motion-product-promo` with a
dithered halftone mascot, `motion-showreel` at 128 BPM, `motion-ui-morph`: one shape through nine UI states).
**How.** Copy the template's `source/` into a HyperFrames project, replace copy and figures with the client's real ones,
keep the timing, restyle to the brand sheet, render with HyperFrames (`reference/engines/hyperframes.md`; ask before any
`npx` install). All but `frame-vignelli` are 16:9: re-compose for 9:16, never crop.
**Licence.** Apache-2.0 (`frame-product-promo-30s` MIT, Nate Herk); attributions in
`video-templates/HYPERFRAMES-ATTRIBUTIONS.md`. Studio and designer names (Pentagram, Build, Takram, Vignelli, Müller-Brockmann,
Brody, Scher, Anadol, Sagmeister, Terrazas, Hillmann) are stylistic inspiration only, with no affiliation: never sell a client
film as "Pentagram-style". The examples rebuild viral posts by named creators (@achxvi, @stephanlivera, @twoclipping):
borrow mechanics only. Demo soundtracks are demo material; don't ship them.
**Conflicts with house rules.** `frame-bold-signal` (section number, breadcrumb) and the `motion-showreel` example (HUD,
timecode, BPM on every frame) carry page chrome: delete it (Ozen never-ship #1). `frame-play-mode` and the Deconstructed and
Folk Frequency styles use elastic/bounce eases (`elastic.out`, `back.out(2.5)`): Ozen bans bounce and elastic presets and
allows visible overshoot on 1 move in 8. Data Drift's purple + cyan on black is the blue-purple look huashu gates as AI slop.
Soft Signal "breathes" (idle floats): replace with story or creep. Velvet Standard's wide-tracked all caps beats Ozen's
sentence case only when it is the client's own typography.

## 7. HyperFrames style-sampling (Pro)
**What.** `vendor/hyperframes/skills/style-sampling/GUIDE.md`: make a new episode in a proven series style. Five templates:
Collage Explainer (`collage-explainer`, an American policy or history question), Finance Explainer 财经讲解
(`finance-explainer`, Chinese presenter, needs voice and face), Animated Science Explainer (`animated-science-explainer`),
3D Brand Explainer (`3d-brand-explainer`, one graphic world with real 3D) and 3D True Crime (`3d-true-crime`).
**Best for.** Longer explainer episodes in a series format; rarely a 15-30 s Ozen brand ad (use their grammar via §10
instead). **How.** Only with the user's yes: it needs a HyperFrames Pro plan and sign-in, pulls templates from HeyGen's
server, and its generated media costs credits; follow the guide's `references/remix.md`. A style that is none of the five goes
to `/reverse-any-video` or a new film from a reference. **Licence/caveats:** the guide asks to send a usage note to HeyGen
before starting: ask the user first and skip it on a no; never use a creator's face, voice, footage, logo or show name.

## 8. herk-edit-kit style library
**What.** `vendor/herk-edit-kit/style-library/`: a card-library format (tier 1 full-screen takeovers: thesis, stat, section,
quote, overview; tier 2 overlays beside a speaker: label, list, equation, definition, lower third) with two draft styles:
- `01-vox-explainer` (`vox-explainer`): warm newsprint #efe9dc, ink #17130e, one signature blue shape per beat, red and
  orange accents; Fraunces (300/900 italic) + Archivo + Caveat for margin notes; paper-collage cut-outs with sticker
  outlines; stop-motion stepping (`steps(6)`), `back.out(2.2)` snaps, rack focus, marker and circle wipes.
- `02-kallaway` (`kallaway`): near-black #0A0E14 with a blue aurora bloom from below, glass cards and pills, edge-lit
  frames, glow text, focus-stack blur; Plus Jakarta Sans + Inter + Space Mono; glide + bloom, slower staggers.
**Best for.** Talking-head explainers with takeover and overlay cards; the two styles are a useful paper-vs-glass contrast.
**How.** Read `style-library/GUIDE.md`, then the style's `DESIGN.md` and `style.json` (slots, max characters, durations).
Only these two files per style are vendored: `tokens.css`, the card HTML, `references/`, previews and `registry.json` are
not, so rebuild cards from `DESIGN.md`. **Licence:** MIT; drafts not yet render-checked; the palette is the original
author's "AIS" brand blue (swap it); the style names follow real creators (Vox, Kallaway), so don't name them to clients.
**Conflicts:** Kallaway's soft glow pulses (finite repeat + yoyo) are idle loops (banned by Ozen and HF motion-doctrine);
Vox's `back.out(2.2)` on every entrance breaks the 1-in-8 overshoot rule.

## 9. lemo-opuscar film styles
**What.** `vendor/lemo-opuscar/GUIDE.md`: films made entirely in code in a named art, print, documentary or data style;
`companions.json` counts 66 styles. The library itself is not vendored. Names visible in the vendored `GUIDE.md`,
`LICENSE` and `REUSE.toml`:
- Art and drawing: Impasto Oil Painting, Watercolor Brush, Ukiyo-e, Woodcut Print, Pen Plotter, Scratchboard Long Take,
  Chalkboard, Comic History Cartoon, Crayon World 3D; slugs `colored-pencil`, `ipad-sketch`, `marker-paper`, `sketchnote`,
  `whiteboard`, `manga-panels`, `neon-tubes`.
- Print, paper and collage: Vintage Collage, Constructivist Montage, Double Exposure, Paper Pop-up Book, Memphis Diorama.
- Documentary and archive: 1920s Newsreel, 1920s Silent Film, Archive Light Table, Visual Investigation, City Symphony,
  Caption News, Broadcast News Package; slug `spy-titles`.
- Real data and material: Satellite Briefing, LiDAR Survey, 3D Map Explainer, Flow-field Wind Lines, Data Physicalization,
  Data Storytelling, Under the Microscope, Engineering Briefing Board, Projection on White Model, Exploded Teardown, Live
  Countdown Split-screen.
- 3D, toy and screen: Brick Toy, Isometric People Scene, Tabletop App Flythrough, Circuit Board, Rhythm Game Show, Sports
  Telestrator, Mascot Screencast (draws Anthropic's Clawd and Claude UI: not licensed, never for client work).
**Best for.** A client who wants a film in a named art or print style; data explainers built from real material
(satellite imagery, laser scans, CAD files, archive scans); product teardowns from CAD. Not the default for SaaS brand reels.
**How.** Prefer the pinned companion route (`python3 "<skill>/scripts/companions.py" show lemo-opuscar`, then install on
the user's yes) over running `vendor/lemo-opuscar/scripts/setup.sh`, which clones the library from GitHub (network: ask first). Then
follow the library's `AGENTS.md`. Styles the library marks with a star need an image generator the user provides.
**Licence.** Code MIT. Docs (every Markdown file, each style's `STYLE.md`, the vendored `GUIDE.md`, image prompts) are CC BY-NC
4.0 plus an extra permission to read, follow, copy and adapt them for your own films, client and commercial films included,
and to include them in that film's project files; no redistribution or selling of the docs (a commercial licence is needed
for that). Demo films and stills are CC BY 4.0 (credit when reused). Films you make are yours and need no credit. Excluded:
Clawd, third-party UIs and marks, six TTS narration tracks, third-party material (each demo's CREDITS).

## 10. huashu-art-motion: art styles and explainer grammars
**What.** `vendor/huashu-art-motion/` (docs in Chinese; English README `README.en.md`). Three parts:
- **36 implemented art styles** with scene code (`vendor/huashu-art-motion/scripts/engine/scenes/`) and recipe cards
  (`references/风格配方/INDEX.md`; quality: 20 three-star, 15 two-star, 1 one-star), split into a *material layer* that works on any topic
  (Van Gogh flow-field brushwork, Impressionism, Seurat pointillism, Ghibli watercolour, Chinese ink wash, Lichtenstein pop,
  8-bit pixel, vaporwave, Shinkai light, Rembrandt chiaroscuro, analytic Cubism, Matisse cut paper, contemporary flat
  illustration `16_2026`, Constructivism, Bauhaus, Pompeii mosaic, early ray-trace CGI) and *era specimens* for
  art-history journeys (cave painting, Egyptian tomb, Greek black-figure, Gothic illumination, Renaissance sfumato, Mucha,
  Klimt, Munch, Dunhuang, Kusama, Dalí, Hopper, Kirby comics, Monet, Haring, 1930s rubber hose, Chinese shadow puppets,
  Picasso blue period, Rick & Morty). 16-17 further "research recipes" (Giotto … Pixar) scored roughly 35-74/100 in review,
  none reaching 80: not production-ready.
- **9 explainer grammars** (`references/动画语法/`, 8 with parameterised clips): t1 3Blue1Brown (one object transforms into
  the next on black), t2 Keynote UI (the product full-bleed, numbers land on the word), t3 finance chart (axes, data, one
  highlight), y1 Kurzgesagt (flat shapes, journeys across scale), y2 Vox (evidence desk, red lines, highlighter), y3
  whiteboard (RSA-style pen reveals), y4 storytime (reaction close-ups and pauses), y5 kinetic type, y6 presenter explainer.
- **8 palettes** (`references/色板.md`: paper, poster, ink, navy, bauhaus, snow, wood …) and delivery gates
  (`vendor/huashu-art-motion/scripts/deliver.py` blocks slideshow-like films and films with >30 % blue-purple frames).
**Choosing a grammar** (`references/09-视频动画语法.md` §2): a concept or mechanism → t1 (with derivation) or y1 (scale,
friendly); news, events, history with real sources → y2; personal stories → y4; lists, steps, a quote → y5; a product,
tutorial or features → t2 (screenshots full-bleed, pushed into); numbers and trends → t3; step-by-step reasoning → y3.
One style and one palette per film; real material is the main picture; the camera moves on events, with push-ins answered by
pull-outs.
**How.** Copy `vendor/huashu-art-motion/scripts/engine` into the project, then from that copy run
`uv run --with playwright python render.py --spec <clip.json> --out <file.mp4>` (needs uv, ffmpeg and Playwright Chromium:
ask before installing). **Licence:** MIT; excluded are Huashu's cartoon likeness and character frames, the Clawd fan demo
and the Arphic stroke data in one reference film; fonts are OFL.
Studio styles (Ghibli, Pixar, Rick & Morty, South Park, Kirby/Marvel) are IP-adjacent pastiche: take the visual language
(brushwork, light, colour logic), never characters, compositions or a recognisable show look in a client ad.

## 11. motionmaxxing taste and moments library
**What.** `vendor/motionmaxxing/taste/verdicts.md` (one user's verdicts on test films: slide layouts, swatch grounds and
"vibe-coded" cards rejected; one carried motif, rich surfaces, designed sound and a calm legible film preferred),
`taste/edits.md` (before/after corrections with reasons: official words over stock words, real UI over type-only films,
end cards ≤1.4 s, UI type at real size with the camera going macro) and `vendor/motionmaxxing/library/moments.jsonl` (716 rows: 507 rules decoded
from human-made films, 53 measured study moments, 156 designer rules; beats hook / turn / proof / cta; fields `mechanic`,
`tags`, `rule`).
**Best for.** Calibrating taste before choosing a look; finding a precedent mechanic for a beat
(`grep -i '"beat": "proof"' vendor/motionmaxxing/library/moments.jsonl`). **Licence:** Apache-2.0 with NOTICE; the moments
file says its rows are study-derived and unverified: never let one outrank a measured number.
**Conflict:** its never-ship #7 bans dots that become logos, transformation chains, circle and colour-flood wipes and typed
headlines as house-style defaults; Ozen allows them when earned (`reference/ozen/ozen-skill-original.md`). Ozen wins; the
cover-the-logo test decides.

## 12. Other look sources
- **Companion skills** (`companions.json`, installed on request with `scripts/companions.py`): `gbro-collage-broll`
  (halftone paper-collage B-roll per sentence; paid Gemini calls), `claude-animation-base` (hand-painted p5.brush cartoons;
  its sample character Clawd is not for commercial use), `vox-editorial` (vertical cut-paper multiplane explainers),
  `vox-explainer` and `vox-director` (collage explainers), `anatomy` (isometric "how it works" machines), `onetake`
  (product films with shutter blur: PolyForm Noncommercial, never for client work).
- **charlie-motion-graphics** (MIT): `apple-launch-film` (an Apple-style Mac launch rebuilt in code: trade-dress risk, use
  the mechanics only), `title-sequence-3d` (cinematic three.js opener), `launch-video`, `vox-explainer`, `animated-chart`,
  `milestone-reveal`, and the 16 effects in `motion-effects/` (interfaces, data, type, systems).
- **video-shotcraft** (Apache-2.0, Remotion): the Ink Press product-promo template with nine theme presets (Ink Press,
  Modern Light, Midnight, Sage, Coral, Iris, Deep Ocean, Obsidian Violet, Vintage Kraft; `template/THEMES.md`) and shot
  cards (`references/shots/`), researched from public promos and re-implemented; Freesound audio keeps per-file licences.
- **barty-motion-graphics** (MIT, SFX CC0): `explainer-default` (airy light canvas, product UI up close),
  `explainer-engaging` (one hero travels through workflow stations in one continuous shot), `explainer-high-energy`
  (beat-locked kinetic promo; strip its HUD frame), `motion-broll` (one-shape B-roll for talking heads).
- **hyperframes-community** (Apache-2.0): `camera-3d-captions` (words in depth around a speaker), `p5-paint-animation`
  (handwriting and painted photos), `vox-explainer`.
- **Director niche formats** (`library/formats/INDEX.md`): explainer and 15 faceless niches with playbooks and checked
  references, for faceless and social formats rather than brand films.

## Decision table: job type × brand personality
Two or three starting looks per cell, best first. Reels by number (§1), F-families (§3), showcase slugs (§5), OD templates
and visual styles (§6), huashu grammars t1-t3 / y1-y6 (§10). Every pick is re-skinned in the client's brand.

| Job | Premium / calm | Clean tech | Playful / consumer | Energetic / hype |
|---|---|---|---|---|
| SaaS / app explainer | Ozen look at level 2 + reel 2.7 · F4 green editorial · OD `frame-swiss-grid` | Ozen look + reel 2.8 · F5 keynote UI · `motion-showvideo` (glassy brands) | F5 on a pastel ground · barty `explainer-engaging` · charlie effects 01-04 | reel 2.3 · F6 dark glossy UI · herk `kallaway` (no pulses) |
| Product / feature launch | reel 2.4 mechanics · F9 cinematic object · OD `frame-build-minimal` | reel 2.3 · `director-showvideo-2` (every seam a dive) · OD `frame-liquid-bg-hero` | F15 toy-pop (`3d-product-reel-handheld`) · OD `frame-product-promo` · huashu t2 | F11 3D world · reel 2.6 treatment · barty `explainer-high-energy` (no HUD) |
| Kinetic-type / manifesto reel | reel 2.2 at level 2 · F8 paper poster · OD `frame-bold-poster` | reel 2.2 · OD `frame-swiss-grid` (Swiss Pulse) · OD `frame-pentagram-stat` (real number only) | OD `frame-creative-voltage` · huashu y5 · F10 loops | OD `frame-kinetic-type` · Maximalist Type · F1 neon accent |
| Logo sting / opener (3-10 s) | reel 2.5 slowed, blobs → logo · OD `frame-logo-outro` (no URL pill) · Ozen move 45 + one light sweep | reel 2.8 glyphs → square → logo · charlie effect 16 particle logo · reel 2.2 scramble | reel 2.5 dot carrier + shape morphs · HF `gooey-split` · OD `frame-play-mode` (tamed) | reel 2.6 small logo after the storm · F15 pixel iris · OD `frame-glitch-title` (tech only) |
| Promo / offer ad (9:16, price, CTA) | Ozen look + brand-colour flood ending (move 50) · OD `frame-vignelli` (red → brand colour) · F4 | reel 2.1 search-bar hook + chat CTA · F5 · charlie effect 07 spring stack | OD example `motion-product-promo` mechanics · OD `frame-play-mode` · F10 | F1 (with a presenter) · OD `frame-bold-signal` (no chrome) · VS riso / impact hits |
| Personal brand / service business | F2 chest lockup · F13 premium talking head · F8 | reel 2.1 · F12 before/after frame · OD `frame-electric-studio` (pull-quote, testimonial) | `claude-animation-base` watercolour (own characters) · huashu y4 · `stickman-explainer` | F1 · F3 Swiss card montage · F13 with big zoom-outs |
| Event / hype teaser | OD `frame-light-leak-cinema` (a static poster: no animation, page chrome to strip, fonts not bundled; layout and colour only) · F9 two worlds · charlie `title-sequence-3d` | `what-if` (swipe into pure type) · F6 · OD `frame-bold-signal` (no chrome) | OD `frame-creative-voltage` · Folk Frequency (no elastic) · lemo Memphis Diorama | reel 2.6 · OD `frame-kinetic-type` · F11 colour strobes |
| Data / results post | OD `frame-data-chart-nyt` · OD `frame-nyt-graph` · huashu t3 | OD `frame-pentagram-stat` · OD `frame-data-rollup` · charlie `animated-chart` | charlie effect 05 chart morph · HF `bar-chart-race` in brand colours · F10 | charlie `milestone-reveal` (the real number) · OD `frame-data-rollup` · F13 accent board |
| How-it-works / research explainer | huashu y2 or `vox-editorial` · herk `vox-explainer` · lemo Archive Light Table or Satellite Briefing | huashu t1 (Manim) · `anatomy` · OD `frame-takram-organic` | huashu y1 · `stickman-explainer` · huashu y3 whiteboard | F7 dark stage · F3 Swiss cards · style-sampling Collage Explainer (long form, Pro) |
| Physical product hero | F9 cinematic object · F16 clay → render · `3d-product-reel-handheld` slowed and damped | F14 3D device UI · HF `product-turntable` · `motion-showvideo` phone fly-in | F15 toy-pop · huashu `16_2026` flat illustration · lemo Brick Toy or Paper Pop-up Book | F11 · reel 2.6 treatment · fly-in + light burst (`library/guides/3d-product-motion.md`) |
