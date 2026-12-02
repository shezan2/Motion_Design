# stickman-explainer · Style bible (read BEFORE any concept or storyboard)

Faceless 2D-cartoon explainer shorts with stick figures, 1080×1920, 30 fps, 39–68 s.
Measured frame by frame on 11 viral reference shorts of this genre (titles below). Four of them were rebuilt shot by shot.
Measurements and descriptions only: no frames or assets from the references ship with this skill.
Reference titles: *Why Humans Can't Pick Random Numbers*, *An Unstoppable Spear vs an Unbreakable Shield*, *Levels of Pirate
Cannonballs*, *The Ancient Jar That Warned an Empire*, *The Burglar Who Only Moved Furniture*, *The Job Nobody Wants in Japan*,
*The Scientists' Insane Time Test*, *This Tree Hates You*, *What If Humans Invented Teleportation*, *Would You Upload Your Brain*,
*Your Brain's Secret Idea Zone*.

**Files:** `design.md` (this, how the style is built) · `rules.md` (mistakes that must never happen + check routine before every
preview) · `tools/` (measurement scripts to analyse your own reference) · code: `<skill>/templates/stickman-starter/`.
Both docs apply. When rebuilding a specific reference, measurements of that reference beat these averages.

---

## 1. Key numbers (measured across all 11)

| Quantity | Value | What it means |
|---|---|---|
| Length | 39–68 s, mostly 45–65 s | Write the script for ~55 s |
| New image (place/shot) | median **2.9 s** (10 %: 1.1 s, 90 %: 7.6 s) | One new image per sentence or half-sentence |
| Hard cuts | **0–2 per video** | Almost everything is dissolved or joined by camera |
| Dissolve | **6–10 frames**, camera keeps moving through it | The default transition |
| Camera still | only **5–32 %** of frames | The camera nearly always moves |
| Push-in | 28–58 % of frames, typically **24 f for ×1.17** (10–90 %: 12–68 f, ×1.03–×1.9) | Base move: slowly towards the subject |
| Pull-out | 7–30 % of frames | Reveals and wide shots |
| Long crane moves | ×2–×5 over 2–4 s (tower, island, city) | Establishing shots and location changes |
| Pan | 16–42 % of frames, up to 40–130 px/frame (whip) | Follow moves; whip pan as transition |
| Dutch/tilt | in all videos, strong in action | Falling, shooting, crashing |
| Brightness | median luma 120–165 (bright); night/lamp scenes ~60–100 | Bright and friendly; night is blue, not black |
| Black point | p5 ≈ 40–58 | Shadows never pure black except outlines |
| Vignette | −3 to −55, varies per scene | Only for mood (night, lamp), never a global filter |
| Caption | **every frame**, centre at **y ≈ 1353**, ~**3 changes/s** | One caption system for every video |
| Sound | never silent (floor −34 to −37 dB) | Continuous music/ambience bed under the VO |

## 2. Story and image sequence
1. **Hook in sentence 1 = premise or question** ("If you…", "A spear that…", "Imagine…", "A man…"). The first image shows figure
   and problem at once, no logo, no title card.
2. **Every sentence gets a new image that shows it literally.** A number spoken = the number visible (cheque, sign, board).
   A place named = the place shown.
3. **Few locations, reused.** Build a location once as a complete world and show it from 2–4 angles. Time passing = **regrade the
   same place**: day → sunset → blue night with rain → firelight.
4. **Numbers and facts are objects in the world**, never overlaid text: facade digits, 3D numerals as buildings, counters
   ("NOW SERVING 4813"), calendars, signs, labels.
5. **The small print carries the gag:** labels (AUDIT, BRAIN DELI, "KEEP FROM FLAME", NORMAL TUESDAY), forms
   ("*The procedure is 100% fatal").
6. **Inserts in a foreign visual language** for explanations: X-ray/thermal HUD with status lines ("LUNGS: 451°F"), satellite map
   with timestamp and red warning pill, cross-section, blueprint, sleep-depth meter, pinboard with red threads, phone UI, game HUD.
   With HUD frame, corner marks, small labels.
7. **Magnifier / binoculars / peephole circle on the decisive detail**: rim with gloss, inside magnified and sharper.
8. **Body reactions instead of explanation text:** sweat drops, red skin, steam, tears, wide ring eyes, teeth. Side characters
   react too (laugh, stare, look at the hero).
