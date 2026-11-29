# Reference breakdown: 7df6b582-ScreenRecording_11-24-2026_12-51-42_1.mp4

- **Format:** 970x1206 (9:16-ish), 59.979 fps, 14.31 s
- **Cutting:** 6 hard cuts, 25.2 per minute, shot length median 0.83 s / mean 2.04 s
- **Flashes:** 1 at 0.55 s
- **Made with:** unknown — major_brand=mp42, creation_time=2026-11-24T04:51:42.000000Z, handler_name=Core Media Video, vendor_id=[0][0][0][0]
- **Audio:** tempo ~120.3 bpm, loudness -14.2 LUFS, 47 onsets; 50.0% of cuts within 150 ms of an onset (median offset 0.005 s, negative = sound before picture)

## Transitions

| # | t (s) | hard cut | guess | blur dip | pan px/f | exit→entry px/f | SFX offset | best library match |
|---|---|---|---|---|---|---|---|---|
| 1 | 0.55 | yes | light-burst | 0.33 | 0.1 | 0.0→0.1 | None | `exposure-flash-cut` (untested, d=0.6) |
| 2 | 1.0 | yes | push | 0.73 | 256.9 | 0.0→256.9 | None | `whip-push-shared-direction` (untested, d=0.61) |
| 3 | 1.834 | yes | whip | 0.53 | 362.8 | 362.8→232.4 | None | `director-showvideo-2-log-zoom-into-display` (approved, d=1.09) |
| 4 | 10.554 | yes | zoom-through | 0.58 | 21.4 | 0.0→21.4 | 0.005 | `director-showcase-card-dive-ramp-brake` (approved, d=0.38) |
| 5 | 11.604 | yes | blur-dissolve | 0.36 | 2.5 | 0.4→0.9 | -0.057 | `motion-showvideo-swipe-exp-cut-at-peak` (approved, d=1.29) |
| 6 | 11.771 | yes | push | 0.35 | 17.1 | 2.5→0.8 | 0.023 | `motion-showvideo-dock-arrive-magnify` (approved, d=0.3) |

## Camera moves (fitted curves)

