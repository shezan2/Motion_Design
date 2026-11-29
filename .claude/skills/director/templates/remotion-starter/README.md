# Remotion starter (director)

Minimal deterministic Remotion project. Copy the folder into your project, never work inside the skill folder.

```bash
cp -R "<skill>/templates/remotion-starter" "<project>/remotion" && cd "<project>/remotion"
npm install                       # exact pinned versions: remotion / @remotion/cli 4.0.535, react 18.3.1
npm run studio                    # live preview
npx remotion render src/index.ts Main out/main.mp4                         # full render
npx remotion render src/index.ts Main out/range.mp4 --frames=60-179 --scale=0.5   # range, small
npx remotion still  src/index.ts Main out/safe.png --frame=90 --props='{"showSafeZones":true}'
```
Range previews with contact sheet + smooth check: `python3 "<skill>/scripts/preview.py" --engine remotion --project . --from 1 --to 3`.

## What is in it
| File | Job |
|---|---|
| `src/project.ts` | size, fps, platform, fonts — the only settings file |
| `beats.json` | timing: `{fps, duration_s?, beats:[{id, t_s}]}` (or `{id, frame}`, or a bare array). Scenes ask `beat('swipe')`, never hard-code seconds |
| `src/lib/curves.ts` | copy of the library curves (`LAND`, `SWIPE`, `SETTLE`, `curveFrom`, `pchip` …). Same names in Python and plain JS |
| `src/lib/LibraryTransition.tsx` | plays any library transition JSON: `<LibraryTransition spec={json} startS={beat('x')} from={<A/>} to={<B/>}/>` |
| `src/transitions/*.json` | transition data copied from the library (`swipe-pair-directional-blur`, approved: SWIPE curve, 0.4 s, full overlap, velocity-following blur ≤ 27 px) |
| `src/lib/fonts.ts` | `FontFace` + `delayRender`; a missing/unusable font **cancels the render** instead of silently falling back |
| `src/lib/SafeZones.tsx` | platform UI overlay (`showSafeZones` prop), zones from `src/safezones.json` |

## Rules this starter keeps
- Every frame is a function of the frame number (no `Date`, `Math.random`, state between frames). Verified: a still of
  frame 90 and frame 90 from a parallel out-of-order image-sequence render are pixel-identical.
- Motion uses library curves only; a transition is data (`curve`, `duration_s`, `overlap_s`, `motion_blur`), not hand-tuned code.
- The background creeps slowly (12 px/s) so there is never a dead-still frame between moves.
- To use another transition: copy its JSON from `<library>/transitions/` into `src/transitions/` and pass it to `LibraryTransition`.
  Roles `out`/`in`/`camera` are supported for x, y, scale, rotate, opacity, blur. Phases on other targets (cards, text)
  need your own component; read the JSON's `phases` and use `curveFrom(phase.curve)`.
- Audio: Remotion plays `<Audio>` about two frames late in some setups — measure once with the sync test clip instead of guessing.

## Fonts
Put files into `public/fonts/` and list them in `src/project.ts`:
`fonts: [{family: 'Display', file: 'fonts/Display.woff2', weight: '800'}]`. Check the licence before shipping a font.
