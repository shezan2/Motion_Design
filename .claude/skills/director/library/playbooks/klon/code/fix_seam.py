#!/usr/bin/env python3
"""Sichtbare Naht nachtraeglich glaetten (Belichtungs-/Farbsprung + unterschiedlich eingedrueckte
Polster), auch auf fremden/fertigen Schnitten mit harter Kante.

Pro Zeile: Hoehe des Sprungs an der Naht per linearer Extrapolation beider Seiten messen,
vertikal glaetten (Median 31 + Gauss 6), Zeilen mit Objektkante (Sprung > --edge/255, z. B. Arm
ueber der Naht) auslassen, und den Sprung je zur Haelfte ueber +-R px Smoothstep-Rampe verteilen.
Reiner Gain-Abgleich einer Seite hilft auf der Wand, aber nicht auf der Couch - deshalb zeilenweise.

16-bit-Pipeline (rgb48le), Ton wird kopiert.

Aufruf:  python3 fix_seam.py IN.mp4 OUT.mp4 --seam 541 [--seam 900] [--radius 70] [--edge 40]
         [--fix-col0]   (x = erste Spalte RECHTS der Naht, in Pixeln des Eingangsvideos)
"""
import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d, median_filter

sys.path.insert(0, str(Path(__file__).parent))
from klon_lib import probe  # noqa: E402


def ramps(W, S, R):
    x = np.arange(W, dtype=np.float32)
    rr = np.clip(1 - (x - S) / R, 0, 1) * (x >= S)
    rl = np.clip(1 - (S - 1 - x) / R, 0, 1) * (x < S)
    return (rr * rr * (3 - 2 * rr))[None, :, None], (rl * rl * (3 - 2 * rl))[None, :, None]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--seam", type=int, action="append", required=True)
    ap.add_argument("--radius", type=int, default=70)
    ap.add_argument("--edge", type=float, default=40)
    ap.add_argument("--fix-col0", action="store_true", help="dunkle 1-px-Spalte bei x=0 ersetzen")
    ap.add_argument("--crf", type=int, default=14)
    a = ap.parse_args()
    p = probe(a.src)
    W, H, fps = p["w"], p["h"], p["fps"]
    R = a.radius
    rp = [(S, *ramps(W, S, R)) for S in a.seam]
    has_audio = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries",
                                "stream=index", "-of", "csv=p=0", a.src], capture_output=True,
                               text=True).stdout.strip() != ""
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.src, "-f", "rawvideo",
                            "-pix_fmt", "rgb48le", "-"], stdout=subprocess.PIPE,
                           stdin=subprocess.DEVNULL)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb48le", "-s", f"{W}x{H}",
           "-r", f"{fps.numerator}/{fps.denominator}", "-i", "-", "-i", a.src, "-map", "0:v"]
    if has_audio:
        cmd += ["-map", "1:a", "-c:a", "copy"]
    cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", str(a.crf), "-pix_fmt", "yuv420p",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-movflags", "+faststart", a.out]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n, mags = 0, []
    fsz = W * H * 6
    while True:
        buf = dec.stdout.read(fsz)
        if len(buf) < fsz:
            break
        f = np.frombuffer(buf, np.uint16).reshape(H, W, 3).astype(np.float32)
        for S, rr, rl in rp:
            Lm = f[:, S - 8:S - 2].mean(1)
            Lg = (f[:, S - 4:S - 1].mean(1) - f[:, S - 12:S - 9].mean(1)) / 8
            Rm = f[:, S + 1:S + 7].mean(1)
            Rg = (f[:, S + 9:S + 12].mean(1) - f[:, S + 1:S + 4].mean(1)) / 8
            d = (Rm - Rg * 4.5) - (Lm + Lg * 4.5)
            d[np.abs(d).max(1) > a.edge * 257] = 0
            d = median_filter(d, size=(31, 1))
            d = gaussian_filter1d(d, 6, axis=0)
            mags.append(np.abs(d).mean() / 257)
            f = f - (d[:, None, :] * 0.5) * rr + (d[:, None, :] * 0.5) * rl
        if a.fix_col0:
            f[:, 0] = f[:, 1]
        enc.stdin.write(np.clip(f, 0, 65535).astype(np.uint16).tobytes())
        n += 1
    enc.stdin.close()
    enc.wait()
    print(f"{n} Frames, mittlerer korrigierter Sprung {np.mean(mags):.2f}/255 (8-bit) ->", a.out)


if __name__ == "__main__":
    main()
