# Premium check — outtakes-launch-clients-9x16-v7.mp4

Sheet: `premium_sheet.jpg` (1 frame/s, render | reference).
Look at the sheet before ticking anything. Fill every box: `[x] PASS — evidence` or `[!] FAIL — evidence`; a FAIL the user accepts gets `(accepted by user: "<quote>")`.

## A. Measured

Orientation only — these numbers do not decide premium (see premium-calibration.json "finding").

- INFO: content in frame 0: 17% · corpus median 15%, you are below p75 · reference 37%
- INFO: detail coverage, median (share of the frame with content): 22% · corpus median 27%, you are below p50 · reference 26%
- INFO: detail coverage, emptiest 10 % of the video: 11% · corpus median 8%, you are below p75 · reference 13%
- INFO: largest content block, height share (median): 24% · corpus median 50%, you are below p25 · reference 95%
- INFO: still sample pairs: 1% · corpus median 5%, you are below p50 · reference 20%
- INFO: world changes per 10 s: 18.2 · corpus median 23.2, you are below p50 · reference 23.9
- INFO: longest stretch in one world (s): 4.5 · corpus median 3.9, you are below p75 · reference 2.8

## B. Checklist (from premium-checks.md)

### A. Motion
- [!] FAIL — deliberate: three small exits/entrances are plain fades (the ruled-out sport chips, the chip row as the results come up, the chat's typing dots); a fade with a move read as a jerk in the smoothness check. Every landing is eased: chat messages and DM threads with the UI spring, statements scale in, slot lines on one easeInOutCubic roll; idle creeps linear by design  ← No linear moves and no plain opacity fades. Text/photos/products land expo-out or blur-in; overshoot only on UI pops/logos/pills (+5–13 %, ≤ 2 oscillations, settle ≤ 26 f).
- [x] PASS — landings 12-32 f (messages, cards, sheet), slot rolls 12 f, presses 8 f, pushes 22-28 f; library curves (SETTLE, SET15, MORPH, easeInOutCubic)  ← Measured curve shapes, not one generic ease: landing 13–34 f, snaps 4–6 f, exits 2–13 f as ease-in into the cut.
- [x] PASS — 4-sub-frame blur from a 120 fps render (about 0.75x travel), sharp on landings; on the fastest frames of the pushes (to the DMs, into match day) the sub-frames show as stacked copies  ← Motion blur only while moving (blur ≈ 0.7–1.0× travel); sharpness peaks on the landing frame.
- [x] PASS — chat messages 12 f, DM threads 10 f, cards 4 f, chips 1.6 f, profile body 3 f, free days 2 f, grid tiles by distance  ← Children staggered (words 2–6 f, layers 4–7 f, small UI parts 1 f, big objects 5–6 f); colour, position and scale keyframes decoupled.
- [x] PASS — VO cut: 'Whatever you play, find a photographer for it' on the turn, 'See their price' on S$65, 'Pick your date' on the calendar, 'Your photos come to you' on the delivered photo; act 1 carries no voice; SFX cut: UI beats land on the finger's taps and the chat's messages  ← Every element lands on its word onset; nothing animates on filler words without a reason.
- [x] PASS — act 1 floats up slowly (about 10 px/s) with a 4 % creep, the statements keep growing while they hold, reading holds later carry a camera creep, breathing slot lines, the request shimmer and the free-day dots; QA's only frozen span is the 0.5 s calendar hold  ← Holds are either dead-still with purpose or carry an intentional idle (glow pulse, 3–6 px drift) — never a frozen, lifeless second; never a random wobble.
- [x] PASS — pushes easeInOutCubic, the camera never overshoots; the tool's camera-overshoot flags (21.3 s, 32.6-32.7 s) are the booking sheet and the grid tiles landing with the UI spring, accepted in the show gate  ← Camera never overshoots; TH pushes 6–15 f ×1.03–1.15; slow 2 s zooms are not what the references do.

### B. Seams
- [x] PASS — no dissolves anywhere; lines roll, pages push  ← Zero crossfades between shots (rack-focus dissolve 3–5 f overlap is the only dissolve).
- [x] PASS — push from the team chat to the DMs, the chat dims under the statement, the chat flies up as the answer rises, slot roll, container morph (card -> profile), sheet rise, push up into match day, push left to the delivered photo, zoom-out into the grid, fold into the wordmark  ← Every scene change is built: motion (cut on velocity peak), morph, object over the seam, light/colour, or a hard cut **on a speech onset**. No undesigned hard cut between graphic beats.
- [x] PASS — the push (team chat -> DMs, into match day, to the delivered photo) and the slot roll (8x); no white flash  ← One signature transition, repeated ≥ 3×, used at chapter borders; pure white flash max 1×.

### C. Frame filling (critical for 3D/illustrated worlds)
- [x] PASS — light scenes on #e5e9ec; dark scenes on #0f0f11 (luma about 15, above 8); the problem statement over a dimmed chat  ← Luma > 10 on ≥ 60 % of the frame (median); light sets ≥ 90 %. No frame > 1 s with > 60 % pixels below luma 8.
- [x] PASS — near-black #0f0f11 with the green glow rising from below  ← Dark scenes are tinted (e.g. #27120e, #1a1a19, #2a3123), never #000; centre:corner brightness 1.4–2.3:1 with the key light on the subject.
- [x] PASS — n/a for a flat UI film (no 3D or illustrated world)  ← Every shot has a space behind the subject (floor + back wall, or a blurred background illustration) and ≥ 2 visible light sources/bokeh points.
- [!] FAIL — measured median largest content block 24 % (target 40 %): the chat panels (62 %), cards, profile and sheet are large, but the end wordmark is about 10 % and the slot lines about 5 %  ← Subject/hero ≥ 25 % frame height in ≥ 90 % of shots, median ≥ 40 %; ≥ 1 close-up (≥ 60 %) per 30 s.
- [x] PASS — the two statements about 6 % of the frame per line (12 % as a block, at the safe width), the slot lines about 5 %: subtitle size or larger; no text below 3 % alone  ← Text: one keyword ≥ 10 % frame height in the negative space next to the subject, or a subtitle ≥ 5 % height; never text < 3 % as the only element.
- [x] PASS — 1 % static sample pairs measured; act 1 floats about 10 px/s with a 4 % creep, later creep about 0.5 %/s; an accent move every 2-5 s  ← Camera alive: ≤ 55 % static frame pairs (energetic ≤ 20 %); creep 0.3–2 %/s; an accent move every 10–15 s.
- [x] PASS — n/a for a flat UI film; depth from shadows, the dimmed chat under the statement, the dimmed profile under the sheet, and the pushes  ← ≥ 3 depth layers with visible DOF.
- [x] PASS — act 1 light grey, darkened under the problem statement (5.3-7 s); the turn and act 2 light with the green glow (7-20.9 s); dimmed grey under the booking sheet (20.9-27.8 s); near-black (27.8-38.5 s); one accent (green), held back in act 1 by design  ← Base colour changes per chapter (every 15–20 s at the latest); exactly 2 accents constant.

### D. Look
- [x] PASS — #e5e9ec / #0f0f11 with radial glows and 5-7 % grain  ← Off-white/off-black with radial fall-off or 2–4 % grain instead of flat #FFF/#000.
- [x] PASS — the brand green arrives only with the solution (the turn's EXACTLY, keyword highlights, the Football chip, the free days, Pay, the CTA); act 1 has none: problem grey, solution green tells the arc  ← One saturated accent, earned and placed on the payoff; semantic colours (red problem / green solution) only if they tell the arc. No muddy accent, no 3+ competing colours.
- [x] PASS — soft drop shadows from above on every chat panel, card, chip and sheet  ← One light direction; shadows move and soften with the object (contact + ambient).
- [!] FAIL — as in v5-v7: OT Wordmark for statements and slot lines plus the site's own UI fonts (OT Display, OT Body, OT Label) in the rebuilt UI and chats; all loaded from files  ← ≤ 2 type families (e.g. heavy grotesk + serif italic), fonts actually loaded, type composed into the frame (behind subject, ghost, staircase).
- [x] PASS — no burnt-in captions (the VO cut's captions are a separate .srt); chat text is ink on white/grey, statements white on dark or ink on light  ← Caption contrast ≥ 4.5:1 at phone size; captions at chest/face height inside safe zones.
- [x] PASS — one beat per frame: team chat, DMs, the problem, the answer, search + chips, cards, profile, calendar, booking, match day, photo, grid, wordmark; each slot line names what its frame shows  ← One idea per frame, max 2 elements per beat; each graphic is a literal picture of the spoken word, not a repeat of the caption.

### E. Hook and ending
- [x] PASS — frame 0 already shows the problem: the team chat asking 'anyone know a sports photographer for sat??', springing up into place  ← Frame 0 already shows the concept (running counter, arrow on the subject, full diagram, or a 2–3 f cover frame); no empty typographic build-up longer than ~1 s on a blank canvas.
- [x] PASS — CTA (Find a Photographer pill) on screen 2.3 s; end hold 1.07 s (VO cut: 4.0 s while the voice says the CTA)  ← Ending loops to the opener or holds 0.8–1.2 s; CTA ≥ 2 s but not ≫ 3 s; CTA preferably as a UI object (profile card, Follow pill, typed DM keyword).

### F. Sound
- [x] PASS — house choice: onsets on the event frame, whoosh peaks on the fastest frame (sync check 38 PASS, median +0.14 f; direct check on the bed-free stem: all 62 cues within 2.2 f, median 0.27 f)  ← SFX transients 2–3 f before their visual event; one hit per seam/keyword; nothing on every frame.
- [x] PASS — 1.7 cues per second  ← Density matches the family: 3D-world films ≥ 0.8 transients/s; premium TH may be silent apart from voice.
- [x] PASS — one beat drop on the OUTTAKES lock, then silence  ← A deliberate level jump or music break marks the biggest moment.

### Negative reference

## C. Idea
- [x] PASS — the carrier runs through: act 1 the chat panel (team chat -> DMs -> up and away under the two statements), act 2 search bar -> chips -> AJ shotzs' card -> profile -> booking sheet -> the delivered photo; the slot names each step  ← The carrier / through-line of the approved concept is visible in the render
- [x] PASS — real photographers, real photos, the site's copy; the chat lines are illustrative (generic names); example date, free days and chip list disclosed  ← No placeholder content (letters, grey bars, lorem, empty cards)