9. **End on a twist or loop:** the last image picks up the first, or lands a punchline. No end card, no CTA.

## 3. Camera
- **Always moving.** Base = slow push-in on the subject of the sentence, continuing through the transition. Static only for
  punchlines and reactions, and even then a slight drift.
- **Push-in before the punchline:** on the word that matters, ×1.1–1.3 in ~1 s onto face or object.
- **Establishing:** crane down and in, whole building/island to the door, ×2–×5 over 2–4 s; or the reverse pull-out from an
  interior through the facade (only works if inside and outside are the same world).
- **Strong shot-size changes:** extreme close-up (eye, fingertip, leaf with drop) · close-up (head 40–60 % of width) · medium
  (full figure, head 10–15 % of width) · wide/aerial. Plus top-down on tables, POV, low angle on authority figures.
- **Foreign hand into frame:** hand with magnifier, pen or pointer from off-screen.
- **Tracking:** camera travels with a walking figure or flying object, foreground/background pass with parallax.
- **Dutch tilt** in action; whip pan as transition.
- **Curves:** in fast, out slow, follows on a critically damped spring, never linear keys (rules.md §4).

## 4. Transitions (by frequency)
1. **Dissolve 6–10 f during a running camera move**, almost always on a word onset. The default.
2. **Match-zoom through an object:** into the pupil and behind it the brain-room; through a hole in the wall; through binoculars.
3. **Wipe by image content:** cannon smoke or cloud fills the frame and reveals the next scene; white flash; object flies into lens.
4. **Whip pan or tilt up** (deck → sail), crane as location change.
5. **Hard cut** only 0–2× per video, on a bang or as contrast.

Never an empty black dip, no split-screen or picture-in-picture as a transition (unless split is the topic).

## 5. Light (the most important part of the look)
- **Each scene has ONE clearly readable key light, visible or implied:** window with blind/sun stripes, low sun with long cast
  shadows, bare bulb with a pool on the floor, forge fire, moon/blue night, screen or neon glow, torch, lantern, candles.
- **Time of day = colour:** day warm-bright with turquoise sky and soft clouds · golden hour pink-orange, long shadows, rays ·
  night saturated blue-violet (not black) with warm practical lights as contrast · fire/danger orange-red with glow.
- **Volumetrics:** shafts from the source onto the hero, dust in them; bloom ONLY around emitting sources (local glow, faces never blown out).
- **Figures are lit:** light side bright edge and sheen; shadow side darker with thicker head outline (crescent outline);
  contact shadows under feet and furniture, cast shadows away from the light.
- **Depth of field:** background soft in close shots; blurred foreground elements (bars, furniture edge, leaves) for depth;
  wide shots nearly sharp.
- **No film grain.** Grade per scene against the channel means, no global sepia/vintage filter.

## 6. Look of the world
- **Painted 2.5D/3D cartoon:** soft gradients, thin dark outlines, clean and bright, no photorealism, no flat unshaded fills.
  Some references look like toon-shaded 3D renders; most are painted illustration with a 2.5D camera.
- **Backgrounds are fully furnished, lived-in places** (tool wall, frames, plants, lamps, posters, window view, rug patterns,
  tiles in perspective). No empty rooms; every room is closed and continues to the horizon.
- **Few hero objects, framed BIG and richly worked:** wood grain, rivets, wear, gloss, outlined lettering.
- **2–3 lead colours per video** (e.g. mustard/turquoise/peach; cobalt/red/yellow). Medium-high saturation, heads cream-white.
- **Materials:** glass with ring gloss and edge darkening, metal with gloss streak, paper with writing and shadow, water with
  reflection and foam, fire with glow.

## 7. Characters
- **Head:** large cream-white circle or slight egg, thin grey-brown outline as a crescent (light side 2–4 px, shadow side 10–30 px).
- **Features** in the scene's outline colour, not black: small oval eyes, tapered brows, small mouth towards the gaze; in 3/4
  view features shift to the gaze side but there are always two eyes.
- **Body:** coloured pill about as wide as the head, 3 tones along the light axis, folds/seams one tone darker. The outfit tells
  the role and stays the same in every location.
