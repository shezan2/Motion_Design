#!/usr/bin/env python3
"""Position grid: full frames at given times with a pixel grid, to read exact coordinates for marks/zooms.

  python3 grid.py <video> <out.png> <t1,t2,...> [--step 100] [--scale 0.5] [--force]

Uses the video's real (rotation-corrected) resolution: lines every --step px in SOURCE pixels, every 5th line red
and labelled. Tiles are scaled by --scale for the sheet; coordinates printed on the lines are source pixels.
"""
import argparse, io, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402
from config import DirectorError  # noqa: E402


def _cli():
    ap = argparse.ArgumentParser(description="Frames with a pixel grid at the video's real resolution.")
    ap.add_argument("video"); ap.add_argument("out"); ap.add_argument("times", help="comma-separated seconds, e.g. 1.2,3.5")
    ap.add_argument("--step", type=int, default=100); ap.add_argument("--scale", type=float, default=0.5); ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    try:
        ts = [float(x) for x in a.times.split(",") if x.strip()]
    except ValueError:
        raise DirectorError(f"times must be comma-separated numbers, got '{a.times}'")
    if not ts or any(t < 0 for t in ts) or len(ts) > 24:
        raise DirectorError("give 1..24 non-negative times")
    if not 10 <= a.step <= 2000 or not 0.05 <= a.scale <= 2:
        raise DirectorError("--step 10..2000, --scale 0.05..2")
    W, H, dur = config.video_size(a.video)
    out = config.out_path(a.out, force=a.force)
    from PIL import Image, ImageDraw
    font, _ = config.load_font(["Helvetica", "Arial", "DejaVuSans"], max(14, a.step // 4))
    ims = []
    for t in ts:
        if dur and t > dur:
            raise DirectorError(f"time {t} s is after the end of the video ({dur:.2f} s)")
        r = subprocess.run(config.ffmpeg_cmd("-ss", f"{t:.3f}", "-i", str(a.video), "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"),
                           capture_output=True)
        if r.returncode != 0 or not r.stdout:
            raise DirectorError(f"could not decode a frame at {t} s")
        im = Image.open(io.BytesIO(r.stdout)).convert("RGB")
        if im.size != (W, H):        # decoder output wins (rotation already applied)
            W, H = im.size
        d = ImageDraw.Draw(im); lw = max(1, W // 540)
        for x in range(0, W, a.step):
            major = (x // a.step) % 5 == 0
            d.line((x, 0, x, H), fill=(255, 0, 0) if major else (255, 255, 0), width=lw * (2 if major else 1))
            if major and x:
                d.text((x + 4, 4), str(x), fill=(255, 0, 0), font=font)
        for y in range(0, H, a.step):
            major = (y // a.step) % 5 == 0
            d.line((0, y, W, y), fill=(255, 0, 0) if major else (255, 255, 0), width=lw * (2 if major else 1))
            if major and y:
                d.text((4, y + 4), str(y), fill=(255, 0, 0), font=font)
        d.text((10, H - a.step // 2), f"t={t}s  {W}x{H}", fill=(255, 0, 0), font=font)
        ims.append(im.resize((max(1, int(W * a.scale)), max(1, int(H * a.scale)))))
    tw, th = ims[0].size
    c = Image.new("RGB", (tw * len(ims), th))
    for i, im in enumerate(ims):
        c.paste(im, (tw * i, 0))
    c.save(out)
    print(f"{len(ims)} frames {W}x{H} (grid {a.step}px) -> {out}")


if __name__ == "__main__":
    config.main_guard(_cli)
