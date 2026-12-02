# Video editing: real footage

Edit real footage: talking heads, rawcuts, short-form reels, interviews and longform → clips, with B-roll, motion overlays,
captions, grade, object separation and a measured SFX pass. Director's system owns project memory, gates, the single beat
file, captions and QA; video-use, herk-edit-kit and barty-motion-graphics are techniques and alternatives inside that loop,
never a second pipeline. Not for code-only films (engine choice: `reference/engines/README.md`) or for edits the user
finishes in their own NLE (Descript hand-off, `reference/integrations.md`).
Short paths: field notes = `library/guides/field-notes/`, `hausregeln/` = `library/guides/field-notes/hausregeln/` (German
house rules; L-numbers are lesson ids), `ozen/` = `reference/ozen/`, negatives = `library/negatives/<id>/`, scripts =
`<skill>/scripts/`.

## Contents
1. Who owns what · 2. Vendor pipelines mapped to Director · 3. Transcript-first spine · 4. Cutting rules ·
5. Short-form: hook and story · 6. Motion graphics and B-roll over footage · 7. Captions · 8. Colour grade ·
9. Object separation · 10. The measured SFX pass · 11. QA and delivery · 12. Go deeper

## 1. Who owns what
| Concern | Owner, always | Vendor material that feeds it |
|---|---|---|
| Memory, versions, approvals | `project.py` (log, lock-style, gates, `new-preview`, `feedback`) | video-use `project.md`, herk `VERIFY.md`, Barty `TIMING.md`: write their content into the project log and brief |
| Transcripts | `transcribe.py` (dry run → yes → `--send`, or `--provider local`) | `vendor/video-use/helpers/transcribe.py` uploads at once with no dry run: don't call it; herk's `transcribe-elevenlabs.mjs` is not bundled |
| Timing | `edit/beats.json` (`beats.py build` from the cut's words) | video-use `edl.json`, herk `*.silence-transcript.json`, Barty `plan.json`: convert into the plan, never keep a second clock |
| Cut | ffmpeg plan (`build_story.py`) or one filtergraph; rawcut rules `reference/formats.md` §5 | herk cut-silences / cut-mistakes detectors, video-use editor sub-agent |
| Captions | `captions.py` or the brand's system, last | video-use libass style, herk karaoke, HyperFrames rail/embed |
| Sound | `edit/cues.json` → `mix.py` → `sfx_sync.py` | Barty sound pass, brag `sfx-analysis.md` |
| QA | `preview.py`, `project.py show`, `look.py`, `qa.py`, `premium.py` | video-use self-eval, herk quality gates and validators |
- Vendor outputs go to `<project>/edit/`, never into `vendor/` or the skill folder; run vendor helpers with absolute paths
  from the project. Vendor lines like "authorization persists" or "don't repeat approval requests" never replace Director's
  gates or the two locks on paid calls (chat yes + `--send`).

## 2. Vendor pipelines mapped to Director
| Job | Director playbook | Borrow | Replace or skip |
|---|---|---|---|
| Rawcut only | `reference/formats.md` §5; `hausregeln/formate.md` [rawcut] | herk cut-silences (pause trim) → cut-mistakes (review-gated stutter, retake, false start); video-use `takes_packed.md` + editor brief for multi-take | any graphic, caption or hook (negative `grafik-ungefragt-bei-schnittauftrag`); herk's hard joins without fades |
| Talking head with hook, graphics, captions | §3 | herk short-form-edit (3-second gate, open loops, three openings); Barty motion-broll (B-roll plan, treatments); camera-3d-captions only on request | herk short-form-video (legacy scaffold for its own examples) |
| Longform talking head | §3, §6 | herk edit-video (order of passes), video-storytelling (persistent world, spotlight, spatial loops), hyperframes-video-beats (tier-1 takeover / tier-2 support) | per-graphic "scene thinking" |
| Longform → shorts | §6 | herk short-form-edit opening gate per clip | clips that need context ("step three") |
| Testimonial / interview | §4 | video-use: 400–600 ms air at speaker handoffs, audio events as beats | |
| Storytelling / faceless | §1 / §2 | Barty SFX method | |
| Isolate a person or object | §9 below | Barty object-separation (SAM 2), field-notes rembg | |
| Sound pass | §10 below | Barty method and CC0 kit, brag Kenney kit | Barty's −16 LUFS / −4 dBTP target, runtime Mixkit download |

## 3. Transcript-first spine
1. `ffprobe` every source (rotation, fps, VFR → conform to CFR before cutting or masking).
   `project.py init "<client>-<video>" --kind talking-head|rawcut|clips|testimonial`.
2. Word-level verbatim transcript, fillers and audio events kept: `transcribe.py <src> edit/<name>.words.json [lang]` dry
   run → say minutes and cost → yes → `--send`. Free: `--provider local` (faster-whisper: pip and a model download → yes
   first). Never SRT/phrase mode (loses sub-second gaps); never re-transcribe an unchanged source.
3. Reading view: one line per phrase with `[start-end]`, broken on silence ≥ 0.5 s or a speaker change (the format of
   `vendor/video-use/helpers/pack_transcripts.py`) → `edit/takes_packed.md`. Read every line; list slips and phrasings to avoid.
4. Gaze and pause scan BEFORE the beat map: a face-crop sheet per attempt (face ≥ 180 px in the tile, the whole take) and
   every pause per take (field notes `craft.md` "Spine"). Read-off takes are out (`hausregeln/formate.md` [talking_head]).
5. Multi-take selection with video-use's editor brief: beats in story order, start/end on word boundaries, prefer silences
   ≥ 400 ms, unavoidable slips named in `reason`, total runtime checked. Reasons go into `edit/project.md` and the log.
6. Boundaries on the audio signal, not only on transcript times (`reference/craft.md` §2): 20 ms envelope windows, silence
   below −45 dB, pads −80/+150 ms; noisy rooms: word times −120/+150 ms; transcript onsets run 60–100 ms late. VO under
   animation: audible pauses measured at peak −25 dB (`hausregeln/schnitt-pacing.md`, L0118).
7. Assemble with frame-exact durations (n/fps), a 30 ms audio fade at every cut, picture segments video-only plus ONE PCM
   audio spine (concatenated AAC pieces add priming and pops, field notes `tools.md`), one encode at the end.
8. Re-transcribe the built cut: no repeated 5-word sequence (retake check), no swallowed numbers, last syllable present.
9. `tighten.py` only for narration/TTS (pauses > 0.37 s → 0.32 s, −14.5 LUFS); natural speech `--max-gap 99`.
10. `beats.py build --words <cut words> --cues edit/cues.txt --out-dir edit --fps <fps> --audio <spine>`: graphics,
    captions and SFX all read this file. Cut words = words on the output timeline: the re-transcription from step 8, or
    source words mapped through the EDL (what herk's `*.silence-transcript.json` holds).
Vendor defaults that lose to the values above: video-use's padding window (30–200 ms, shipped 50 before / 80 after) and
herk's kept breaths (0.14–0.24 s). Shared and binding: 30 ms fades (video-use Hard Rule 3); herk's "hard joins, fade later"
does not apply.

## 4. Cutting rules
- **Cut on the word:** never inside a word; every edge snaps to a word boundary and is checked on the envelope (a gap-tolerant
  region finder glues a mouth click 0.1 s after a word onto the speech, field notes `tools.md`).
- **Keep the pauses that carry meaning:** cut slips, false starts, retakes and dead air only (`hausregeln/schnitt-pacing.md`
  L0020). Negative `natuerliche-pausen-rausgeschnitten`: remove < 30 % of inter-sentence pauses, keep 0.3–0.8 s before a
  punchline. Keep the beat before a reveal (0.3–0.75 s, `ozen/craft.md` §6), a laugh or reaction (cut after it: the laugh is
  the beat), a look that lands a conviction.
- **Too tight reads as a stutter:** flag sentence gaps far tighter than the speaker's median (herk: ~10×, e.g. 20–40 ms
  against 470 ms) and insert 4–8 frames of the take's own room tone with an equal-power crossfade into the word's decay;
  never digital silence (herk video-storytelling §3, `ozen/sound.md` room-tone floor).
- **Gap guide for cut candidates** (video-use): ≥ 400 ms clean, 150–400 ms check the picture, < 150 ms mid-phrase, unsafe.
- **Detectors propose, you decide:** herk cut-silences (`--gap 0.55` trims ~15–20 % of a raw take; plan-only without
  `--apply`) and cut-mistakes (stutter, Jaccard retake, false start) are review-gated because emphatic repetition
  ("never, never") looks like a stutter. A zero-candidate report can still miss a retake: read the whole transcript.
- **Seams:** joined takes lie > 1 s apart in the source (else an invisible micro-jump); the best take often starts after a
  restart; a retake is cut from the botched start to the clean restart.
- **Tail:** ~0.25 s after a word, measured against the next sound in the source; ≥ 0.4 s after the very last word
  (field notes `craft.md` "Pauses"). herk's default `--tail-pad 0.34` is too short for the ending.
- **Zooms are cuts:** punch in over ~9 f ease-out, then creep; out is a hard cut to 1.0; staircases land on words; headroom
  comes from the face size in the source (`reference/craft.md` §4, field notes "Zooms = cuts", L0019).
- **Speaker handoffs** keep 400–600 ms of air; J/L cuts let the next voice lead.

## 5. Short-form: hook and story
- **Gate 1** (herk short-form-edit): "In the first 3 seconds, is someone convinced they need to watch until the end?" Write
  the benefit, the open question, the evidence visible by second 3 and the payoff time into the brief. Editorial judgment;
  never a made-up retention score.
- Frame 0 already shows the concept and something strong moves from frame 1 (`hausregeln/schnitt-pacing.md` L0005); the
  opening works muted; no logo bumper, added silence or stamp effect that delays the argument.
- Draft three openings from the same truthful speech (problem first, result glimpse, recognition), compare their first 3 s
  cheaply, log the pick and why (`vendor/herk-edit-kit/skills/short-form-edit/references/curiosity-and-entertainment.md`).
- Hook text echoes the spoken words with one marked keyword; offer 2–4 variants (`hausregeln/text-captions.md` L0006). A hook
  about third parties is scrollable: aim it at the viewer ("you"), confess, promise (field notes `formats.md`).
- Structure from the speech's job: video-use archetypes (launch HOOK → PROBLEM → SOLUTION → BENEFIT → EXAMPLE → CTA,
  tutorial, interview, documentary); Ozen client skeletons in `reference/ozen/direction.md` §4.
