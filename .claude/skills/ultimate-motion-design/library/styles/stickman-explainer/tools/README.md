# Measurement scripts (Python 3 + opencv-python + numpy)

Run in an empty working folder; outputs land in the current directory.

1. `python3 measure.py <video.mp4> <name>.json` — per frame at 270×480: luma, saturation, warmth, black/white point, vignette,
   sharpness, caption box (white text with dark outline), frame diff, histogram correlation, camera via LK optical flow +
   RANSAC similarity (scale/rotation/dx/dy).
2. `python3 analyse.py` — reads every `*.json` here → `summary.json` (hard/soft cuts, % zoom-in/out/pan/still, contrast,
   vignette, caption coverage and height).
3. `python3 pass2.py <video.mp4> <name>` — shot boundaries (histogram correlation f vs f+8, minima < 0.55) → `<name>_p2.json`
   + `<name>_sheet.jpg` contact sheet.
4. `python3 pass3.py` — dissolve lengths, shot intervals and zoom profiles from all `*_p2.json`.
5. `python3 strips.py <video.mp4> <name> <f1,f2,…>` — frame strips (every 2 frames, ±8) around given frames, to classify each
   transition by eye (dissolve, match-zoom, content wipe, whip, hard cut).

Always look at the strips yourself: diff-based fade lengths are noisy; the strip decides.
