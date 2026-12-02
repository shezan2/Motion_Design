# Preview v02: html 0.00–20.03 s

- 601 frames @ 30 fps, scale 0.5; render 25.6 s, total 53.5 s
- Audio: **NO — motion previews without sound mislead; add the mix (negative: vorschau-ohne-sound-design)**
- Seams checked: 0.000, 2.667, 3.533, 5.867, 5.967, 9.533, 9.633, 10.467, 11.467, 13.733, 13.833, 15.500, 17.500, 17.567, 17.900
- Cuts detected: 3.633, 5.967, 9.833, 13.833, 17.567

Files: `sheet.jpg` (overview), `seam_01.jpg` (seam 0.000s hook), `seam_02.jpg` (seam 2.667s step1), `seam_03.jpg` (seam 3.533s tap_look), `seam_04.jpg` (seam 5.867s tap_card), `seam_05.jpg` (seam 5.967s step2), `seam_06.jpg` (seam 9.533s tap_book), `seam_07.jpg` (seam 9.633s step3), `seam_08.jpg` (seam 10.467s tap_extra), `seam_09.jpg` (seam 11.467s tap_date), `seam_10.jpg` (seam 13.733s tap_continue), `seam_11.jpg` (seam 13.833s step4), `seam_12.jpg` (seam 15.500s tap_terms), `seam_13.jpg` (seam 17.500s tap_pay), `seam_14.jpg` (seam 17.567s end), `seam_15.jpg` (seam 17.900s lock), `profile.png`, `preview.mp4`.

## Smooth check on the rendered pixels

| t (s) | kind | value | at seam | library negative | note |
|---|---|---|---|---|---|
| 0.4 | velocity-jump | 0.69 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 69% of peak between two frames (1.2 -> 3.8 px/f) |
| 6.667 | object-overshoot | 20.2 |  | `landung-ohne-nachfedern` | object scale move overshoots 20.2% (objects: 3-8 % is the library target; changes span only 35% of the frame) |
| 6.7 | object-overshoot | 11.8 |  | `landung-ohne-nachfedern` | object y move overshoots 11.8% (objects: 3-8 % is the library target; changes span only 34% of the frame) |
| 7.067 | velocity-jump | 0.97 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 97% of peak between two frames (73.7 -> 2.5 px/f) |
| 8.433 | object-overshoot | 7.2 |  | `landung-ohne-nachfedern` | object y move overshoots 7.2% (objects: 3-8 % is the library target; changes span only 36% of the frame) |
| 8.433 | object-overshoot | 147.9 |  | `landung-ohne-nachfedern` | object scale move overshoots 147.9% (objects: 3-8 % is the library target; changes span only 36% of the frame) |
| 8.567 | object-overshoot | 49.5 |  | `landung-ohne-nachfedern` | object x move overshoots 49.5% (objects: 3-8 % is the library target; changes span only 37% of the frame) |
| 8.7 | velocity-jump | 0.73 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 73% of peak between two frames (14.6 -> 53.6 px/f) |
| 8.733 | velocity-jump | 0.99 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 99% of peak between two frames (53.6 -> 0.4 px/f) |
| 9.933 | velocity-jump | 0.86 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 86% of peak between two frames (20.9 -> 146.7 px/f) |
| 9.967 | velocity-jump | 0.9 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 90% of peak between two frames (146.7 -> 15.3 px/f) |
| 14.1 | velocity-jump | 0.9 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 90% of peak between two frames (10.3 -> 0.8 px/f) |
| 14.167 | velocity-jump | 0.92 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 92% of peak between two frames (0.9 -> 10.7 px/f) |
| 14.6 | object-overshoot | 53.2 |  | `landung-ohne-nachfedern` | object scale move overshoots 53.2% (objects: 3-8 % is the library target; changes span only 31% of the frame) |
| 14.967 | end-snap | 1.0 |  | `stillstand-und-luecken-an-der-naht` | move stops from 100% of peak to rest in one frame |
| 15.0 | start-jump | 0.64 |  | `bewegung-startet-mit-vollgas` | speed goes 0 -> 64% of peak in one frame (peak 63.2 px/f) |
| 17.567 | object-overshoot | 3.8 | yes | `landung-ohne-nachfedern` | object scale move overshoots 3.8% (objects: 3-8 % is the library target; changes span only 8% of the frame) |
| 18.333 | velocity-jump | 0.75 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 75% of peak between two frames (1.2 -> 4.7 px/f) |

## Measured vs needs eyes

- **Measured:** speed per frame (global motion), visible change per frame, cuts, curve fit of camera-like moves, audio presence.
- **Not measured:** small objects moving inside a still frame are only seen as 'visible change', not as a speed curve; taste, readability and whether a still is an intended pause need a human look at the seam strips.
- Thresholds: still = p99.9 |diff| < 2/255 for > 0.2 s; jump = speed change > 60 % of the move's peak in one frame; end-snap = from > 25 % of peak to rest in one frame; camera overshoot > 1.5 %.
