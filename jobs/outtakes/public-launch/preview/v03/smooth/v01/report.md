# Preview v01: video 0.00–30.00 s

- 900 frames @ 30 fps, scale 0.5; render 8.8 s, total 52.8 s
- Audio: yes
- Seams checked: 0.000, 3.733, 6.000, 11.000, 15.000, 20.000, 25.333, 26.933
- Cuts detected: 15.367, 15.5

Files: `sheet.jpg` (overview), `seam_01.jpg` (seam 0.000s hook), `seam_02.jpg` (seam 3.733s play), `seam_03.jpg` (seam 6.000s search), `seam_04.jpg` (seam 11.000s profile), `seam_05.jpg` (seam 15.000s book), `seam_06.jpg` (seam 20.000s matchday), `seam_07.jpg` (seam 25.333s end), `seam_08.jpg` (seam 26.933s lock), `profile.png`, `preview.mp4`.

## Smooth check on the rendered pixels

| t (s) | kind | value | at seam | library negative | note |
|---|---|---|---|---|---|
| 0.0 | object-overshoot | 27.4 | yes | `landung-ohne-nachfedern` | object scale move overshoots 27.4% (objects: 3-8 % is the library target; changes span only 7% of the frame) |
| 2.533 | object-overshoot | 46.8 |  | `landung-ohne-nachfedern` | object scale move overshoots 46.8% (objects: 3-8 % is the library target; changes span only 27% of the frame) |
| 6.267 | object-overshoot | 2.2 |  | `landung-ohne-nachfedern` | object y move overshoots 2.2% (objects: 3-8 % is the library target; changes span only 18% of the frame) |
| 6.3 | object-overshoot | 3.3 |  | `landung-ohne-nachfedern` | object scale move overshoots 3.3% (objects: 3-8 % is the library target; changes span only 18% of the frame) |
| 7.133 | start-jump | 0.98 |  | `bewegung-startet-mit-vollgas` | speed goes 0 -> 100% of peak in one frame (peak 9.9 px/f) |
| 8.433 | start-jump | 0.7 |  | `bewegung-startet-mit-vollgas` | speed goes 0 -> 74% of peak in one frame (peak 5.7 px/f) |
| 8.7 | velocity-jump | 0.73 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 73% of peak between two frames (5.7 -> 1.5 px/f) |
| 8.767 | object-overshoot | 23.5 |  | `landung-ohne-nachfedern` | object scale move overshoots 23.5% (objects: 3-8 % is the library target; changes span only 43% of the frame) |
| 8.8 | start-jump | 0.71 |  | `bewegung-startet-mit-vollgas` | speed goes 0 -> 71% of peak in one frame (peak 156.1 px/f) |
| 11.6 | object-overshoot | 4.5 |  | `landung-ohne-nachfedern` | object scale move overshoots 4.5% (objects: 3-8 % is the library target; changes span only 48% of the frame) |
| 13.9 | velocity-jump | 0.78 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 78% of peak between two frames (0.6 -> 2.6 px/f) |
| 13.933 | velocity-jump | 0.65 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 65% of peak between two frames (2.6 -> 0.9 px/f) |
| 13.967 | end-snap | 0.35 |  | `stillstand-und-luecken-an-der-naht` | move stops from 35% of peak to rest in one frame |
| 15.5 | object-overshoot | 3.9 |  | `landung-ohne-nachfedern` | object y move overshoots 3.9% (objects: 3-8 % is the library target; changes span only 50% of the frame) |
| 15.533 | start-jump | 1.0 |  | `bewegung-startet-mit-vollgas` | speed goes 0 -> 100% of peak in one frame (peak 150.2 px/f) |
| 24.5 | still | 0.267 |  | `stillstand-und-luecken-an-der-naht` | 8 frames (0.27 s) without visible change |
| 24.833 | camera-overshoot | 1.9 |  | `landung-ohne-nachfedern` | whole-frame y move overshoots 1.9% (camera never overshoots; changes span 82% of the frame) |
| 24.833 | camera-overshoot | 3.0 |  | `landung-ohne-nachfedern` | whole-frame scale move overshoots 3.0% (camera never overshoots; changes span 82% of the frame) |
| 26.9 | velocity-jump | 0.87 | yes | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 87% of peak between two frames (65.1 -> 7.2 px/f) |
| 27.133 | start-jump | 0.95 | yes | `bewegung-startet-mit-vollgas` | speed goes 0 -> 100% of peak in one frame (peak 6.1 px/f) |

## Measured vs needs eyes

- **Measured:** speed per frame (global motion), visible change per frame, cuts, curve fit of camera-like moves, audio presence.
- **Not measured:** small objects moving inside a still frame are only seen as 'visible change', not as a speed curve; taste, readability and whether a still is an intended pause need a human look at the seam strips.
- Thresholds: still = p99.9 |diff| < 2/255 for > 0.2 s; jump = speed change > 60 % of the move's peak in one frame; end-snap = from > 25 % of peak to rest in one frame; camera overshoot > 1.5 %.
