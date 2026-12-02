# Craft rules (defaults — the user's lessons (lessons.py), the brief and, when rebuilding, the measured reference override them)

## 1. Look before you decide
- `ffprobe` first; `rotation=-90` means a 3840×2160 file is really 2160×3840 portrait. Contact sheets keep the true aspect.
- Judge from rendered frames (contact sheets of the actual output), not from code or timelines.
- Before any graphic idea: make a sheet of a finished render of the same brand or series — the visual language is in the pictures.

## 2. Spine and boundaries
- Voice/sound spine first, picture second. Cut on the audio signal (energy envelope / silence detection), not only on
  transcript times — transcripts merge attempts and swallow pauses.
- Never cut inside a word; 30 ms audio fades at every cut; frame-exact clip durations (round to n/fps).
- Starting values: envelope 20 ms windows, silence below −45 dB, pad −80 ms / +150 ms around speech, check inner silences
  ≥ 0.4 s. Over engine/street noise the envelope fails → cut on word times (−120 / +150 ms). Transcript onsets are often
  60–100 ms late. Re-transcribe the built cut (swallowed numbers show up). The best take often starts after a restart.
- Talking head: only takes with eyes on the lens — check gaze per attempt on a face-crop sheet before building.

## 3. Pauses
- Narration/TTS: pauses > 0.37 s → 0.32 s. Vlog/personal speech: keep natural pauses, don't strip every breath.
- The picture keeps running through a speech pause; shorten the tail against the next look, not the moment itself.

## 4. Zooms = cuts (punch model)
- Zoom in fast (≈ 9 frames, ease-out) then creep slowly; zoom out = hard cut back to 1.0, never a slow pull-out.
- Overlapping punches form a staircase (1.0 → 1.12 → 1.25), each on a word.
- Face punch on a look into the camera: ~2×, face slightly above centre (45 %), drama hit on the first frame.

## 4b. Grade
- White balance before the contrast curve (a curve on all channels amplifies a cast). Judge on the face, not the frame mean:
  skin G/R ≈ 0.78–0.82, B/R ≈ 0.65–0.72; desaturate red/magenta in the skin rather than the whole picture.

## 5. Captions
- One caption system per video. Big, high contrast, effortless to read. Break at commas and sentence ends, not mid-phrase.
- Position: slightly below the middle (eyes rest slightly above). Stay out of platform UI zones: top ~250 px, bottom ~370 px,
  right ~130 px (at 1080×1920).
- Default systems in `style-menu.md` §3. Captions are rendered last, after the cut is approved.

## 6. Marks (arrows, circles, glows)
- Choose per moment: **arrow** (direction, "look here"), **red circle** (an object, or a face when the narration talks about
  that person), **glow** (an object lights up red/green — "this is the thing").
- **Vary arrow angles** — slightly diagonal or right-angled are both fine, but never every arrow at the same angle. Prefer
  coming from free space above/beside the target; arrows to a person often point at the head from above.
- Small (≈150–200 px long at 1080 wide), tip 20–40 px before the target.
- **Fast in, fast out**: pop in over ~4 frames, fade out over ~5; visible 0.5–1.0 s. Shorter than the motif stays on screen.
- **Move with the target** when it moves (tracking, or hand keyframes every 0.125 s for fast motion).
- Every mark gets the mark SFX. Check every mark at start, middle and end of its window in the render.
- Rectangular red highlight boxes stay straight and square (no rotation/skew), darker red.

## 7. Graphics
- Form follows what the beat claims (see `formats.md` §3). Graphics show picture/amount/symbol, never repeat the caption.
- One idea at a time; generous negative space; one font family; physically plausible text (shadow only where a surface is).
- Smooth, intentional easing; "not smooth" is usually the curve, not the timing — hang the next element on the previous
  element's curve. Fewer effects read as more expensive.

## 8. Sound
- SFX on the same cues as the picture; short, trimmed to one hit; no stray whooshes.
- Music bed under narration ≈ 16–17 LU below the voice, measured on the render (beds set 22–24 LU below were practically
  inaudible). Gain differs per bed: gain_dB = voice LUFS − gap − bed LUFS. Fade in 0.4 s, out 1 s.
- Mix target: voice ≈ −14.5 LUFS, total −14 LUFS / −1.5 dBTP. Limiter with make-up gain off.
- Word that pops in = one transient (no rattle); same tick per text block; no accidental risers; zoom-outs never silent;
  counters tick per number. Details and the scene-by-scene workflow: `sound.md` §6.

## 9. Final checklist (before showing the user)
- [ ] Hook lands in ≤ 3 s; frame 0 already interesting.
- [ ] Every story moment lands on its word; no dead holds; no repeated motif back to back.
- [ ] Marks: varied angles, on target at start/middle/end, fast in/out.
- [ ] Captions match the voice, no typos, inside safe zones, readable on their real background.
- [ ] Loudness measured; voice intelligible over music; no clipped peaks.
- [ ] `ffprobe`: duration, fps, 1080×1920, H.264 yuv420p, AAC 48 kHz, faststart.
- [ ] Contact sheet of the whole render checked.
- [ ] Brief updated with any new decision; user feedback that should last → `lessons.py add`.
