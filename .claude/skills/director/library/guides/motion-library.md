<!-- Video-Bibliothek guide · measured from reference videos; source accounts in brackets are citations -->
# 17. Measured reference library — style families

Distilled from ~100 frame-by-frame-analysed reels by top motion designers/editors (9:16 reels, 16:9 brand/tutorial pieces, UI micro-interactions). Every number below was measured from frames (scale/position per frame, luma, hex from pixels), not guessed. Use this file to **pick a style family** for a brief that has no reference, or to name what a user's reference belongs to. Techniques with full numbers live in `technique-catalog.md`; pass/fail checks in `premium-checks.md`.

How to use: (1) map the brief to 1 family (max. 2 — e.g. a TH family + a page family for chapter breaks), (2) take its canvas/type/motion defaults as the starting design direction, (3) still analyse any real reference the user provides — this library never replaces the user's own reference or the the project's locked style memo (`project.py lock-style`).

## Cross-family findings (what ~100 videos agree on)
1. **No crossfade** between shots in virtually every piece (exceptions: one light-leak, one 8 f UI→3D dissolve, logo fades). Seams are built from motion, light, colour or an object.
2. **Spring overshoot is rare.** Only UI pops, logos, pills overshoot (+5–13 %, settle 7–26 f, ≤ 2 visible oscillations). Text, photos, products and hero objects land with **expo-out** or **blur-in** and no overshoot. Premium brand spots (Apple, Starbucks spec ads) use zero overshoot.
3. **Landing is slow, switching is fast:** arrivals 13–34 f, snaps/morphs 4–6 f, exits 2–13 f (ease-in into the cut).
4. **One accent colour, semantically loaded** (green = money/solution, red = problem/pain); a second colour only as blurred glow (≥ 80 px blur). The accent is used **once as a full-frame field** at the core sentence (e.g. 53 f) or for chapter canvases.
5. **Text lives where the eye already is:** chest/face height (y 50–78 %) or behind the head; no editor in the set uses a classic bottom caption bar.
6. **Cuts sit on speech onsets** (≤ 0.14 s before the first word transient) in talking-head work; graphics land on the word, SFX 2–3 f *before* the visual event.
7. **Frame 0 already carries the idea** (counter already running, arrow already on the subject, full diagram on screen, or a 3-frame cover frame).
8. **Holds are dead-still or purposeful** — no idle wobble during a hold; 3 f hold before a snap, 1.2 s near-stillness before a claim, end frame 0.8–1.2 s.

## Families