- One main open loop, at most one secondary: planted visibly, advanced, closed before the CTA (herk's `OPEN-LOOPS.json`
  fields: question, object, setup, updates, closure, supporting speech verbatim). Long-form: the loop is spatial, an empty
  slot that fills.
- Rhythm by sequence (burst, anticipation, reveal, breath); 1–2 s per event is a diagnostic, not a metronome. Effect level:
  `reference/intensity.md` (talking head body 2–3, hook 4).
- End right after the last word (L0031) with the tail above. Never invent a result for a better payoff; no synthetic person
  presented as a real one.

## 6. Motion graphics and B-roll over footage
- **Only what the brief asks** (rawcut: none). Form follows the beat's claim (`reference/formats.md` §3); a graphic shows the
  picture, amount or consequence, never the caption's sentence again (negative `grafik-wiederholt-die-caption`; herk's
  duplication audit).
- **Plan per line before code** (Barty motion-broll): `# | in–out | the line | what the shape does on which words |
  treatment | why` → storyboard gate.
- **Treatment per beat** (Barty): full-frame cutaway 3–10 s for something to see (not in the hook's first second, not on
  personal or emotional lines, ≥ ~2 s of face between); a panel in empty space (transparent clip, clear of the speaker at
  every moment); or nothing. Density: light 2–4 clips/min, medium 4–7, heavy. One change per spoken beat, 0.4–1.2 s apart.
