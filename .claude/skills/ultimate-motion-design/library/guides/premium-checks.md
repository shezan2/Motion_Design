<!-- Video-Bibliothek guide · measured from reference videos; source accounts in brackets are citations -->
# 19. Premium checks — cheap vs. expensive (measurable)

Run these on preview contact sheets (1 frame/s over the full length, plus every transition frame by frame) **before** asking for approval, and compare side by side with the reference at the same sheet density. They complement the delivery QA (`director/scripts/qa.py`); the project's locked style memo (`project.py lock-style`) and the user's current instructions take precedence. Values come from the measured library (`motion-library.md`, `technique-catalog.md`).

## A. Motion
- [ ] No linear moves and no plain opacity fades. Text/photos/products land expo-out or blur-in; overshoot only on UI pops/logos/pills (+5–13 %, ≤ 2 oscillations, settle ≤ 26 f).
- [ ] Measured curve shapes, not one generic ease: landing 13–34 f, snaps 4–6 f, exits 2–13 f as ease-in into the cut.
- [ ] Motion blur only while moving (blur ≈ 0.7–1.0× travel); sharpness peaks on the landing frame.
- [ ] Children staggered (words 2–6 f, layers 4–7 f, small UI parts 1 f, big objects 5–6 f); colour, position and scale keyframes decoupled.
- [ ] Every element lands on its word onset; nothing animates on filler words without a reason.
- [ ] Holds are either dead-still with purpose or carry an intentional idle (glow pulse, 3–6 px drift) — never a frozen, lifeless second; never a random wobble.
- [ ] Camera never overshoots; TH pushes 6–15 f ×1.03–1.15; slow 2 s zooms are not what the references do.

## B. Seams
- [ ] Zero crossfades between shots (rack-focus dissolve 3–5 f overlap is the only dissolve).
- [ ] Every scene change is built: motion (cut on velocity peak), morph, object over the seam, light/colour, or a hard cut **on a speech onset**. No undesigned hard cut between graphic beats.
- [ ] One signature transition, repeated ≥ 3×, used at chapter borders; pure white flash max 1×.

## C. Frame filling (critical for 3D/illustrated worlds)
- [ ] Luma > 10 on ≥ 60 % of the frame (median); light sets ≥ 90 %. No frame > 1 s with > 60 % pixels below luma 8.
- [ ] Dark scenes are tinted (e.g. #27120e, #1a1a19, #2a3123), never #000; centre:corner brightness 1.4–2.3:1 with the key light on the subject.
- [ ] Every shot has a space behind the subject (floor + back wall, or a blurred background illustration) and ≥ 2 visible light sources/bokeh points.
- [ ] Subject/hero ≥ 25 % frame height in ≥ 90 % of shots, median ≥ 40 %; ≥ 1 close-up (≥ 60 %) per 30 s.
- [ ] Text: one keyword ≥ 10 % frame height in the negative space next to the subject, or a subtitle ≥ 5 % height; never text < 3 % as the only element.
- [ ] Camera alive: ≤ 55 % static frame pairs (energetic ≤ 20 %); creep 0.3–2 %/s; an accent move every 10–15 s.
- [ ] ≥ 3 depth layers with visible DOF.
- [ ] Base colour changes per chapter (every 15–20 s at the latest); exactly 2 accents constant.
Quick metric: per sampled frame compute share of pixels with luma > 10, share < 8, centre/corner luma ratio, and the subject bbox height (matte or detector); write them into the preview log.

## D. Look
- [ ] Off-white/off-black with radial fall-off or 2–4 % grain instead of flat #FFF/#000.
- [ ] One saturated accent, earned and placed on the payoff; semantic colours (red problem / green solution) only if they tell the arc. No muddy accent, no 3+ competing colours.
- [ ] One light direction; shadows move and soften with the object (contact + ambient).
- [ ] ≤ 2 type families (e.g. heavy grotesk + serif italic), fonts actually loaded, type composed into the frame (behind subject, ghost, staircase).
- [ ] Caption contrast ≥ 4.5:1 at phone size; captions at chest/face height inside safe zones.
- [ ] One idea per frame, max 2 elements per beat; each graphic is a literal picture of the spoken word, not a repeat of the caption.

## E. Hook and ending
- [ ] Frame 0 already shows the concept (running counter, arrow on the subject, full diagram, or a 2–3 f cover frame); no empty typographic build-up longer than ~1 s on a blank canvas.
- [ ] Ending loops to the opener or holds 0.8–1.2 s; CTA ≥ 2 s but not ≫ 3 s; CTA preferably as a UI object (profile card, Follow pill, typed DM keyword).

## F. Sound
- [ ] SFX transients 2–3 f before their visual event; one hit per seam/keyword; nothing on every frame.
- [ ] Density matches the family: 3D-world films ≥ 0.8 transients/s; premium TH may be silent apart from voice.
- [ ] A deliberate level jump or music break marks the biggest moment.

## Negative reference
"Money Typography" (stock AE template): flat cream #E2E2D9, low-contrast grey type (~1.6–2.0:1), muddy olive accent #6B6C48, fade 0→1 + scale 0.9→1.0 without character, baked static shadows under drifting props, ~1 s dead freeze, undesigned hard cut at 2.05 s, placeholder copy. Any of these in a preview = not premium yet.
