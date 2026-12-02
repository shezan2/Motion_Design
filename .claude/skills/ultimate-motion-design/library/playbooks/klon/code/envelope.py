#!/usr/bin/env python3
"""Sprechbereiche aus der RMS-Huellkurve (20-ms-Fenster) -> speech.json.

Wird von plan_timeline.py fuer die Zuhoer-Pruefung benutzt (laeuft eine Spur beim Zuhoeren in
einen anderen Anlauf derselben Person?). Die Bereiche werden dort pro Spur auf `take` gefiltert.

Achtung: Huellkurve versagt bei lautem Grundgeraeusch (Auto, Lueftung) -> dann Schwelle hoch
oder Wortzeiten aus dem Transkript nehmen. Schnittpunkte immer am Ton pruefen, nicht nur am
Transkript (Scribe verschluckt Pausen und Anlaeufe).

Aufruf:  python3 envelope.py SRC speech.json [--threshold -45] [--merge 0.4] [--min 0.15]
         [--range 0 135]
"""
import argparse
import json
import subprocess

import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--threshold", type=float, default=None,
                    help="dBFS; Standard = Rauschboden(p10) + 15 dB")
    ap.add_argument("--merge", type=float, default=0.4)
    ap.add_argument("--min", type=float, default=0.15)
    ap.add_argument("--range", type=float, nargs=2, default=None)
    a = ap.parse_args()
    sr, w = 16000, 320
    cmd = ["ffmpeg", "-v", "error"]
    if a.range:
        cmd += ["-ss", str(a.range[0]), "-to", str(a.range[1])]
    cmd += ["-i", a.src, "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True, stdin=subprocess.DEVNULL).stdout
    x = np.frombuffer(raw, np.float32)
    n = len(x) // w
    db = 20 * np.log10(np.sqrt((x[:n * w].reshape(n, w) ** 2).mean(1) + 1e-12))
    floor = float(np.percentile(db, 10))
    th = a.threshold if a.threshold is not None else floor + 15
    on = db > th
    segs, i = [], 0
    while i < n:
        if on[i]:
            j = i
            while j < n and on[j]:
                j += 1
            segs.append([i * w / sr, j * w / sr])
            i = j
        else:
            i += 1
    merged = []
    for s in segs:
        if merged and s[0] - merged[-1][1] < a.merge:
            merged[-1][1] = s[1]
        else:
            merged.append(s)
    off = a.range[0] if a.range else 0.0
    regions = [[round(s[0] + off, 3), round(s[1] + off, 3)] for s in merged if s[1] - s[0] > a.min]
    json.dump(dict(threshold_db=th, floor_db=floor, regions=regions), open(a.out, "w"), indent=1)
    for r in regions:
        print(f"{r[0]:8.2f} {r[1]:8.2f}  ({r[1]-r[0]:.2f})")
    print(f"Rauschboden p10 {floor:.1f} dB, Schwelle {th:.1f} dB, {len(regions)} Bereiche ->", a.out)


if __name__ == "__main__":
    main()