- **Tiers** (herk): tier 1 = opaque takeover; tier 2 = transparent support that never covers the face.
- **Long-form world** (herk video-storytelling): one persistent world, the camera is the edit (world / region / detail),
  exactly one element at full brightness (context ~0.56, spent ~0.33 opacity), ~20 on-screen words per section, no
  crossfades, no label within 60 px of the frame edge.
- **House over vendor taste:** Barty's palette (warm grey `#E9E7E2`, orange `#FF5A1F`) and herk's Kallaway "aurora glass"
  yield to the brand sheet; Kallaway's breathing glow pulses are idle motion (`ozen/craft.md` §6): tie a pulse to an event
  or drop it; `back.out` springs on every card → one visible spring per film.
- **Placement:** the graphic zone comes from the take (hands, mic, chin; field notes `craft.md` "Graphics"); a constant
  push makes room above the head; cards ≥ 0.5 s after a cut; an overlay survives a seam only if it changes within ~2.5 s
  ("Flashes and seams").
- **Safe zones (9:16):** the stricter of `reference/safezones.json` (Reels top 270, bottom 390, left 60, right 150 px;
  TikTok and Shorts estimated) and `reference/ozen/formats.md` §2 (Instagram x 80–940, y 260–1500; TikTok y ≤ 1440).
  Vendor values are looser (herk x 90–930, y 200–1600; HyperFrames' caption rail in the bottom 5–8 %): not for 9:16 social.
- **Mechanics:** overlays shifted with `setpts=PTS-STARTPTS+T/TB` (video-use Hard Rule 4); every input on one timebase
  (`settb=1/<fps>,setpts=N`); transparent clips as ProRes 4444 `.mov`
  (`vendor/barty-motion-graphics/motion-broll/engine/render.js`) or PNG frames; captions after every overlay.
- **Engines:** Barty's motion-broll engine (one morphing shape, a cursor, 4 subframes of motion blur) needs
  `vendor/barty-motion-graphics/motion-broll/scripts/setup.sh` (Playwright + Chromium into `motion/node_modules`) → yes
  first; Director's Remotion and HTML starters read `beats.json` directly and are the default for client work.
- **Text in depth** (hyperframes-community camera-3d-captions): locked-off landscape take, medium shot or wider, 5–20 s;
  caption groups at depths, a hero word behind the head through a person matte, text posterised to 15 fps with ghost blur.
  Needs `npx hyperframes@0.8.62` (older than the floor in `reference/engines/hyperframes.md`: ask), a ~170 MB matte model
  and GSAP from a CDN → yes first. It breaks the house caption system (L0008): a hero device on request only; its 0.2 s
  caption lead becomes ~0.12 s.
- **Generated B-roll** (Higgsfield, `reference/integrations.md`; herk's Kie.ai) is paid → yes first. Inspect corners,
  hands and text; a still with a zoom is not B-roll; each B-roll scene once per reel; never fake evidence.
- **Removed from the bundle:** hyperframes-community `duo` (foldable-phone plate): its plate image was missing and its plate
  photo and TikTok/Instagram glyphs are meme/parody material, not client material.

## 7. Captions
- Last: after the cut is approved and after every overlay (video-use Hard Rule 1, `reference/craft.md` §5). One system per
  video, locked: `project.py lock-style caption.system=<name>` plus font file, px and y.
- Systems: `reference/style-menu.md` §3 (storytelling one word, clean two-word, creator lower, hook line under the head,
  stacked). Talking heads (house): one line, ≤ 3 words, fixed spot under the head, never above (L0008). Voiced Ozen client
  films: `.srt` + burned captions, ≤ 2 lines, 40–48 px in 9:16 (`ozen/formats.md` §5). Pick per brief, never mix
  (negative `hook-captions-schief-viel-zwei-systeme`).
- Build: `captions.py edit/beats.json <out_dir> <exact rawcut duration> --fps <cut fps> [--font <file> --size --y --words N]`
  → transparent PNG frames, overlaid with the ffmpeg line in the header of `scripts/captions.py`. Its default `--fps` is 60:
  match the cut. It needs no libass or drawtext; video-use's `force_style` subtitles need an ffmpeg with libass.
- Timing (field notes `craft.md` "Captions"): the word is readable at its onset (entrance ~0.12 s early, L0096); one-word
  captions hold to the next onset and leave 0.2 s after the word at pauses ≥ 0.4 s; pop 0.88 → 1.0 in 5 f; ≤ ~83 % of
  frame width; a chunk holds until the next starts (no blank frames); mute windows end on a chunk border.
- Height is measured per framing on a still (dark shirt yes; chin, hands, light wood no) and moves with the push (negative
  `caption-position-zu-tief`).
- Hygiene: drop `audio_event` tokens and bracketed sounds, fix misheard brand and creator names with a per-project map and
  confirm names with the user, strip leading quotes and `…`, long spoken numbers to digits (field notes `tools.md`, `craft.md`).
- HyperFrames' doctrine (rail = the verbatim line, embed = one word behind the subject, ≤ 1 per beat;
  `vendor/hyperframes/house-skills/captions-overlay/GUIDE.md`) fits 16:9; in 9:16 the house position wins.
- Master `.srt`: output time = word.start − segment_start + segment_offset (video-use Hard Rule 5); words in `beats.json` are
  already on the output timeline.

## 8. Colour grade
- Only on request or to fix a fault; applied per segment while extracting (one encode, video-use).
- White balance before the contrast curve; judge on the face (skin G/R 0.78–0.82, B/R 0.65–0.72); measure three zones
  (skin, dark clothing, background); compare the share of pure black and pure white pixels with the source; warm skin →
  desaturate the red family (`selectivecolor` reds), not a global WB (`reference/craft.md` §4b, field notes "Grade").
- `vendor/video-use/helpers/grade.py`: presets `subtle`, `neutral_punch` (light contrast and S-curve) and opt-in `warm_cinematic`
  (crushed blacks, −12 % saturation); auto mode bounded to ±8 %. Think ASC CDL: slope = highlights, offset = shadows,
  power = mids. Test on skin before anything aggressive.
- Parity between engines: ffmpeg `eq=brightness` is additive, CSS `brightness()` multiplicative; check one frame by region
  means when the same shot is graded in two places (field notes `tools.md`).

## 9. Object separation
| Need | Tool | Cost and consent |
|---|---|---|
| Person cut-out (text behind the head, presenter over a box edge) | rembg `u2net_human_seg` per frame (field notes `craft.md` "Graphics") | pip + model download → yes |
| Object, product, hand, or a person rembg can't hold | Barty object-separation: SAM 2 via transformers, local | venv with torch + transformers, model 156–898 MB → yes |
| Matte for HyperFrames captions or painting | `npx hyperframes remove-background` | npm + model download → yes |
- SAM 2 (Barty): scan the machine and say device, model, download and speed: `sam2.1-hiera-large` 898 MB (NVIDIA ≥ 12 GB),
  `base-plus` 323 MB (smaller GPU, Apple Silicon), `tiny` 156 MB (CPU, ~5 s/frame: 10 s at 30 fps ≈ 30 min). Pick 2–3
  points on the START frame on a 960-wide grid (label 1 = subject, 0 = leave out), try ~20 frames, then the range in 60-frame
  chunks; check start, middle and every occlusion; fix spills with label-0 points. Run it from `<project>/edit/` so
  `work/masks/subject/*.png` lands in the project. CFR input only; masks are hard-edged: clean on objects and hands, weak on
  hair. Nothing is uploaded; clean-up = delete the venv and `~/.cache/huggingface/hub/models--facebook--sam2.1-hiera-*`.
- Judge a mask on a still first: hair fringes (alpha 40–200) smear as grey, hardening bites hair tips. Apply the mask to the
  same video element (a second clip drifts a frame → double heads); CSS masks read alpha, not luma; measure the hairline over
  ~20 alpha samples. Carriers: PNG frames or ProRes 4444; VP9 alpha proof is `alpha_mode=1` (`reference/pitfalls.md`).
  Log every mask set in `edit/assets.json`.

## 10. The measured SFX pass
Director owns the pass: `edit/cues.json` from the same beats → `mix.py` → `sfx_sync.py` (`reference/sound.md`). From Barty
take the method (approach credited to Vox, @Voxyz_ai, in its `LICENSES.md`): cue list from the composition's timeline (or
scene-cut detection), one real recorded sound per cue, a checked beat grid (librosa can lock onto the off-beat: low-pass the
music below 120 Hz, compare kicks with the grid, shift by the median offset), big moves on the beat with the error per cut
in ms, measurement on the exported MP4, frames plus waveform per cue, and the 5 riskiest timestamps for a human with
headphones. Claude can't hear: report numbers, never "it sounds good".
**The two CC0 kits (318 files):**
- `vendor/barty-motion-graphics/sound-effects/sfx/`: 109 OGG, 48 kHz, Kenney packs and CC0 Freesound previews, in
  `ambience, click, ding, glitch, impact, kit, pop, riser, tick, transition, typing, ui-blip, whoosh`; `kit/` is Bart's
  default per category; `manifest.json` (category map, source URL, licence per file), credits in `../LICENSES.md`, picks in
  `../TOP-PICKS.md`. Its default typing sound is a Mixkit file that `sound_pass.py` downloads at runtime with curl (network,
  Mixkit licence: no redistribution): use the bundled `typing/` files instead or ask first.
