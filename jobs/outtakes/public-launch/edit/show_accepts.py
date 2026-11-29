"""Show gate for the v9 cuts: every remaining smoothness finding must be an intended move, named with its reason.
Reads the newest smoothness report of the render, matches each WARN to the reason for that moment, and runs
project.py show with --accept. A finding outside every window is printed and NOT accepted (look at it first).
    python3 edit/show_accepts.py preview/v09/outtakes-launch-clients-9x16-v8.mp4 preview/v09/smooth
"""
import json
import subprocess
import sys
from pathlib import Path

import sys as _s
_s.path.insert(0, str(Path(__file__).resolve().parent))
from warp import ns                                              # v6 seconds -> film seconds (the v9 time map)
V6 = [  # (from, to) in v6 seconds, reason: the intended moves of the v6 film, placed on the film's timeline through ns()
    (0.0, 4.7, "the sport reel: words swap on pchip seams with speed peaks, alternating size (photo-filled words)"),
    (4.7, 6.3, "the reel lands on WHATEVER YOU PLAY, with a settle"),
    (6.3, 6.9, "the statement leaves upwards as the search bar rises with start velocity (UI landing spring)"),
    (7.3, 8.4, "search: the chips pop in, filter while Football is typed (caret steps), the pick turns green, the search button pops"),
    (8.4, 8.47, "search bar press: the house 3.5 % press (sin curve, 8 f) starts with speed by design"),
    (8.47, 8.77, "results arrive: three cards rise 4 f apart with the UI spring while the press releases"),
    (8.77, 9.0, "AJ shotzs' card arrives as an object with start velocity (UI landing spring)"),
    (9.0, 13.2, "the list scrolls on a flick curve, the carousel slides, AJ's card is tapped (press, ring)"),
    (13.2, 14.6, "AJ's card morphs into the profile (container morph); the profile body staggers in with the UI spring"),
    (14.6, 17.9, "the profile carousel slides, See packages is tapped (press, ring)"),
    (17.9, 18.5, "booking sheet rises with start velocity and lands with the 1.5 % UI spring; it covers half the frame, so the tool reads it as camera"),
    (18.5, 22.4, "booking taps: Sat 12, Book, the request shimmer, accepted, Pay (presses, rings, the finger lifting)"),
    (22.4, 23.5, "Pay tap feedback (3.5 % press, ring, the finger lifting) while SECURE PAYMENTS. rolls in"),
    (24.6, 27.0, "the pushes into match day and to the delivered photo (one curve each; the tool reads the frame-wide move as camera)"),
    (29.2, 29.9, "the delivered photo zooms out into the grid; tiles land with the UI spring (most of the frame moves, read as camera)"),
    (31.9, 32.8, "the grid folds into the wordmark and stops on the beat drop: the hit is the point"),
    (32.8, 33.2, "OUTTAKES lock pops on the beat drop (intended accent)"),
]
REASONS = [  # (from s, to s, reason) on the film's own timeline
    (0.0, 2.15, "the headaches slam in on a 14 f beat (scale 1.55 -> 1, expo-out), older lines step back, the stack drifts and zooms"),
    (2.15, 3.05, "the headaches fly up out of frame as the light comes on and the first sport rises in"),
] + [(ns(a), ns(b), why) for a, b, why in V6]

render, smooth = sys.argv[1], Path(sys.argv[2])
rep = sorted(smooth.glob("v*/report.json"))[-1]
found = [x for x in json.loads(rep.read_text())["findings"] if x["severity"] == "WARN"]
acc, miss = [], []
for x in found:
    r = next((why for a, b, why in REASONS if a <= x["t"] < b), None)
    (acc if r else miss).append((x, r))
for x, _ in miss:
    print(f"NOT ACCEPTED (look first): {x['t']} {x['kind']}: {x['note']}")
args = [f"{x['t']}={r}" for x, r in acc]
print(f"{len(acc)} findings matched to a reason, {len(miss)} not; report {rep}")
if not miss:
    sys.exit(subprocess.call([sys.executable, "/home/user/w5-recovery-club-website/.claude/skills/director/scripts/project.py", "show", render, "--accept", *args]))
sys.exit(1)
