#!/usr/bin/env python3
"""Check marks (arrows/circles/glows): 4 frames per window (start / early / middle / end) as one sheet.

  python3 checkmarks.py <video> <out.png> t0:dur [t0:dur ...] [--force]
"""
import argparse, io, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402
from config import DirectorError  # noqa: E402


def _cli():
    ap = argparse.ArgumentParser(description="Start/middle/end frames of every mark window.")
    ap.add_argument("video"); ap.add_argument("out"); ap.add_argument("windows", nargs="+", help="t0:dur in seconds")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    wins = []
    for w in a.windows:
        try:
            t0, d = map(float, w.split(":"))
        except ValueError:
            raise DirectorError(f"window must be t0:dur, got '{w}'")
        if t0 < 0 or d <= 0:
            raise DirectorError(f"window {w}: t0 >= 0 and dur > 0 needed")
        wins.append((t0, d))
    W, H, dur = config.video_size(a.video)
    out = config.out_path(a.out, force=a.force)
    tw = 270; th = max(2, int(round(tw * H / W / 2)) * 2)
    from PIL import Image
    rows = []
    for t0, d in wins:
        if dur and t0 > dur:
            raise DirectorError(f"window {t0}:{d} starts after the end of the video ({dur:.2f} s)")
        ims = []
        for f in (0.05, 0.3, 0.6, 0.9):
            r = subprocess.run(config.ffmpeg_cmd("-ss", f"{t0 + d * f:.3f}", "-i", str(a.video), "-frames:v", "1", "-vf", f"scale={tw}:{th}",
                                                 "-f", "image2pipe", "-vcodec", "png", "-"), capture_output=True)
            ims.append(Image.open(io.BytesIO(r.stdout)).convert("RGB") if r.returncode == 0 and r.stdout else Image.new("RGB", (tw, th), (60, 0, 0)))
        rows.append(ims)
    c = Image.new("RGB", (tw * 4, th * len(rows)))
    for r, ims in enumerate(rows):
        for i, im in enumerate(ims):
            c.paste(im, (tw * i, th * r))
    c.save(out)
    print(f"{len(rows)} window(s) -> {out}")


if __name__ == "__main__":
    config.main_guard(_cli)