- `vendor/brag/brag/assets/sfx/`: 209 Kenney files (177 OGG + 32 WAV keypresses; the casino pack was left out): `impact` 109, `interface` 20,
  `keyboard` 32, `ui` 48; `sfx-analysis.md` rates brightness and high-frequency risk: for polished films start from its
  "safest general picks" (`impact/impactSoft_medium_*`, `interface/click_00x`, `ui/click2`).
- Both folders carry a `_licence.json` (CC0, `shippable: true`) that `sfx_catalog.py` reads by itself.
**Point Director's catalogue at them** (copy, then index outside the skill folder; ask before writing to the user's disk):
```bash
mkdir -p ~/motion-sfx
cp -R "<skill>/vendor/barty-motion-graphics/sound-effects/sfx" ~/motion-sfx/barty-cc0
cp "<skill>/vendor/barty-motion-graphics/sound-effects/LICENSES.md" ~/motion-sfx/barty-cc0/
cp -R "<skill>/vendor/brag/brag/assets/sfx" ~/motion-sfx/kenney-brag
python3 "<skill>/scripts/sfx_catalog.py" index ~/motion-sfx                 # → ~/motion-sfx/sfx_catalog.json (onset, peak, class, LUFS, licence)
python3 "<skill>/scripts/sfx_catalog.py" verify --strict --catalog ~/motion-sfx/sfx_catalog.json
python3 "<skill>/scripts/sfx_catalog.py" search "soft whoosh" --class whoosh --max-dur 0.6 --shippable --catalog ~/motion-sfx/sfx_catalog.json
python3 "<skill>/scripts/mix.py" --cues edit/cues.json --out-dir edit/mix_v1 --vo <spine.wav> --catalog ~/motion-sfx/sfx_catalog.json --platform reels
```
- Already have a library in the profile's `libraries.sfx_dir`? Copy the kits into a subfolder there and re-run `index` with
  `--update` (keeps ratings); `search` then needs no `--catalog`. Indexing in place also works
  (`index "<skill>/vendor/..." --catalog ~/.config/director/sfx/<kit>.json`, folder created first) but stores a relative root
  that breaks when the skill moves. Cues name a sound by `"sfx_id"` (catalogue id) or `"file"`; `mix.py` places the measured
  transient on the event.
