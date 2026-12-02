# Style menu — the options offered in the intake

All options are proven in finished reels. When proposing, offer three that differ **clearly**, each with a `preview`
(hex values / font sample + what it suits). The brand's profile notes come first (if the video is for a named brand).

## 1. Colour worlds
| World | Values | Suits |
|---|---|---|
| **Dark stage** | bg `#0E0E11` + faint dot grid + soft centre glow + vignette; white type with glow; one red accent | talking head, explainers |
| **Warm paper (editorial)** | `#F5F4F0` base, `#FDFBF7` light, `#EAE8E3` edges, paper grain, directional shadows | listicles, premium editorial |
| **Cool tech white** | `#F5F5F7` / `#F2F2F4` / `#EBECEF` | UI/app motion, product, iOS look |
| **Neutral grey + neon** | `#FAFAFA` / `#EDEDED` / `#E5E5E5` + one loud accent | brutalist, car/sport edits |
| **Green editorial** | paper `#FCFAFD`, accent green `#43A047`, no black | success/proof stories |
| **Footage only** | no background; footage ungraded or white-balanced on skin; red `#E8361E` for marks | storytelling, faceless |
| **Dark green glass** | deep green, glassy cards | course/flowchart explainers |
Exactly **one** accent colour per video. White glow only on white type; coloured lines get a dark shadow instead.

## 2. Fonts
Check what is installed (`fc-list : family` or the font folders) and only offer installed fonts or free ones the user agrees to
install. Pairing rule: one family for the whole video, at most one accent font used only on words that mean something.
| Role | Good choices (free alternative in brackets) |
|---|---|
| Neutral premium sans | Helvetica Now Display, Helvetica Neue (Inter, Manrope) |
| Loud story captions | Montserrat Black (free), Arial Black |
| Geometric modern | Gilroy ExtraBold, Proxima Nova Extrabold (Poppins, Outfit) |
| Serif accent (italic) | ITC Garamond Narrow Italic (EB Garamond Italic, Instrument Serif) |
| Caps display / sport | LEMON MILK (Anton, Bebas Neue) |
| Typewriter / documentary | Courier Prime (free), Special Elite |
| Code / tech | Source Code Pro (free), JetBrains Mono |

## 3. Caption systems
| System | Spec | Tool |
|---|---|---|
| **Storytelling** | Montserrat Black 82 px, one word, white + 7 px black outline + soft shadow, pop 0.88→1.0 in 5 frames, y = 1180 | `captions.py` defaults |
| **Clean two-word** | neutral bold sans ~60 px, max 2 words, word-by-word reveal, lowercase, centred | `captions.py --font … --size 60 --words 2 --stroke 0` (or Remotion) |
| **Creator lower** | neutral bold sans ~64 px at y ≈ 1250, big caps keywords (90–108 px) for emphasis | Remotion/HyperFrames |
| **Hook line under the head** | one line ≤ 3 words at a fixed spot under the head, phrases set by hand | `captions.py --words 3 --y <under head>` |
| **Stacked multi-weight** | 2–3 lines, one word heavy + coloured | Remotion/HyperFrames |

## 4. Marks
Arrow (rotatable, red with white outline), red circle (draws itself), glow (red/green pulse) — all built into `build_story.py`.
Rules in `craft.md` §6. Users with their own arrow PNGs: profile `libraries.arrows_dir` (rotate them, find the tip).

## 5. Sound
| Need | Default if the profile has nothing |
|---|---|
| Mark/highlight | short bright "ting"/"pop" (≤ 0.3 s) |
| Drama hit / look into camera | deep "boom" hit |
| Swipe between graphics | soft whoosh ≤ 0.4 s |
| Music | playful pizzicato/chess beat for pranks, soft piano for emotional, dark pulse for mystery; gain ≈ 0.14 for loud tracks |
Generate missing SFX with ElevenLabs only after approval (`integrations.md`).

Missing a sound: procedural first (`scripts/sfx_synth.py`, free, deterministic), ElevenLabs only after approval (`reference/sound.md`).

## 6. Voices
Use the profile's default narrator. Storytelling narration that works: documentary male/female voice, speed ~1.1, stability ~0.55,
style ~0.6, speaker boost on, multilingual model. Always transcribe the result and compare with the script.
