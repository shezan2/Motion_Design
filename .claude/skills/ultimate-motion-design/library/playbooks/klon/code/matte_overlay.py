#!/usr/bin/env python3
"""Variante C: Klone UEBERLAPPEN (sitzt vor/hinter dem anderen, Arm/Bein ueber der Naht).

Eine Spur (fg_band) wird per Maske freigestellt und ueber den Spalten-Composite gelegt.
Maske als eigenes Graustufen-Video (FFV1, verlustfrei) + maskedmerge - KEIN Alpha-Video
(VP9-Alpha verliert den Alphakanal still und wird opak).

Methoden:
  plate : Differenz gegen eine Clean Plate (leerer Frame desselben Stativ-Takes). Schnell, ohne
          Modell, haelt Schatten NICHT (Schatten ist Differenz -> wird mitgenommen oder abgeschnitten
          je nach Schwelle). Braucht stabiles Licht; bei Lichtdrift Plate aus der Naehe des Takes.
  rembg : u2net_human_seg pro Frame (langsam, ~0.3-1 s/Frame bei 1080p). Haare/Haende weicher,
          aber Kissen-Delle/Schatten fehlen, Rand-Halos moeglich -> dilate/feather justieren.

klon.json:
  "matte": {"fg_band": "M", "method": "plate", "threshold": 28, "open": 2, "dilate": 3,
            "feather": 2.5, "keep_largest": 1, "region": [x, y, w, h]}   (region optional, work-Raster)
  "clean_plate": "leer.png"   (bei method=plate; Quellpixel, wird wie die Spuren gecroppt/skaliert)

Aufruf:  python3 matte_overlay.py klon.json [--max-frames N]
         -> sichert composite.mp4 einmalig als composite_columns.mp4 und schreibt composite.mp4 neu;
            danach render_composite.py --only mux.
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).parent))
from klon_lib import count_frames, enc_args, fps_of, load_config, run, work_vf  # noqa: E402


def read_frames(path, W, H, limit=None):
    cmd = ["ffmpeg", "-v", "error", "-i", str(path)]
    if limit:
        cmd += ["-frames:v", str(limit)]
    cmd += ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stdin=subprocess.DEVNULL)
    n = W * H * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
    p.wait()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--max-frames", type=int)
    a = ap.parse_args()
    cfg = load_config(a.config)
    m = cfg["matte"]
    wd = Path(cfg["workdir"])
    W, H = cfg["work_size"]
    fps = fps_of(cfg)
    base = wd / "composite_columns.mp4"
    if not base.exists():
        shutil.copy(wd / "composite.mp4", base)
    fg = wd / "bands" / f"{m['fg_band']}.mp4"
    method = m.get("method", "plate")
    if method == "plate":
        plate_p = wd / "plate_work.png"
        run(["ffmpeg", "-v", "error", "-y", "-i", cfg["clean_plate"], "-vf", work_vf(cfg),
             "-frames:v", "1", plate_p])
        from PIL import Image
        plate = np.asarray(Image.open(plate_p).convert("RGB")).astype(np.int16)
    else:
        from rembg import new_session, remove
        from PIL import Image
        sess = new_session(m.get("model", "u2net_human_seg"))
    region = m.get("region")
    mask_v = wd / "matte_mask.mkv"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray",
                           "-s", f"{W}x{H}", "-r", f"{fps.numerator}/{fps.denominator}", "-i", "-",
                           "-c:v", "ffv1", str(mask_v)], stdin=subprocess.PIPE)
    n = 0
    cover = []
    for f in read_frames(fg, W, H, a.max_frames):
        if method == "plate":
            d = np.abs(f.astype(np.int16) - plate).max(2)
            mk = d > m.get("threshold", 28)
            if m.get("open", 2):
                mk = ndi.binary_opening(mk, iterations=m["open"])
            mk = ndi.binary_fill_holes(mk)
            if m.get("keep_largest"):
                lab, k = ndi.label(mk)
                if k > 1:
                    sizes = ndi.sum(mk, lab, range(1, k + 1))
                    keep = np.argsort(sizes)[::-1][:m["keep_largest"]] + 1
                    mk = np.isin(lab, keep)
            mk = mk.astype(np.float32)
        else:
            mk = np.asarray(remove(Image.fromarray(f), session=sess, only_mask=True)).astype(np.float32) / 255
        if m.get("dilate", 0):
            mk = ndi.grey_dilation(mk, size=(2 * m["dilate"] + 1,) * 2)
        if m.get("feather", 0):
            mk = ndi.gaussian_filter(mk, m["feather"])
        if region:
            x, y, w, h = region
            r = np.zeros_like(mk)
            r[y:y + h, x:x + w] = 1
            mk = mk * r
        cover.append(float(mk.mean()))
        enc.stdin.write((np.clip(mk, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
        n += 1
    enc.stdin.close()
    enc.wait()
    print(f"Maske: {n} Frames, Flaeche mittel {100*np.mean(cover):.1f} %, "
          f"min {100*min(cover):.1f} % max {100*max(cover):.1f} %")
    lim = ["-frames:v", str(n)]
    ts = f"settb={fps.denominator}/{fps.numerator},setpts=N"  # gemeinsame Zeitbasis, s. render_composite
    run(["ffmpeg", "-v", "error", "-y", "-i", base, "-i", fg, "-i", mask_v, "-filter_complex",
         f"[0:v]{ts},format=gbrp[b];[1:v]{ts},format=gbrp[f];"
         f"[2:v]{ts},format=gray,format=gbrp[m];[b][f][m]maskedmerge,format=yuv420p[v]",
         "-map", "[v]"] + lim + enc_args(cfg) + [wd / "composite.mp4"])
    print("composite.mp4 neu:", count_frames(wd / "composite.mp4"), "Frames  (Basis gesichert:",
          base.name + ")")


if __name__ == "__main__":
    main()
