# Field notes — Motion, 3D, analysis and rebuild

Measured on real productions. Knowledge, not rules: a measured reference or the user's wish wins.

## UI mockups and proof
- [technique] Living list panel: one small panel (~600 px wide at 1080) stays the whole reel and rewrites itself — counts the items, strikes completed ones through (not removed), turns into the detail of the current item with a new tiny header (marker + counter + title), the decisive row flips to the accent colour; the closing sentence can be performed on it (strike the costs, strike the result).
- [technique] Pixelated teaser: a blurred still of a later moment under the hook with a 'coming up' tag makes viewers wait for the reveal.

## Depth and 3D
- [technique] Shot change inside a 3D world without a mosaic look: the old shot tears away with motion blur, the new one uncovers tile by tile out of black with accent-coloured tiles only along the reveal edge, and the camera pushes in fast right after the cut.

## Motion values
- [technique] Anticipation: a short pull-back opposite to the move (~6 f at 30 fps) before an object starts gives it intent; without it starts read mechanical.

## Design step
- [workflow] Classic motion-design order (brief → concept via mind-mapping → style frames → animation → audio): the LAST frame is designed before animating, so the build knows where it must land; audio is its own stage of equal weight, not a finishing pass.

## Search and delivery workflow
- [workflow] Layered design assets without Photoshop: `sips -s format png in.psd --out out.png` flattens a PSD at full res on macOS (flattened art keeps its background — not transparent). AE preset packs (.mbr Motion Bro) only run inside After Effects, not convertible for code pipelines.

## Transitions and seams
- [technique] Swipe-carousel page change: lay all pages as frame-wide tiles in one strip and move only its translateX; ornament icons are children of the strip sitting ON the seams (left = k·W), so they show half on page k, whole mid-swipe, other half on page k+1. Use n+1 seams (outer edges too) and alternate top/bottom for diagonal pairs. Proven: hold 54 f, swipe 20 f, ease in-out cubic (30 fps).

## Entrances and exits
- [value] Bounce pop for cards: spring damping 7, stiffness 280, mass 0.5 → scale 0.6 → ~1.06 overshoot → 1. Swipe overlay: easeInOutCubic in 0.75 s from the right, out 0.55 s, starting 0.9 s before the next overlay; exit can twist `rotateY(±70°)` at perspective 900 px with scale → 0.75 to mask the presenter flying back.

## Rebuild
- [method] Filmed-monitor references make windowed comparisons unreliable (room shake, flood artefacts). Register rebuild → original per frame directly (ECC affine on gradient images, frame to frame) and feed the residual back as a camera correction; three rounds took median error 2.6 → 1.0 px, p95 22 → 7 px.

## Camera
- [technique] Generated zoom curve for list videos (alternative to the punch model): opener 1.40 → 1.10 fast, then long ease to 1.00; per list item 0.3 s in to 1.12, hold, 2.6 s out (easeOutCubic in, smoothstep out). If the next item comes too soon, shorten the hold first, then the out-ramp — never cut the curve. During an overlay the zoom holds; the jump to the next start value hides inside the flash.

## Captions
- [technique] Spoken brand names can appear as the brand wordmark inside the caption line, at cap height (~46 px logo at 60 px text), row `align-items: center`, logo trimmed to its alpha bounding box.

## Mining long videos for frames
- [method] Scene detection fails on slide decks with a webcam overlay (51 min → 22 hits). Sample densely (`fps=1/10`), dedupe with dHash (16×16, Hamming threshold 40/256: 3700 → 1880 frames), build 24-cell contact sheets at 300 px and look at them; text search for demo phrases found only a fraction.

## Remotion structure
- [workflow] Give each scene the global frame number instead of a Sequence offset — scenes can then be reused as thumbnails elsewhere. For many stills, bundle once and render frames from that bundle instead of calling `remotion still` per frame.

## General
- [technique] Realistic products: a real model (Sketchfab CC-BY/CC0 with credit) beats code primitives — self-modelled versions were rejected as 'not close'. Boolean cuts or face deletion on an open scanned/imported skin give holes and jagged edges; subdivide only the local area (~6 mm edges) and push vertices inward. `visible_shadow=False` on a shell makes it look flat and see-through.
- [pitfall] Blender 5 removed `Action.fcurves` (set default key interpolation via `preferences.edit.keyframe_new_interpolation_type`). UDIM textures: a part may sit in tile 1002 (u 1..2) → offset the mapping. AgX view transform desaturated a bright product look; Khronos PBR Neutral kept the colours.
- [technique] Which side of an object shows depends on its screen position too (left in frame reveals its right side); 'top visible' means tilting the top edge toward camera. Before the final render, check every object in image space for being visible too early (a module stood in frame 35 frames before its entrance → scale 0 until then). Snap-in/insert moves without back-ease (reads as a pull-back); object exits shrink rather than fly far (no stray shadow).

