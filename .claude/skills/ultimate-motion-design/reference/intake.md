# Intake — ask first, then direct

`/ultimate-motion-design` (or any video request) opens with a question, not with a build. The first one is open; clickable questions (`AskUserQuestion`: ≤4 per
round, 2–4 options — a tool limit, so never use it to list what the director can do) come after, for what is still unknown,
with options built from the user's answer; you translate everything into a direction, a look and tools.
**Only ask what is unknown**: the user's message, the profile, `<project>/edit/brief.md` and the material answer questions too.

No intake for: small fixes on a running project · "rawcut only" with clear material · "just do it" / "go all the way"
(fast mode: choose defaults and name them in one sentence).

## Step 1 — the first question (right after /ultimate-motion-design)
One short plain-text message in the user's language, no menu tool, **no list of what the director can do** (any list is
incomplete and steers people toward the listed types). Shape:

> What would you like to make? Describe it in a sentence, or drop what you have — a video, a voice-over, a script,
> photos, a link, a reference.

Do not name the user's saved brands, past projects or lessons here; they come in only once the job is clear and only if
they fit it.

Classify the answer yourself (type, likely format, what exists). Then **one** clickable round only for what is still open
and changes the work, options built from their answer, e.g. for "a launch film for my app":
- Is there a reference? — Yes, a video · several · No, start from my idea
- What do you have? (multiSelect) — App screen recordings · Logo + brand colours · A script / voice-over · Only the idea
- Where will it run? — only if the format is unclear: Website / YouTube 16:9 · Social 9:16 · Both · Presentation
Never ask for a channel, account or niche. A brand/client is used when the user names one (profile `brands`).
Missing paths afterwards: ask once in plain text ("Drop the reference and the voice-over here").

## Step 2 — take the reference apart (whenever there is one)
Measure before talking about it:
1. `scripts/ref_analyze.py <reference> <project>/edit/ref/` → `breakdown.md`, `shots.jpg`, `drills/` (every frame of every
   transition at native fps), `analysis.json`. Look at the sheets; numbers come from the script.
2. Write `edit/ref/design.md` — the reference's **design DNA**, kept for the whole project:
   - Format, length, cutting rate, structure (hook → … → payoff with times)
   - Palette (hex + where used), fonts (closest installed + size/weight/case), layout grid and safe zones
   - Text system (words per card, position, animation in/out)
   - Every transition: library match (`approved` → reuse) or "measure + add", with curve, frames, overshoot
   - Camera language (zooms, pushes, whips), depth/texture, graphics vocabulary (cards, UI, arrows)
   - Sound: music mood/tempo, SFX moments and offsets, loudness
   - What cannot be rebuilt 1:1 (AE plugins, AI footage, real camera 3D) and the planned approximation
   `project.py lock-style` the values the user wants to keep (as `draft` until the design gate).
3. Show "This is what I see" as one compact table:

| | Reference |
|---|---|
| Format / length | e.g. 9:16, 18.7 s, 60 fps |
| Story / structure | hook → setup → twist → payoff, with times |
| Hook (first 3 s) | what you see + hear |
| Cutting | avg. shot length, speed ramps, zooms, jump cuts |
| Text & captions | closest font, size, colour, position, words per caption |
| Transitions | count, families, library matches |
| Colour / grade | mood + 2–4 hex values |
| Sound | voice type, music mood, SFX moments |
| Why it works | 1–2 sentences |

Rights: style, timing and structure may be copied; the reference's footage, music, logos, brand fonts and its exact designs
may not — say so when the user asks for a 1:1 clone. Reference frames are `reference-only` and never ship.

## Step 3 — briefing (a conversation, not a form)
Ask in plain text, one block, and fill what the user leaves open with a proposal:
- **What is the video about?** Topic, the one message, who watches it, what they should do after.
- **Where it runs and how long** (only if still unknown: format, safe zones, language, variants).
- **Style wishes?** Mood, colours, fonts, "like X but …"; more references welcome (each goes through step 2, briefly).
- **Must be in / must not be in** — becomes the brief's `Must:` and `Never:` lists; the storyboard check enforces them.
- **Storyboard as text or visual (HTML)?** — store as `Storyboard: text|html`.

## Step 4 — voice
- **Voice-over exists** → transcribe it first; the storyboard is built on its word times (`storyboard.md` §4).
- **No voice-over** → script first (`voiceover.md`), then offer the voice options, always naming the third:
  own recording · an ElevenLabs voice from the profile · **a voice designed for this video (ElevenLabs Voice Design)** —
  you write the voice prompt (`voiceover.md` §6). Paid steps: dry run, cost, the user's yes, `--send`.

## Step 5 — brief.md
Write `<project>/edit/brief.md`, `project.py approve brief`:
```
Type: explainer · For: own project (brand: none) · Deliver: finished video (rawcut + final)
Topic: why posting daily doesn't grow you — message: the hook decides, not the frequency
Audience: beginner creators · Runs on: Reels + TikTok, 9:16, ~30 s
Reference: edit/ref/design.md (keep: rhythm, red accent, card system; not: their mascot)
Material: VO existing (edit/vo.wav) · footage: none
Style wishes: dark, one red accent, no stock footage
Must: 0-views counter, own face in the hook · Never: emojis, stock footage
Storyboard: html · Variants: 2 directions, 2 designs
Voice: existing VO
Approvals: concept · script · design · storyboard · animatic · preview
```
The brief now counts as the user's instruction. Then follow `storyboard.md` (two directions → design → detailed board →
animatic) before building. Later changes from the user go into the brief.
