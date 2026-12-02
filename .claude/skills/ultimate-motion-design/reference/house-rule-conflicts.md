# Where the merged sources disagree, and what wins

This skill merges three rule sets that were written for different work: **Ozen's playbook** (`reference/ozen/`: branded
motion films for clients, Shezan's taste), **Director's shipped house rules and negatives** (`library/guides/field-notes/
hausregeln/` as H-rules, `library/negatives/`: learned on its author's social, explainer and showcase videos) and the
**vendor skills** (`vendor/`). The ranking is in SKILL.md ("Which rule wins"). This page settles the collisions that come
up in practice, so nobody has to re-decide them per film.

**The principle.** The user's own words and lessons beat everything. Then, for **Ozen brand and motion films** (ads,
explainers, launch films, kinetic type, logo stings) the Ozen playbook beats Director's H-rules and negatives; for
**footage-based social video** (talking heads, faceless, storytelling, clips, testimonials) Director's H-rules apply, since
Ozen has no rules there. Vendor defaults come last everywhere; vendor correctness rules (API, render traps) always apply.

## The lessons file
`lessons.py recall` writes `edit/lessons.md` with two kinds of lines: **L-numbers** (`L0001` ...) are the user's own lessons
(rank 2: read every line, apply everywhere), **H-numbers** (`H-sound-105` ...) are Director's shipped house rules (rank 4:
defaults). Read the H-sections for the areas this job touches and skip the rest (2D figures, Blender, rawcut rules on a
pure motion film). In the preview checklist, verify every line that applies and mark the others `n/a: <area>`; writing
the checklist is not checking it.

## Workflow
| Topic | Disagreement | Rule here |
|---|---|---|
| Concept and storyboard depth | H-3/H-4 and `reference/intake.md` want two directions plus a full board for every film | Studio films follow the plan (SKILL.md §1). Concept = the three ideas as variants A/B/C in `edit/concepts.json` + `"chosen"` (`storyboard.py concepts` checks carrier, arc, hook, payoff, world) → `approve concept`. Storyboard = the beat sheet written as `edit/storyboard.json` → `storyboard.py check` → shown as text or `storyboard.py render` → `approve storyboard` (both are hard gates: never skipped without the user saying so). The HTML board with a still per scene is required from 60 s up |
| Beats in 30 s | SKILL.md says 4-6; `example-ozen-launch.md` uses 10 | 4-6 for a standard plan; the 10-beat example is Ozen's own showpiece budget |
| Films without voice | `beats.py build` used to need a word track | build with `--cues` timed by `at_s` and `--duration` (or `--audio <music>`), no `--words`; add VO later as a new build |
| Gate list | `reference/naming.md` lists six gates | nine gates, as in SKILL.md and `project.py` |
| Storyboard format question | `intake.md` asks "text or HTML"; `storyboard.md` says don't ask | don't ask: text board for Studio under 60 s, HTML board otherwise |
| Asset-mode gates | SKILL.md once said Asset mode had only design and final gates; `project.py` treats concept, storyboard and preview as hard gates | every gate kept, each in minutes: a one-line brief, two one-line directions in `concepts.json`, a 2-4 scene `storyboard.json`, the style frame, preview, final |
| Preview cleanup | H-workflow-qualitaet-20: delete the superseded preview; `reference/naming.md`: never overwrite, clean up only after final | never delete during a job; after `approve final`, `project.py cleanup` moves superseded previews to the trash |
| Preview numbering | `project.py new-preview --label x` makes `preview/v02-x` while `preview.py` numbers its own `preview/v02` | use `project.py new-preview` without `--label`; range checks let `preview.py` number its own folders |