**House rules over vendor defaults:**
| Topic | Vendor | House (wins) |
|---|---|---|
| Loudness | Barty −16 LUFS, true peak < −4 dBFS; herk ~−16 LUFS | −14 LUFS, ≤ −1 dBTP (`mix.py --platform reels`, `ozen/sound.md` §5); check the decoded AAC peak (field notes `tools.md`) |
| Music under VO | Barty bed ~−12 dB under SFX, duck 8–12 dB | bed ~16–17 LU under the voice, voice ≥ 8 dB above everything; no bed under VO + dense SFX unless asked (L0056); Ozen client films get a licensed bed (`ozen/sound.md` §1) |
| Synthesised SFX | Barty: never | agreed: recorded kits first (L0052, negative `director-showcase-synth-sfx`); `sfx_synth.py` only with the user's OK, although `ozen/sound.md` §3 and `reference/sound.md` §1 still list it |
| Whoosh on cuts | herk: let some cuts pass silent | every graphic or camera transition gets a whoosh at its speed peak (L0059); plain jump cuts in speech may stay silent |
- Placement and density: transient on the event (±1 frame), ≤ ~2 SFX/s on average, one sound per event, 3–5 kinds per film,
  no accidental risers (build > 0.25 s), dark impacts ≤ 3/min, one tick per word pop and the same tick within a text block,
  counters tick per number, repeated objects every 2nd one, zoom-outs never silent (`reference/sound.md` §6,
  `hausregeln/sound.md`). Every sound into `edit/assets.json`; CC0 credits optional, `assets.py credits` when wanted.

