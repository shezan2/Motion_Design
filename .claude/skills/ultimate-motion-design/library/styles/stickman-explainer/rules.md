# stickman-explainer · Rules (MANDATORY before every scene and every preview)

Collected from six stickman productions (rebuilds and original videos). About 70 % of all corrections were the same few
mistakes — they are section 0. Every new correction from the user goes HERE (and as a lesson), not into a project file.
How the style is built: `design.md`.

---

## 0. The three repeat offenders

### A. Light direction
1. **Decide the light per scene, never inherit it from the previous scene.** Find time of day, sun position or lamp first,
   then fix the direction as a vector. Never default to "light from above".
2. **One source, everything consistent:** every figure and object has its lit side on the SAME side. Cast shadows lie, in
   perspective, on the image line light → object; plus contact shadows under feet and furniture.
3. **One side of the body is lit:** head and body get a bright edge plus a soft sheen inwards on the light side; the other side
   stays dark. Never evenly bright or evenly dark all round.
4. **After any light change, update ALL figures in the scene** (hero, extras, figures inside screens).
5. **Rays and light shafts** point from the source (window, lamp) onto the main figures, never beside them. They move only with
   the CAMERA, never over time. Stripes come from dark gaps between bands; overlapping fans only make a veil.
6. **Light cones are physical:** start exactly at the lamp opening, point where the lamp points, move with the hand.
7. **Backlight is NOT an outline:** light behind a figure becomes a soft shaft/glow BEHIND it, never a rim around it.
8. Rounded objects (ball, crown, glass, lantern): highlight shifted to the light side, core shadow opposite, bounce at the
   edge, contact shadow. Objects behind glass: measure the tint per channel, reflection on top.
9. Grade by matching channel means (reference vs. ours, e.g. one multiply), no sepia/grain/leak overload.

### B. Outlines (halo / sticker edge) — especially on legs
1. **Default = NO light outline.** Only add one if the reference has it, and then measure colour, width and side.
2. **Arms and legs NEVER get an all-round outline.** An edge, if any, is only around head and body and only on the light side.
   Draw order: legs under, arms over the halo group.
3. **Light-looking legs in a reference are almost always dark sticks with a light edge on ONE side** (e.g. ~11 px dark + ~7 px
   light). Always check with a pixel row across the leg; never assume a "pale leg". With side light: a bright line NEXT to each
   leg on the light side (offset = half leg width + ~1.5 px).
4. **Measure limb thickness and colour per figure** (bright core at 2–3 heights per limb). Never set them globally
   (typical failure: 19–20 px filled bars instead of 7–9 px thin lines).
5. **Never lay light overlays (source-atop, window light, tint) over the legs** if the reference keeps them dark — draw the legs
   AFTER the overlay with destination-over. With side light one leg is lit and the other in shadow.
6. Props get no sticker edge unless the reference has one.
7. Fix bugs in the shared rig/kit at the SOURCE, not in a scene wrapper, or they come back next scene.

### C. Arms and legs pointing the wrong way
1. **Measure each arm:** shoulder, elbow, hand (and whether the arm is visible at all). Set upper and lower arm explicitly;
   set the measured elbow directly instead of only an IK hand target with default length.
2. **Elbows point outwards or down/back, never inwards across the torso and never towards the object being reached for.**
   Check the IK bend side per arm. No elbow above the shoulder in a punch.
3. **Arms never cross.** Invisible arms go behind the torso or show only as a hand.
4. **Legs never cross:** rear hip → rear foot, front hip → front foot.
5. **Knees bend in the walking direction, feet point in the walking direction**, shoes stay level.
6. **Walk/run as a real cycle:** thigh swings from the hip, knee bends clearly (run 20–65°), hip and torso swing along. Count
   the cycle length in the reference.
7. **Feet on the ground:** compute body y per frame from leg geometry (including lean); the lower foot sits exactly on the
   ground line. No floating, no fake hopping. With planted feet the head can only rise as far as torso and legs allow.
8. **Every moving figure moves through joints** (hip, knee, ankle, shoulder, elbow), never as a rigid block, never rotating
   about the frame centre. Leaning = bend hip and knee; changing place = steps. Seated figures need seated legs.

---

## 1. Figure and face
- The head sits ON the body (collar behind the chin), never floating above it.
- Always two eyes, also when turning away (only the face shifts).
- Every face has brows and a visible mouth, extras included. Check every row of extras as a crop.
- Shapes, not strokes: mouth as a crescent (pointed ends, thick middle), tapered brows with a slight arc, eyes clipped by the
  brow. Feature colour = median of the dark pixels.
- Faces live: gaze target, blinks, expression changes; read an expression timeline per figure from the reference.
- Hair is not a cap: no peak, no symmetric dome; edges meet the head outline; hair may be wider than the head; when the head
  tilts the hair stays seated on it.
- Brows and sweat drops sit BEHIND the hair (the drop emerges from under it, it does not pop in).
- Clothes follow the body contour (clip patterns at the contour) and fit place and era of the story.
- Measure proportions in the reference (e.g. torso ~1.3× head diameter).
- SVG feature filters always `filterUnits="userSpaceOnUse"` with a fixed region, or flat mouths/lids vanish.

## 2. Space, perspective, physics
- Construction first: horizon, vanishing points, object boxes, light arrow, shadow direction as a sketch with guide lines.
  All objects in the SAME perspective; everything on one cylinder shares the same camera ellipse.
- A rebuild = infer the 3D scene from the image (including what is never shown); the goal stays: looks EXACTLY like the reference.
- Who holds what? What covers what? Foot y decides what is in front; think through every overlap.
- Cables and hoses continuous and attached; things only move on contact; objects stand ON surfaces.
- Fixed furniture hangs on its room's world camera, never on a prop's camera.
- No flat single-colour surface: texture, wear, dirt. Trees complete (trunk reaches into the crown).
- Props at realistic scale. No endless rooms.

## 3. Details (the difference to other channels)
- Every material has its look (glass: reflection, ring gloss, edge darkening; metal; paper).
- Every hero prop gets a gloss or sparkle moment.
- Side characters live (eyes, gaze towards the hero).
- Detail means working out existing objects, not adding more objects.

## 4. Camera and motion
- Never connect camera keys linearly; fit a smooth curve and compute velocity/acceleration per frame before showing.
- Zoom in fast (~9 f ease-out), out slow. Following = critically damped spring. No hard jumps.
- Objects overshoot 3–8 % after a landing/morph and settle; the camera never does.
- Transitions = camera move or dissolve, very few hard cuts.

## 5. Check routine before EVERY preview (never skip)
1. Reference | ours as an image sequence (every 2nd–3rd frame), not a single still.
2. Per figure, crops at 3–4 frames: **light/edge, outline on arms/legs, arm and leg direction, feet on the ground, face
   (brows, mouth, eyes)**. Leg crop every 2 f.
3. Tick section 0 (A, B, C) point by point, then 1–4.
4. In the report to the user, name which points were checked and say honestly what still deviates.
5. Never claim "1:1" without an overlay measurement.