## Picture
| Topic | Disagreement | Rule here |
|---|---|---|
| Text placement | H-80 (subject word huge), H-84 (words spread around the subject, 3+ entrances, overshooting landings), H-85 (tilt 3-8°) | Ozen films: centred, medium, 2-6 words, fixed slots planned from the final line (the Ozen look). The H-rules are for graphics over talking heads and social cuts |
| Hard cuts | H-37: never cut hard between graphics | Ozen films: 1-3 hard cuts per 15-20 s, always on motion. H-37 holds for graphics over footage |
| Zoom-out | `reference/ozen/craft.md`: a one-frame reveal snap, then a 0.3-0.6 s tail; H-31: slow linear zoom-out over the segment | snap + tail on Ozen films; H-31 for talking-head punch-outs |
| Overshoot and settle | Ozen: 1 move in 8, one spring per film; negative `landung-ohne-nachfedern`: 3-8 % on every landing; H motion rule 1-3 %; vendors: `back.out`, bounce, elastic | a barely visible damped settle (about 1.5-3 %) on landings is fine and doesn't count; anything visibly springy obeys 1 in 8. The camera never overshoots mid-move, at most a 2-3 % settle after it stops |
| Click feedback | Ozen: no ripples or rings; H-129: flash + outward ring + ~4 % camera punch; HyperFrames `press-ripple` | Ozen films: press squash 2-3 f, the target answers a frame later. H-129 only in screen-recorded tutorials where the viewer must find the click |
| Phone UI | cursor rules assume a desktop; HyperFrames' `touch-indicator` is a circle | no cursor and no touch circle on a phone screen: the pressed control squashes itself; show a finger only when filming a real hand |
| Counters and timers | Never ship 1 bans counters and timecodes | that targets decorative chrome. The product's own timer or counter inside its UI is content |
| Tropes | motionmaxxing's never-ship bans dots-into-logos, transformation chains, flood wipes, typed headlines | Ozen: tropes are earned, not banned; the cover-the-logo test decides |
| Page chrome in templates | open-design `frame-bold-signal`, `motion-showreel` HUD, barty `explainer-high-energy` scene counters, shotcraft "PAUSED", charlie's corner labels, registry URL rows | strip all of it |
| Glass | vendor clear glass (~12 % white) | house milk glass: blur ~30 px, 66-78 % white, unless the brand's own UI shows otherwise |
| Idle loops | Kallaway style, text-to-lottie `soft-glow`, ambient pulses | no breathing or pulsing glows; one living thing per hold, driven by story |
| Accent contrast | nothing checked it | display words ≥ 3:1 against the ground, small text ≥ 4.5:1 (`board.py` warns under 3:1). If the brand pair fails, emphasise by scale or put the accent word on the other ground |
| Effect level for a launch | `intensity.md` 3-4 (5 in the first 1.5 s); `fx-catalogue.md` 4; clean tech 2-3 | personality adjusts it: clean tech body 3, hook 4; playful consumer 4/5; corporate 2/3 |
| End hold | Never ship 2 and `logo-animation.md` §6: 0.6-1.4 s; recipes 0.6-0.8 / 0.8-1.0 / 1.2-1.4 s; `direction.md` 0.6-1 s; premium-checks 0.8-1.2 s | 0.6-1.4 s is the range; a logo sting's resolved hold is usually 0.8-1.2 s, a mid-film payoff 0.6-1.2 s |
| Holds and the three still-detectors | `look.py` G3 wants an unchanged end hold; `preview.py` flags stills over 0.2 s (and `show` refuses); `qa.py` warns on freezes of 0.5 s+ | give every hold one living thing: a linear creep of 0.3-2 %/s (or a drift) that lands exactly on the final value on the last frame. `look.py` still reads it as the hold; a remaining `qa.py` freeze WARN on the end hold is explained in the report |
| Creep units | `reference/ozen/craft.md`: "a 0.5-1 % creep" (no unit); `intensity.md`: 0.3-2 %/s | creep speed is per second (0.3-2 %/s); craft's 0.5-1 % is the total over a ~1 s hold |
| Creep vs. the final frame | `logo-animation.md` §4: the last frame equals the approved logo; §6: a creep during the hold | land the creep at exactly 1.000 on the last frame |
| Stagger | `reference/ozen/craft.md` §4: a group's total stagger under ~0.5 s; fx-catalogue: particle flights over ~1.1 s | the 0.5 s is for groups of elements (words, cards); a particle swarm assembling one mark spreads its flights over up to ~1.1 s |
| Grain | fx-catalogue: grain plus motes dirties the frame; 2-4 % grain against banding; premium-checks: grain or fall-off | one texture per film: 2-4 % grain (dark gradients band without it) or dust/motes, not both; in the HTML starter draw grain from seeded per-frame noise, never an overlay with its own clock |
| Effect level for a sting | fx-catalogue: level 5 for logo stings; `intensity.md` has no sting row; `logo-animation.md` §8 varies it | personality decides: clean tech or premium 3, playful 4, hype teaser 5 |
| premium-checks vs. the house look | `premium.py`'s rubric: exactly 2 accents, hero ≥ 25 % of frame height, luma > 10 on ≥ 60 % of the frame, caption contrast ≥ 4.5:1 | Director's generic rubric: on Ozen films one accent, a dark ground and a one-line wordmark are allowed; mark such boxes `[!] FAIL — n/a: <house rule or brief>` rather than redesigning to pass. Contrast: 4.5:1 for small text, 3:1 for display words |
| A light leak the brief asks for | fx-catalogue: "slop: a leak with no cut or reason"; its numbers cover only the cut-hiding leak | a requested sweep has its reason: use the light-sweep numbers (30-75 f, linear or near-linear, peak under 0.5) |
| Dominant direction | `reference/ozen/transitions.md`: "the current (left)"; `logo-animation.md`: wordmarks wipe in reading direction | "left" means motion toward the left: the old beat exits left, the next enters from the right. A left-to-right wordmark reveal is a reveal, not a seam, and doesn't break it |
| Type size for a long name | `reference/ozen/craft.md` §7: hero cap height 220-300 px at 1080p | a ceiling, not a target: fit the longest line inside the title-safe width (about 65 % of the frame for a title), measured with `fonts.py width` |

