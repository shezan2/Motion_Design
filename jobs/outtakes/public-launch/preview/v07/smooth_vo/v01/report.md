# Preview v01: video 0.00–36.80 s

- 1104 frames @ 30 fps, scale 0.5; render 10.7 s, total 71.0 s
- Audio: yes
- Seams checked: 0.000, 3.733, 6.533, 13.867, 17.833, 24.667, 31.933, 32.867
- Cuts detected: 18.033, 18.2

Files: `sheet.jpg` (overview), `seam_01.jpg` (seam 0.000s hook), `seam_02.jpg` (seam 3.733s play), `seam_03.jpg` (seam 6.533s search), `seam_04.jpg` (seam 13.867s profile), `seam_05.jpg` (seam 17.833s book), `seam_06.jpg` (seam 24.667s matchday), `seam_07.jpg` (seam 31.933s end), `seam_08.jpg` (seam 32.867s lock), `profile.png`, `preview.mp4`.

## Smooth check on the rendered pixels

| t (s) | kind | value | at seam | library negative | note |
|---|---|---|---|---|---|
| 0.0 | object-overshoot | 27.4 | yes | `landung-ohne-nachfedern` | object scale move overshoots 27.4% (objects: 3-8 % is the library target; changes span only 7% of the frame) |
| 2.533 | object-overshoot | 46.8 |  | `landung-ohne-nachfedern` | object scale move overshoots 46.8% (objects: 3-8 % is the library target; changes span only 27% of the frame) |
| 6.267 | object-overshoot | 1.9 |  | `landung-ohne-nachfedern` | object y move overshoots 1.9% (objects: 3-8 % is the library target; changes span only 19% of the frame) |
| 6.467 | object-overshoot | 75.2 | yes | `landung-ohne-nachfedern` | object scale move overshoots 75.2% (objects: 3-8 % is the library target; changes span only 19% of the frame) |
| 6.833 | object-overshoot | 5.9 |  | `landung-ohne-nachfedern` | object x move overshoots 5.9% (objects: 3-8 % is the library target; changes span only 15% of the frame) |
| 8.433 | start-jump | 0.56 |  | `bewegung-startet-mit-vollgas` | speed goes 0 -> 59% of peak in one frame (peak 3.3 px/f) |
| 8.6 | object-overshoot | 1.8 |  | `landung-ohne-nachfedern` | object y move overshoots 1.8% (objects: 3-8 % is the library target; changes span only 43% of the frame) |
| 8.7 | velocity-jump | 0.65 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 65% of peak between two frames (3.3 -> 1.1 px/f) |
| 8.733 | end-snap | 0.35 |  | `stillstand-und-luecken-an-der-naht` | move stops from 35% of peak to rest in one frame |
| 8.8 | start-jump | 0.71 |  | `bewegung-startet-mit-vollgas` | speed goes 0 -> 71% of peak in one frame (peak 156.5 px/f) |
| 8.8 | object-overshoot | 42.1 |  | `landung-ohne-nachfedern` | object scale move overshoots 42.1% (objects: 3-8 % is the library target; changes span only 48% of the frame) |
| 13.733 | object-overshoot | 14.7 | yes | `landung-ohne-nachfedern` | object scale move overshoots 14.7% (objects: 3-8 % is the library target; changes span only 39% of the frame) |
| 18.2 | camera-overshoot | 5.7 |  | `landung-ohne-nachfedern` | whole-frame y move overshoots 5.7% (camera never overshoots; changes span 52% of the frame) |
| 18.233 | start-jump | 1.0 |  | `bewegung-startet-mit-vollgas` | speed goes 0 -> 100% of peak in one frame (peak 112.4 px/f) |
| 20.933 | start-jump | 0.98 |  | `bewegung-startet-mit-vollgas` | speed goes 0 -> 100% of peak in one frame (peak 3.3 px/f) |
| 23.033 | velocity-jump | 0.9 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 90% of peak between two frames (5.0 -> 0.5 px/f) |
| 23.2 | start-jump | 0.96 |  | `bewegung-startet-mit-vollgas` | speed goes 0 -> 100% of peak in one frame (peak 2.8 px/f) |
| 29.433 | camera-overshoot | 1.7 |  | `landung-ohne-nachfedern` | whole-frame y move overshoots 1.7% (camera never overshoots; changes span 79% of the frame) |
| 29.467 | camera-overshoot | 3.3 |  | `landung-ohne-nachfedern` | whole-frame scale move overshoots 3.3% (camera never overshoots; changes span 79% of the frame) |
| 29.6 | camera-overshoot | 5.2 |  | `landung-ohne-nachfedern` | whole-frame x move overshoots 5.2% (camera never overshoots; changes span 81% of the frame) |
| 32.633 | velocity-jump | 0.89 | yes | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 89% of peak between two frames (70.2 -> 7.7 px/f) |
| 32.867 | start-jump | 0.97 | yes | `bewegung-startet-mit-vollgas` | speed goes 0 -> 100% of peak in one frame (peak 6.1 px/f) |

## Measured vs needs eyes

- **Measured:** speed per frame (global motion), visible change per frame, cuts, curve fit of camera-like moves, audio presence.
- **Not measured:** small objects moving inside a still frame are only seen as 'visible change', not as a speed curve; taste, readability and whether a still is an intended pause need a human look at the seam strips.
- Thresholds: still = p99.9 |diff| < 2/255 for > 0.2 s; jump = speed change > 60 % of the move's peak in one frame; end-snap = from > 25 % of peak to rest in one frame; camera overshoot > 1.5 %.