- **Limbs:** dark stick limbs (measure thickness per figure), visible elbow and knee, small shoes. The hand nearly always holds something.
- **Hair:** own shape per figure, wider than the head, never a cap.
- **Expression** changes every 6–15 f: blinks, gaze shifts, brows up with wide eyes; shock = huge ring eyes and teeth; sweat
  drop emerges from under the hair.
- **Figure is big:** many shots are close-ups with the head filling the top third. Keep the action above y ≈ 1300.

## 8. Captions (identical in all 11)
- Arial-Black-like (weight 900), white fill, ~9 px black outline, soft shadow down-right. Template component: `Caption`
  in the starter (baseline 1376, size 71.5, stroke 13).
- Lower-case as spoken, punctuation kept ("number," / "made it?"). One word or a short phrase (1–3 words), usually 250–350 px wide.
- Always centred at y ≈ 1353, regardless of shot.
- Changes on every word/phrase (~3/s), no pop or scale animation, hard switch on the word onset.
- The main action never sits behind the caption zone (y 1290–1420).

## 9. Sound
- **VO:** one narrator, continuous, ~3 words/s; the image rhythm follows the VO (voice/music style not analysed, only levels).
- **Bed:** quiet music or ambience under the VO the whole time (never silent, floor ~−36 dB).
- **SFX:** on every visible action (shot, impact, pen, click, whoosh on a pan) from a library.

## 10. Checklist before the first image
1. Does sentence 1 carry a premise or question, and does image 1 show figure + problem?
2. One image per sentence that shows it literally? Numbers as objects in the world?
3. Every location planned as a whole world with 2–4 angles? Time shown by regrading, not a new place?
4. Every location has ONE key light (time of day, colour, rays) and the figure's light side is fixed?
5. Every shot has its camera move (push-in, crane, tracking, whip)? Camera still ≤ 30 %?
6. Every transition fixed: dissolve 6–10 f on a word onset, match-zoom, content wipe or whip? ≤ 2 hard cuts?
7. At least one foreign-language insert (HUD, map, cross-section, blueprint), one magnifier on a detail, one small-print gag?
8. Characters react with their body, and side characters react too?
9. Ends on a twist or loop back to image 1?
10. Then rules.md §5 (check routine) before every preview.

## 11. Top tier: one continuous 3D world (measured on *The Ancient Jar*)
Some references (Jar, Pirate, Scientists) are built differently: **every location is a real, complete 3D world and the camera is
a physical camera flying through it.** Not "one image per sentence" but camera positions in a built world.
- 65 s with a single hard cut. The throne hall carries the first 14 s without a cut.
- **Shot changes = camera flights through the room**, not cuts or dissolves: past the figure (real parallax, it slides out of
  frame) into a macro close-up of a detail (zoom up to +13 %/f, candles become bokeh); whip pans across the hall (up to
  ~100 px/f with motion blur), then a calm push-in.
- Pattern per change: **calm (0.3–1 s drift, ~0.1–0.5 %/f) → 0.3–0.7 s flight/whip → calm.** Motion blur hides the jump.
- 6 s slow arc around the hero object plus push-in, parallax in 3 depth layers, ending in a macro; only then a dissolve.
- Between worlds: dissolve or match-move. The camera also flies INTO an object (cross-section of its mechanism) and back out.

Requirements if you build this tier:
1. World first, camera second: a complete 3D room per location (back walls, ceiling, reverse angle); objects as real models
   with toon/painted materials; figures as 2D cards IN the world (receiving light, DoF, shadows).
2. Camera as a keyframed path (position + target + focal length), never a 2D zoom on a picture. Every shot needs visible parallax.
3. New shot in the same room = 10–20 f flight/whip with motion blur, arriving with ease-out into a drift. Dissolve only between worlds or times of day.
4. Macro close-ups of hero objects with very shallow DoF = the "expensive" moment.
5. One place, several times of day: same geometry, new light.
6. Production: 2D canvas/layer templates (like the starter) can NOT do this. It needs a 3D renderer (three.js with real GLB
   models and toon shading, or Blender) or AI image→video. Primitive shapes without real models and materials look cheap —
   do not start this tier without them, and agree on it with the user first (cost, time).
