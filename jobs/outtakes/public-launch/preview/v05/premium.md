# Premium check — outtakes-launch-clients-9x16-v5.mp4

Sheet: `premium_sheet.jpg` (1 frame/s, render | reference).
Look at the sheet before ticking anything. Fill every box: `[x] PASS — evidence` or `[!] FAIL — evidence`; a FAIL the user accepts gets `(accepted by user: "<quote>")`.

## A. Measured

Orientation only — these numbers do not decide premium (see premium-calibration.json "finding").

- INFO: content in frame 0: 7% · corpus median 15%, you are below p50 · reference 37%
- INFO: detail coverage, median (share of the frame with content): 18% · corpus median 27%, you are below p50 · reference 26%
- INFO: detail coverage, emptiest 10 % of the video: 8% · corpus median 8%, you are below p75 · reference 13%
- INFO: largest content block, height share (median): 26% · corpus median 50%, you are below p25 · reference 95%
- INFO: still sample pairs: 0% · corpus median 5%, you are below p50 · reference 20%
- INFO: world changes per 10 s: 20.0 · corpus median 23.2, you are below p50 · reference 23.9
- INFO: longest stretch in one world (s): 3.2 · corpus median 3.9, you are below p50 · reference 2.8

## B. Checklist (from premium-checks.md)

### A. Motion
- [x] PASS — every landing eased (spring with start velocity, 1.5 % overshoot per the house UI rule); only the idle creeps are linear by design  ← No linear moves and no plain opacity fades. Text/photos/products land expo-out or blur-in; overshoot only on UI pops/logos/pills (+5–13 %, ≤ 2 oscillations, settle ≤ 26 f).
- [x] PASS — landings 26 f, presses 8 f, exits ease-in into the pushes; library curves (SETTLE, MORPH, pchip)  ← Measured curve shapes, not one generic ease: landing 13–34 f, snaps 4–6 f, exits 2–13 f as ease-in into the cut.
- [x] PASS — 4-sub-frame blur from a 120 fps render: blur only in motion, sharp on landings  ← Motion blur only while moving (blur ≈ 0.7–1.0× travel); sharpness peaks on the landing frame.
- [x] PASS — cards 4 f, profile body 3 f, grid tiles by distance  ← Children staggered (words 2–6 f, layers 4–7 f, small UI parts 1 f, big objects 5–6 f); colour, position and scale keyframes decoupled.
- [x] PASS — n/a here: no voiceover; UI beats land on the finger's taps  ← Every element lands on its word onset; nothing animates on filler words without a reason.
- [x] PASS — holds carry glow drift and a 0.5 %/s camera creep; the typing beat changes a letter every 2.6 f  ← Holds are either dead-still with purpose or carry an intentional idle (glow pulse, 3–6 px drift) — never a frozen, lifeless second; never a random wobble.
- [x] PASS — pushes easeInOutCubic, no camera overshoot  ← Camera never overshoots; TH pushes 6–15 f ×1.03–1.15; slow 2 s zooms are not what the references do.

### B. Seams
- [x] PASS — no dissolves anywhere  ← Zero crossfades between shots (rack-focus dissolve 3–5 f overlap is the only dissolve).
- [x] PASS — reel push, container morph, sheet rise, push up, push left, zoom-out, fold-in  ← Every scene change is built: motion (cut on velocity peak), morph, object over the seam, light/colour, or a hard cut **on a speech onset**. No undesigned hard cut between graphic beats.
- [x] PASS — the push (reel seams, push into match day, push left); no white flash  ← One signature transition, repeated ≥ 3×, used at chapter borders; pure white flash max 1×.