### F1 · Dark talking head + one neon accent ("light carries the cut")
- Refs: vani.editor, render.rrush, ravix.mov, zarniliya.
- Canvas: crushed dark TH (black point 0–14, saturation +20–100 %); one accent (lime #A0D06C / neon green #7CFF4F glow / blue flash); red only for pain.
- Type: light sans lead (2 % frame height) + heavy/condensed punch (3–37 % height), giant keyword behind the head.
- Motion: hook camera rush 1.31→1.0 (×0.82 remaining/f), punch-in-flash 1.25×; signature light-painting flash only at chapter borders (4× in 23–45 s).
- Use: hook-heavy business reels, problem→solution. Neon risks looking cheap — keep glow as accent, not field.

### F2 · Chest lockup TH (script/serif keyword + small sans)
- Refs: _heysumanht, haniarteq, "Trust the process", shayancmc, edita.visuals, dopemotionzone.
- Canvas: one world colour across set/shirt/UI; lower third darkened.
- Type: script/serif italic 6–9 % height + small sans 1.8–2.5 % glued to its corner, ratio 1:3–4, overlap ~30 %.
- Motion: hook zoom-out 1.29→1.0 in 21 f; accent punch +3–4 % over 8–13 f; return-to-camera 1.77→1.0 S-curve ~25 f; caption pre-roll 1–2 f before the cut.
- Seams: hard jump cuts where text changes on the cut; blinds 4 f, levels flash 4 f, invert 3 f.

### F3 · Swiss card montage
- Ref: theeditroomx (24 fps).
- Cards flip navy #08204C / white #FDFDFD / black #00020E per phrase (~10 f per card @24); one Helvetica in three weights, lead:keyword 1:2.5; macro zoom-out 5.1→1.0 in 18 f as the glue back to camera (used 3× identically).
- Use: fast lists/enumerations without B-roll.

### F4 · TH ↔ light editorial page ("green editorial")
- Refs: ref-editorial ×2, ayoubhilmi, inrevelation, inmenta_digital, omgadrian.
- Canvas: page #FEFCFF/#FDFCF2 + radial glow + top/bottom vignette; one accent (green #4D9741 or red #EE0000/#E01515).
- Type: neo-grotesk regular/medium + bold punch + high-contrast serif italic 1.25–1.7× the sans size in the accent.
- Motion: linear TH push +0.0029 scale/f; 90° camera roll 29–34 f; 3-layer parallax (×1/×1.43/×1.81); vertical whip TH→page with exposure flash.
- Use: argument reels with proof (counters, toggles, cards); CTA "Comment: <WORD>" in large accent serif.

### F5 · Native-UI keynote, light (caret, pill, chip, morph chain)
- Refs: a reference creator ×2, kreatively, motionthekx, vitalyframes/floating-ui, ref-seamless-3, flowframezz, framekush, olafmotion, buksedits, simo.dsgn, shazyy.aep, marksierraa, adiishere.
- Canvas: #F9F9F9–#FDFDFD, lavender #E4E0E8, mint #E2EEE8 or mesh gradient; one app accent (iOS blue, Spotify green, Figma #0D99FF).
- Type: SF Pro/Inter regular–medium; new characters appear in the accent, then grey; no serif.
- Motion: **the graphic is the transition** — dot → card → tile → list, bar → triangle → bullet, screenshot → card → 3D ring; zoom-through into an icon (×7.6 in 24 f); camera never fully still in UI scenes, overshoot only in UI objects. 60 fps for pure-motion beats.
- Use: AI/tool/workflow topics; "the UI is the caption".

### F6 · Dark glossy UI mockups + push-through-Z
- Refs: ref-seamless (+-1/-2), pin-1021.
- Canvas: #000–#0A0A0F + vignette, card chrome #111318, borrowed app colours (iMessage #0A84FF, Discord #5865F2, Netflix #E50914).
- Motion: 3D cards on Z, tilt 15–40°; push-through-Z 8–16 f (old 1→2.4 + blur 0→20, new 0.7→1 + blur 14→0); one capsule morphs through ~11 UI states in 25 s; one music-synced retention spike.
- Use: 16:9 tutorial/tool intros (re-compose for 9:16).

### F7 · Dark stage explainer (dark-stage)
- Refs: a reference creator ×4 + recreations.
- Canvas: #0A0A0B + dot grid #2A2A2E @24 px + tinted radial glow + vignette + grain ↔ light graph paper #ECEAE6 for proof/CTA chapters.
- Type: heavy display grotesk + serif-italic accent on a red marker #E01B1B; captions 1–2 words, bold + hard shadow.
- Layout: presenter box bottom (top 55 % free), switches box/fullscreen every 3–8 s by hard cut. Here hard cuts on speech ARE the standard; no whips/glitches.

### F8 · Editorial paper poster (one stage, never cut)
- Refs: editing-storytelling, minimal-digital-mktg, porsche, thomas-edison, pin-9243, chatgpt-codes, divyansh, expensive-edits, Solution Wagon ("3 things matter", "Most agencies…").
- Canvas: paper with light fall-off (#EDECEC→#949494, #F0ECE0, #FDFCF6 + grid), ink #120D07–#151515, one accent used once (red #CE202C, acid yellow #D9F00C with shading tones).
- Type: heavy grotesk + serif italic, emphasis via weight/grey-out rather than colour.
- Motion: stagger 4–7 f per layer; scale 0.9→1.0 + 15–25 px slide; on-canvas swap (stage stays mounted); rack-focus dissolve; empty page 10–11 f as a breath between objects; Solution Wagon: **one 3D object per sentence on a greyscale grid page, colour only in the outro**.
- Use: quotes, story, brand, faceless VO.

### F9 · Cinematic 3D object / two worlds
- Refs: cinematic-ai-mg, pin-1414, pin-1086, pin-1050, motion-frames, wecreate, la-mente, Apple Watch spec ad, Starbucks spec.
- Canvas: near-white studio with grounded photoreal objects and soft contact shadows, or textured black → studio grey; accent red #E1000F / purple #6E09A3 / green.
- Type: heavy grotesk + serif italic; ghost outline giant letter at 10–15 % grey behind the object.
- Motion: objects tumble with real rotation + motion blur, expo-out landing 13–34 f; camera +2–4 % push per beat; one continuous camera move (Apple: macro→wide 2.2 s, 3.7× pull).
- Seams: colour swap 4–6 f, white flash 1–3 f as act hinge, circle mask wipe out of the payoff word, grey→colour hinge.

### F10 · UI micro-interaction & DOF loops (motion-physics lab)
- Refs: ☆/star, pin-2885, pin-1069, pin-9133, the-takeover, pin-9268, ginyboi, dnyxstudioss.
- Physics: ignite/hold/decay; colour decoupled from position (colour starts ~0.4 s before the slide); shadow reacts to velocity; DOF word drum 1 word/15 f; extended ease (keyframe drift tail, no bounce-back); readable AE expressions: bounce `A·e^(−6t)·cos(2π·2.5·t)` stagger 0.06 s, scale pop `100 % + 50 %·cos(2π·2·t)/e^(8t)` stagger 0.03 s.
- Use: toggles, buttons, pickers inside proof scenes; loop endings; year/list reveals.

### F11 · Cinematic 3D world with a character (film level)
- Refs: 3 long-form 3D-world films (16:9, 120–144 s), Spatial 3d Environments (9:16).
- The lesson is **filled frames**, not brightness: dark scenes are tinted (#27120e–#533320, never #000), vignette around a lit centre (centre:corner 1.4–2.3:1), always a room behind the figure (floor + back wall + ≥ 2 visible light sources becoming bokeh). Figure/hero ≥ 25 % frame height in ≥ 90 % of shots, median ~45 %.
- Type: one keyword 10–25 % height in the negative space beside the figure (staircase syntax), or a 5.5 % subtitle bottom-centre; real 3D type only on an arc **behind** the figure (figure occludes letters), 1 letter/f in, 4 f blur-fade out.
- Camera: creeping push/pull 0.3–2 %/s linear; accents every 10–15 s (punch ×2–2.5 in 10 f with hard cut back, zoom ramp into a screen +3/+8/+15/+20 % per 0.1 s, truck 120–290 px/s for 2 s then hold). One-takes of 6–28 s allowed if a new object appears every 2–4 s.
- Colour: base colour flips per chapter every 5–20 s; exactly 2 accent colours constant across the whole film.
- Seams (each repeated ≥ 3×): colour strobe (same frame in 3–6 grades × 2–3 f), pixel-block wipe (blocks 1/12 width, 4 f on/4 full/4 off), zoom-through into a screen, iris orb 12 f, light-flood dissolve 4–6 f.
- Sound: ≥ 0.8 transients/s, hit on every seam and keyword, tick chains on spawns (0.35–0.7 s), bed 8–18 dB under VO.
- Three.js/R3F: voxel sets (InstancedMesh), 500+ instance crowds, gobo spotlights, DOF/bokeh, all seams as post passes — feasible. Soft GI/bounce light needs baked lightmaps or offline path tracing; painted/pixel-art inserts are textures/video.

### F14 · „Kamera lebt auf dem Screen" — 3D-Device-UI (aesaket)
- Ref: `breakdowns/aesaket.md` (9:16, 10,7 s). Replik: `remotion/src/replicas/Aesaket.tsx`.
- Ein Geraet ist der einzige Darsteller; Farbfeld-Hintergrund (Flieder-Radial #EBC2F2→#9C78AE), kein Boden.
- Kamera reist von UI-Element zu UI-Element: Dive 6 f (Dolly ×6), Station 6–12 f mit Mikro-Drift, Whip 4 f mit echtem Richtungs-Blur. Makro immer schraeg (Roll 20–30°, Pitch 35–55°), 60–70 mm, Schaerfeebene auf EINEM Element.
- Seams: Produkt-Flip 360° (Inhaltswechsel auf der Rueckseite), Screen-Portal (Video im Screen = Vollbild-Footage, deckungsgleich im Uebergangsframe), Burn-Holes 6 f als einziger Bruch, Whip-raus + Einflug-aus-der-Tiefe als Szenenwechsel, Loop-Ende.
- Bewegung nie unter Energie 7 ausser EINEM Atemfenster.

### F15 · Spielzeug-Pop Produkt-Hero (stunn3d)
- Ref: `breakdowns/stunn3d.md` (16:9, 10 s). Replik: `replicas/Stunn3d.tsx`.
- Helle Hohlkehle, Produkt transluzent-neutral, Satelliten in Bonbon-Primaerfarben (Clearcoat). Kamera fast statisch, das OBJEKT bewegt sich.
- Ablauf: Pixel-Iris auf (22 f) → 1 s leeres Studio → Einflug aus Fluchtpunkt mit Zoom-Tunnel (16 f easeOutQuint) → Licht-Burst + Satelliten-Pop (Feder ω15 ζ0,42, 2 f Versatz) → zweites Objekt Flip-to-face → Achsensprung-Doppel auf Audio-Hits (Aktion „einstecken" aus 2 Winkeln) → Screen bootet → Dolly in den Screen → Pixel-Iris zu (26 f). Klammer = gleiche Form.

### F16 · Clay-Aufbau → finaler Render (akshit)
- Ref: `breakdowns/akshit.md` (9:16, 8,3 s). Replik: `replicas/Akshit.tsx`.
- Fester bodennaher 15–16-mm-Ausschnitt auf eine Raumecke; Objekte fallen nacheinander (t², 8–10 f, Huepfer 5 %, Stauchung 12 %; gross→mittel→Schwarm), harter Schnitt auf den Beat in DENSELBEN Ausschnitt als fertiger Render (warmes Fensterlicht, volle Waende), danach fast Stillstand, nur der Bildschirm lebt.
- Uebertragbar auf: Setup-Reveals, „so habe ich das gebaut", Produkt-Packshots (Wireframe/Clay → final), Vorher/Nachher.

### F12 · Before/after showcase frame (editor sells themself)
- Refs: amiri.vp, ara.editorr, mahdiology.edit, hosseinhosseinnezhad.edit, inrevelation, flowframezz-1.
- Layout held for the **whole video**: "after" card 54–72 % width, "before" card 18–28 % width, both fixed; CTA fixed in the lower third ("DM me", "Comment 'Edit'"). mahdiology: 0 scene cuts in 23.8 s — only the card plays.
- Backgrounds: off-white #EDEBE7 + 36 px dot grid, white #FDFDFD, radial dark red #290800→#0C0301.
- Extras: raw file as a running waveform with red 2 px playhead + timecode (proof + built-in progress bar); stepped hard shadow (3 bands × 5 px).
- Use: testimonials, "raw take → edit" reels, portfolio.

### F13 · Premium talking head, onset-cut (no graphic seams)
- Refs: williamscxtt, christianwolf, personalbrandlaunch-3, socialcontentking, omgadrian, ant.lon, gp__multimedia, bhavinipanjwanii.
- Cuts on speech onset; short pushes 6–15 f at ×1.03–1.15 (peak 1–4 %/f) — no 2 s slow zooms; zoom-outs rarer, bigger (×0.83 in 13 f) and get the loudest SFX.
- Chapter canvases in the accent (lime #CBFF09 analysis board for 50 % of runtime; light #F2F0FB inserts 3–6 s), switched by hard cut or 2–8 f accent flash.
- Semantic word boxes: red #DD0003 for problem terms, green only in the solution part. Quantities as object grids (10 per row, a row every 6–8 f, ghost 30 %→100 % in 3 f).
- Variety without graphics: location hopping (6 locations/53 s, change only on sentence starts), self-dialogue with costume change.
- CTA as UI object (glass IG profile card opens in 6 f, Follow→Following pill).

### Not motion design (use only for cut/sound reference)
13_the_realest (hidden-cam story, 76 s uncut), nicolasdamerius (raw vlog — good as raw-vs-built contrast insert), Conference Mun (handheld pan: ease-in 40 f / plateau 120 / out 30), Pinterest 946037… (tripod jump cuts), realline.media (CGI tank in footage, +20 dB on the cut), tobias.wandall (VO story, word captions 3.3 words/s), arrowffofficial_ (tracked meme arrows from frame 0), facto_pointer (faceless fact compilation + 5 px progress bar, cuts tighten to 0.5–0.75 s in the last 3 s), new9_crystals (UGC sketch with karaoke box captions).

## Local library (licensee's machine — private)
Per-video deep-dives with per-frame numbers, contact sheets and some rebuild code:
- `…/Motion Design Beispiele/Style-Bibliothek/<nn_name>/Reverse_Engineering.md` (+ rebuild vs. original comparisons), `…/Analyse_Referenzen_19-10-2026.md`, `…/Animations-Bibliothek/` (rebuild code, see its README).
- `…/client-project/Editing Referenz Analyse/` (`<slug>.md`, `transitions/`, `templates/`) and `…/DCT Referenz Analyse/MASTER_DCT_Graphics_Transitions.md`.
Open the matching deep-dive when building in a family; numbers there are more complete than this summary. These are reference-only: copy techniques, not artwork/audio.
