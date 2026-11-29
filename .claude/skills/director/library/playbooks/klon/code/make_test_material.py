#!/usr/bin/env python3
"""Synthetisches Klon-Rohmaterial (kein Kundenmaterial noetig).

Ein "Stativ-Take" 540x960 @ 29.97 fps: statischer Hintergrund (Verlauf + Textur), eine "Person"
(dunkler Koerper + Kopf + Mund) sitzt nacheinander an drei Plaetzen links/mitte/rechts.
Waehrend der Sprechfenster flackert der Mund und es laeuft ein Sinus (Frequenz pro Platz),
sonst nur Raumrauschen. Zusaetzlich: langsame Belichtungsdrift (wie Fensterlicht) -> sichtbare
Naht im Composite, damit fix_seam.py etwas zu tun hat. Ein leerer Frame dient als Clean Plate.

Aufruf:  python3 make_test_material.py <zielordner>
Erzeugt: take.mp4, clean_plate.png, truth.json
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

W, H = 540, 960
FPS_N, FPS_D = 30000, 1001
FPS = FPS_N / FPS_D
DUR = 62.0
SR = 48000
PLACES = {"L": 95, "M": 270, "R": 445}          # Koerpermitte x
TAKES = {"L": (0.5, 19.5), "M": (21.0, 40.0), "R": (41.5, 60.5)}
SPEECH = {"L": [(3.0, 5.0), (8.0, 10.5), (13.0, 15.0)],
          "M": [(24.0, 26.0), (29.0, 31.5), (34.0, 36.0)],
          "R": [(44.5, 46.5), (50.0, 52.5), (55.0, 57.0)]}
FREQ = {"L": 300.0, "M": 500.0, "R": 800.0}
EMPTY_T = 20.2                                   # niemand im Bild


def background():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    rng = np.random.default_rng(7)
    tex = rng.normal(0, 6, (H // 8 + 1, W // 8 + 1)).repeat(8, 0).repeat(8, 1)[:H, :W]
    bg = np.stack([150 + 40 * y / H + tex, 140 + 30 * x / W + tex, 120 + 20 * (1 - y / H) + tex], -1)
    bg[600:700] *= 0.55                          # "Couch"
    return bg


def frame(t, bg):
    gain = 1.0 + 0.06 * np.sin(2 * np.pi * t / DUR)   # Lichtdrift ueber den Take
    f = bg * gain
    for P, (a, b) in TAKES.items():
        if a <= t < b:
            cx = PLACES[P] + int(round(4 * np.sin(t * 0.7)))   # leichtes Wippen
            f[420:700, cx - 55:cx + 55] = (40, 45, 60)          # Koerper
            yy, xx = np.ogrid[0:H, 0:W]
            head = (yy - 360) ** 2 + (xx - cx) ** 2 < 48 ** 2
            f[head] = (190, 150, 130)
            talking = any(s <= t < e for s, e in SPEECH[P])
            m = 230 if (talking and int(t * 8) % 2 == 0) else 90
            f[380:392, cx - 16:cx + 16] = (m, 40, 40)           # Mund
    return np.clip(f, 0, 255).astype(np.uint8)


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    bg = background()
    n = int(DUR * FPS)
    # Ton
    t = np.arange(int(DUR * SR)) / SR
    rng = np.random.default_rng(3)
    a = rng.normal(0, 0.004, t.shape)
    for P, wins in SPEECH.items():
        for s, e in wins:
            m = (t >= s) & (t < e)
            a[m] += 0.3 * np.sin(2 * np.pi * FREQ[P] * t[m])
    wav = out / "take_audio.f32"
    a.astype(np.float32).tofile(wav)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y",
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", f"{FPS_N}/{FPS_D}", "-i", "-",
                            "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", str(wav),
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                            "-pix_fmt", "yuv420p", "-g", "60", "-c:a", "aac", "-b:a", "192k",
                            "-shortest", str(out / "take.mp4")], stdin=subprocess.PIPE)
    for i in range(n):
        enc.stdin.write(frame(i / FPS, bg).tobytes())
    enc.stdin.close()
    enc.wait()
    wav.unlink()
    Image.fromarray(frame(EMPTY_T, bg)).save(out / "clean_plate.png")
    json.dump(dict(places=PLACES, takes=TAKES, speech=SPEECH, freq=FREQ, fps=f"{FPS_N}/{FPS_D}",
                   size=[W, H]), open(out / "truth.json", "w"), indent=1)
    print("->", out / "take.mp4", n, "Frames")


if __name__ == "__main__":
    main()