### C. Frame filling (critical for 3D/illustrated worlds)
- [x] PASS — light scenes on #e5e9ec; dark scenes on #0f0f11 (luma about 15, above 8)  ← Luma > 10 on ≥ 60 % of the frame (median); light sets ≥ 90 %. No frame > 1 s with > 60 % pixels below luma 8.
- [x] PASS — near-black #0f0f11 with the green glow rising from below  ← Dark scenes are tinted (e.g. #27120e, #1a1a19, #2a3123), never #000; centre:corner brightness 1.4–2.3:1 with the key light on the subject.
- [x] PASS — n/a for a flat UI film (no 3D or illustrated world)  ← Every shot has a space behind the subject (floor + back wall, or a blurred background illustration) and ≥ 2 visible light sources/bokeh points.
- [!] FAIL — the reel words are about 13 % tall (they fill the width) and the end wordmark about 10 %; every other shot is 26-66 % (cards, profile, sheet, photo band, delivered photo as the close-up)  ← Subject/hero ≥ 25 % frame height in ≥ 90 % of shots, median ≥ 40 %; ≥ 1 close-up (≥ 60 %) per 30 s.
- [x] PASS — reel words 13 %, WHATEVER YOU PLAY, 11 % per line; UI scenes carry their own UI as the subject  ← Text: one keyword ≥ 10 % frame height in the negative space next to the subject, or a subtitle ≥ 5 % height; never text < 3 % as the only element.
- [x] PASS — 0 % static sample pairs measured; creep about 0.5 %/s; an accent move every 4-8 s  ← Camera alive: ≤ 55 % static frame pairs (energetic ≤ 20 %); creep 0.3–2 %/s; an accent move every 10–15 s.
- [x] PASS — n/a for a flat UI film; depth from shadows, the receding profile and the push  ← ≥ 3 depth layers with visible DOF.
- [x] PASS — light editorial grey for 0-20 s, near-black for 20-30 s; one accent (green) throughout  ← Base colour changes per chapter (every 15–20 s at the latest); exactly 2 accents constant.

### D. Look
- [x] PASS — #e5e9ec / #0f0f11 with radial glows and 5-7 % grain  ← Off-white/off-black with radial fall-off or 2–4 % grain instead of flat #FFF/#000.
- [x] PASS — the brand green, on the search button, the Football chip, the bookings and the CTA  ← One saturated accent, earned and placed on the payoff; semantic colours (red problem / green solution) only if they tell the arc. No muddy accent, no 3+ competing colours.
- [x] PASS — soft drop shadows from above on every card and sheet  ← One light direction; shadows move and soften with the object (contact + ambient).
- [!] FAIL — accepted deviation: OT Wordmark for statements plus the site's own UI fonts (OT Display, OT Body) inside the rebuilt UI; all loaded from files  ← ≤ 2 type families (e.g. heavy grotesk + serif italic), fonts actually loaded, type composed into the frame (behind subject, ghost, staircase).
- [x] PASS — no captions; UI text is ink on white  ← Caption contrast ≥ 4.5:1 at phone size; captions at chest/face height inside safe zones.
- [x] PASS — one beat per frame: word, search, cards, profile, booking, photo, grid, wordmark  ← One idea per frame, max 2 elements per beat; each graphic is a literal picture of the spoken word, not a repeat of the caption.

### E. Hook and ending
- [x] PASS — FOOTBALL, filled with a real match photo, is already moving on frame 0  ← Frame 0 already shows the concept (running counter, arrow on the subject, full diagram, or a 2–3 f cover frame); no empty typographic build-up longer than ~1 s on a blank canvas.
- [x] PASS — CTA (Find a Photographer pill) on screen 2.7 s; end hold 1.4 s  ← Ending loops to the opener or holds 0.8–1.2 s; CTA ≥ 2 s but not ≫ 3 s; CTA preferably as a UI object (profile card, Follow pill, typed DM keyword).

### F. Sound
- [x] PASS — transients on the event frame (sync check: 31 PASS, median offset -0.1 f); whoosh peaks on the fastest frame  ← SFX transients 2–3 f before their visual event; one hit per seam/keyword; nothing on every frame.
- [x] PASS — 1.5 transients per second  ← Density matches the family: 3D-world films ≥ 0.8 transients/s; premium TH may be silent apart from voice.
- [x] PASS — one beat drop on the OUTTAKES lock, then silence  ← A deliberate level jump or music break marks the biggest moment.

### Negative reference

## C. Idea
- [x] PASS — the carrier runs through: search bar -> AJ shotzs' card -> profile -> booking sheet -> the delivered photo  ← The carrier / through-line of the approved concept is visible in the render
- [x] PASS — no placeholders: real photographers, real photos, the site's copy; example date disclosed  ← No placeholder content (letters, grey bars, lorem, empty cards)

