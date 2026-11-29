"""Direct sync check on the effects alone (edit/sfx/sfx_raw_nobed.wav: every cue, no room tone), cue by cue:
whooshes -> the 10 ms RMS envelope peak within +-150 ms must sit on the cue frame (fastest frame of the move);
clicks, pops, chimes, the drop -> the onset (first 1 ms envelope sample above 30 % of the local maximum in -50..+120 ms).
sfx_sync.py measures soft UI sounds with an onset heuristic that often finds nothing; this is the direct number.
    OT_DUR=38.533 OT_NOBED=1 python3 edit/sfx/mix.py && python3 edit/check_sync_direct.py > preview/v08/sync_direct.txt
"""
import json
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
w = wave.open(str(HERE / "sfx" / "sfx_raw_nobed.wav")); sr = w.getframerate()
x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32).mean(1) / 32768
env = lambda win: np.sqrt(np.convolve(x ** 2, np.ones(int(win * sr)) / int(win * sr), mode="same"))
e10, e1 = env(0.010), env(0.001)
rows = []
cues = json.loads((HERE / "cues_director.json").read_text())["cues"]
ts = sorted(c["t_s"] for c in cues)
for c in cues:
    t = c["t_s"]
    # each window stops halfway to the nearest other cue, so a neighbour's hit is not measured as this one
    prev = max([x for x in ts if x < t - 1e-6], default=-1.0); nxt = min([x for x in ts if x > t + 1e-6], default=1e9)
    lo, hi = max(prev + (t - prev) / 2, t - (0.15 if c["kind"] == "whoosh" else 0.05)), min(t + (nxt - t) / 2, t + (0.15 if c["kind"] == "whoosh" else 0.12))
    a, b = max(0, int(lo * sr)), int(hi * sr)
    if c["kind"] == "whoosh":
        m = (a + int(np.argmax(e10[a:b]))) / sr
    else:
        seg = e1[a:b]; m = (a + int(np.argmax(seg > 0.3 * seg.max()))) / sr
    off = (m - t) * 30; rows.append(off)
    print(f"{c['id']}  {t:7.3f} s  {c['kind']:7s} {'peak ' if c['kind'] == 'whoosh' else 'onset'} {off:+5.2f} f   {c['why']}")
o = np.abs(np.array(rows))
print(f"cues {len(rows)}: within 0.5 f {(o <= 0.5).sum()}, within 1 f {(o <= 1).sum()}, within 2.2 f {(o <= 2.2).sum()}; median |off| {np.median(o):.2f} f; max {o.max():.2f} f")
