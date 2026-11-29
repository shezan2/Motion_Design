# Beats — one timing source for picture, captions, marks and SFX

Every build with a voice spine has exactly one `edit/beats.json`. Graphics, captions, marks and sound effects read their
times from it; nobody types a second set of numbers into scene code. A retime (new VO take, tighter pauses) means:
re-run `beats.py build`, re-export, re-render — one file changes, everything stays in sync.

Schema: `schema/beats.schema.json` (`director.beats/1`). Tool: `scripts/beats.py`.

## Inputs
1. **Word timings after tightening** — `vo_words.json` from `tighten.py` (Scribe format `{"words": [{text, start, end, type}]}`).
   Build beats from the *tightened* words, never from the raw transcript.
2. **Cue list** — the storyboard as data. JSON (full control) or a text file (quick):
   ```text
   # id: phrase            -> beat starts on the first word of the phrase (searched in order after the previous cue)
   hook: nobody knows
   reveal: the camera
   proof @ 14              -> word index 14
   cta @ 41.2s             -> absolute seconds (use for silence or music-only beats)
   ```
   ```json
   [{"id": "hook", "phrase": "nobody knows", "label": "cold open",
     "events": [{"type": "sfx", "sfx": "whoosh", "file": "../sfx/whoosh.wav", "onset_s": 0.012, "offset_s": -0.03, "gain": 0.5}]},
    {"id": "reveal", "phrase": "the camera", "transition_id": "push-settle-card",
     "events": [{"type": "mark", "phrase": "saw", "data": {"kind": "circle", "target": [620, 1040]}},
                {"type": "sfx", "phrase": "saw", "sfx": "ting", "file": "../sfx/ting.wav", "onset_s": 0.0}]},
    {"id": "cta", "phrase": "follow", "end_at_s": 44.0}]
   ```
   Cue keys: `id` (letter first), one of `phrase` / `word` / `at_s`, optional `occurrence` (nth match), `anywhere: true`
   (search from the start instead of after the previous cue), `pre_s` (start earlier), `end_phrase` / `end_word` / `end_at_s`
   (explicit end; default = next beat's start), `label`, `transition_id`, `events`.
   Event keys: `type` (sfx, transition, mark, caption, cut, zoom, graphic, music, custom), position via `phrase` / `word` / `at_s`
   (default: beat start) + `delay_s`, and payload (`file`, `sfx`, `onset_s`, `offset_s`, `gain`, `dur_s`, `transition_id`, `data`, `note`).
   Relative `file` paths are resolved against the cue file and stored relative to `beats.json`.

## What one beat holds
| field | meaning |
|---|---|
| `start_s` / `end_s` | canonical times in seconds; `start_f` / `end_f` are derived for `fps` |
| `anchor` | the word the beat is pinned to (`word`, `text`, `phrase`, `word_start_s`) — the story moment lands on the word that names it |
| `words` | `[first, last]` word index inside the beat (captions of this beat) |
| `transition_id` | library transition used INTO this beat (`<library>/transitions/<id>.json`) |
| `events[]` | everything that happens in the beat, each with `at_s` / `at_f` |

**SFX timing.** `at_s` is the picture event. `onset_s` = measured transient position inside the sound file (the click/hit is
not at byte 0). `offset_s` = intended sound-vs-picture offset, negative = sound earlier (take it from the reference
breakdown). The derived `play_at_s = at_s + offset_s - onset_s` is when the file must start so its transient lands where
it should. A sound that would have to start before 0 is a validation error, not a silent clamp.

## Validation (`beats.py validate`, also run by `build` before anything is written)
- ids unique and well-formed; beats monotonic; no overlaps; every beat ≥ 1 frame long at the stated fps
- every beat, word and event inside the audio (`--audio` duration, 1-frame tolerance)
- words monotonic, no word ending before it starts
- SFX files exist; no SFX starting before 0
- structure against `schema/beats.schema.json` when `jsonschema` is installed

## Readers
| engine | file | how |
|---|---|---|
| ffmpeg plan builds | `beats.json` | `build_story.py` plan key `"beats": "beats.json"`: every SFX event with a `file` is mixed at `play_at_s`; marks/sfx may say `"beat": "reveal", "beat_offset": 0.1` instead of `"t"`. `beats.py sfx-plan` prints the same list. |
| captions | `beats.json` | `captions.py edit/beats.json ...` reads its `words` (same times as the picture). |
| Remotion | `beats.ts` | `import {BEATS, WORDS, beat, f, FPS} from "./beats"`; `<Sequence from={beat("reveal").start} durationInFrames={beat("reveal").dur}>`. Frames are pre-computed for the composition fps — re-export with `--fps` when the composition fps changes. |
| HyperFrames / HTML / canvas | `beats.js` | `<script src="beats.js"></script>` then `window.BEATS.beat("reveal").start_s`; drive the timeline by seconds. |
| Python tools | `beats.json` | `from beats import load, by_id` (validates on load). |

Generated `beats.ts` / `beats.js` say "do not edit": change the cue list or the words and rebuild.

## Commands
```bash
python3 "<skill>/scripts/beats.py" build --words edit/vo_words.json --cues edit/cues.txt --out-dir edit --fps 30 --audio edit/vo_tight.wav
python3 "<skill>/scripts/beats.py" show edit/beats.json
python3 "<skill>/scripts/beats.py" export edit/beats.json --out-dir remotion/src --fps 60
python3 "<skill>/scripts/beats.py" validate edit/beats.json
```
Outputs are never overwritten without `--force`; on any validation error nothing is written.
