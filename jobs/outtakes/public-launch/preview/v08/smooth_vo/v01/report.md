# Preview v01: video 0.00–40.00 s

- 1200 frames @ 30 fps, scale 0.5; render 9.9 s, total 64.4 s
- Audio: yes
- Seams checked: 0.000, 2.533, 5.333, 7.000, 9.667, 17.000, 20.967, 27.800, 35.067, 36.000
- Cuts detected: 5.267, 5.5, 7.0, 7.133, 21.167, 21.333

Files: `sheet.jpg` (overview), `seam_01.jpg` (seam 0.000s problem), `seam_02.jpg` (seam 2.533s dms), `seam_03.jpg` (seam 5.333s statement), `seam_04.jpg` (seam 7.000s turn), `seam_05.jpg` (seam 9.667s search), `seam_06.jpg` (seam 17.000s profile), `seam_07.jpg` (seam 20.967s book), `seam_08.jpg` (seam 27.800s matchday), `seam_09.jpg` (seam 35.067s end), `seam_10.jpg` (seam 36.000s lock), `profile.png`, `preview.mp4`.

## Smooth check on the rendered pixels

| t (s) | kind | value | at seam | library negative | note |
|---|---|---|---|---|---|
| 0.033 | start-jump | 0.9 | yes | `bewegung-startet-mit-vollgas` | speed goes 0 -> 90% of peak in one frame (peak 28.1 px/f) |
| 3.0 | end-snap | 0.85 |  | `stillstand-und-luecken-an-der-naht` | move stops from 85% of peak to rest in one frame |
| 3.067 | start-jump | 1.0 |  | `bewegung-startet-mit-vollgas` | speed goes 0 -> 100% of peak in one frame (peak 44.8 px/f) |
| 3.2 | end-snap | 0.29 |  | `stillstand-und-luecken-an-der-naht` | move stops from 29% of peak to rest in one frame |
| 3.2 | object-overshoot | 2.1 |  | `landung-ohne-nachfedern` | object scale move overshoots 2.1% (objects: 3-8 % is the library target; changes span only 24% of the frame) |
| 3.233 | start-jump | 1.0 |  | `bewegung-startet-mit-vollgas` | speed goes 0 -> 100% of peak in one frame (peak 43.5 px/f) |
| 3.567 | velocity-jump | 0.84 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 84% of peak between two frames (2.3 -> 14.9 px/f) |
| 7.6 | velocity-jump | 0.92 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 92% of peak between two frames (151.0 -> 1.7 px/f) |
| 9.4 | object-overshoot | 1.8 |  | `landung-ohne-nachfedern` | object y move overshoots 1.8% (objects: 3-8 % is the library target; changes span only 15% of the frame) |
| 9.567 | object-overshoot | 103.4 | yes | `landung-ohne-nachfedern` | object scale move overshoots 103.4% (objects: 3-8 % is the library target; changes span only 15% of the frame) |
| 11.567 | start-jump | 0.66 |  | `bewegung-startet-mit-vollgas` | speed goes 0 -> 67% of peak in one frame (peak 3.5 px/f) |
| 11.833 | velocity-jump | 0.68 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 68% of peak between two frames (3.5 -> 1.1 px/f) |
| 11.867 | end-snap | 0.32 |  | `stillstand-und-luecken-an-der-naht` | move stops from 32% of peak to rest in one frame |
| 11.933 | start-jump | 0.7 |  | `bewegung-startet-mit-vollgas` | speed goes 0 -> 70% of peak in one frame (peak 156.4 px/f) |
| 12.0 | object-overshoot | 59.5 |  | `landung-ohne-nachfedern` | object scale move overshoots 59.5% (objects: 3-8 % is the library target; changes span only 48% of the frame) |
| 16.867 | object-overshoot | 15.2 | yes | `landung-ohne-nachfedern` | object x move overshoots 15.2% (objects: 3-8 % is the library target; changes span only 41% of the frame) |
| 21.333 | camera-overshoot | 5.7 |  | `landung-ohne-nachfedern` | whole-frame y move overshoots 5.7% (camera never overshoots; changes span 52% of the frame) |
| 21.367 | start-jump | 1.0 |  | `bewegung-startet-mit-vollgas` | speed goes 0 -> 100% of peak in one frame (peak 112.5 px/f) |
| 23.9 | end-snap | 1.0 |  | `stillstand-und-luecken-an-der-naht` | move stops from 100% of peak to rest in one frame |
| 24.067 | start-jump | 0.98 |  | `bewegung-startet-mit-vollgas` | speed goes 0 -> 100% of peak in one frame (peak 3.4 px/f) |
| 26.167 | velocity-jump | 0.66 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 66% of peak between two frames (4.7 -> 0.5 px/f) |
| 26.3 | velocity-jump | 0.9 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 90% of peak between two frames (0.6 -> 6.5 px/f) |
| 32.567 | camera-overshoot | 1.7 |  | `landung-ohne-nachfedern` | whole-frame y move overshoots 1.7% (camera never overshoots; changes span 79% of the frame) |
| 32.6 | camera-overshoot | 3.1 |  | `landung-ohne-nachfedern` | whole-frame scale move overshoots 3.1% (camera never overshoots; changes span 79% of the frame) |
| 32.733 | camera-overshoot | 8.6 |  | `landung-ohne-nachfedern` | whole-frame x move overshoots 8.6% (camera never overshoots; changes span 81% of the frame) |
| 35.767 | velocity-jump | 0.89 | yes | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 89% of peak between two frames (63.3 -> 7.2 px/f) |
| 36.0 | start-jump | 0.97 | yes | `bewegung-startet-mit-vollgas` | speed goes 0 -> 100% of peak in one frame (peak 6.1 px/f) |

## Measured vs needs eyes

- **Measured:** speed per frame (global motion), visible change per frame, cuts, curve fit of camera-like moves, audio presence.
- **Not measured:** small objects moving inside a still frame are only seen as 'visible change', not as a speed curve; taste, readability and whether a still is an intended pause need a human look at the seam strips.
- Thresholds: still = p99.9 |diff| < 2/255 for > 0.2 s; jump = speed change > 60 % of the move's peak in one frame; end-snap = from > 25 % of peak to rest in one frame; camera overshoot > 1.5 %.