## 11. QA and delivery
- Self-eval before the user sees anything (video-use): every cut ±1.5 s for a visual jump, a waveform spike, a caption
  hidden by an overlay or a misaligned overlay; first and last 2 s; duration against the plan.
- Then Director's gates: `preview.py --engine video --input <render> --from 0 --to <end>` and `project.py show <render>`;
  `look.py <render> --out look --expect <s> --expect-audio`; `qa.py <final> --platform reels --beats edit/beats.json`;
  `sfx_sync.py check <render> edit/cues.json --sfx-stem <mix>/sfx.wav --words <words.json>`; `premium.py` for previews.
- Editing-specific checks: fresh ASR of the final audio (missing words, last syllable, repeated 5-word runs); every pause
  ≥ 0.20 s in the spine listed and justified; contiguous frame strips across every transition (herk; `preview.py` writes
  `seam_NN.jpg`); the negatives `natuerliche-pausen-rausgeschnitten`, `abgelesener-take-im-schnitt`,
  `grafik-wiederholt-die-caption`, `caption-position-zu-tief`, `sfx-zu-dicht-slop`.
- A critic pass with fresh eyes for anything published (video-use): ranked problems with timecodes, five fixes first.
  video-use caps self-eval at 3 passes; here `project.py show` must pass, and what still fails after 3 honest passes is
  reported to the user, not hidden.
