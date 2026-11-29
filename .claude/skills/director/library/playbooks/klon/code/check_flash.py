#!/usr/bin/env python3
"""Pruefung des FERTIGEN Composites, Frame fuer Frame (das sehen Kontaktboegen nicht).

Pro Spur (Bereich zwischen den Naehten):
  * Frame-zu-Frame-Differenz. Ein Ausreisser-PAAR (hin + zurueck innerhalb von 1-3 Frames)
    = Flash (z. B. Klon verschwindet 1-2 Frames, weil ein Eingang mit PTS>0 startet).
    Ein einzelner Sprung = Posensprung an einem Schnitt -> gegen die geplanten Schnitte halten.
  * Mittlere Helligkeit (Einbruch = leere Couch).
Pro Naht: Helligkeitssprung quer zur Naht ueber die Zeit (Varianz gross = flackernde Naht).

Aufruf:  python3 check_flash.py klon.json [--video composite.mp4]
Exit 4 bei Flash-Verdacht.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from klon_lib import load_config  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--video")
    ap.add_argument("--k", type=float, default=8.0, help="Ausreisser-Schwelle in MADs")
    ap.add_argument("--min-jump", type=float, default=2.0,
                    help="Mindest-Differenz (mittl. /255 ueber die Spur); Mundbewegung liegt darunter")
    a = ap.parse_args()
    cfg = load_config(a.config)
    wd = Path(cfg["workdir"])
    T = json.loads((wd / "timeline.json").read_text())
    vid = a.video or str(wd / "composite.mp4")
    W, H = cfg["work_size"]
    sw = 270
    sh = int(round(sw * H / W / 2)) * 2
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", vid, "-vf",
                          f"scale={sw}:{sh}:flags=area,format=gray", "-f", "rawvideo", "-"],
                         capture_output=True, check=True, stdin=subprocess.DEVNULL).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, sh, sw).astype(np.float32)
    n = len(fr)
    print(f"{vid}: {n} Frames (Zeitachse {T['nframes']})")
    s = sw / W
    xs = [0] + [int(round(x["x"] * s)) for x in cfg["seams"]] + [sw]
    ids = [b["id"] for b in cfg["bands"]]
    cuts = {P: {seg["f"][0] for seg in T["tracks"][P][1:]} for P in ids}
    bad = False
    for k, P in enumerate(ids):
        x0, x1 = xs[k] + 3, xs[k + 1] - 3
        reg = fr[:, :, x0:x1]
        d = np.abs(np.diff(reg, axis=0)).mean((1, 2))
        lum = reg.mean((1, 2))
        med = np.median(d)
        mad = np.median(np.abs(d - med)) + 1e-3
        thr = max(med + a.k * mad, a.min_jump)
        out = np.where(d > thr)[0] + 1  # Frame, an dem der Sprung ankommt
        flashes, jumps = [], []
        for f in out:
            # Flash = Bild springt weg und kehrt in 1-3 Frames zum Zustand VOR dem Sprung zurueck
            back = [np.abs(reg[f + k] - reg[f - 1]).mean() for k in (1, 2, 3) if f + k < n]
            if back and min(back) < 0.35 * d[f - 1]:
                flashes.append(int(f))
            else:
                jumps.append(int(f))
        unexpected = [f for f in jumps if not any(abs(f - c) <= 1 for c in cuts[P])]
        print(f"Spur {P}: Helligkeit min/med {lum.min():.1f}/{np.median(lum):.1f}  "
              f"Spruenge an Schnitten {len(jumps) - len(unexpected)}, "
              f"ungeplant {unexpected[:10]}, FLASH-Verdacht {flashes[:10]}")
        if flashes:
            bad = True
    for j, sx in enumerate(xs[1:-1], start=1):
        step = fr[:, :, sx + 2:sx + 5].mean((1, 2)) - fr[:, :, sx - 5:sx - 2].mean((1, 2))
        print(f"Naht {j} (x={cfg['seams'][j-1]['x']}): Sprung mittel {step.mean():+.2f}, "
              f"Std ueber Zeit {step.std():.2f} /255")
    print("FLASH-VERDACHT - Frames einzeln ansehen" if bad else "ok: keine Flash-Paare")
    sys.exit(4 if bad else 0)


if __name__ == "__main__":
    main()
