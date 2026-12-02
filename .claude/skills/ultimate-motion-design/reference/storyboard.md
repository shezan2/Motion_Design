# Storyboard — the director's creative part

A director brings ideas. The user chooses between **two directions**, then between **two designs**, then shapes **one detailed
storyboard** with you, and sees it as an **animatic** before anything is animated. Order is fixed:

```
direction (2 concepts) → [script + voice] → design (2 looks) → detailed storyboard → animatic → build
gates:   concept            script            design             storyboard            animatic
```
Storyboard before design: the look has to serve the idea, not the other way round. Two variants each, never more (choice,
not a catalogue). Fast mode ("just do it", small fixes) skips this file: pick, state it in one sentence, build.

## 1. Two directions — `edit/concepts.json`
Write two **really different** directions, not A and A-with-other-colours. Typical pair: **A** close to the reference / the
safe, proven structure · **B** a bolder idea (other metaphor, other hook, other world). Without a reference: two metaphors, each anchored on a shipped style or showcase playbook (SKILL.md §1.2), never a free-invented look.
```json
{"title": "Hook-Reel", "topic": "why posting daily doesn't grow you",
 "variants": [
  {"id": "A", "title": "The empty feed", "pitch": "2–3 sentences: what the viewer experiences and why it lands",
   "carrier": "the one object / metaphor that runs through the whole video and changes (e.g. a feed tile that becomes a door)",
   "arc": "problem -> turn -> resolution", "hook": "what is in frame 0 and why it stops the scroll",
   "payoff": "the moment everything leads to, and how the carrier lands there",
   "look": "mood in a few words (design comes later)", "why": "why it works for this audience", "risk": "what could fail",
   "moments": [{"t": "0–2 s", "world": "endless grey feed wall", "what": "feed scrolls, every post 0 views"},
               {"t": "2–5 s", "world": "...", "what": "..."}]},
  {"id": "B", "...": "..."}],
 "chosen": ""}
```
`carrier`, `arc`, `hook`, `payoff` and a `world` per moment are required (`storyboard.py concepts` refuses thin or missing
ones, and A/B with the same carrier). A list of features ("field, then cards, then timeline") is not a direction: it gave a
templated-looking test video. After the user's choice set `"chosen"` ("A", "B" or the mix in words), then approve.
4–6 moments each, covering the whole length. Render: `scripts/storyboard.py concepts edit/concepts.json [--html]` →
`concepts.md` (+ `.html`). Show it, ask: A · B · mix ("A with the ending of B"). Record the choice in the brief
(`Direction: A — …`), then `project.py approve concept --note "<choice>"` (refused on brief.md or without `"chosen"`).

## 2. Storyboard = always an HTML preview (house standard)
Do not ask "text or HTML". Every storyboard comes as `edit/storyboard_vN/storyboard.html` and opens in the browser:
- **one REAL still per scene at its peak moment**, rendered in the project's engine (three.js/Remotion/Blender) with the real
  fonts and text system, NOT a sketch or placeholder. Use an existing render (e.g. a Blender frame) where one exists.
