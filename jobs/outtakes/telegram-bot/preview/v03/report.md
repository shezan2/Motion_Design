# Preview v03: video 0.00–16.93 s

- 508 frames @ 30 fps, scale 0.5; render 4.6 s, total 29.8 s
- Audio: yes
- Seams checked: 0.000, 2.867, 4.133, 5.467, 5.567, 6.400, 8.733, 8.900, 10.600, 11.433, 11.733, 14.733, 15.067
- Cuts detected: 5.6, 6.667, 8.333, 14.733

Files: `sheet.jpg` (overview), `seam_01.jpg` (seam 0.000s hook), `seam_02.jpg` (seam 2.867s step1), `seam_03.jpg` (seam 4.133s tap_name), `seam_04.jpg` (seam 5.467s tap_settings), `seam_05.jpg` (seam 5.567s step2), `seam_06.jpg` (seam 6.400s tap_notifications), `seam_07.jpg` (seam 8.733s tap_connect), `seam_08.jpg` (seam 8.900s step3), `seam_09.jpg` (seam 10.600s tap_start), `seam_10.jpg` (seam 11.433s connected), `seam_11.jpg` (seam 11.733s check), `seam_12.jpg` (seam 14.733s end), `seam_13.jpg` (seam 15.067s lock), `profile.png`, `preview.mp4`.

## Smooth check on the rendered pixels

| t (s) | kind | value | at seam | library negative | note |
|---|---|---|---|---|---|
| 6.7 | start-jump | 0.88 |  | `bewegung-startet-mit-vollgas` | speed goes 0 -> 88% of peak in one frame (peak 2.0 px/f) |
| 6.867 | end-snap | 0.28 |  | `stillstand-und-luecken-an-der-naht` | move stops from 28% of peak to rest in one frame |
| 7.0 | start-jump | 0.78 |  | `bewegung-startet-mit-vollgas` | speed goes 0 -> 79% of peak in one frame (peak 18.7 px/f) |
| 8.033 | velocity-jump | 0.65 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 65% of peak between two frames (6.5 -> 18.7 px/f) |
| 8.067 | velocity-jump | 0.86 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 86% of peak between two frames (18.7 -> 2.7 px/f) |
| 8.367 | start-jump | 1.0 |  | `bewegung-startet-mit-vollgas` | speed goes 0 -> 100% of peak in one frame (peak 2.4 px/f) |
| 8.967 | object-overshoot | 44.3 | yes | `landung-ohne-nachfedern` | object scale move overshoots 44.3% (objects: 3-8 % is the library target; changes span only 37% of the frame) |
| 10.033 | object-overshoot | 13.9 |  | `landung-ohne-nachfedern` | object scale move overshoots 13.9% (objects: 3-8 % is the library target; changes span only 35% of the frame) |
| 10.167 | velocity-jump | 0.73 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 73% of peak between two frames (3.9 -> 18.5 px/f) |
| 10.233 | velocity-jump | 0.71 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 71% of peak between two frames (19.9 -> 5.8 px/f) |
| 11.933 | velocity-jump | 0.8 | yes | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 80% of peak between two frames (19.4 -> 99.3 px/f) |
| 14.8 | start-jump | 0.91 | yes | `bewegung-startet-mit-vollgas` | speed goes 0 -> 91% of peak in one frame (peak 19.6 px/f) |
| 15.5 | velocity-jump | 0.72 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 72% of peak between two frames (1.4 -> 5.1 px/f) |

## Measured vs needs eyes

- **Measured:** speed per frame (global motion), visible change per frame, cuts, curve fit of camera-like moves, audio presence.
- **Not measured:** small objects moving inside a still frame are only seen as 'visible change', not as a speed curve; taste, readability and whether a still is an intended pause need a human look at the seam strips.
- Thresholds: still = p99.9 |diff| < 2/255 for > 0.2 s; jump = speed change > 60 % of the move's peak in one frame; end-snap = from > 25 % of peak to rest in one frame; camera overshoot > 1.5 %.
