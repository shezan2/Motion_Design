# Premium check — outtakes-launch-clients-9x16-v8.mp4

Sheet: `premium_sheet.jpg` (1 frame/s, render | reference).
Look at the sheet before ticking anything. Fill every box: `[x] PASS — evidence` or `[!] FAIL — evidence`; a FAIL the user accepts gets `(accepted by user: "<quote>")`.

## A. Measured

Orientation only — these numbers do not decide premium (see premium-calibration.json "finding").

- INFO: content in frame 0: 5% · corpus median 15%, you are below p50 · reference 37%
- INFO: detail coverage, median (share of the frame with content): 20% · corpus median 27%, you are below p50 · reference 26%
- INFO: detail coverage, emptiest 10 % of the video: 9% · corpus median 8%, you are below p75 · reference 13%
- INFO: largest content block, height share (median): 24% · corpus median 50%, you are below p25 · reference 95%
- INFO: still sample pairs: 0% · corpus median 5%, you are below p50 · reference 20%
- INFO: world changes per 10 s: 18.9 · corpus median 23.2, you are below p50 · reference 23.9
- INFO: longest stretch in one world (s): 3.8 · corpus median 3.9, you are below p50 · reference 2.8

## B. Checklist (from premium-checks.md)

### A. Motion
- [!] FAIL — deliberate: older headache lines step back by opacity and the ruled-out sport chips and the chip row fade out with no move (a fade with a move read as a jerk in the smoothness check). Every landing is eased: headaches slam in expo-out, UI with the spring, slot lines on one easeInOutCubic roll; idle creeps linear by design  ← No linear moves and no plain opacity fades. Text/photos/products land expo-out or blur-in; overshoot only on UI pops/logos/pills (+5–13 %, ≤ 2 oscillations, settle ≤ 26 f).
- [x] PASS — headache slams 7 f, landings 12-32 f (cards, sheet), slot rolls 12 f (10 f after the map), presses 8 f, pushes 22-28 f; library curves (SETTLE, SET15, MORPH, pchip, easeInOutCubic)  ← Measured curve shapes, not one generic ease: landing 13–34 f, snaps 4–6 f, exits 2–13 f as ease-in into the cut.
- [x] PASS — 4-sub-frame blur from a 120 fps render (about 0.75x travel), sharp on landings; on the single fastest frames of the reel flicks and the pushes the sub-frames show as stacked copies  ← Motion blur only while moving (blur ≈ 0.7–1.0× travel); sharpness peaks on the landing frame.
- [x] PASS — headaches on a 14 f beat, cards 4 f, chips 1.6 f, profile body 3 f, free days 2 f, grid tiles by distance  ← Children staggered (words 2–6 f, layers 4–7 f, small UI parts 1 f, big objects 5–6 f); colour, position and scale keyframes decoupled.
- [x] PASS — VO cut: each phrase sits on its beat through the time map ('Whatever you play' on the statement, 'See their price' on S$65, 'Your photos come to you' on the delivered photo); the headaches and the reel carry no voice; SFX cut: hits on each headache, UI beats on the finger's taps  ← Every element lands on its word onset; nothing animates on filler words without a reason.
- [x] PASS — the headaches drift and zoom while they pile up; reading holds carry a camera creep, breathing slot lines, the request shimmer and the free-day dots; QA's only frozen span is the end card hold  ← Holds are either dead-still with purpose or carry an intentional idle (glow pulse, 3–6 px drift) — never a frozen, lifeless second; never a random wobble.
- [x] PASS — pushes easeInOutCubic, the camera never overshoots; the tool's camera-overshoot flag (17.8 s) is the booking sheet landing with the UI spring, accepted in the show gate  ← Camera never overshoots; TH pushes 6–15 f ×1.03–1.15; slow 2 s zooms are not what the references do.

### B. Seams
- [x] PASS — no dissolves anywhere; lines roll, pages push, the light comes on under the reel  ← Zero crossfades between shots (rack-focus dissolve 3–5 f overlap is the only dissolve).
- [x] PASS — the headaches fly up as the light comes on and the first sport rises in, reel push, slot roll, container morph (card -> profile), sheet rise, push up into match day, push left to the delivered photo, zoom-out into the grid, fold into the wordmark  ← Every scene change is built: motion (cut on velocity peak), morph, object over the seam, light/colour, or a hard cut **on a speech onset**. No undesigned hard cut between graphic beats.
- [x] PASS — the push (reel seams, into match day, to the delivered photo) and the slot roll (8x); no white flash (the light comes on over 8 f)  ← One signature transition, repeated ≥ 3×, used at chapter borders; pure white flash max 1×.