- top: a **timeline bar** over the full length, one colour per scene (the scene's background), clickable to its card.
- if there is an open question (e.g. "where does object X come in?"), put an **answer box** first: recommendation with time
  and VO word, a before→after still pair of the transition, and 1–2 alternatives with why they are weaker.
- per card: number, time range in s, VO line, what is seen/moves, on-screen text (lead + keyword), transition into the next
  scene, tags (hook open / done / screen shows next scene / special object).
- look the page over (screenshot) before showing: no number over text, no cut-off keywords, no black stills.
Text `storyboard.md` only on request.

## 2b. (old) Text or visual
2. Text or visual — ask once
"Storyboard as text, or visual as an HTML page?" Store the answer in the brief (`Storyboard: text|html`) and in the profile's
as a `preference` lesson (`lessons.py add`) if the user says "always". Text = `storyboard.md`, HTML = `storyboard.html` (scene cards with a frame per
scene; opens in the browser). Both come from the same `storyboard.json`, so switching later costs nothing.

## 3. Two designs (after the direction, before the detailed board)
Two `style.json` files (`edit/style_A.json`, `edit/style_B.json`) from `<skill>/templates/style.example.json`, each a real
look: palette (hex + use), display + text font (installed files), caption system, transition family, texture/depth.
Build the **same key scene** (usually the hook, `key_scene.headline` in the style) in both: `scripts/board.py edit/style_A.json
edit/board_A.html --screenshot edit/board_A.png` (same for B), then ONE page with both on one clock:
`scripts/board.py edit/style_A.json edit/board_AB.html --compare edit/style_B.json` (play/pause, 0.5×/0.25×, scrub, frame
steps, safe-zone toggle; `board_AB.html#t=0.8` opens paused at 0.8 s for stills). Plus one rendered still of the key scene per
look when the engine is ready. Show the A/B page; the user picks or mixes. Always offer the same board in Figma (connect it
if needed): the user edits it by hand, you read every change back incl. layout and build it (`reference/figma-board.md`). Copy the winner to `edit/style.json`, `lock-style` its values, `approve design`.
With a reference: A = the reference's design DNA (`edit/ref/design.md`), B = own look with the same rhythm.

## 4. The detailed storyboard — `edit/storyboard.json`
**Not a sketch: a build plan someone else could execute without asking.** Every scene names what is seen, where, how big,
in which colour, how it moves (library transition, curve, frames), what text is on screen and what is heard.
```json
{"schema": "director.storyboard/1", "title": "Hook-Reel", "direction": "A", "format": "9:16", "fps": 30, "duration_s": 24.6,
 "voice": {"source": "existing|tts|voice-design|own-recording", "name": "Narrator", "words": "edit/words.json"},
 "design": {"palette": ["#E8361E", "#111114", "#F5F5F7"], "fonts": ["Inter Black"], "look": "dark, red accent"},
 "must": ["0-views counter", "own face in the hook"], "never": ["emojis", "stock footage"],
 "scenes": [
  {"id": "S01", "start": 0.0, "end": 2.95, "vo": "Die meisten Creator posten jeden Tag.",
   "picture": "Phone mockup centre, 78 % of frame width, dark feed of 6 posts, every view count red '0'",
   "elements": [{"what": "phone mockup", "where": "centre, top edge at y 18 %", "size": "78 % width"},
                {"what": "counter '0 Views'", "where": "under the phone, y 82 %", "size": "96 px, #E8361E"}],
   "motion": {"in": "transition:<library-id>", "curve": "easeOutBack", "dur_f": 12, "overshoot": "6 %",
              "during": "feed scrolls 40 px/s", "camera": "push-in 1.00→1.06 over the scene", "out": "transition:<id>"},
   "onscreen_text": "0 Views", "sound": ["soft whoosh on the phone landing (−2 f)", "tick on each 0"],
   "notes": "counter must never move: that is the joke", "frame": "storyboard/S01.png"}]}
```
Rules:
- Scenes are gapless (each `start` = previous `end`); with a voice-over every scene sits on its words.
- `motion` uses `transition:<id>` from the library wherever one fits; unknown IDs fail the check (measure and add first).
- Every must-have appears in some scene; nothing from the never-list does.
- 1 scene ≈ one idea, usually 1.5–4 s; more than ~12 scenes per 30 s means the cut is too busy — say so.
- `frame` is optional: a quick still per scene (HTML/Remotion still, sketch, or a frame grabbed from the reference for
  orientation only — reference frames never ship).

**With an existing voice-over** start from the words, not from a blank page:
`scripts/transcribe.py` (paid, dry run first) → `scripts/storyboard.py from-vo edit/words.json edit/storyboard.json` → a
skeleton with one scene per phrase, VO text and times filled → you fill picture/motion/text/sound with the user.
**Without one**, write the script first (`reference/voiceover.md`), then the board follows the script's sentences; times are
estimates until the voice exists, re-time with `from-vo` afterwards.

Work it **with** the user: walk the scenes in blocks of 3–5, ask what stays, goes, changes; log every change
(`project.py log`). `scripts/storyboard.py check edit/storyboard.json [--words edit/words.json]` must show 0 FAIL, then
`render --as text|html` and `project.py approve storyboard`.

## 5. Animatic
`scripts/storyboard.py animatic edit/storyboard.json preview/vNN/animatic.mp4 [--audio <vo>]` — one still per scene (its
`frame`, else a card with text, picture and motion), held exactly for the scene's time, under the real voice. Cheap and fast:
the user sees and hears the whole film's pacing before any animation is built. Fix timing here, not in the build.
`project.py approve animatic`. From now on the storyboard is the build's instruction; changes need the user's yes and a log line.
