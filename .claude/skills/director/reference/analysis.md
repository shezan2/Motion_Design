# Analyse → Nachbau → eigenes Video

The core loop of this skill: understand a reference so well that you can rebuild it, then carry its style and its
construction over to the user's own idea. No checklists — measure, look, explain, transfer.

## 1. Analyse: what happens AND why
`ref_analyze.py` measures (cuts, camera curves with overshoot · settle swings · wind-up, transitions, audio, tool tags).
Then look at `shots.jpg`, every `drills/` sheet and the video itself, and write two files into the ref folder:

**design.md** — the style DNA in plain words: background, palette, materials/fonts, layout, camera, motion character,
sound, 2D layers, and what cannot be copied 1:1 (brands, footage, music).

**blueprint.json** — the construction plan, one entry per beat:
```json
{"title": "...", "summary": "one or two sentences",
 "why_it_works": "the 2–3 decisions that make it feel expensive",
 "beats": [{"t0": 3.3, "t1": 5.1, "function": "scene-change",
            "what": "what the viewer sees",
            "technique": "how it is made (motion, curve, transition, layer)",
            "transition": "<library id, if one matches>",
            "why": "what it does for the viewer / for the story"}]}
```
`function` is free text; useful words: hook, reveal, build-up, explain, proof, twist, scene-change, emphasis, payoff,
cta, outro, loop. The `why` is the important field: it is what lets a technique travel to a different topic.
Ask for every move: what would be missing if it were cut? That answer is the why.

Save it so it outlives the project: `scripts/style_lib.py save <ref_dir> --slug <name> --tags a,b`
(measured transitions go into the library as `untested`; near-duplicates are only noted).

## 1b. The small things ("pay attention to detail")
Most users want a NEW video in the SAME style as the reference. The look of the main shapes is easy to copy. What makes the
result look like the reference is the small stuff, so measure it with a low threshold and write it into design.md, one
line per detail, instead of "similar style". Go through the reference frame by frame for:
- **Secondary motion:** glints that run over metal/glass, sparkles on props, sweat drops coming out FROM UNDER the hair,
  eyes that look at the other character, things that keep moving after the main action (nothing freezes in a hold).
- **Materials:** glass looks like glass (reflection, rim glint, darker edge), metal has a moving highlight, paper is paper.
- **Light logic:** one source; it lands on EVERY surface in its path (also furniture, not only the face); light strips
  line up with their source; shading and tint stay right when the camera zooms (no colour shift in a close-up).
- **Occlusion logic:** what is in front of what. A prop on the table in front of the figure covers the arm behind it, or
  the prop sits outside the arm's path. Brows/drops sit behind hair. A tool never passes through the face.
- **Anatomy and props:** complete figures (legs, feet on the floor), arm bends that fit the motion (elbow out and down on
  a strike, no elbow above the shoulder), clothes and props from the story's place and era, realistic sizes.
- **Who holds what:** a hand from outside the frame vs. the character's own hand is a story decision; copy it exactly.
- **Camera with purpose:** zoom so the key action is clearly visible; after the action the camera goes on to the object
  that carries the story further. Prefer an object that opens a loop (calendar with a circled day = "tomorrow") over one that
  only states a fact (event poster). Zoom in fast, out slow.
- **Enough action:** one hit and a frozen hold is too little; repeat or vary the action until the line is over.
- **Sound under the voice:** SFX support and never sit on top of the VO; check levels after every change.
- **Clothes stay inside the body:** every pattern/layer is clipped to the body outline too, not only to its own garment
  shape (argyle lines stuck out past the outline).
- **Reveal by action:** a mark that carries the story (circled date) is drawn on in shot once the camera has arrived,
  with its own sound (pen scratch), instead of being there from the start.
- **Moved prop = moved details:** labels, hollows and shadows that belong to a prop must follow it (no hard-coded positions).
Before showing anything: crop every one of these areas at 3-4 frames and look at them yourself, next to the reference.


- **Hero object up close before the action (golf scene).** When the line is about a property of an object ("the smoother the ball"), the camera starts on the establishing shot, then punches in until that object fills the frame and shows the property (gloss, a clean highlight, a light sweep). Only then does the action happen (the strike). After the strike the camera rides along with the object (chase cam), it does not stay behind.
- **Ground has to look real in close-ups ("the grass should look more realistic").** Never use flat colour stripes. Use texture at several scales (clumps, mowing stripes, single blades), fade the fine detail with distance, and put real grass blades around the object once the camera gets close.
- **Follow pans run on a spring, never snap onto the target ("looks very jerky").** When the camera turns to follow a fast object (a struck ball), move yaw and pitch with a critically damped spring (ω about 0.4 per frame). Measure the degrees per frame: the old version turned 65° in one frame and then stopped; the spring peaks at about 12°/frame with a soft start and a soft settle. While the object is out of frame during the whip, add motion blur from the camera's own movement: shutter about 0.3 frame, copies no more than 4 px apart so it reads as a smear and not as ghost images.
- **Stickman-explainer references (10 reference videos), what makes them look expensive:**
  - **A new place on almost every line:** a new location or angle every 1-3 s. One location is regraded instead of rebuilt
    (day, golden hour, blue night with rain, firelight).
  - **Every background is a full, lived-in place:** a shop wall with tools, a filling station with price signs, a bank with a
    LED sign, a neon street. They have depth of field, light shafts, bloom and dust in the air.
  - **Props carry labels that tell the story:** AUDIT, ACCOUNTS PAYABLE, BRAIN DELI, a consent form with "SIGN HERE X",
    "*The procedure is 100% fatal". A gag often hides in the small print.
  - **Inserts in a different visual language, with HUD frames and status lines:** X-RAY / THERMAL views ("THROAT: ON FIRE",
    "LUNGS: 451°F"), a skin cross-section, a voxel video game with a SCORE, a brain-wave depth gauge, an evidence board with
    red strings, a blueprint.
  - **A magnifier or lens circle on the detail that matters:** the number on a cheque, a fruit fly.
  - **Camera:** extreme close-ups (eyes, fingertips, a hair next to a slice), POV and top-down shots, push-ins on faces.
    Cut-ins share one continuous light.
  - **The body reacts:** the face goes red with steam clouds, tears and sweat drops, blisters. Clothes stay the same across
    every location (the Hawaiian shirt stays).
  - **Captions:** 1-2 words, white with a dark outline, centred at mid-frame. They sit in the same place in every shot.
  - **Transitions:** mostly hard cuts, cross-dissolves for passing time, now and then a camera fly-over between places
    (tower → city).

