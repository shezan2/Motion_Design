"""Show gate for the v8 cuts: every remaining smoothness finding must be an intended move, named with its reason.
Reads the newest smoothness report of the render, matches each WARN to the reason for that moment, and runs
project.py show with --accept. A finding outside every window is printed and NOT accepted (look at it first).
    python3 edit/show_accepts.py preview/v08/outtakes-launch-clients-9x16-v7.mp4 preview/v08/smooth
"""
import json
import subprocess
import sys
from pathlib import Path

REASONS = [  # (from s, to s, reason)
    (0.0, 0.1, "frame 0: the team chat springs up into place with start velocity, so the film opens in motion (the hook)"),
    (2.8, 3.15, "push from the team chat to the DMs: the chat leaves the frame at speed and the DMs enter at speed on one curve; the tool loses or finds them at the edge"),
    (3.15, 4.2, "the DM threads arrive 10 f apart, each with the UI spring (start velocity)"),
    (5.2, 5.6, "the chat dims and STILL NO PHOTOGRAPHER. lands with the UI spring"),
    (7.0, 7.9, "the turn: the chat flies up out of frame while the answer rises; the tool switches between the two moves"),
    (9.3, 9.9, "the answer leaves upwards as the search bar rises with start velocity (UI landing spring)"),
    (11.5, 11.62, "search bar press: the house 3.5 % press (sin curve, 8 f) starts with speed by design"),
    (11.62, 11.92, "results arrive: three cards rise 4 f apart with the UI spring while the press releases"),
    (11.92, 12.05, "AJ shotzs' card arrives as an object with start velocity (UI landing spring)"),
    (21.2, 21.45, "booking sheet rises with start velocity and lands with the 1.5 % UI spring; it covers half the frame, so the tool reads it as camera"),
    (23.9, 24.25, "booking sheet feedback after the Book tap: finger lifts, press ring, request shimmer"),
    (26.0, 26.5, "Pay tap feedback (3.5 % press, ring, the finger lifting) while SECURE PAYMENTS. rolls in"),
    (32.4, 32.9, "the delivered photo zooms out into the grid; tiles land with the UI spring (most of the frame moves, read as camera)"),
    (35.6, 35.92, "the grid folds into the wordmark and stops on the beat drop: the hit is the point"),
    (35.92, 36.1, "OUTTAKES lock pops on the beat drop (intended accent)"),
]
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
