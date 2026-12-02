<!-- Video-Bibliothek guide · measured from reference videos; source accounts in brackets are citations -->
# 18. Measured technique catalog

Reproducible techniques from the reference library (`motion-library.md`), each with measured values. Frames f at 30 fps unless marked; px in a 1080-wide frame. "×0.73/f" = 73 % of the remaining distance is left after each frame (expo-out). Source accounts in brackets so the deep-dive can be opened. Build these as absolute-time functions of the frame (see `runtime/curves.ts`: every value is a pure function of time); keep measured curves as tables and interpolate (PCHIP/monotone cubic) rather than approximating with a generic ease.

## 0. Default numbers (start here, then match the reference)
| Thing | Default | Range seen |
|---|---|---|
| Hero object / photo / product landing | expo-out 15–20 f, no overshoot | 13–34 f; half-life 4–5 f |
| UI pop / logo / pill | overshoot +6–12 %, settle 7–11 f | +5–13 %, settle up to 26 f, ≤ 2 oscillations |
| Text word entrance | blur 6–8 px→0 + opacity in 4–6 f, stagger 5 f, no scale | blur-in 4–10 f; stagger 2–6 f; letters 0.6–1.8 f |
| Snap / morph to a new shape | 4–6 f | 2–7 f |
| Exit | ease-in into the cut 6–13 f, or tilt/blur exit 4 f | 2–13 f; never opacity-only |
| Talking-head push | ×1.03–1.15 in 6–15 f, peak 1–4 %/f | creep 0.3–2 %/s in 3D worlds |
| Zoom-out (TH) | ×0.83–0.85 in 12–13 f, loudest SFX | hook zoom-out 1.29→1.0 in 21 f |
| Zoom-through | 13–24 f, per-frame factor peaking 1.25 | ×1.78–×7.6 total |
| Whip | 10–17 f in, ~2× as long out, cut on velocity peak | 5 f out + 4 empty + 12 f in |
| White/colour flash | 2–3 f, max 1× per video for pure white | strobe chains up to 13 f |
| Hold before a big move | 3 f | 3–9 f |
| SFX offset | perceived transient 2–3 f before the visual event | 1–6 f |
| Fps | 30 for TH; 60 for pure-motion/UI beats | graphics on twos (12–15 fps) for hand-made feel |

