# Reference breakdown: 063dd05e-ScreenRecording_11-24-2026_12-49-19_1.mp4

- **Format:** 924x952 (9:16-ish), 58.098 fps, 13.57 s
- **Cutting:** 9 hard cuts, 38.6 per minute, shot length median 1.53 s / mean 1.4 s
- **Flashes:** 3 at 0.723, 3.15, 12.737 s
- **Made with:** unknown — major_brand=mp42, creation_time=2026-11-24T04:49:19.000000Z, handler_name=Core Media Video, vendor_id=[0][0][0][0]
- **Audio:** tempo ~None bpm, loudness -14.0 LUFS, 10 onsets; 33.0% of cuts within 150 ms of an onset (median offset 0.082 s, negative = sound before picture)

## Transitions

| # | t (s) | hard cut | guess | blur dip | pan px/f | exit→entry px/f | SFX offset | best library match |
|---|---|---|---|---|---|---|---|---|
| 1 | 0.723 | yes | light-burst | 0.01 | 575.8 | 0.6→9.1 | 0.082 | `light-burst-arrival` (untested, d=0.64) |
| 2 | 3.098 | no | light-burst | 0.43 | 8.1 | 8.1→0.1 | 0.008 | `light-burst-arrival` (untested, d=0.45) |
| 3 | 3.735 | yes | cut | 0.97 | 2.2 | 1.3→2.2 | None | `opener-zoom-two-stage` (approved, d=0.99) |
| 4 | 4.458 | yes | cut | 1.02 | 3.5 | 1.8→0.2 | None | `motion-showvideo-searchbar-to-claude-composer` (approved, d=1.1) |
| 5 | 6.369 | yes | cut | 1.52 | 5.7 | 0.2→0.1 | 0.153 | `director-showcase-orbit-dive-lcd` (approved, d=1.3) |
| 6 | 6.954 | yes | push | 0.77 | 15.9 | 4.4→2.2 | None | `motion-showvideo-dock-arrive-magnify` (approved, d=0.51) |
| 7 | 8.778 | yes | zoom-through | 0.47 | 5.0 | 2.8→4.7 | None | `director-showvideo-2-log-zoom-into-display` (approved, d=0.26) |
| 8 | 9.966 | no | blur-dissolve | 0.43 | 7.0 | 0.5→1.0 | None | `blur-cut-scale-settle` (untested, d=0.26) |
| 9 | 10.809 | yes | zoom-through | 0.54 | 15.5 | 10.4→3.7 | None | `director-showcase-monitor-zoom-through` (approved, d=0.09) |
| 10 | 12.754 | yes | light-burst | 0.21 | 1.3 | 0.2→1.3 | 0.106 | `light-burst-arrival` (untested, d=0.37) |

## Camera moves (fitted curves)

