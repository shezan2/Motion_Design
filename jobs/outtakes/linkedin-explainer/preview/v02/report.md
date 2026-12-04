# Preview v02: html 0.00–38.00 s

- 1140 frames @ 30 fps, scale 0.5; render 49.9 s, total 94.4 s
- Audio: yes
- Seams checked: 0.000, 1.800, 3.500, 6.167, 6.667, 9.667, 12.800, 12.900, 15.900, 16.000, 18.000, 19.333, 23.000, 27.267, 30.333, 32.000, 34.667, 36.400
- Cuts detected: 6.567, 6.7, 12.9, 13.8, 15.433, 16.133, 19.467, 20.667, 30.6

Files: `sheet.jpg` (overview), `seam_01.jpg` (seam 0.000s hook), `seam_02.jpg` (seam 1.800s focus_lock), `seam_03.jpg` (seam 3.500s problem), `seam_04.jpg` (seam 6.167s turn), `seam_05.jpg` (seam 6.667s outtakes), `seam_06.jpg` (seam 9.667s find), `seam_07.jpg` (seam 12.800s tap_card), `seam_08.jpg` (seam 12.900s see), `seam_09.jpg` (seam 15.900s tap_book), `seam_10.jpg` (seam 16.000s book), `seam_11.jpg` (seam 18.000s tap_date), `seam_12.jpg` (seam 19.333s held), `seam_13.jpg` (seam 23.000s photographers), `seam_14.jpg` (seam 27.267s telegram), `seam_15.jpg` (seam 30.333s proof), `seam_16.jpg` (seam 32.000s count), `seam_17.jpg` (seam 34.667s tagline), `seam_18.jpg` (seam 36.400s lockup), `profile.png`, `preview.mp4`.

## Smooth check on the rendered pixels

| t (s) | kind | value | at seam | library negative | note |
|---|---|---|---|---|---|
| 0.267 | velocity-jump | 0.88 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 88% of peak between two frames (1.0 -> 8.9 px/f) |
| 1.167 | still | 0.233 |  | `stillstand-und-luecken-an-der-naht` | 7 frames (0.23 s) without visible change |
| 3.367 | object-overshoot | 30.3 | yes | `landung-ohne-nachfedern` | object scale move overshoots 30.3% (objects: 3-8 % is the library target; changes span only 7% of the frame) |
| 3.667 | end-snap | 1.0 | yes | `stillstand-und-luecken-an-der-naht` | move stops from 100% of peak to rest in one frame |
| 3.8 | start-jump | 0.99 |  | `bewegung-startet-mit-vollgas` | speed goes 0 -> 100% of peak in one frame (peak 12.1 px/f) |
| 6.733 | start-jump | 1.0 | yes | `bewegung-startet-mit-vollgas` | speed goes 0 -> 100% of peak in one frame (peak 3.5 px/f) |
| 13.833 | camera-overshoot | 29.8 |  | `landung-ohne-nachfedern` | whole-frame scale move overshoots 29.8% (camera never overshoots; changes span 52% of the frame) |
| 15.067 | camera-overshoot | 2.3 |  | `landung-ohne-nachfedern` | whole-frame x move overshoots 2.3% (camera never overshoots; changes span 57% of the frame) |
| 15.433 | camera-overshoot | 7.0 |  | `landung-ohne-nachfedern` | whole-frame x move overshoots 7.0% (camera never overshoots; changes span 55% of the frame) |
| 15.467 | camera-overshoot | 3.9 |  | `landung-ohne-nachfedern` | whole-frame scale move overshoots 3.9% (camera never overshoots; changes span 55% of the frame) |
| 16.167 | start-jump | 1.0 | yes | `bewegung-startet-mit-vollgas` | speed goes 0 -> 100% of peak in one frame (peak 147.5 px/f) |
| 19.267 | velocity-jump | 0.94 | yes | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 94% of peak between two frames (0.5 -> 8.8 px/f) |
| 19.3 | velocity-jump | 0.61 | yes | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 61% of peak between two frames (8.8 -> 3.4 px/f) |
| 19.367 | end-snap | 0.26 | yes | `stillstand-und-luecken-an-der-naht` | move stops from 26% of peak to rest in one frame |
| 22.867 | camera-overshoot | 2.4 | yes | `landung-ohne-nachfedern` | whole-frame x move overshoots 2.4% (camera never overshoots; changes span 55% of the frame) |
| 23.333 | velocity-jump | 0.93 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 93% of peak between two frames (0.8 -> 11.3 px/f) |
| 27.2 | velocity-jump | 0.83 | yes | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 83% of peak between two frames (2.8 -> 16.8 px/f) |
| 27.233 | velocity-jump | 0.92 | yes | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 92% of peak between two frames (16.8 -> 1.4 px/f) |
| 28.033 | start-jump | 0.99 |  | `bewegung-startet-mit-vollgas` | speed goes 0 -> 100% of peak in one frame (peak 32.3 px/f) |
| 30.6 | camera-overshoot | 6.8 |  | `landung-ohne-nachfedern` | whole-frame y move overshoots 6.8% (camera never overshoots; changes span 70% of the frame) |
| 30.6 | camera-overshoot | 9.9 |  | `landung-ohne-nachfedern` | whole-frame scale move overshoots 9.9% (camera never overshoots; changes span 70% of the frame) |
| 30.633 | start-jump | 1.0 |  | `bewegung-startet-mit-vollgas` | speed goes 0 -> 100% of peak in one frame (peak 86.9 px/f) |
| 30.833 | end-snap | 0.26 |  | `stillstand-und-luecken-an-der-naht` | move stops from 26% of peak to rest in one frame |
| 30.867 | start-jump | 0.77 |  | `bewegung-startet-mit-vollgas` | speed goes 0 -> 78% of peak in one frame (peak 5.4 px/f) |
| 31.267 | end-snap | 0.31 |  | `stillstand-und-luecken-an-der-naht` | move stops from 31% of peak to rest in one frame |
| 34.733 | camera-overshoot | 58.1 | yes | `landung-ohne-nachfedern` | whole-frame y move overshoots 58.1% (camera never overshoots; changes span 51% of the frame) |
| 35.0 | velocity-jump | 0.93 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 93% of peak between two frames (76.1 -> 5.4 px/f) |
| 36.1 | object-overshoot | 26.4 |  | `landung-ohne-nachfedern` | object scale move overshoots 26.4% (objects: 3-8 % is the library target; changes span only 44% of the frame) |

## Measured vs needs eyes

- **Measured:** speed per frame (global motion), visible change per frame, cuts, curve fit of camera-like moves, audio presence.
- **Not measured:** small objects moving inside a still frame are only seen as 'visible change', not as a speed curve; taste, readability and whether a still is an intended pause need a human look at the seam strips.
- Thresholds: still = p99.9 |diff| < 2/255 for > 0.2 s; jump = speed change > 60 % of the move's peak in one frame; end-snap = from > 25 % of peak to rest in one frame; camera overshoot > 1.5 %.
