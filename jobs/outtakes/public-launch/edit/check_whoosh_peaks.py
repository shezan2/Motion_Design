"""Ground truth for 'every whoosh puts its PEAK on the fastest frame': the 10 ms RMS envelope peak of the effects track
(no room-tone bed: edit/sfx/sfx_raw_vo.wav, same cue times as the sound-effects cut) within +-150 ms of each whoosh cue.
sfx_sync.py measures whoosh peaks with an onset heuristic; this is the direct check it is compared against.
    python3 edit/check_whoosh_peaks.py > preview/v07/whoosh_peaks.txt
"""
import json
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
w = wave.open(str(HERE / "sfx" / "sfx_raw_vo.wav")); sr = w.getframerate()
stem = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32).mean(1) / 32768
n = int(0.010 * sr); env = np.sqrt(np.convolve(stem ** 2, np.ones(n) / n, mode="same"))
rows = []
for c in json.loads((HERE / "cues_director.json").read_text())["cues"]:
    if c["kind"] != "whoosh":
        continue
    t = c["t_s"]; a, b = max(0, int((t - 0.15) * sr)), int((t + 0.15) * sr)
    off = ((a + int(np.argmax(env[a:b]))) / sr - t) * 30
    rows.append(off); print(f"{c['id']}  {t:7.3f} s  envelope peak {off:+5.2f} f   {c['why']}")
o = np.abs(np.array(rows))
print(f"whooshes {len(rows)}: within 0.2 f {(o <= 0.2).sum()}, within 1 f {(o <= 1).sum()}, within 2.2 f {(o <= 2.2).sum()}; max {o.max():.2f} f")
