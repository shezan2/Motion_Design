# Sound — SFX library, generation, placement, mix and the sync check

Rule of the house: a sound is **placed by its transient and checked in the render**. Nothing here is "remember to…";
every step either measures or refuses.

## 1. Where sounds come from (in this order)
1. **The user's own library** — `scripts/sfx_catalog.py index "<sfx dir>"` once (profile `libraries.sfx_dir`), then
   `search "soft whoosh" --class whoosh --max-dur 0.6 --shippable`. Each entry is measured: onset (transient) and peak time
   from file start, tail, loudness, brightness, an acoustic class next to the filename tags, licence and `shippable`.
   Put a `_licence.json` (`{"licence": "...", "source": "...", "shippable": true}`) in each pack folder; files without a
   licence are listed as **not shippable** by `verify`.
2. **Procedural** — `scripts/sfx_synth.py make <recipe> out.wav --seed N` or `pack <dir>` (click, tick, pop, whoosh_up,
   whoosh_down, swoosh, soft_impact, riser, glitch). Seeded = reproducible; licence "self-generated", free to ship; the
   QC compares where the recipe put the anchor with where it is measured. Use it for previews too: a preview without sound
   design gets rejected as "no sound design".
3. **ElevenLabs** — `scripts/sfx_gen.py <out> --prompt "..." --duration 0.6` prints the plan and the credit estimate
   (40 credits/s with a duration). Say the number in the chat, wait for a yes, then add `--send`: exactly one request,
   no retry, no overwrite, provenance file + an auto-trimmed `<name>.hit.wav`. `--from-transition <id>` writes the prompt
   from the library transition's `sfx.kind`, so the same move always gets the same type of sound. Then re-index the catalogue.

Prompt shape that works: *source + action, material, space (dry/room), tail (short/long), and what to exclude*
("single wooden tick on a desk, dry, short tail. No music, no voice").

## 2. Cue table = the one timing source for sound
`<project>/edit/cues.json` (schema `<skill>/schema/sfx_cues.schema.json`):
```json
{"fps": 30, "latency_frames": 0,
 "cues": [{"id": "logo-land", "frame": 42, "kind": "impact", "anchor": "onset", "file": "sfx/soft_impact_01.wav", "gain_db": -6, "end_s": 1.9, "why": "logo lands"}]}
```
- `anchor: onset` for hits (pop, click, impact, ting); `anchor: peak` where the loudest moment must sit on the event
  (the middle of a whoosh passing the cut, the end of a riser on the reveal).
- One sound per event. A move that should stay silent gets a row with `"why": "deliberately silent"` and no file.
- Density targets from the library negatives (`sfx-zu-dicht-slop`, `sfx-monoton-falsche-klassen`): about 2 SFX per second
  at most on average, a minimum gap per class, ≥ 5 distinct files once there are 10+ cues, never the same file 4× in a row.

## 3. Mix
`scripts/mix.py --cues cues.json --out-dir "<project>/edit/mix_v1" --vo vo.wav --music bed.mp3 --music-start 12 --catalog <sfx_catalog.json> --platform reels`
- SFX start = event − measured onset (or peak) of that file — a whoosh with a 300 ms run-up starts 300 ms early.
- Music: read 5 s longer, loudness-normalise, *then* trim and fade; ducked under the voice (slow attack ~180 ms, release ~1.2 s).
- Voice untouched; the whole mix gets one static gain to the platform target and a limiter with make-up gain off.
  Reels/TikTok/Shorts/YouTube −14 LUFS, podcast −16, broadcast −23; ceiling −1 dBTP.
- Every stem is measured against the target length (±1 frame) before mixing; a short stem stops the mix with an error.
- Mux the WAV with ffmpeg (`-map 0:v -map 1:a -c:v copy`). That path has no engine latency, unlike `<Audio>` in Remotion.