| shot | channel | visible start–dur (s) | amount | overshoot · swings · wind-up | peak at | best free fit (rmse) | **authored: curve · start · dur (rmse)** |
|---|---|---|---|---|---|---|---|
| 1 | rot | 0.74–0.275 | -0.097 deg | 0.3% · 0 · 263.3% | 0.2 | bezier [0.637, 0.85, 0.337, 0.0] (0.200) | **LAND** · 0.878 · 0.205 (0.843) |
| 1 | y | 0.757–0.361 | 752.518 px@1080 | 0.0% · 0 · 1.3% | 0.2 | bezier [0.348, 0.252, 0.0, 1.178] (0.074) | **SWIPE** · 0.754 · 0.17 (0.045) |
| 1 | scale | 0.757–0.258 | 0.924 x | 0.0% · 0 · 0.0% | 0.43 | bezier [0.896, 0.608, 0.0, 0.845] (0.029) | **SWIPE** · 0.694 · 0.363 (0.049) |
| 1 | x | 0.826–0.688 | -558.655 px@1080 | 8.5% · 1 · 0.5% | 0.0 | bezier [0.0, 1.5, 0.29, 0.579] (0.058) | **LAND** · 0.8 · 0.245 (0.102) |
| 1 | y | 1.274–1.239 | -73.768 px@1080 | 0.0% · 0 · 0.0% | 0.24 | bezier [1.0, 1.5, 0.261, 0.37] (0.031) | **easeOutQuart** · 1.316 · 2.247 (0.050) |
| 1 | rot | 1.687–0.585 | -1.705 deg | 59.9% · 0 · 15.0% | 0.03 | bezier [0.759, -0.292, 0.0, 1.388] (0.052) | **SETTLE** · 1.877 · 0.309 (0.493) |
| 1 | x | 2.083–1.377 | -162.072 px@1080 | 0.0% · 0 · 0.8% | 0.71 | bezier [1.0, 0.731, 0.419, 0.772] (0.024) | **fall** · 1.83 · 1.402 (0.045) |
| 1 | scale | 2.152–0.912 | 1.389 x | 0.0% · 0 · 0.4% | 0.98 | bezier [0.432, 0.694, 0.812, 0.433] (0.003) | **linear** · 2.084 · 1.085 (0.039) |
| 1 | rot | 2.857–0.207 | 3.924 deg | 0.0% · 0 · 6.4% | 1.0 | bezier [0.702, -0.059, 0.653, 0.0] (0.021) | **fall** · 2.955 · 0.105 (0.036) |
| 1 | x | 3.356–0.361 | -20.208 px@1080 | 0.0% · 0 · 0.0% | 0.3 | bezier [0.732, 0.985, 0.0, 0.661] (0.020) | **WHIP** · 3.285 · 0.515 (0.035) |
| 2 | x | 3.89–0.551 | -33.411 px@1080 | 0.0% · 0 · 0.0% | 0.23 | bezier [0.998, 1.303, 0.266, 0.0] (0.040) | **easeOutCubic** · 3.921 · 1.021 (0.065) |
| 2 | y | 3.89–0.551 | -27.522 px@1080 | 10.3% · 0 · 0.0% | 0.29 | bezier [0.423, 0.322, 0.386, 1.177] (0.027) | **SETTLE** · 3.905 · 1.053 (0.043) |
| 3 | y | 4.544–1.291 | 46.894 px@1080 | 4.1% · 2 · 0.0% | 0.15 | bezier [0.408, 1.464, 0.0, 0.849] (0.041) | **easeInOutSine** · 4.556 · 0.325 (0.028) |
| 3 | x | 5.146–1.136 | -83.615 px@1080 | 0.1% · 0 · 0.5% | 0.74 | bezier [1.0, 0.553, 0.391, 0.0] (0.100) | **DIVE** · 4.833 · 1.324 (0.107) |
| 5 | y | 6.506–0.43 | -79.798 px@1080 | 0.0% · 0 · 0.0% | 0.25 | bezier [0.61, 1.108, 0.368, 0.0] (0.038) | **linear** · 6.45 · 0.521 (0.092) |
| 5 | x | 6.644–0.293 | -12.317 px@1080 | 12.5% · 2 · 24.5% | 0.44 | bezier [0.858, -0.345, 0.0, 1.428] (0.077) | **settle(0.125)** · 6.764 · 0.06 (0.130) |
| 5 | rot | 6.799–0.138 | -1.563 deg | 0.0% · 0 · 0.1% | 0.57 | bezier [1.0, 0.808, 0.317, 0.92] (0.052) | **easeInQuad** · 6.773 · 0.13 (0.048) |
| 6 | scale | 7.005–1.153 | 1.291 x | 0.0% · 0 · 43.9% | 1.0 | bezier [1.0, -0.086, 0.872, 0.0] (0.031) | **fall** · 7.938 · 0.215 (0.297) |
| 6 | y | 7.074–1.188 | -226.018 px@1080 | 0.0% · 0 · 7.2% | 0.96 | bezier [0.886, -0.044, 0.709, 0.0] (0.011) | **fall** · 7.773 · 0.476 (0.042) |
| 6 | x | 7.763–0.998 | 168.176 px@1080 | 0.0% · 0 · 0.0% | 0.37 | bezier [0.546, 0.153, 0.203, 0.847] (0.006) | **INOUT** · 7.742 · 1.203 (0.011) |
| 6 | rot | 7.797–0.964 | 0.891 deg | 56.7% · 0 · 0.0% | 0.96 | bezier [0.362, 1.229, 0.0, 1.007] (0.077) | **SETTLE** · 7.797 · 0.809 (0.372) |
| 6 | scale | 8.055–0.706 | 1.575 x | 10.5% · 0 · 0.0% | 0.15 | bezier [0.441, 1.142, 0.305, 0.994] (0.008) | **SETTLE** · 8.012 · 1.151 (0.022) |
| 6 | y | 8.159–0.602 | -177.332 px@1080 | 0.0% · 0 · 0.0% | 0.06 | bezier [0.294, 0.797, 0.43, 0.769] (0.003) | **LAND** · 8.107 · 0.939 (0.014) |
| 7 | y | 8.778–1.222 | -61.181 px@1080 | 9.1% · 1 · 0.0% | 0.09 | bezier [0.236, 1.312, 0.602, 0.919] (0.016) | **LAND** · 8.743 · 0.886 (0.038) |
| 7 | scale | 8.778–1.463 | 1.007 x | 1438.5% · 0 · 1166.3% | 0.04 | bezier [1.0, -0.401, 0.669, 0.785] (0.146) | **SETTLE** · 9.896 · 0.394 (44.651) |
| 7 | rot | 8.778–1.325 | -1.879 deg | 75.2% · 1 · 0.0% | 0.01 | bezier [0.051, 1.5, 0.0, 0.0] (0.167) | **settle(0.752)** · 8.745 · 1.851 (0.350) |
| 7 | y | 9.966–0.826 | 130.25 px@1080 | 0.0% · 0 · 11.7% | 0.87 | bezier [1.0, 0.284, 0.684, 0.034] (0.035) | **easeInExpo** · 9.645 · 1.141 (0.067) |
| 7 | rot | 10.104–0.688 | -7.488 deg | 8.3% · 0 · 7.9% | 0.79 | bezier [1.0, -0.3, 0.608, 0.749] (0.052) | **easeInOutQuad** · 10.533 · 0.21 (0.061) |
| 7 | scale | 10.379–0.413 | 1.561 x | 0.0% · 0 · 0.0% | 0.52 | bezier [0.699, 0.03, 0.406, 0.643] (0.019) | **easeInOutCubic** · 10.37 · 0.51 (0.021) |
| 7 | x | 10.517–0.275 | -59.145 px@1080 | 5.9% · 0 · 0.0% | 0.73 | bezier [0.539, 0.089, 0.294, 0.978] (0.027) | **easeInOutQuad** · 10.522 · 0.229 (0.035) |
| 8 | y | 11.653–1.067 | 5.142 px@1080 | 289.8% · 1 · 36.4% | 0.11 | bezier [0.347, 1.5, 0.0, 0.028] (0.243) | **settle(2.898)** · 11.693 · 2.097 (0.744) |
| 9 | scale | 12.754–0.568 | 0.604 x | 0.0% · 0 · 0.0% | 0.0 | bezier [0.278, 0.445, 0.464, 0.886] (0.011) | **easeOutQuad** · 12.756 · 0.595 (0.013) |
| 9 | x | 13.512–0.465 | -582.284 px@1080 | 23.1% · 1 · 0.0% | 0.0 | bezier [0.0, 1.249, 0.0, 0.889] (0.039) | **settle(0.231)** · 13.522 · 0.042 (0.093) |
| 9 | y | 13.512–0.361 | -471.544 px@1080 | 16.9% · 0 · 0.0% | 0.0 | bezier [0.0, 1.5, 0.0, 0.876] (0.020) | **settle(0.169)** · 13.51 · 0.074 (0.079) |

## How to read this

- `drills/drill_NN.jpg` shows every frame around transition NN: confirm the guess there; object motion (cards, text) is NOT in the camera numbers.
- **Authored** = library curve with free start + duration fitted to the whole move: use these numbers in the rebuild. The visible duration is shorter because ease-out tails are invisible.
- A fit with rmse < 0.03 is a reliable curve; > 0.08 means the move is composed of several parts — split it in the drill.
- Overshoot on a camera channel is rare in good references; on objects 3–8 % is typical for UI landings.
- Exit velocity high and entry velocity similar = cut on motion (good seam). Large mismatch = hard seam, check if intended.
- `transitions_draft/` are library-schema drafts: fix family/phases after the drill, then move them into the library.
