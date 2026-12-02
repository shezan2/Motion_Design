# Playbooks per video type

Each playbook: deliverable → steps → traps. Craft rules and values are in `craft.md`; only type-specific things live here.
Project layout for footage jobs: `<project>/Referenz|Reference/`, `<project>/Clips/`, `<project>/edit/` (all working files),
outputs `<Name>_rawcut.mp4` and `<Name>_final.mp4` next to them.

## 1. Storytelling (found footage + narrator)
**Deliver:** narrated reel (15–40 s) cut from someone else's footage, with marks, zooms, SFX, music and one-word captions.
1. Breakdown of the reference (intake). The reference is a template for story and rhythm, never a picture source.
2. Script: translate/rewrite as a native story — hook sentence first ("This woman wanted to embarrass…"), short sentences,
   twist with "But then…", length ≈ reference. Approval → `tts.py` → `transcribe.py` → `tighten.py` (pauses > 0.37 s → 0.32 s,
   −14.5 LUFS; TTS files arrive around −27 LUFS, without lifting the mix ends ~−22 LUFS).
3. Map story moments in the source on a timestamped sheet (0.5 s, then 0.1 s around key moments). Note where people look into
   the camera — those are zoom moments.
4. Write `edit/plan.json` for `build_story.py`: segments cut on phrase boundaries from `vo_words.json`; one continuous source
   → jump forward + speed ≤ ~1.5× instead of switching clips; several clips → one clip per phrase, a 1.12× punch-in instead
   of a cut inside the same shot. The moment must land on the word that names it.
5. Face zoom: own segment with `"zoom"` (punch 2.1× in 9 frames, slight creep, face keyframes from `grid.py`), drama SFX on its
   first frame, out = hard cut to the next segment.
6. Marks (`craft.md` §6): mix arrow / circle / glow, vary angles, track moving targets, mark SFX on each.
7. Build → check sheet + marks → captions (`captions.py`, default storytelling system) → final.
**Traps:** tracker jumps on fast hand-overs (use `keys`); marks that point into empty space after the camera pans (check the
end of every mark window); speech pauses swallowed by the transcript (`pitfalls.md`).

## 2. Faceless niche (no face: B-roll / stock / AI / gameplay + VO)
**Deliver:** VO + image sequence + captions + music/SFX, usually 20–60 s.
1. Script (from reference or new), approval, TTS, tighten — as §1.
2. Shot list per sentence: what the picture **shows**, not what the sentence says. Sources in order: user's footage →
   licensed stock / provided clips → Higgsfield image-to-video (`integrations.md`) → built graphics.
3. Cut on words: new picture per sentence or half sentence (avg. 1.5–3 s); punch-ins instead of still frames; never the same
   motif twice in a row.
4. Captions carry this format: big, high contrast, one coloured keyword at most.
5. Music by mood; SFX only on picture changes that mean something.
**Traps:** AI shots with text, hands or flicker (check frames at 0.1 s around cuts); watermarked stock; 16:9 stock in 9:16 —
centre crop only if the subject is central, otherwise blurred fill.

## 3. Talking head (personal brand)
**Deliver:** cut + reframe/zooms + graphics + captions + sound (+ variants on request).
1. Rough cut per §5 (or use an approved one).
2. Look: the brand's skill/profile notes (if one is named), or a style family from `style-menu.md`.
3. Visual hook in the first 3–5 s with the strongest graphic; frame 0 already shows the concept; on-screen hook text echoes the
   spoken words.
4. Graphics per beat follow what the beat **claims** (quote → comment card, amount → counter, A→B → transformation, two
   prices → face-off, call to action → comment composer, real list → list). Show image/amount, not the caption's sentence.
5. Seamless transitions between graphics (push-through, morph, staggered exits); one caption system for the whole video.
**Traps:** read-off takes (eyes on a phone/laptop) — check gaze per take before building the spine.

## 4. Testimonial / interview with call recordings
1. Narration spine in beats; the beat that announces a quote is the hinge.
2. Pick quotes: literal match to the claim; screen-share proof beats a face.
3. Call recording as a card (~1000×562, rounded, shadow + thin light border) on a blurred, darkened own shot; punch into
   dashboards until numbers are readable.
4. Levels per segment (calls ≈ −19 dB RMS), then global loudness. Captions at one height for full-frame and card.
**Traps:** file names ≠ people (name transcripts by speaker); call exports at 640×360.

## 5. Rawcut only
**Deliver:** picture/sound skeleton only — no hook text, badges, captions, graphics or music, and no questions about them.
1. Transcribe; mark beats against the script (H, A, B, …, X).
2. List every attempt per beat; reject read-off takes (gaze sheet per attempt).
3. Choose the best free attempt (wording, energy, gaze); boundaries on the audio signal, not the transcript.
4. One filtergraph (or video-only + PCM spine); check A/V length; frame-exact durations.
5. `edit/project.md`: chosen takes with reasons. Output `<Name>_rawcut.mp4`; extra hook variants as `_v2`, `_v3`.

## 6. Longform → short clips
- Define clips as text anchors (start/end words), resolve via transcript.
- Every clip must work without context: cut "step three", "number four", rankings.
- The trap is the picture: burned-in chapter cards, 16:9 text cut off in 9:16 → filmstrip of every clip before delivery.

## 7. Motion graphics / explainer / teaser (no footage)
- Brief → storyboard → final narration → beat list → deterministic build (only time + explicit inputs) → range previews →
  approval → render.
- Engine: keep an existing project's engine. Remotion (React) or HyperFrames (HTML/GSAP) for type, UI, numbers, logos;
  Higgsfield for organic motion/hero shots, with type layered on top.
- "Clean" means shorter pauses, not faster motion; no dead holds; overshoot only on UI pops/logos.

## 8. 3D world / cinematic
- Fill the frame: tinted darkness instead of #000, space behind the figure, figure ≥ 25 % of height, hero word ≥ 10 % beside it,
  new framing or colour per sentence.
- Text as extruded geometry that lands straight; transitions = smear out + reveal; never preview without sound.
- Open loop: the end dives into frame 0.

## 9. Variants (on request or per brand rule)
| Variant | Mirror | Music | SFX | Look |
|---|---|---|---|---|
| normal | off | on | on | A |
| mirrored | on | **different** music | on | B: other caption style + other text hook |
| no music | off | track removed | on | A |
Cut stays identical across variants; only the surface changes. Name `<project>_<variant>.mp4`.