| shot | channel | visible start–dur (s) | amount | overshoot · swings · wind-up | peak at | best free fit (rmse) | **authored: curve · start · dur (rmse)** |
|---|---|---|---|---|---|---|---|
| 1 | y | 0.917–0.017 | -56.666 px@1080 | 0.0% · 0 · 0.0% | 0.0 | LAND (0.000) | **SETTLE** · 0.921 · 0.036 (0.000) |
| 2 | y | 1.0–0.25 | -1344.945 px@1080 | 0.0% · 0 · 0.0% | 0.07 | bezier [0.25, 0.329, 0.129, 1.016] (0.007) | **easeOutQuint** · 1.011 · 0.317 (0.007) |
| 2 | y | 1.734–0.083 | 726.34 px@1080 | 0.0% · 0 · 0.0% | 1.0 | bezier [1.0, 0.07, 0.724, 0.734] (0.008) | **easeInExpo** · 1.692 · 0.12 (0.008) |
| 3 | y | 1.834–0.8 | 636.035 px@1080 | 30.5% · 0 · 0.0% | 0.0 | bezier [0.082, 1.474, 0.0, 0.887] (0.019) | **settle(0.305)** · 1.772 · 1.11 (0.205) |
| 3 | x | 1.851–1.2 | 11.008 px@1080 | 160.9% · 0 · 12.7% | 0.61 | bezier [0.323, 1.298, 0.0, 0.98] (0.096) | **SETTLE** · 1.617 · 2.151 (0.824) |
| 3 | rot | 1.851–1.167 | -0.451 deg | 415.7% · 0 · 86.7% | 0.62 | bezier [0.76, -0.184, 0.05, 1.296] (0.038) | **SETTLE** · 2.105 · 1.309 (2.137) |
| 3 | scale | 1.951–1.134 | 0.753 x | 0.0% · 0 · 72.3% | 0.88 | bezier [1.0, -0.108, 0.872, 0.0] (0.056) | **easeOutQuad** · 2.966 · 0.14 (0.400) |
| 3 | y | 2.651–0.6 | 4.353 px@1080 | 1173.1% · 0 · 44.8% | 0.4 | bezier [0.327, 0.617, 0.0, 1.256] (0.110) | **SETTLE** · 2.612 · 0.663 (4.605) |
| 3 | scale | 2.984–1.25 | 1.189 x | 0.0% · 0 · 0.0% | 0.0 | bezier [1.0, -0.195, 0.31, 0.545] (0.028) | **easeOutExpo** · 3.704 · 1.045 (1.023) |
| 3 | rot | 2.984–1.617 | 88.758 deg | 0.0% · 0 · 0.4% | 0.43 | bezier [0.678, 0.115, 0.151, 0.92] (0.006) | **SWIPE** · 2.732 · 2.058 (0.005) |
| 3 | x | 3.334–0.667 | -162.281 px@1080 | 0.0% · 0 · 0.0% | 0.51 | bezier [0.616, 0.195, 0.396, 0.78] (0.004) | **easeInOutCubic** · 3.199 · 0.947 (0.005) |
| 3 | y | 3.368–1.434 | 75.953 px@1080 | 18.9% · 0 · 0.0% | 0.18 | bezier [0.353, 0.365, 0.0, 1.215] (0.027) | **SETTLE** · 3.373 · 1.846 (0.059) |
| 3 | scale | 4.185–1.267 | 1.383 x | 1.7% · 0 · 0.0% | 0.84 | bezier [0.757, 0.966, 0.186, 0.0] (0.052) | **linear** · 4.175 · 1.266 (0.069) |
| 3 | x | 4.318–1.334 | 12.403 px@1080 | 211.6% · 2 · 129.3% | 0.75 | bezier [0.102, 1.5, 0.542, 0.029] (0.360) | **SETTLE** · 4.205 · 1.063 (1.202) |
| 3 | rot | 4.868–1.617 | -4.546 deg | 43.9% · 2 · 0.7% | 0.08 | bezier [0.277, 1.406, 0.0, 0.917] (0.058) | **settle(0.441)** · 4.938 · 1.862 (0.082) |
| 3 | y | 4.918–0.684 | -124.294 px@1080 | 8.2% · 0 · 0.1% | 0.25 | bezier [0.554, 0.707, 0.176, 1.101] (0.020) | **SETTLE** · 4.939 · 1.045 (0.028) |
| 3 | x | 6.819–0.684 | -183.576 px@1080 | 7.6% · 1 · 1.2% | 0.15 | bezier [0.42, -0.019, 0.0, 1.325] (0.046) | **SETTLE** · 6.907 · 0.566 (0.015) |
| 3 | scale | 6.852–0.7 | 0.939 x | 2.1% · 1 · 0.8% | 0.12 | bezier [0.308, 0.201, 0.0, 1.28] (0.050) | **easeOutQuad** · 6.922 · 0.221 (0.018) |
| 3 | rot | 6.852–0.634 | -14.722 deg | 5.7% · 1 · 0.8% | 0.32 | bezier [0.399, 0.238, 0.0, 1.273] (0.045) | **SETTLE** · 6.908 · 0.562 (0.017) |
| 3 | y | 6.919–0.6 | -48.358 px@1080 | 10.2% · 1 · 0.2% | 0.23 | bezier [0.434, 1.392, 0.0, 0.913] (0.023) | **settle(0.102)** · 6.924 · 0.543 (0.023) |
| 3 | y | 7.953–1.317 | -112.075 px@1080 | 6.4% · 3 · 0.0% | 0.18 | bezier [0.498, 1.5, 0.0, 0.331] (0.194) | **LAND** · 7.924 · 1.399 (0.216) |
| 3 | scale | 8.019–1.25 | 1.09 x | 16.5% · 3 · 0.0% | 0.41 | bezier [0.387, 1.5, 0.0, 0.05] (0.281) | **LAND** · 7.804 · 2.211 (0.363) |
| 3 | rot | 8.036–1.217 | -1.856 deg | 18.5% · 1 · 0.0% | 0.11 | bezier [0.075, 0.657, 1.0, 1.125] (0.189) | **linear** · 7.858 · 1.008 (0.208) |
| 3 | x | 8.353–1.217 | -10.099 px@1080 | 137.2% · 3 · 0.9% | 0.14 | bezier [0.26, 1.5, 0.0, 0.336] (0.202) | **settle(1.372)** · 8.374 · 2.468 (0.291) |
| 3 | rot | 10.054–0.45 | 5.116 deg | 0.0% · 0 · 0.0% | 0.54 | bezier [1.0, 0.209, 0.136, 0.92] (0.006) | **SWIPE** · 10.079 · 0.46 (0.035) |
| 3 | scale | 10.17–0.317 | 1.036 x | 0.0% · 0 · 0.0% | 0.39 | bezier [0.734, 0.354, 0.06, 0.901] (0.003) | **SWIPE** · 10.108 · 0.404 (0.014) |
| 4 | x | 10.554–0.584 | 58.138 px@1080 | 6.2% · 2 · 0.0% | 0.03 | bezier [0.115, 1.483, 0.0, 0.879] (0.027) | **linear** · 10.554 · 0.048 (0.032) |
| 4 | y | 10.554–1.034 | -4.049 px@1080 | 455.2% · 2 · 0.0% | 0.15 | bezier [0.746, 0.809, 0.0, 1.087] (0.394) | **settle(4.552)** · 10.444 · 2.101 (1.662) |
| 4 | scale | 10.554–0.684 | 0.866 x | 9.9% · 1 · 0.0% | 0.05 | bezier [0.109, 1.115, 0.0, 0.947] (0.042) | **LAND** · 10.543 · 0.227 (0.061) |
| 4 | rot | 10.554–0.167 | -28.434 deg | 3.3% · 0 · 0.0% | 0.22 | bezier [0.453, 1.388, 0.017, 0.922] (0.010) | **linear** · 10.554 · 0.049 (0.023) |
| 5 | x | 11.604–0.15 | 12.229 px@1080 | 0.0% · 0 · 0.0% | 0.88 | bezier [0.776, 0.331, 0.686, 0.55] (0.002) | **easeInCubic** · 11.545 · 0.206 (0.012) |
| 5 | rot | 11.604–0.15 | 0.896 deg | 0.0% · 0 · 0.0% | 0.88 | bezier [0.695, 0.299, 0.669, 0.543] (0.001) | **easeInCubic** · 11.54 · 0.209 (0.011) |
| 6 | x | 11.787–0.267 | 52.898 px@1080 | 0.2% · 0 · 2.2% | 0.2 | bezier [0.411, -0.194, 0.029, 0.77] (0.014) | **easeOutQuint** · 11.838 · 0.363 (0.011) |
| 6 | y | 11.787–0.8 | -94.853 px@1080 | 0.0% · 0 · 1.5% | 0.06 | bezier [0.171, -0.037, 0.0, 0.981] (0.011) | **easeOutExpo** · 11.832 · 1.171 (0.009) |
| 6 | scale | 11.787–0.717 | 1.146 x | 0.0% · 0 · 2.3% | 0.07 | bezier [0.215, 0.14, 0.0, 1.041] (0.023) | **easeOutExpo** · 11.834 · 0.843 (0.015) |
| 6 | rot | 11.804–0.834 | 0.778 deg | 119.8% · 0 · 8.5% | 0.04 | bezier [0.158, 1.5, 0.0, 0.885] (0.073) | **settle(1.198)** · 11.802 · 1.801 (0.490) |
| 6 | rot | 12.804–0.984 | -3.246 deg | 0.0% · 0 · 0.0% | 0.17 | bezier [0.351, 0.759, 0.0, 0.869] (0.101) | **easeOutExpo** · 12.917 · 0.572 (0.092) |
| 6 | x | 12.821–0.534 | -33.35 px@1080 | 22.6% · 0 · 0.0% | 0.29 | bezier [0.467, 0.127, 0.0, 1.372] (0.077) | **settle(0.226)** · 12.894 · 0.63 (0.090) |
| 6 | scale | 12.838–1.184 | 1.002 x | 0.0% · 0 · 1064.6% | 0.11 | bezier [1.0, -0.083, 0.657, 0.0] (0.033) | **easeOutQuad** · 13.748 · 0.332 (7.925) |

## How to read this

- `drills/drill_NN.jpg` shows every frame around transition NN: confirm the guess there; object motion (cards, text) is NOT in the camera numbers.
- **Authored** = library curve with free start + duration fitted to the whole move: use these numbers in the rebuild. The visible duration is shorter because ease-out tails are invisible.
- A fit with rmse < 0.03 is a reliable curve; > 0.08 means the move is composed of several parts — split it in the drill.
- Overshoot on a camera channel is rare in good references; on objects 3–8 % is typical for UI landings.
- Exit velocity high and entry velocity similar = cut on motion (good seam). Large mismatch = hard seam, check if intended.
- `transitions_draft/` are library-schema drafts: fix family/phases after the drill, then move them into the library.
