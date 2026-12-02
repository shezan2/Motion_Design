# Stickman explainer – Playbook (idea → finished short)

Group: faceless · 9:16 · 1080×1920 · 30 fps · 45–65 s.
Style bible: `<library>/styles/stickman-explainer/design.md` · Rules: `…/rules.md` · Code: `<skill>/templates/stickman-starter/`.
Read design.md and rules.md completely before the first image. "Same as this stickman video" with a reference file →
measure it first (`…/styles/stickman-explainer/tools/`), measurements beat the averages.

## Format
A curious question or thought experiment told as a tiny story with stick figures ("Why can't humans pick random numbers?",
"What if you uploaded your brain?"). Painted 2D-cartoon worlds, one key light per scene, camera always moving, 1–3-word captions.

## Pipeline
1. **Script (~55 s, ~150–170 words).** Sentence 1 = premise or question. One sentence = one image. Numbers become objects in
   the world. Plan one foreign-language insert (HUD/map/cross-section/blueprint), one magnifier on a detail, one small-print
   gag, body reactions, and a twist or loop ending. Show the script to the user before voicing.
2. **VO** (ElevenLabs or user recording), one narrator, ~3 words/s, then tighten pauses. Word timings → `beats.json`.
3. **Shot list from the VO:** per sentence: location (from a short list of 3–6 reused locations), time of day / key light
   direction, shot size, camera move, transition into the next shot (dissolve 6–10 f on the word onset by default), props with
   lettering. Run checklist design.md §10 on the shot list and show it to the user.
4. **Build per location, then per shot** in the starter: world + light buffer for the location, figures from the rig
   (outfit fixed per character), camera path (smooth curves, push-in base move), captions from beats.
   Work scene by scene; for important scenes build two variants (A/B) and let the user choose.
5. **Check before every preview:** rules.md §5 (image sequence, per-figure crops: light/edge, limb outlines, arm/leg
   direction, feet on ground, face). Report honestly what deviates.
6. **Sound:** quiet music/ambience bed under the whole VO (never silent), SFX from a library on every visible action.
7. **Assemble** all scenes on the VO timeline (scene starts on its VO boundary, dissolves overlap the previous scene's tail),
   preview at half scale, full render only when the user asks.

## What makes it look expensive (most frequent misses)
- Light: one source per scene, all figures lit from the same side, night = blue not black.
- No light outline around arms and legs; dark stick limbs, edge only on the light side.
- Elbows and knees bend the right way, feet exactly on the ground line.
- Fully furnished locations, few hero props framed big and richly detailed.
- Camera never linear, almost never still; ≤ 2 hard cuts per video.

## Top tier (continuous 3D world)
Videos where the camera flies through a built 3D world (design.md §11) need real 3D models + a 3D renderer or AI image→video.
The 2D starter cannot do that. Agree on the route, time and cost with the user before starting.