## Sound
| Topic | Disagreement | Rule here |
|---|---|---|
| SFX when the brief says only "music" | `ozen/sound.md` §1, SKILL.md, taste.md, H-94 | Ozen films: a bed plus 3-5 kinds of SFX on the big moves; an SFX-only mix (no music) only when asked; no preview without its sound design (H-94) |
| Synthesised SFX | recommended in `ozen/sound.md`, `ozen/pipeline.md`, `reference/sound.md`, the explainer playbook; rejected by H-sound-95 and negative `director-showcase-synth-sfx` ("cheap") | recorded kits first (the user's library, then the bundled CC0 kits); synthesised hits for drafts, or in a final only with the user's OK |
| Risers | allowed in `ozen/sound.md`, `moves.md`, the Ozen launch example; banned by H-sound-100 and `reference/sound.md` | Ozen films: at most one riser, into the payoff. Social and talking-head cuts: none |
| Deep hits and small ticks | H-107 bans them in UI-style films; `ozen/sound.md` wants a low hit under the logo | one low hit under the logo resolve on Ozen films; otherwise H-107 |
| Music bed under a voice | H-sound-105: no bed under voice plus dense SFX unless asked; the Ozen rate card promises music | Ozen client films get a ducked bed; social talking heads don't unless asked |
| Counter ticks | `reference/sound.md` and H-103: one tick per number change; `ozen/sound.md`: every 3rd-4th value; density limit ~2 sounds/s | tick every 3rd-4th value and stay under ~2 sounds/s; for a fast roll use one continuous roll sound and one hit on the final value. Rising pitch: `ffmpeg -i tick.ogg -af "asetrate=48000*1.06,aresample=48000" tick_up1.wav` per step (`mix.py` has no pitch control) |
| True peak | `ozen/sound.md` and `reference/craft.md` §8 say -1.5 dBTP; `reference/sound.md`, `mix.py` default -1.0 | about -14 LUFS integrated; master to -1.5 dBTP (AAC encoding adds peaks), never above -1.0 |
| Music source | nothing bundled | a licensed library whose licence covers the client's commercial use on every platform (paid ads included); record source, track and licence in `NOTE.md`. CC BY tracks need a credit line a white-label job can't carry |
| `sfx_catalog.py search --class` | the measured classifier can tag keypresses as "swoosh" | filter by folder or file name when `--class` returns odd hits |
| Sound for a sting or title card | qa.md G0 wants audio; `preview.py` warns without it; the brief may not mention sound | ask once; if nobody can answer, deliver it silent, say so, and treat G0's audio check as n/a (a channel's title card often sits under the channel's own music) |

## Delivery and formats
| Topic | Disagreement | Rule here |
|---|---|---|
| Safe zones | `reference/safezones.json` (Reels: top 270, bottom 390, left 60, right 150), `ozen/formats.md` (Instagram x 80-940, y 260-1500), HyperFrames `check` band (x 120-888, y 288-1248) | merged stricter edges for Reels: top 270, bottom 420, left 80, right 150 px at 1080x1920; one cut for several platforms or a paid ad: the HyperFrames band |
| 1:1, 4:5, LinkedIn | `qa.py`, `mix.py` and `safezones.json` have no preset | `--platform none` and Ozen's margins (at least 60 px from every edge) |
| File names | Director `final/<Name>_final.mp4`; Ozen `<client>-<video>-<ratio>-v<N>.mp4` | Director names inside the project (its scripts look for them); Ozen names on the copies the client receives (`final/client/`) |
| Rawcut | SKILL.md asks for `_rawcut.mp4` | footage edits only; a pure motion-graphics film delivers `_final` (plus a textless version only when ordered) |
| Measured frame rates | SKILL.md once said the library was measured at 60 fps | each transition carries `measured.fps_source` (158 at 30, 54 at 60, the rest 24/25/29.97): durations in seconds transfer as they are; convert per-frame values (speed, blur per frame) to the project's fps |
| Library transitions in the HTML starter | "plays library transitions by id" | it plays roles `out`/`in`/`camera` with x, y, scale, rotate, opacity and blur. Mask, morph and flood items are rebuilt from their numbers; their `external:` code is not in the package |
| Brand colour in the encode | RGB frames encoded untagged with the BT.601 matrix shift hues in BT.709 players (#2F6BFF showed as #266CFF) | encode with the BT.709 matrix and tag the stream (the HTML starter does now); check the accent on a decoded frame (`ffmpeg -ss <t> -i final.mp4 -frames:v 1 probe.png`) |
| `assets.py verify` and your own files | it flagged renders, sheets and covers the skill's own tools made | `preview/` and `logs/` are skipped now; register your own renders and covers once: `assets.py add <file> --source own --status own --project <dir>` |
