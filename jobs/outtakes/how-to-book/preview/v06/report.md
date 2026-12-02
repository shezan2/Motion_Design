# Preview v06: video 0.00–19.80 s

- 594 frames @ 30 fps, scale 0.5; render 4.5 s, total 34.8 s
- Audio: yes
- Seams checked: 0.000, 2.667, 3.533, 5.867, 5.967, 9.533, 9.633, 10.467, 11.467, 13.733, 13.833, 15.500, 17.500, 17.567, 17.900
- Cuts detected: 3.633, 6.0, 13.867, 17.567

Files: `sheet.jpg` (overview), `seam_01.jpg` (seam 0.000s hook), `seam_02.jpg` (seam 2.667s step1), `seam_03.jpg` (seam 3.533s tap_look), `seam_04.jpg` (seam 5.867s tap_card), `seam_05.jpg` (seam 5.967s step2), `seam_06.jpg` (seam 9.533s tap_book), `seam_07.jpg` (seam 9.633s step3), `seam_08.jpg` (seam 10.467s tap_extra), `seam_09.jpg` (seam 11.467s tap_date), `seam_10.jpg` (seam 13.733s tap_continue), `seam_11.jpg` (seam 13.833s step4), `seam_12.jpg` (seam 15.500s tap_terms), `seam_13.jpg` (seam 17.500s tap_pay), `seam_14.jpg` (seam 17.567s end), `seam_15.jpg` (seam 17.900s lock), `profile.png`, `preview.mp4`.

## Smooth check on the rendered pixels

| t (s) | kind | value | at seam | library negative | note |
|---|---|---|---|---|---|
| 0.3 | velocity-jump | 0.67 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 67% of peak between two frames (1.2 -> 3.7 px/f) |
| 6.667 | object-overshoot | 18.2 |  | `landung-ohne-nachfedern` | object y move overshoots 18.2% (objects: 3-8 % is the library target; changes span only 35% of the frame) |
| 6.667 | object-overshoot | 36.6 |  | `landung-ohne-nachfedern` | object scale move overshoots 36.6% (objects: 3-8 % is the library target; changes span only 35% of the frame) |
| 7.0 | velocity-jump | 0.7 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 70% of peak between two frames (34.9 -> 10.5 px/f) |
| 8.433 | object-overshoot | 12.0 |  | `landung-ohne-nachfedern` | object y move overshoots 12.0% (objects: 3-8 % is the library target; changes span only 37% of the frame) |
| 8.667 | end-snap | 0.49 |  | `stillstand-und-luecken-an-der-naht` | move stops from 49% of peak to rest in one frame |
| 8.933 | object-overshoot | 2.1 |  | `landung-ohne-nachfedern` | object scale move overshoots 2.1% (objects: 3-8 % is the library target; changes span only 38% of the frame) |
| 9.933 | velocity-jump | 0.92 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 92% of peak between two frames (13.6 -> 160.1 px/f) |
| 9.967 | velocity-jump | 0.92 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 92% of peak between two frames (160.1 -> 13.2 px/f) |
| 14.1 | velocity-jump | 0.73 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 73% of peak between two frames (9.9 -> 2.7 px/f) |
| 14.567 | object-overshoot | 10.8 |  | `landung-ohne-nachfedern` | object scale move overshoots 10.8% (objects: 3-8 % is the library target; changes span only 31% of the frame) |
| 14.9 | end-snap | 1.0 |  | `stillstand-und-luecken-an-der-naht` | move stops from 100% of peak to rest in one frame |
| 15.1 | velocity-jump | 0.91 |  | `geschwindigkeitssprung-an-rampen-naht` | speed changes by 91% of peak between two frames (3.1 -> 35.1 px/f) |
| 17.633 | start-jump | 1.0 | yes | `bewegung-startet-mit-vollgas` | speed goes 0 -> 100% of peak in one frame (peak 24.0 px/f) |

## Measured vs needs eyes

- **Measured:** speed per frame (global motion), visible change per frame, cuts, curve fit of camera-like moves, audio presence.
- **Not measured:** small objects moving inside a still frame are only seen as 'visible change', not as a speed curve; taste, readability and whether a still is an intended pause need a human look at the seam strips.
- Thresholds: still = p99.9 |diff| < 2/255 for > 0.2 s; jump = speed change > 60 % of the move's peak in one frame; end-snap = from > 25 % of peak to rest in one frame; camera overshoot > 1.5 %.
