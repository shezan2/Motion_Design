# Preview v04: video 0.00–23.86 s

- 716 frames @ 30 fps, scale 0.5; render 6.5 s, total 39.4 s
- Audio: yes
- Seams checked: 0.000, 3.133, 5.733, 6.800, 7.333, 8.800, 10.867, 11.633, 14.867, 15.700, 15.867, 20.933, 21.267
- Cuts detected: 6.933, 9.067, 9.367, 10.367, 11.1, 20.933

Files: `sheet.jpg` (overview), `seam_01.jpg` (seam 0.000s hook), `seam_02.jpg` (seam 3.133s step1), `seam_03.jpg` (seam 5.733s tap_name), `seam_04.jpg` (seam 6.800s tap_settings), `seam_05.jpg` (seam 7.333s step2), `seam_06.jpg` (seam 8.800s tap_notifications), `seam_07.jpg` (seam 10.867s tap_connect), `seam_08.jpg` (seam 11.633s step3), `seam_09.jpg` (seam 14.867s tap_start), `seam_10.jpg` (seam 15.700s connected), `seam_11.jpg` (seam 15.867s check), `seam_12.jpg` (seam 20.933s end), `seam_13.jpg` (seam 21.267s lock), `profile.png`, `preview.mp4`.

## Smooth check on the rendered pixels

| t (s) | kind | value | at seam | library negative | note |
|---|---|---|---|---|---|
| 9.1 | start-jump | 0.65 |  | `bewegung-startet-mit-vollgas` | speed goes 0 -> 65% of peak in one frame (peak 2.1 px/f) |
| 9.267 | end-snap | 0.26 |  | `stillstand-und-luecken-an-der-naht` | move stops from 26% of peak to rest in one frame |
| 9.9 | object-overshoot | 11.4 |  | `landung-ohne-nachfedern` | object scale move overshoots 11.4% (objects: 3-8 % is the library target; changes span only 11% of the frame) |
| 10.5 | start-jump | 0.9 |  | `bewegung-startet-mit-vollgas` | speed goes 0 -> 100% of peak in one frame (peak 2.3 px/f) |
| 11.9 | velocity-jump | 0.72 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 72% of peak between two frames (8.7 -> 2.2 px/f) |
| 14.5 | velocity-jump | 0.61 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 61% of peak between two frames (12.3 -> 4.8 px/f) |
| 15.233 | velocity-jump | 0.68 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 68% of peak between two frames (2.2 -> 10.5 px/f) |
| 16.2 | velocity-jump | 0.89 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 89% of peak between two frames (86.1 -> 9.3 px/f) |
| 20.967 | object-overshoot | 3.4 | yes | `landung-ohne-nachfedern` | object y move overshoots 3.4% (objects: 3-8 % is the library target; changes span only 6% of the frame) |
| 20.967 | object-overshoot | 4.6 | yes | `landung-ohne-nachfedern` | object scale move overshoots 4.6% (objects: 3-8 % is the library target; changes span only 6% of the frame) |
| 21.0 | start-jump | 1.0 | yes | `bewegung-startet-mit-vollgas` | speed goes 0 -> 100% of peak in one frame (peak 20.3 px/f) |

## Measured vs needs eyes

- **Measured:** speed per frame (global motion), visible change per frame, cuts, curve fit of camera-like moves, audio presence.
- **Not measured:** small objects moving inside a still frame are only seen as 'visible change', not as a speed curve; taste, readability and whether a still is an intended pause need a human look at the seam strips.
- Thresholds: still = p99.9 |diff| < 2/255 for > 0.2 s; jump = speed change > 60 % of the move's peak in one frame; end-snap = from > 25 % of peak to rest in one frame; camera overshoot > 1.5 %.
