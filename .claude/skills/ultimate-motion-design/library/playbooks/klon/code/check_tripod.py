#!/usr/bin/env python3
"""Stativ-Pruefung: hat sich die Kamera ueber den Take bewegt?

Zieht alle --step Sekunden einen Frame (Graustufen, seitenverhaeltnistreu auf 360 px Breite),
und misst per Phasenkorrelation die Verschiebung gegen den ersten Frame - in einer Region, in der
NIEMAND sitzt (Wand, Boden, Decke). Personen in der Region verfaelschen die Messung.

Grenze: |dx|,|dy| < 0.5 px (im 360er Raster ~ <3 px in 4K) -> Spalten-Composite ok.
Bewegt? -> Spuren vor dem Composite pro Take ausrichten (nicht Teil dieses Werkzeugs) oder neu drehen.

Aufruf:  python3 check_tripod.py SRC [--step 10] [--region x y w h]   (Region in Quell-Pixeln,
         angezeigte Ausrichtung, also nach Rotation)
"""
import argparse
import subprocess
import sys

import numpy as np

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from klon_lib import probe  # noqa: E402

SW = 360


def grab(src, t, sh):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", src, "-frames:v", "1",
                          "-vf", f"scale={SW}:{sh}:flags=area,format=gray", "-f", "rawvideo", "-"],
                         capture_output=True, check=True, stdin=subprocess.DEVNULL).stdout
    return np.frombuffer(raw, np.uint8).reshape(sh, SW).astype(np.float32)


def phase_shift(a, b):
    win = np.outer(np.hanning(a.shape[0]), np.hanning(a.shape[1]))
    A, B = np.fft.fft2((a - a.mean()) * win), np.fft.fft2((b - b.mean()) * win)
    R = A * np.conj(B)
    r = np.fft.ifft2(R / (np.abs(R) + 1e-9)).real
    iy, ix = np.unravel_index(np.argmax(r), r.shape)
    dy = iy if iy < a.shape[0] // 2 else iy - a.shape[0]
    dx = ix if ix < a.shape[1] // 2 else ix - a.shape[1]
    # parabolische Subpixel-Verfeinerung
    def para(m1, c0, p1):
        d = m1 - 2 * c0 + p1
        return 0.0 if abs(d) < 1e-12 else 0.5 * (m1 - p1) / d
    h, w = r.shape
    fy = para(r[(iy - 1) % h, ix], r[iy, ix], r[(iy + 1) % h, ix])
    fx = para(r[iy, (ix - 1) % w], r[iy, ix], r[iy, (ix + 1) % w])
    return dx + fx, dy + fy


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--step", type=float, default=10.0)
    ap.add_argument("--region", type=int, nargs=4, default=None)
    a = ap.parse_args()
    p = probe(a.src)
    print(f"angezeigt {p['w']}x{p['h']}  (Rotation {p['rotation']})  fps {p['fps']}  {p['duration']:.1f} s")
    sh = int(round(SW * p["h"] / p["w"] / 2)) * 2
    s = SW / p["w"]
    if a.region:
        x, y, w, h = [int(round(v * s)) for v in a.region]
    else:
        x, y, w, h = 0, 0, SW, sh
    ref = grab(a.src, 0.0, sh)[y:y + h, x:x + w]
    worst = 0.0
    t = a.step
    while t < p["duration"] - 0.5:
        cur = grab(a.src, t, sh)[y:y + h, x:x + w]
        dx, dy = phase_shift(ref, cur)
        mad = float(np.abs(ref - cur).mean())
        worst = max(worst, abs(dx), abs(dy))
        print(f"  t={t:7.1f}s  dx={dx:+6.2f}  dy={dy:+6.2f}  mittl. Diff {mad:5.1f}/255")
        t += a.step
    verdict = "STATIV OK" if worst < 0.5 else "KAMERA BEWEGT - ausrichten oder neu drehen"
    print(f"max Verschiebung {worst:.2f} px (360er Raster) -> {verdict}")
    sys.exit(0 if worst < 0.5 else 3)


if __name__ == "__main__":
    main()
