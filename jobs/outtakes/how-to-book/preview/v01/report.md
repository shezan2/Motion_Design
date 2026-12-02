# Preview v01: html 0.00–20.03 s

- 601 frames @ 30 fps, scale 0.5; render 29.8 s, total 59.3 s
- Audio: **NO — motion previews without sound mislead; add the mix (negative: vorschau-ohne-sound-design)**
- Seams checked: 0.000, 2.667, 3.533, 5.867, 5.967, 9.533, 9.633, 10.467, 11.467, 13.733, 13.833, 15.500, 17.500, 17.567, 17.900
- Cuts detected: 3.633, 5.967, 9.833, 13.833, 17.567

Files: `sheet.jpg` (overview), `seam_01.jpg` (seam 0.000s hook), `seam_02.jpg` (seam 2.667s step1), `seam_03.jpg` (seam 3.533s tap_look), `seam_04.jpg` (seam 5.867s tap_card), `seam_05.jpg` (seam 5.967s step2), `seam_06.jpg` (seam 9.533s tap_book), `seam_07.jpg` (seam 9.633s step3), `seam_08.jpg` (seam 10.467s tap_extra), `seam_09.jpg` (seam 11.467s tap_date), `seam_10.jpg` (seam 13.733s tap_continue), `seam_11.jpg` (seam 13.833s step4), `seam_12.jpg` (seam 15.500s tap_terms), `seam_13.jpg` (seam 17.500s tap_pay), `seam_14.jpg` (seam 17.567s end), `seam_15.jpg` (seam 17.900s lock), `profile.png`, `preview.mp4`.

## Smooth check on the rendered pixels

| t (s) | kind | value | at seam | library negative | note |
|---|---|---|---|---|---|
| 0.4 | velocity-jump | 0.69 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 69% of peak between two frames (1.2 -> 3.8 px/f) |
| 6.667 | object-overshoot | 5.3 |  | `landung-ohne-nachfedern` | object y move overshoots 5.3% (objects: 3-8 % is the library target; changes span only 35% of the frame) |
| 6.967 | velocity-jump | 0.99 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 99% of peak between two frames (71.4 -> 0.9 px/f) |
| 7.3 | velocity-jump | 0.89 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 89% of peak between two frames (2.7 -> 66.0 px/f) |
| 8.6 | object-overshoot | 47.8 |  | `landung-ohne-nachfedern` | object x move overshoots 47.8% (objects: 3-8 % is the library target; changes span only 36% of the frame) |
| 8.8 | object-overshoot | 7.8 |  | `landung-ohne-nachfedern` | object y move overshoots 7.8% (objects: 3-8 % is the library target; changes span only 38% of the frame) |
| 9.933 | velocity-jump | 0.71 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 71% of peak between two frames (18.5 -> 64.7 px/f) |
| 11.967 | velocity-jump | 0.97 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 97% of peak between two frames (0.7 -> 21.0 px/f) |
| 12.0 | velocity-jump | 0.94 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 94% of peak between two frames (21.0 -> 1.2 px/f) |
| 12.2 | start-jump | 0.99 |  | `bewegung-startet-mit-vollgas` | speed goes 0 -> 100% of peak in one frame (peak 38.1 px/f) |
| 14.1 | velocity-jump | 0.93 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 93% of peak between two frames (11.9 -> 0.8 px/f) |
| 14.667 | velocity-jump | 0.72 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 72% of peak between two frames (0.4 -> 52.8 px/f) |
| 14.833 | object-overshoot | 33.6 |  | `landung-ohne-nachfedern` | object scale move overshoots 33.6% (objects: 3-8 % is the library target; changes span only 31% of the frame) |
| 17.567 | object-overshoot | 3.8 | yes | `landung-ohne-nachfedern` | object scale move overshoots 3.8% (objects: 3-8 % is the library target; changes span only 8% of the frame) |
| 18.333 | velocity-jump | 0.75 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 75% of peak between two frames (1.2 -> 4.7 px/f) |

## Measured vs needs eyes

- **Measured:** speed per frame (global motion), visible change per frame, cuts, curve fit of camera-like moves, audio presence.
- **Not measured:** small objects moving inside a still frame are only seen as 'visible change', not as a speed curve; taste, readability and whether a still is an intended pause need a human look at the seam strips.
- Thresholds: still = p99.9 |diff| < 2/255 for > 0.2 s; jump = speed change > 60 % of the move's peak in one frame; end-snap = from > 25 % of peak to rest in one frame; camera overshoot > 1.5 %.