## 4. Sync check on the render (before the user hears it)
`scripts/sfx_sync.py check <render.mp4> cues.json --sfx-stem <mix dir>/sfx.wav --words words.json --engine remotion`
- Per cue: measured anchor time, offset in ms and frames, PASS (≤ 1 frame) / WARN (≤ 2) / FAIL / NOT-MEASURABLE.
- Measured by sliding the cue's own file over the render (works under voice and music); falls back to the sample-accurate
  onset rule shared with `ref_analyze.py`. No stem? `--minus <render without SFX>` isolates the SFX by subtraction.
- A constant offset over all cues is reported as **latency**, with the fix. Remotion: an `<Audio>` inside a `<Sequence>`
  sounds about 2 frames late — prefer the mixed WAV; otherwise record `latency_frames` in the cue file.
  Measure an engine once: `sfx_sync.py calibrate <library>/test-material/generated/sync_flash_beep_60fps.mp4` style clip
  rendered through that engine.
- Also reported: SFX per second (planned and measured), layers on one event, repeats, sounds still ringing after `end_s`,
  and SFX louder than the voice within ±100 ms of a word.
Report the result in one line ("8/8 cues within 1 frame, 2.1 SFX/s, no masking").

## 5. Self-test
`python3 scripts/selftest_sound.py` (add `--network` to also fetch one free font) — synthetic material with known answers,
mocked ElevenLabs, ~30 s.

## 6. Scoring a whole video scene by scene (learned on a 60 s motion build, 197 cues)
Workflow that converged:
- **Score one scene, show it, change, then the next.** Each preview starts ~1 s before the scene so the transition in is heard.
  Every 2–3 scenes, mix everything so far from 0 s — the user judges repetition only on the whole.
- **When a spot is rejected, offer 3–4 variants as ONE comparison clip** (same 2 s, concatenated, labelled in the chat 1–4).
  Two rounds rejected → stop guessing and ask what the sound should express (physical / magic / cinematic / generate).
  ElevenLabs then works well for the one unique moment (a morph): 4 prompts × 1.2 s, the user picks one.
- **Isolate the change.** Before rendering variants, list every cue within ±0.5 s of the spot. A cue that stays in all
  variants (an Enter click, a tick) makes them sound "all the same" — remove or vary it too.
- No music bed unless asked; a bed under VO + dense SFX was heard as "background noise".

Sound rules that held:
- **Whole word pops in → ONE transient.** Many "text"/"typing" SFX are rattles (10–15 transients in 300 ms) — on a word that
  appears at once they read as chatter ("like a dinosaur"). Count transients in the placed slice before using a file as a tick.
  Rattle/typing only where text really types letter by letter, or for a flood of many items.
- **Same tick within a text block, switch the tick between blocks** (line A = tick 1, line B = tick 2 …). Per-word switching
  sounds random; one tick everywhere sounds generic.
- **Repeated objects (cards, notes, comments): sound every 2nd, ≥ 3 different files, pitch spread 0.85–1.3, pan alternating.**
  Twelve identical ticks at the same pitch = generic.
- **No risers by accident.** Anything whose loudness or brightness builds for > 0.25 s before its hit reads as a riser:
  reverse swooshes, "suck-back", airy slices played from file start, long whoosh lead-ins, glitches that crescendo, UI sweeps
  that rise in pitch. Measure the placed slice (peak − slice start ≤ 0.25 s, centroid not rising) or start the slice at
  peak − 0.3 s. A peak-anchored cue with `cut` shorter than the file's peak time plays ONLY the build-up — check `ss < peak < ss+cut`.
- **High, sustained sounds (> 4 kHz) right after a transition** are heard as "a high sound / riser" — keep them ≤ 0.15 s.
- **Zoom-outs are never silent:** long full whoosh + granular air layer under it + a soft thud when the frame settles.
- **The big dark impact max ~3× a minute,** only on the biggest beats; vary the others (washed hit, dull thud, error sound).
- **Counters (100 → 0, 0 → 75 %): one tick per displayed number change,** times computed from the counter's own easing,
  minimum gap ~45 ms (drop ticks when faster), pitch and level rising, last tick exactly on the final number. A generic
  "counter" loop ends early or late and was rejected.
- A morph/smear between scenes takes a *designed* transition sound (one clean swish with a tonal sweep + click), not a
  game blip or generic whoosh stack.
