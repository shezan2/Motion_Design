# Preview v01: video 0.00–34.03 s

- 1021 frames @ 30 fps, scale 0.5; render 8.8 s, total 60.1 s
- Audio: yes
- Seams checked: 0.000, 2.467, 5.867, 8.100, 14.233, 17.533, 23.233, 29.300, 30.100
- Cuts detected: 2.667, 17.633, 17.8

Files: `sheet.jpg` (overview), `seam_01.jpg` (seam 0.000s headaches), `seam_02.jpg` (seam 2.467s reel), `seam_03.jpg` (seam 5.867s play), `seam_04.jpg` (seam 8.100s search), `seam_05.jpg` (seam 14.233s profile), `seam_06.jpg` (seam 17.533s book), `seam_07.jpg` (seam 23.233s matchday), `seam_08.jpg` (seam 29.300s end), `seam_09.jpg` (seam 30.100s lock), `profile.png`, `preview.mp4`.

## Smooth check on the rendered pixels

| t (s) | kind | value | at seam | library negative | note |
|---|---|---|---|---|---|
| 0.0 | object-overshoot | 3.0 | yes | `landung-ohne-nachfedern` | object scale move overshoots 3.0% (objects: 3-8 % is the library target; changes span only 8% of the frame) |
| 2.733 | object-overshoot | 12.4 |  | `landung-ohne-nachfedern` | object scale move overshoots 12.4% (objects: 3-8 % is the library target; changes span only 9% of the frame) |
| 2.767 | start-jump | 0.52 |  | `bewegung-startet-mit-vollgas` | speed goes 0 -> 52% of peak in one frame (peak 109.1 px/f) |
| 4.033 | object-overshoot | 3.1 |  | `landung-ohne-nachfedern` | object scale move overshoots 3.1% (objects: 3-8 % is the library target; changes span only 11% of the frame) |
| 5.8 | end-snap | 1.0 | yes | `stillstand-und-luecken-an-der-naht` | move stops from 100% of peak to rest in one frame |
| 5.833 | start-jump | 0.94 | yes | `bewegung-startet-mit-vollgas` | speed goes 0 -> 94% of peak in one frame (peak 193.9 px/f) |
| 7.9 | object-overshoot | 1.8 | yes | `landung-ohne-nachfedern` | object y move overshoots 1.8% (objects: 3-8 % is the library target; changes span only 19% of the frame) |
| 8.0 | object-overshoot | 80.6 | yes | `landung-ohne-nachfedern` | object scale move overshoots 80.6% (objects: 3-8 % is the library target; changes span only 19% of the frame) |
| 9.7 | start-jump | 0.65 |  | `bewegung-startet-mit-vollgas` | speed goes 0 -> 71% of peak in one frame (peak 2.7 px/f) |
| 9.8 | end-snap | 0.54 |  | `stillstand-und-luecken-an-der-naht` | move stops from 54% of peak to rest in one frame |
| 9.833 | object-overshoot | 2.8 |  | `landung-ohne-nachfedern` | object y move overshoots 2.8% (objects: 3-8 % is the library target; changes span only 43% of the frame) |
| 9.933 | velocity-jump | 0.77 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 77% of peak between two frames (3.8 -> 0.9 px/f) |
| 10.033 | start-jump | 1.0 |  | `bewegung-startet-mit-vollgas` | speed goes 0 -> 100% of peak in one frame (peak 118.5 px/f) |
| 14.1 | object-overshoot | 18.5 | yes | `landung-ohne-nachfedern` | object scale move overshoots 18.5% (objects: 3-8 % is the library target; changes span only 39% of the frame) |
| 14.167 | object-overshoot | 13.6 | yes | `landung-ohne-nachfedern` | object x move overshoots 13.6% (objects: 3-8 % is the library target; changes span only 41% of the frame) |
| 17.8 | camera-overshoot | 4.0 |  | `landung-ohne-nachfedern` | whole-frame y move overshoots 4.0% (camera never overshoots; changes span 54% of the frame) |
| 17.833 | start-jump | 1.0 |  | `bewegung-startet-mit-vollgas` | speed goes 0 -> 100% of peak in one frame (peak 168.3 px/f) |
| 21.833 | velocity-jump | 0.64 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 64% of peak between two frames (1.7 -> 4.8 px/f) |
| 21.867 | velocity-jump | 0.87 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 87% of peak between two frames (4.8 -> 0.6 px/f) |
| 22.0 | start-jump | 0.96 |  | `bewegung-startet-mit-vollgas` | speed goes 0 -> 100% of peak in one frame (peak 2.3 px/f) |
| 29.867 | velocity-jump | 0.88 | yes | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 88% of peak between two frames (72.0 -> 8.4 px/f) |
| 30.1 | start-jump | 0.99 | yes | `bewegung-startet-mit-vollgas` | speed goes 0 -> 100% of peak in one frame (peak 5.9 px/f) |

## Measured vs needs eyes

- **Measured:** speed per frame (global motion), visible change per frame, cuts, curve fit of camera-like moves, audio presence.
- **Not measured:** small objects moving inside a still frame are only seen as 'visible change', not as a speed curve; taste, readability and whether a still is an intended pause need a human look at the seam strips.
- Thresholds: still = p99.9 |diff| < 2/255 for > 0.2 s; jump = speed change > 60 % of the move's peak in one frame; end-snap = from > 25 % of peak to rest in one frame; camera overshoot > 1.5 %.
