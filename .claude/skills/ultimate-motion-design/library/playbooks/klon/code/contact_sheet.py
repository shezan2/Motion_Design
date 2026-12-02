#!/usr/bin/env python3
"""Kontaktboegen fuer Blickrichtung, Zuhoer-Material und Pose-Spruenge (PIL, kein drawtext).

Seitenverhaeltnistreu (nie fester scale=W:H - der verdeckt gedrehte/gequetschte Bilder).

  frei      : python3 contact_sheet.py free SRC OUT.jpg --range 10 20 [--every 0.35]
                  [--crop x y w h] [--tile 150] [--cols 12]
  segmente  : python3 contact_sheet.py segments klon.json   -> ein Blatt PRO SPUR-SEGMENT aus dem
                  fertigen composite.mp4 (Kopf-Box je Spur = bands[].head_box im work-Raster),
                  Segmentname + Zeit im Kopf. Fuer: Blick zum Partner? Handy? Lippen beim Zuhoeren?
  spruenge  : python3 contact_sheet.py jumps klon.json      -> je Spur-Schnitt 3 Frames davor /
                  3 danach nebeneinander (Pose-Sprung sichtbar?)

Regel: Kontaktboegen bei 2-3 fps zeigen KEINE 1-2-Frame-Flashes -> dafuer check_flash.py.
"""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
from klon_lib import load_config  # noqa: E402


def grab_frames(src, a, b, every, crop, tile, frames=None, fps=None):
    tmp = Path(tempfile.mkdtemp(prefix="ks_"))
    vf = []
    if crop:
        x, y, w, h = crop
        vf.append(f"crop={w}:{h}:{x}:{y}")
    vf.append(f"scale={tile}:-2")
    if frames is not None:
        sel = "+".join(f"eq(n\\,{f})" for f in frames)
        subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vf",
                        f"select='{sel}'," + ",".join(vf), "-fps_mode", "passthrough",
                        "-q:v", "3", str(tmp / "%04d.jpg")], check=True, stdin=subprocess.DEVNULL)
        labels = [f"f{f}" for f in frames]
    else:
        subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", src,
                        "-vf", f"fps=1/{every}," + ",".join(vf), "-q:v", "3", str(tmp / "%04d.jpg")],
                       check=True, stdin=subprocess.DEVNULL)
        labels = None
    ims = [Image.open(p).convert("RGB") for p in sorted(tmp.glob("*.jpg"))]
    shutil.rmtree(tmp)
    if labels is None:
        labels = [f"{a + i * every:.2f}" for i in range(len(ims))]
    return ims, labels


def sheet(ims, labels, out, title, cols=12):
    if not ims:
        print("leer:", out)
        return
    w, h = ims[0].size
    cols = min(cols, len(ims))
    rows = (len(ims) + cols - 1) // cols
    S = Image.new("RGB", (cols * w, rows * (h + 14) + 20), "black")
    d = ImageDraw.Draw(S)
    d.text((4, 4), title, fill="white")
    for i, (im, lb) in enumerate(zip(ims, labels)):
        x, y = (i % cols) * w, 20 + (i // cols) * (h + 14)
        d.text((x + 2, y + 1), lb, fill="yellow")
        S.paste(im, (x, y + 14))
    S.save(out, quality=85)
    print(out, S.size, len(ims), "Bilder")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("free")
    f.add_argument("src")
    f.add_argument("out")
    f.add_argument("--range", type=float, nargs=2, required=True)
    f.add_argument("--every", type=float, default=0.35)
    f.add_argument("--crop", type=int, nargs=4)
    f.add_argument("--tile", type=int, default=150)
    f.add_argument("--cols", type=int, default=12)
    for n in ("segments", "jumps"):
        s = sub.add_parser(n)
        s.add_argument("config")
        s.add_argument("--every", type=float, default=0.35)
        s.add_argument("--tile", type=int, default=150)
    a = ap.parse_args()
    if a.cmd == "free":
        ims, lb = grab_frames(a.src, *a.range, a.every, a.crop, a.tile)
        sheet(ims, lb, a.out, f"{Path(a.src).name} {a.range[0]:.2f}-{a.range[1]:.2f}s", a.cols)
        return
    cfg = load_config(a.config)
    wd = Path(cfg["workdir"])
    T = json.loads((wd / "timeline.json").read_text())
    F = eval(T["fps"])
    comp = str(wd / "composite.mp4")
    od = wd / "sheets"
    od.mkdir(exist_ok=True)
    boxes = {b["id"]: b.get("head_box") for b in cfg["bands"]}
    for P, segs in T["tracks"].items():
        for i, s in enumerate(segs):
            if a.cmd == "segments":
                a0, b0 = s["f"][0] / F, s["f"][1] / F
                ims, lb = grab_frames(comp, a0, b0, a.every, boxes[P], a.tile)
                sheet(ims, lb, od / f"seg_{P}_{i:02d}.jpg",
                      f"Spur {P} Segment {i} ({s['kind']}, {s['mode']}) out {a0:.2f}-{b0:.2f}s "
                      f"src {s['src']:.2f}")
            elif i > 0:
                c = s["f"][0]
                fr_ = [x for x in range(c - 3, c + 3) if 0 <= x < T["nframes"]]
                ims, lb = grab_frames(comp, 0, 0, 0, boxes[P], a.tile, frames=fr_)
                sheet(ims, lb, od / f"jump_{P}_{i:02d}.jpg",
                      f"Spur {P} Schnitt bei Frame {c} ({c/F:.2f}s) -> {s['kind']}", cols=6)


if __name__ == "__main__":
    main()