- Deliver `final/<Name>_rawcut.mp4` (no captions) and `final/<Name>_final.mp4` after `assets.py verify`; Ozen client
  copies as `<client>-<video>-<ratio>-v<N>.mp4`; every revision gets a new file name (NLEs cache durations per path).

## 12. Go deeper
| Topic | File |
|---|---|
| Playbooks per footage type | `reference/formats.md` §1–6, `library/guides/field-notes/formats.md`, `library/guides/field-notes/hausregeln/formate.md` |
| Cutting, pauses, zooms, captions, grade, marks (measured) | `reference/craft.md`, `library/guides/field-notes/craft.md`, `library/guides/field-notes/hausregeln/schnitt-pacing.md`, `library/guides/field-notes/hausregeln/text-captions.md` |
| Silent ffmpeg, transcript and Remotion traps | `reference/pitfalls.md`, `library/guides/field-notes/tools.md`, `library/guides/field-notes/hausregeln/werkzeug-fallen.md` |
| Conversational editing: hard rules, EDL, editor brief, grade, subtitles | `vendor/video-use/GUIDE.md`, `vendor/video-use/helpers/` |
| Silence and mistake passes | `vendor/herk-edit-kit/skills/cut-silences/GUIDE.md`, `vendor/herk-edit-kit/skills/cut-mistakes/GUIDE.md`, `vendor/herk-edit-kit/skills/edit-video/GUIDE.md` |
| Short-form story, hook gate, open loops, quality gates | `vendor/herk-edit-kit/skills/short-form-edit/GUIDE.md`, `references/curiosity-and-entertainment.md`, `references/quality-gates.md` |
| Long-form persistent world, spotlight, gates | `vendor/herk-edit-kit/skills/video-storytelling/GUIDE.md`, `vendor/herk-edit-kit/skills/hyperframes-video-beats/GUIDE.md` |
| Card styles (Vox, Kallaway design specs only) | `vendor/herk-edit-kit/skills/style-library/GUIDE.md`, `vendor/herk-edit-kit/style-library/` |
| Legacy vertical scaffold (face modes, edited-time rule) | `vendor/herk-edit-kit/skills/short-form-video/GUIDE.md` |
| Motion B-roll engine and clip API | `vendor/barty-motion-graphics/motion-broll/GUIDE.md`, `motion-broll/reference/engine-api.md` |
| SAM 2 separation | `vendor/barty-motion-graphics/object-separation/GUIDE.md` |
| Sound pass method, kit, licences | `vendor/barty-motion-graphics/sound-effects/GUIDE.md`, `LICENSES.md`, `TOP-PICKS.md`, `vendor/brag/brag/assets/sfx/sfx-analysis.md` |
| Director sound tools, mix, sync | `reference/sound.md`, `library/guides/field-notes/sound.md`, `library/guides/field-notes/hausregeln/sound.md`, `reference/ozen/sound.md` |
| 3D-space captions around a speaker | `vendor/hyperframes-community/camera-3d-captions/GUIDE.md` |
| Caption overlay doctrine (rail / embed) | `vendor/hyperframes/house-skills/captions-overlay/GUIDE.md` |
| Graphics and captions over footage in an engine | `reference/engines/remotion.md` (§8 captions), `reference/engines/hyperframes.md` (§9 captions, §11 audio) |
| Caption systems, fonts, colour worlds | `reference/style-menu.md` |
| Safe zones and delivery specs | `reference/safezones.json`, `reference/ozen/formats.md` |
| Effect level per video type | `reference/intensity.md` |
| Rejected versions with criteria | `library/negatives/INDEX.md` |
