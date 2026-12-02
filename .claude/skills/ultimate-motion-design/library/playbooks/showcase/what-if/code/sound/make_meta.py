"""BIBLIOTHEK (what-if): _meta.json für einen Sound-Ordner messen (gleiche Regel wie Director Showcase build_lib3.py):
peak_db = Maximum der 10-ms-RMS (dB), peak = deren Zeit, onset = erstes 10-ms-Fenster über peak_db - 30 dB, dur.
Aufruf: python3 make_meta.py <ordner_mit_wav>   BRAUCHT: ffmpeg, numpy. Wandelt nichts um (WAVs sollten 48 kHz Stereo sein)."""
import glob, json, os, subprocess, sys
import numpy as np
D = sys.argv[1]; meta = {}
for f in sorted(glob.glob(os.path.join(D, "*.wav"))):
    n = os.path.splitext(os.path.basename(f))[0]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "1", "-ar", "48000", "-"], capture_output=True, stdin=subprocess.DEVNULL).stdout
    x = np.frombuffer(raw, np.float32); w = 480; nfr = max(1, len(x) // w)
    r = np.sqrt((x[:nfr * w].reshape(nfr, w) ** 2).mean(1) + 1e-12); db = 20 * np.log10(r)
    p = int(db.argmax()); on = int(np.argmax(db > db[p] - 30))
    meta[n] = dict(dur=round(len(x) / 48000, 3), onset=round(on * 0.01, 3), peak=round(p * 0.01, 3), peak_db=round(float(db[p]), 1))
json.dump(meta, open(os.path.join(D, "_meta.json"), "w"), indent=0); print(len(meta), "Sounds gemessen")