## UI motion design — measured in five 1:1 rebuilds (Nov 2026)
- [method] Measuring: the whole-frame flow in `ref_compare` reads typing and many independently moving UI parts as camera zoom/rotation (reported "wrong direction" where frame pairs were identical). On UI scenes, judge by frame pairs + per-object boxes; on white or near-empty frames build the camera from two tracked points per frame (distance → scale, midpoint → pan). A "growing shape" is not a pan.
- [method] Rotation of the whole world around a fixed point (~105°, peak 4°/f) is invisible to pan tracking: find it with a rotation search + phase correlation on a colour mask. Measure tilt direction on a straight line in the picture, never from memory.
- [method] Check whether an "end state" frame is really at rest — a frame just before a cut was already the overshoot of a spring.
- [value] Motion blur in UI/screen motion is weak: 0.1–0.15 × px/frame displacement (0.25 already smeared); list scrolls ≈ 4.5 % of velocity. Average K sub-frames (1/K opacity each, `plus-lighter` inside an isolated group), shutter 0.5–0.55 for cards/lines, 1.0 only for small fast objects. Blur only the fast part of a move, never the whole landing.
- [value] Staggered entrances in premium UI run ~1 frame apart (3 f already feels slow). Exits are short: a bubble leaves in 3 f. A background panel must be gone in ~6 f before one of its elements grows into the hero.
- [value] Word entrances: visible after ~0.6 f, colour change after ~2.5 f (two separate offsets). "Stutter" entrance without scale: 1 f dark, 1 f gone, then 4 f grey→black — reads as a beat hit. Word rise blur on a lyric/kinetic line 10–18 px (much more than the 3 px of a keynote style).
- [value] Iris edge needs heavy feather (~28 px at 1920 wide); an icon born from the iris overshoots ≤ 8 % and settles in 6–8 f. Ring radii in a tunnel fall exponentially — measure them, guesses jump visibly.
- [technique] Shape inheritance instead of cuts: one rectangle keeps its frame while its content changes (map → cover → white square → weather card → search bar → sheet); put the colour switch on the frame of strongest 3D tilt. At every hand-over (puck → pill → lens) centre and height must be identical in the hand-over frame.
- [technique] A collapse of concentric rings is not a group scale: outer bands drop away one every 1–2 f while the inner ones keep growing; the last outline becomes the next object. Bands have a horizontal gradient — sample both sides.
- [technique] A list is ONE scroll curve; new rows only get a decaying 150 px offset as they enter. The highlight sits on the row above the incoming one (where the list just was).
- [technique] Whip across a continuous element: build the line as one object in world space moved with the camera; its end parks on the point where the next scene starts. A redrawn substitute line looks foreign at once.
- [technique] Fake 3D in 2D: a near bar (tab bar, dock) as its own layer with stronger scale than the plane behind it. Real 3D tilt (page/calendar dive) stays visibly flat in 2D — use a perspective transform when it matters.
- [technique] Background ramps of 12–26 f between black / white / blurred cover replace scene cuts. UI word swaps are hard cuts with 2 f blur on the new word, no crossfade. Text in bubbles/pills grows from the centre; only typed characters take space.
- [technique] Map dive needs far more zoom than expected (×7.5, not ×4) or roads stay thin; zoom into the sheet first, then dive — a jump reads as a cut.
- [tool] Cutting UI art from reference frames for a private rebuild: build alpha from the background→colour gradient, not from a `screen` blend (left a grey box); cut screen elements individually from the final frame and pop them on a surface masked with the device outline. Scale substitute fonts to measured word width (46 → 41 px).

## Precision rebuild with builders + checkers — measured on a Liquid-Glass UI reference (Nov 2026)
- [method] Element tolerances beat whole-frame %: "% pixels off >24" (per frame, full res) is the progress number, but a scene is only checked when every element has a table orig vs rebuild (box, centre, size, rotation, fill RGB inside vs next to it, rim peak/width, shadow depth/half-width, 10–90 % edge width, timing).
- [pitfall] Blur fits lie: a box-blur fit reads a position offset as "too little blur" (saturates at ±80 px for a 10 px shift), and pixel metrics always prefer less blur. Read the shutter from a strength series (0/0.4/0.8/1.2) next to the original and from 10–90 % edge widths; register first, then judge blur.
- [technique] Per-element smear clamp: in the original a large element (bar) stays crisper than small ones (icons) and neighbouring smears never run into each other. Pull each element's sub-frame time toward the centre frame so its smear ≤ gap × factor (bar 0.9, icons 2.0). The user's complaint "blur looks odd" was the overlap, not the strength.
- [technique] Discrete ghost copies in the original (e.g. a dock sliding in) are matched by a LOW copy count: 19 copies at shutter 0.8 ≈ 10 px spacing reproduced the stripes; more copies made it worse.
- [value] Liquid glass in this style is translucent frosted, not milky white: fit inside = a·bg + b per channel (a ≈ 0.35–0.9, b ≈ 10–40); a near-opaque white default was the first thing the user saw as wrong. Rims are a separate overlay layer (inset shadows paint under children); refraction showed only in pill end caps (radial magnification), straight edges stay plain blur.
- [value] 3D card turns: fit the pose from left/right edge heights (rotateY) with perspective at screen centre (P ≈ 2500 for the notification spin-out, ≈ 2944 for the map card from icon circularity). CSS rotateY(+θ) moves the RIGHT edge away. A turn that hands over to the next card continues the same rotation direction (clockwise feel) — check the sign on the frames, the first guess was mirrored.
- [pitfall] A correctly fitted pose can break a layout that was rectified under the old pose (pixel error 8.6 → 12.8). Re-rectify the content layout together with the new pose; a silhouette plane under the card is only a workaround.
- [pitfall] "Ghost stripes" / grey boxes can be holes in a cutout's alpha, not blur: recut the element from a sharp original frame via the exact inverse of the background. Cutouts also leak background (clouds, brown smear on an avatar edge → circle 11 % too small, centre −13…−19 px).
- [pitfall] Inpainted clean plates can be wrong for whole ranges (black from one frame on, frozen for 45 frames). Check plates against the original outside the UI before trusting glass measurements.
- [technique] Logo/chip entries in this style scale up with overshoot from the centre (no fade); text inside grows with the chip. Card flips: per-frame homography (corner fit) for the outline layer, content layer separate — splitting them removed a double rim.