## 1. Seams / transitions (no crossfade)
- **Cutting the curve** — outgoing shot gets a narrow velocity bell (zoom step/f 0.05→0.17→0.32→0.47→0.68→1.0→1.4→1.9→2.7→3.9→5.6 %), cut exactly on the peak; incoming is parented to the same motion and is near still at 0.1 %/f. A cut while still accelerating or almost stopped reads as jarring. [chrismoran]
- **Velocity-matched exit** — element accelerates out by ease-in 12 f (Δ 5,4,5,5,7,7,10,13,18,26,44,62 px/f → cut); next scene starts with the same direction and speed. [buksedits]
- **Cut on motion** — push to +1.7 %/f or drift to −17 px/f, cut on a motion-blur frame, new shot continues the vector ≥ 2 f (e.g. 53/14/8/6 px/f momentum). [shayancmc, ref-keynote-ui]
- **Land oversized** — incoming shot 10–30 % too big, expo-out −8.6/−4.4/−3.3/−2.6/−2.0 %/f; B-roll ~20 f, TH ~6 f. [A19, ref-keynote-ui]
- **Macro zoom-out back to camera** — hard cut to 4–5.1×, log-interpolate to 1.0 in 12–18 f (5.1→3.79→2.94→2.37→2.0→1.73→1.52→1.375→1.27→1.19→…→1.0), zoom blur b = ln(s_max/s_min) fading to 0 in 12 f, caption arrives in the last 4 f on the zooming layer. [theeditroomx]
- **Return with rotated big caption** — footage 1.79→1.0 S-curve (4 f slow, peak −0.1/f at f7–11, calm ~25 f); caption 1.74→1.0 with rotation −1.5→−5.9°→+1.8°→0 by f20; caption starts 1–2 f before the cut. ["Trust the process"]
- **Zoom-through into a UI element** — camera falls into an icon/screen, per-frame factor 1.01→1.07→1.15→1.25→1.13 (×7.6 in 24 f); its inside becomes the next scene; motion blur only on the last 2–3 f. Mirrored version as hook exit: expo-out 2.4→1.0 in 22 f, 3 f hold, mirrored ease-in 13 f out. [olafmotion, simo.dsgn, 3D-world refs]
- **Push-through-Z** — old 1→2.4 + blur 0→20 + opacity→0; new 0.7→1 + blur 14→0 from behind; ease-in-out 8–16 f. [ref-seamless-2]
- **Rack-focus dissolve** (the one acceptable "dissolve") — old blur 0→14 px + fade, new blur 14→0, overlap 3–5 f; heavy version 30–40 px. [ERA transitions, pin-1086]
- **Morph as seam** — the graphic becomes the next graphic: dot → circle wipe (radius 72→105→194→377→569→663→718→756→784→799 px in 10 f, biggest growth f3–4) → accent dot → avatar; bar → triangle in 4 f (195→578 px) → shrinks 20 px/f → next bullet (28 f total); screenshot → card 7 f → 3D ring of ~12 cards 10 f, then one carousel turn per VO phrase (~6 f with blur). Morph snap 4–6 f + blur-in. [adiishere, shazyy, framekush, olafmotion]
- **Card whip** — 5 f out, 4 empty frames, 12 f back in at −8° with ease-out. [marksierraa]
- **Whip rotation with text lead** — text tilts first (2 f), then the whole scene tears away with rotational blur (4–6 f), 10–15 f total; whoosh 5 f before the picture. [Solution Wagon]
- **3D card flip with hidden colour change** — 2 f to edge-on, background switches (white→#203CEF) on the edge frame, 3 f back. [ant.lon]
- **Colour swap as cut** — stage colour flips in 2–6 f while one element carries over the seam; hide the flip inside a motion frame. [pin-1414, presetify, floating-ui]
- **Colour strobe** — the same frame in 3–6 grades × 2–3 f (0.4–0.8 s). [3D-world refs]
- **Pixel-block wipe** — blocks 1/12 width, red/white/black, 4 f on / 4 f full / 4 f off. [3D-world refs]
- **White strobe (60 fps)** — 3 f white · 2 f old · 3 f white · 2 f new · 3 f white = 0.22 s. [hosseinhosseinnezhad]
- **Built transition chain** — burn 6 f → streaks 4 → white 6 → glitch 2 → noise 3 → letterbox 2 → scanline 3 (reads "built", not preset). Use once. [hossein]
- **Glitch as punctuation** — 2 f false colour + 1 f dark + 2 f mosaic (~120 px blocks), max 2× per video. [amiri.vp]
- **White flash (levels)** — out = A + B·img: A250/B0.005 → 232/0.034 → 185/0.15 → 60/0.51 → normal; luma 251/237/204/120 over 4 f; next camera move already runs underneath. ["Trust the process", A19]
- **Exposure flash via tone curve** — 1 − (1 − x)^p with p 1.4→2.1→3.0→white frame→new page; TH→TH +1.7 EV last frame out, +3.3 EV first in. [ref-editorial]
- **Blur-ramp cut** — out σ 1/2/4/6/8 over 4–5 f, one glue frame (white/invert), in σ 13→8→sharp over 4–6 f with scale settle. [A19]
- **Blur cut (simple)** — new shot starts blurred and sharpens in 4–6 f. [gp__multimedia, ant.lon, dopemotionzone]
- **Light-painting flash** — ellipse around the speaker (trim 0→100 % in ~3 f, white core + accent glow), radial fill 0→100 % in 2–3 f, hold 2–3, decay 3–4, cut on the peak; chapter borders only. [render.rrush]
- **Light leak** — 8 f with 2 pure-white frames hiding a zoom jump; ring version starts at the face (luma 57→83→129→195→171→144→83→38), cut on the peak. [bhavinipanjwanii, A19]
- **Camera iris on a literal word** ("zooms in") — close 3 f, hold 2, open 4 + shutter click. [socialcontentking]
- **Blinds / scanline** — 4–6 f, ~4 px stripes, old colour tints the new image for 2 f. [A19, haniarteq]
- **Liquid wipe** — area doubles per frame in, halves out, 1-f peak at ~70 % coverage, cut on the peak, white edge, 18 f. [A19]
- **Ring wipe from the chest** — centre at chest, radius ~85 px/f linear (110→1070 in 12 f), 2–3 px bright contour. [render.rrush]
- **Foreground object wipe** — a blurred banknote/object covers the frame 2–3 f, cut underneath; or it scales ×6 in 2 f into the lens. [vani, render.rrush]
- **Vertical scroll as time jump** — ~15 f ease-in, peak at 1/3–45 % (47–66 px/f), ~28 f expo tail; caption stays on the old shot and scrolls out. [shayancmc, A19]
- **Push-out into a phone** — 55 % of the way in 4 f, expo tail to ~30–40 % scale; blur only on the 3 fastest frames. [shayancmc]
- **Shrink-to-tile** — footage 1.0→0.62 in 7 f ease-out into an IG/feed card or avatar tile (mask radius 0→55 px, 9:16→1:1). [omgadrian, vani]
- **Silhouette matte flash (opener)** — person filled red 2 f, white 3 f, then the real image: a 5-frame hook without a cut. [ara.editorr]
- **Panel drop** — full-frame presenter slides in 6 f into a bottom panel (radius ~200 px, accent edge), head stays in front of the edge, B-roll fills the top. [williamscxtt]
- **Hard cut, object already in flight** — first frame of the new scene shows the object mid-flight with motion blur; decoration layer (grid, line) stays constant. [motion graphic edits]
- **Text as the cut** — old text disappears on the cut frame, new starts 1–3 f later; or text 1–2 f before the picture to glue a seam. [A19, bhavini, adiishere]
- **Hold before the big move** — 3–9 nearly frozen frames, then the move pops. [A19, buksedits, pashanim, simo]

## 2. Entrances and exits
- **Blur-in per word** — opacity + blur 6–8 px→0 in 4–6 f, stagger 5 f, no scale; sharpness peaks exactly on the landing frame. [omgadrian, Apple spec, starbucks]
- **Blur-fade + darken** — opacity 0→99 % in 7–10 f, rise 22 px, width +2.7 % only; colour keeps darkening #9A9A9A→black over 10–12 f. [Solution Wagon]
- **Defocus reveal** — σ 10–14 px at ~30 % opacity → sharp in ~6 f, words 4–5 f apart, small sans 1–2 f after the script word; exit: whole block blurs away in 2–3 f. [heysumanht]
- **Grey→white emphasis** — word arrives at 55–75 % grey, turns white in 3–6 f; coming words wait at 40–50 % grey (karaoke preview). [ant.lon, render.rrush, pashanim]
- **Flicker-on/off** — 4–6 f, opacity 100/40/80/40/100 %. [ant.lon]
- **Typewriter** — 1 char/f (or ~1.7 f/char with 30 px rise + 4.7 f fade); caret no blink. [ara, theeditroomx, ref-keynote-ui]
- **Scramble/decode** for numbers — 6 f of random characters before the value. [mahdiology]
- **Grow from depth** — scale 0.12→1.0 in 8 f, no overshoot, stagger 7–8 f, all props share one gobo shadow. [mahdiology]
- **Expo rise** — word at final position rises from +300 px easeOutExpo ~13 f (188/100/60/38/24/15/9/5/3/1/0), linear opacity 6.5 f; words 2–9 f before speech. [ref-editorial]
- **Tracking collapse** — claim/location starts +40–60 % tracking, closes in ~10 f. [olafmotion, simo]
- **Glyph cascade** — glyph i starts at t0 + 0.29·i f, per-glyph opacity in ~1.7 f, no movement. ["Trust the process"]
- **Spring caption (when overshoot IS wanted)** — 52 px from the right, damping 0.27/f, ω 0.54 rad/f: +34→+17→0→−10.8→+2.3, calm after 13 f; with blur 2.5→0. [vani]
- **AE expressions (read from screen)** — bounce `A·e^(−6t)·cos(2π·2.5·t)`, stagger 0.06 s/char; scale pop `100 % + 50 %·cos(2π·2·t)/e^(8t)` (undershoot −6.8 % at 0.25 s), stagger 0.03 s. [dnyxstudioss]
- **Container first** — empty pill/box 2–4 f before its text; box wipe ease-out 10 f to full line width. [A19, heysumanht]
- **Strech instead of fly (pill)** — left edge fixed, width 0→95→240→405→515→553 px in 5 f, tilt −13.4°→+6.6→−2.9→+1.3°, gloss/text 2 f behind the shape. [vani]
- **Phone/card pop** — linear growth 82 px/f, +6 % overshoot for 2 f, settle 3 f, stagger 5–6 f between phones. [adiishere]
- **Logo assembly** — 5 parts with motion blur at offsets 1/2/4/5 f, then a 1.6→1.0 scale snap in 2 f as a hard beat. [marksierraa]
- **Object grid quantities** — 10 per row, new row every 6–8 f, each row ghost 30 %→100 % in 3 f (70 objects in 1.4 s). [christianwolf]
- **Asymmetric 3D tilt exit** — in 10 f slow, out 4 f as rotateX ~30° + y +72 px + motion blur. [Solution Wagon]
- **Exit by subtraction** — everything except the hero fades over ~19 f; hero moves 8 f before the cut. [ref-keynote-ui]
- **Radier exit** — right→left ~1 char/f. [shayancmc]

## 3. Camera
- TH punches are short: 6–15 f, ×1.03–1.15; zoom-outs ×0.83–0.85 in 12–13 f. Zoom in fast, zoom out slow only when it is a creep. Camera never overshoots — overshoot lives in objects.
- Hook camera rush back 1.31/1.24/1.19/1.16/1.13/1.11/1.09/1.07/1.05(f10)/…/1.0(f20), plus barrel distortion k1 0.86→0.02 to sell "3D". [vani]
- Creeping push/pull 0.3–2 %/s linear as the base layer in 3D/illustrated worlds; accent move every 10–15 s. [3D-world refs]
- Truck push 120–290 px/s (1920 wide) for 2 s, then hold; stop the camera on the punchline. [3D-world refs]
- One camera, no cut: macro → wide over 2.2 s (≈3.7× pull, 29 f @25). [Apple spec]
- B-roll zoom around a fixed anchor (1.86→1.0, ~38 f, peak −0.07/f); anchor outside the frame reads as a slide. ["Trust the process"]
- 90° camera roll 29–34 f cubic-bezier(.68,−.03,.26,.99), pivot off-centre, next text pre-rotated. [ref-editorial]
- Parallax pan 3 layers ×1.00/×1.43/×1.81 on one curve cubic-bezier(.368,.013,.137,.865), deeper layers 0.24/0.88 f later. [ref-editorial]
- Keep the camera rolling ~1°/f across hard cuts while a circle shape stays fixed in position (brain → eye → spotlight). [How to edit viral reels]
- Crop steps instead of a second camera: MCU → offset → ECU per cut; no punch mid-sentence. [haniarteq]

## 4. Type systems and type animation
- **Small-big-small staircase** — feeder 22–35 px top left, main word 70–130 px cap, follow-up bottom right; small line over big word ≈ 1:4. [Solution Wagon, christianwolf, shazyy]
- **Serif as the punchline voice** — whole captions in serif (omgadrian, amiri) or serif-italic numerals ("no. 2" at 350 px, ant.lon); accent via italic/serif, never a second grotesk. 7/9 pure-motion pieces use SF Pro/Apple grotesk.
- **Weight swap instead of colour** for faceless one-word VO: 0.25–0.5 s per word centred, regular↔bold. [shazyy, marksierraa]
- **Text behind the head** is standard (5/8 edit-creator reels): head covers 10–30 % of the letters; extensions: words on a circular path around the person (~600 px circle, 30–40° in 2 s, front/back matte), extruded 3D word behind; logo behind the head scaling 0→1 in 4 f. [ara, gp, socialcontentking]
- **Giant keyword** — condensed 17–37 % frame height behind the head; enter with ~2 f letter offsets or a 2–6 f bulge warp; exit hard cut. [A19]
- **Difference blend** instead of rotoscoping for text "behind the hands". [theeditroomx]
- **Counters are always animated**: 1 value per frame with linearly falling step (2030→1919 in 14 f, step 16→3) over images cutting every 2–3 f; count-up 0→450,000 in 76 f ease-out (90 % at 55 % of time) with hearts Ø 40–150 px every 3–5 f; odometer ~3 f per digit with vertical blur; append characters ("7"→"75"→"75%"). [amiri, gp, shazyy, omgadrian]
- **Ellipse ring around a word** — trim from the right end counter-clockwise 0/27/45/56/67/74/85/91/95/97/99/100 % in 18 f expo-out. [theeditroomx]
- **Highlighter wipe** — dark accent from the left 22 f ease-out, glyphs turn light. [ref-editorial]
- **Script write-on** — ~1 glyph/f, last letters slow (1.0/1.4/1.4/1.9/3.0/5.5 f per letter), 12–15 f total. ["Trust the process"]
- **Typeface morph on one anchor word** — glyph crossfade marker-serif→Didot→script→Helvetica in 6–10 f across cuts. [pin-9268]
- **Ghost type** — outline giant word at 10–15 % grey behind the object, ~150 ms after it. [cinematic-ai-mg]

## 5. Captions
- Chest/face height (y 50–78 %), never a bottom bar; fixed positions (sentence pre-centred, words appear in place, line never re-centres).
- Grey karaoke: inactive #9C9C9C, active white; second line in a gradient, leading −15 %, sentence dot in the accent as a signature. [williamscxtt]
- Caption pre-roll 1–2 f before the cut on the scaling layer.
- Summarise instead of transcribing when the visual carries the line.
- Two-layer caption shadow σ5/.95/+3 px + σ13/.7/+5 px; frosted-glass bar with real backdrop blur, ~35 % darkening, r ~20 px, appearing 3 f before the word. [ref-editorial, heysumanht]
- Big-word caption: heavy caps ~165 px, pop 105–107 %→100 in 2–3 f. [ref-keynote-ui]

## 6. UI mockups and proof
- "The UI is the caption": render the spoken line inside a native app element (iMessage, notification, search bar, Finder, IG profile) with real app colours/type (SF Pro, 9:41) and state gags (Follow→Following, Delivered→Read).
- Breakdown board: foreign clip 370×660 with original audio + label pills + bullets, each line appears hard on its spoken word — zero animation, 50 % of runtime. [personalbrandlaunch-3]
- Raw-file waveform card with playhead as proof and progress bar. [amiri]
- Click: hover lift 39 px in 3 f, press 0.75 in 4 f, hold 3, release with overshoot 1.125 over 6 f; ripple 12→190 px in 6 f. [ref-keynote-ui, motionthekx, kreatively]
- Cursor: macOS arrow, flies straight rotated +23.5° at ~75 px/f, un-rotates in 4 f on landing. [ref-keynote-ui]
- Toggle: width grows symmetrically 3/13.5/26/44/62/81/101/110/111/102/92/86.5/92/100 % in 14 f, knob 1 f later 0→126→93→100 %; colour starts ~0.4 s before the slide; shadow longer at speed. [ref-editorial, pin-1069]
- Tracked arrows stick to the object from frame 0; an arrow can become the reading cursor that runs along the text line. [arrowffofficial_, shazyy]
- Hand-drawn marker ellipses (1.5 loops) around the named button. [inmenta_digital]

## 7. Depth and 3D
- Z-sandwich: plate → panels → light/lightning → person (matte) → caption — the strongest premium effect.
- ≥ 3 depth layers (blurred background with lights, sharp subject, foreground text/prop/occluder); background lights as bokeh circles 2–5 % of frame width. [3D-world refs]
- One light; shadows move with objects (contact + ambient); card shadow starts large (offset ~18 px, blur ~30) and tightens on landing (~8 px). [floating-ui, pin-1069]
- Depth without 3D: blurred foreground silhouettes in corners, soft drop shadows under cards. [starbucks, motion graphic edits]
- Tilted scroll plane rotateY 10–15° with per-row rack focus 0→6–10 px, blur only while moving, 1.6 s hold. [the-takeover]
- Numbers/lists as objects: 500+ as a crowd of 500 figures, list items as icons spawning behind a walking figure, 75/25 % as a voxel flag. [3D-world refs]

## 8. Colour and light
- Off-white/off-black, never flat #FFF/#000 (#F5F5F5, #FDFEF9, #F9F9F9, #131619, tinted darks #27120e/#1a1a19 + radial fall-off or 2–4 % grain).
- Accent with tonal values (light #E1F90F / base #D9F00C / shadow #C4D91C→#727528), not one flat swatch. [editing-storytelling]
- Colour decoupled from motion: colour lands/changes 2–5 f apart from position; accent typed in colour, then cools to grey in ~4 f.
- Grade shift per word in one shot: three times of day in 1.0 s (~10 f each, 10 f grading shift). [gp__multimedia]
- Grey→colour as a retention hinge (act 1 fully desaturated, colour returns with the presenter). [la-mente]
- Base colour per chapter, 2 constant accents across the film. [3D-world refs]
- One full-frame accent field at the core sentence (e.g. orange #FC5800 for 53 f). [shazyy]

## 9. Timing and rhythm
- Elements leave ~8 f before their word and land on the onset; text accents 2–6 f before the word; cuts 0–3 f before the sentence, never mid-word.
- Talking-head cuts: ≤ 0.14 s before the first word transient.
- Card rhythm ~10 f per card (24 fps); stock montage 5–6 f per cut for "hard/heavy"; B-roll montage 0.6–1 s per shot carried by UI that grows across 3–6 shots.
- Energetic 3D/illustration: 2–3 s per shot average; calm one-takes 6–28 s only with a new object every 2–4 s.
- Graphic events on a musical grid (e.g. every 2.83 s at ~85 BPM, double hits 0.18 s apart).
- Signature transition repeated ≥ 3× (that repetition is what makes it a style); pure white flash max 1×.
- Ending: loop back to the opener frame, or hold the end frame 0.8–1.2 s; a CTA held 7 s (28 % of runtime) is too long.

## 10. Sound (measured from onsets; not human-auditioned)
- Perceived SFX transient 2–3 f before the visual event; whoosh 3–6 f before a whip peak.
- Text pieces: one click per word; UI pieces: hits out of silence (−90 dB → hit) or morphs on kicks.
- SFX pairs 0.33–0.35 s apart (whoosh + hit) on object whips; tick chains 0.35–0.7 s on spawns.
- A big level jump = a big moment (+20 to +31 dB onto the drop/cut); music break (−30 dB) 1.5 s before the logo.
- Density in 3D-world films ≥ 0.8 transients/s; bed 8–18 dB under VO. Three of seven premium TH reels had no music and no SFX at all — silence is a valid choice.


## Aus eigenen Skills (gemessen, 11/2026)
- **Wort-Bumps:** Headline federt pro betontem Wort: `scale = 1 + A·e^(−0.2t)·sin(0.57t)` (t in Frames), A ≈ 0.06, sichtbar +2–4 %, Pivot links unten.
- **Kamera-Kicks:** die ganze Bühne +0.5–2.5 % in 1.5 f, Abklingen τ ≈ 4.5 f, im Median alle ~18 f — hält Erklärvideos lebendig ohne Zappeln.
- **Nachfedern nach Auftritt:** +2 % in 3 f, dann settle.
- **Roter Faden:** ein festes Objekt (Fortschritt, Figur, Leiste) begleitet das ganze Video; Platzhalter füllen sich auf dem gesprochenen Wort; Objekte gehen dorthin ab, wo die Handlung weitergeht.
- **Kamera im Fenster:** UI-Fenster steht, die Kamera fährt auf der Fläche dahinter.
- **Text bekommt nie Motion Blur.** Blur nur als durchgehender Schmier (≥ 20 Subsamples). Nichts von außerhalb des Bildes reinschieben, außer bei einem bewussten Whip.
- **Gemessene Übergänge (noch nicht als JSON):** Halbton-Wipe (4–5 f Punkte wachsen → 2–3 f fast schwarz → 5 f öffnet von der Mitte), Stempel-Slam (Feder-Scale 1.8–2.5 → 1), Kachel-Welle (~64 px Kacheln, 7 f), Block-Glitch (14×8 Blöcke, 25–30 % Dichte, 2 f), Editor-Tippen ~70 Zeichen/s.