### C. Frame filling (critical for 3D/illustrated worlds)
- [x] PASS — the headaches on #0f0f11 (luma about 15, above 8), light scenes on #e5e9ec, dark scenes on #0f0f11  ← Luma > 10 on ≥ 60 % of the frame (median); light sets ≥ 90 %. No frame > 1 s with > 60 % pixels below luma 8.
- [x] PASS — near-black #0f0f11 with a soft glow under the headaches and the green glow rising from below at the end  ← Dark scenes are tinted (e.g. #27120e, #1a1a19, #2a3123), never #000; centre:corner brightness 1.4–2.3:1 with the key light on the subject.
- [x] PASS — n/a for a flat UI film (no 3D or illustrated world)  ← Every shot has a space behind the subject (floor + back wall, or a blurred background illustration) and ≥ 2 visible light sources/bokeh points.
- [!] FAIL — as in v5-v7: measured median largest content block 24 % (target 40 %); the headache lines are about 5.5 % each (a 24 % stack), the reel words 13 %, the end wordmark about 10 %; UI shots 26-66 %  ← Subject/hero ≥ 25 % frame height in ≥ 90 % of shots, median ≥ 40 %; ≥ 1 close-up (≥ 60 %) per 30 s.
- [x] PASS — reel words 13 %, WHATEVER YOU PLAY, 11 % per line; the headaches and slot lines about 5 %: subtitle size or larger; no text below 3 % alone  ← Text: one keyword ≥ 10 % frame height in the negative space next to the subject, or a subtitle ≥ 5 % height; never text < 3 % as the only element.
- [x] PASS — 0 % static sample pairs measured; the headaches drift about 18 px/s with a 4.5 % push; later creep about 0.5 %/s; an accent move every 0.5-5 s  ← Camera alive: ≤ 55 % static frame pairs (energetic ≤ 20 %); creep 0.3–2 %/s; an accent move every 10–15 s.
- [x] PASS — n/a for a flat UI film; depth from shadows, the dimmed profile under the sheet, and the pushes  ← ≥ 3 depth layers with visible DOF.
- [x] PASS — the headaches black (0-2.7 s), light (2.7-17.8 s), dimmed grey under the booking sheet (17.8-23.2 s), near-black (23.2-32.6 s); green held back during the headaches  ← Base colour changes per chapter (every 15–20 s at the latest); exactly 2 accents constant.

### D. Look
- [x] PASS — #e5e9ec / #0f0f11 with radial glows and 5-7 % grain  ← Off-white/off-black with radial fall-off or 2–4 % grain instead of flat #FFF/#000.
- [x] PASS — the brand green arrives with the answer (PLAY, in WHATEVER YOU PLAY,, the keyword highlights, the Football chip, the free days, Pay, the CTA); the headaches have none: problem black and white, solution green tells the arc  ← One saturated accent, earned and placed on the payoff; semantic colours (red problem / green solution) only if they tell the arc. No muddy accent, no 3+ competing colours.
- [x] PASS — soft drop shadows from above on every card, chip and sheet  ← One light direction; shadows move and soften with the object (contact + ambient).
- [!] FAIL — as in v5-v7: OT Wordmark for headaches, statements and slot lines plus the site's own UI fonts (OT Display, OT Body, OT Label) in the rebuilt UI; all loaded from files  ← ≤ 2 type families (e.g. heavy grotesk + serif italic), fonts actually loaded, type composed into the frame (behind subject, ghost, staircase).
- [x] PASS — no burnt-in captions (the VO cut's captions are a separate .srt); headaches white on black, UI text ink on white  ← Caption contrast ≥ 4.5:1 at phone size; captions at chest/face height inside safe zones.
- [x] PASS — one beat per frame: the headaches, the sport reel, the statement, search + chips, cards, profile, calendar, booking, match day, photo, grid, wordmark; each slot line names what its frame shows  ← One idea per frame, max 2 elements per beat; each graphic is a literal picture of the spoken word, not a repeat of the caption.

### E. Hook and ending
- [x] PASS — frame 0 already shows the problem: NO PHOTOGRAPHER? is slamming in  ← Frame 0 already shows the concept (running counter, arrow on the subject, full diagram, or a 2–3 f cover frame); no empty typographic build-up longer than ~1 s on a blank canvas.
- [x] PASS — CTA (Find a Photographer pill) on screen 2.3 s; end hold 1.07 s (VO cut: 3.9 s while the voice says the CTA)  ← Ending loops to the opener or holds 0.8–1.2 s; CTA ≥ 2 s but not ≫ 3 s; CTA preferably as a UI object (profile card, Follow pill, typed DM keyword).

### F. Sound
- [x] PASS — house choice: onsets on the event frame, whoosh peaks on the fastest frame (sync check 35 PASS, median +0.17 f; direct check on the bed-free stem: all 64 cues within 2.2 f, median 0.42 f)  ← SFX transients 2–3 f before their visual event; one hit per seam/keyword; nothing on every frame.
- [x] PASS — 2.0 cues per second (upbeat: a hit on every headache)  ← Density matches the family: 3D-world films ≥ 0.8 transients/s; premium TH may be silent apart from voice.
- [x] PASS — one beat drop on the OUTTAKES lock, then silence  ← A deliberate level jump or music break marks the biggest moment.

### Negative reference

## C. Idea
- [x] PASS — the carrier runs through: the headache stack -> the sport reel -> the search bar -> chips -> AJ shotzs' card -> profile -> booking sheet -> the delivered photo; the slot names each step  ← The carrier / through-line of the approved concept is visible in the render
- [x] PASS — real photographers, real photos, the site's copy; the headaches are the user's own; example date, free days and chip list disclosed  ← No placeholder content (letters, grey bars, lorem, empty cards)