## 2. Rebuild (when the user wants it) — the proof of understanding
First look for an earlier rebuild of the same creator or technique: the library (`style_lib.py list`, transitions) and the
user's own rebuild archive if the profile names one (`libraries.rebuilds_dir`). Reuse its measured values; note where the new
reference differs.
Build it, then measure instead of eyeballing: `scripts/ref_compare.py <original> <rebuild> <out>` → `compare.md`
lists the worst windows (timing, amount, duration, overshoot, curve shape, blur, cut frame) with a fix each.
Every gap is a place where the analysis was not precise yet. When a fix lands, write the lesson back:
correct design.md / blueprint.json, then `style_lib.py note <slug> "<what the rebuild taught>"` and `save --force`.
A transition that matched in the rebuild gets `verdict: rebuilt` in its JSON, with the measured values; `approved` only after the user has seen and accepted it.
On UI-heavy references (many independently moving objects, typing) the whole-frame flow in compare.md misreads text changes
as camera zoom/rotation: judge those windows on the frame pairs and per-object boxes, trust it on real camera moves.

How a precise 1:1 rebuild gets there (tools to write per project when needed):
- **Element list first**, then track every element over all frames (colour mask → box, minAreaRect rotation, opacity,
  scale → JSON → keyframes). Decide the motion type per element from the track — never substitute a standard pop.
- **Timing from the picture, not the words**: in the original, graphics often arrive before the word. Caption onsets:
  first frame with ≥ 35 % of the final ink; merge clusters < 8 f.
- **Layout and colour measured**: dark contours → boxes, colour samples, red marks via connected components.
- **Font by fit**: white text mask vs candidate fonts × size × tracking (IoU), per glyph if needed; 3D text via homography.
  Load fonts before measuring (`document.fonts.load`), otherwise the fallback is measured.
- **Overlay check**: original in the red channel, rebuild in green/blue — every offset shows as a colour fringe.
- **Amount of motion vs the reference**: mean frame difference inside the content area and share of static frame pairs,
  compared to the original's (a rebuild with 28 % static frames vs 2.8 % in the original feels dead even if every
  transition matches).
- **Hand-off rule — overlay every frame**: the user sees a rebuild only when the original (red) over the rebuild (cyan)
  shows no colour fringe on any frame: position, size, stroke width, path shape, colour-change frame, blur type, stagger
  curve of every object. At transitions check every single frame. "Roughly" is not 1:1; compare.md alone is not enough.
  Accumulated motion blur needs enough samples that the copies merge; visible stepped copies read as stutter — unless the
  original itself shows discrete ghosts: then match their spacing with a low copy count (spacing = shutter·speed/(n−1)).
- **Before saying "matches"**: a complete difference list `f a–b · element · difference` (long videos: parallel checkers,
  ~300 frames each).
- **Team rebuild for long or strict jobs** (measured: 20 % → 1.9 % pixels off in one day, user accepted):
  one builder agent per scene FILE (own blur table, own tracks JSON), shared kit/index locked; one brief with tolerances
  (3 px · 1.5 % size · 1° · 6 RGB · blur edge width ±20 % · timing exact to the frame) and the traps already paid for;
  then three independent checkers per range — position, colour, transition — writing `f a–b · element · orig vs rebuild`.
  Builders re-measure every finding before fixing (checkers are wrong too) and report CONFIRMED / REJECTED / OPEN.
  Scenes the user approved are locked: findings there are reported, never changed. On stop: each builder writes
  `STAND BEI STOPP` (verified changes, reverted tries, verdicts, next step) and the lead writes one `RESUME.md`.

## 3. Transfer to the user's own video
1. Split the user's script/idea into beats and give each a function, like the blueprint.
2. Map by FUNCTION, not by content: the reference's scene-change becomes the user's scene-change, whatever the topic.
3. Per beat, bring options — this is where you brainstorm with the user:
   - the reference technique adapted to the new content (keeps the style),
   - a technique from another saved style with the same function (`style_lib.py ideas <function>`),
   - one bolder idea of your own.
   Say in one line why each fits. The user picks, mixes or rejects; rejections that should hold go to `lessons.py`.
4. Style values (palette, motion character, camera, sound) come from design.md and stay consistent across the video.
