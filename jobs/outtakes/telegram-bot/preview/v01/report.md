# Preview v01: html 0.00–16.93 s

- 508 frames @ 30 fps, scale 0.5; render 42.2 s, total 72.3 s
- Audio: yes
- Seams checked: 0.000, 2.867, 4.133, 5.467, 5.567, 6.400, 8.733, 8.900, 10.600, 11.433, 11.733, 14.733, 15.067
- Cuts detected: 6.7, 8.3, 8.933, 14.733

Files: `sheet.jpg` (overview), `seam_01.jpg` (seam 0.000s hook), `seam_02.jpg` (seam 2.867s step1), `seam_03.jpg` (seam 4.133s tap_name), `seam_04.jpg` (seam 5.467s tap_settings), `seam_05.jpg` (seam 5.567s step2), `seam_06.jpg` (seam 6.400s tap_notifications), `seam_07.jpg` (seam 8.733s tap_connect), `seam_08.jpg` (seam 8.900s step3), `seam_09.jpg` (seam 10.600s tap_start), `seam_10.jpg` (seam 11.433s connected), `seam_11.jpg` (seam 11.733s check), `seam_12.jpg` (seam 14.733s end), `seam_13.jpg` (seam 15.067s lock), `profile.png`, `preview.mp4`.

## Smooth check on the rendered pixels

| t (s) | kind | value | at seam | library negative | note |
|---|---|---|---|---|---|
| 5.8 | velocity-jump | 0.6 | yes | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 60% of peak between two frames (5.6 -> 0.7 px/f) |
| 5.9 | velocity-jump | 0.88 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 88% of peak between two frames (1.0 -> 8.3 px/f) |
| 7.767 | object-overshoot | 9.3 |  | `landung-ohne-nachfedern` | object scale move overshoots 9.3% (objects: 3-8 % is the library target; changes span only 12% of the frame) |
| 8.033 | velocity-jump | 0.66 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 66% of peak between two frames (8.0 -> 23.3 px/f) |
| 8.067 | velocity-jump | 0.78 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 78% of peak between two frames (23.3 -> 5.1 px/f) |
| 8.367 | start-jump | 0.95 |  | `bewegung-startet-mit-vollgas` | speed goes 0 -> 100% of peak in one frame (peak 5.3 px/f) |
| 8.933 | object-overshoot | 49.4 | yes | `landung-ohne-nachfedern` | object scale move overshoots 49.4% (objects: 3-8 % is the library target; changes span only 33% of the frame) |
| 9.2 | velocity-jump | 0.92 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 92% of peak between two frames (19.6 -> 1.6 px/f) |
| 10.2 | velocity-jump | 0.71 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 71% of peak between two frames (5.6 -> 19.3 px/f) |
| 10.233 | velocity-jump | 0.77 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 77% of peak between two frames (19.3 -> 4.3 px/f) |
| 10.833 | object-overshoot | 67.4 | yes | `landung-ohne-nachfedern` | object y move overshoots 67.4% (objects: 3-8 % is the library target; changes span only 35% of the frame) |
| 10.933 | start-jump | 1.0 |  | `bewegung-startet-mit-vollgas` | speed goes 0 -> 100% of peak in one frame (peak 49.5 px/f) |
| 14.8 | velocity-jump | 0.79 | yes | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 79% of peak between two frames (3.8 -> 19.7 px/f) |
| 15.5 | velocity-jump | 0.89 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 89% of peak between two frames (0.5 -> 5.2 px/f) |

## Measured vs needs eyes

- **Measured:** speed per frame (global motion), visible change per frame, cuts, curve fit of camera-like moves, audio presence.
- **Not measured:** small objects moving inside a still frame are only seen as 'visible change', not as a speed curve; taste, readability and whether a still is an intended pause need a human look at the seam strips.
- Thresholds: still = p99.9 |diff| < 2/255 for > 0.2 s; jump = speed change > 60 % of the move's peak in one frame; end-snap = from > 25 % of peak to rest in one frame; camera overshoot > 1.5 %.
