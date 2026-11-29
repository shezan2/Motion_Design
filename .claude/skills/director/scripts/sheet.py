#!/usr/bin/env python3
"""Contact sheet with timestamps.

  python3 sheet.py <video> <t0> <t1> <step> <out.png> [tile_width] [--cols 10] [--force]

One tile every <step> seconds from t0 to t1, timestamp burned into each tile. The tile height follows the
video's real (rotation-corrected) aspect ratio. Label font: Helvetica/Arial/DejaVu if found, else PIL's built-in font.
"""
import argparse, io, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402
from config import DirectorError  # noqa: E402

LABEL_FONTS = ["Helvetica", "Arial", "DejaVuSans", "LiberationSans-Regular", "Segoe UI", "Inter"]


def grab(src, t, w, h):
    r = subprocess.run(config.ffmpeg_cmd("-ss", f"{t:.3f}", "-i", str(src), "-frames:v", "1", "-vf", f"scale={w}:{h}",
                                         "-f", "image2pipe", "-vcodec", "png", "-"), capture_output=True)
    if r.returncode != 0 or not r.stdout:
        return None
    from PIL import Image
    return Image.open(io.BytesIO(r.stdout)).convert("RGB")


def _cli():
    ap = argparse.ArgumentParser(description="Contact sheet with timestamps.")
    ap.add_argument("video"); ap.add_argument("t0", type=float); ap.add_argument("t1", type=float); ap.add_argument("step", type=float)
    ap.add_argument("out"); ap.add_argument("width", type=int, nargs="?", default=180, help="tile width in px (default 180)")
    ap.add_argument("--cols", type=int, default=10); ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    if a.step <= 0 or a.t1 < a.t0 or a.t0 < 0:
        raise DirectorError("need 0 <= t0 <= t1 and step > 0")
    if not 16 <= a.width <= 4000 or a.cols < 1:
        raise DirectorError("tile width must be 16..4000 px, cols >= 1")
    n = int((a.t1 - a.t0) / a.step + 1e-6) + 1
    if n > 400:
        raise DirectorError(f"{n} tiles is too many: raise the step")
    vw, vh, dur = config.video_size(a.video)
    out = config.out_path(a.out, force=a.force)
    from PIL import Image, ImageDraw
    w = a.width - a.width % 2; h = max(2, int(round(w * vh / vw / 2)) * 2)
    font, _ = config.load_font(LABEL_FONTS, max(10, w // 10))
    ims = []
    for k in range(n):
        t = a.t0 + k * a.step
        im = grab(a.video, min(t, max(0, dur - 0.04)) if dur else t, w, h)
        if im is None:
            im = Image.new("RGB", (w, h), (40, 0, 0)); ImageDraw.Draw(im).text((4, h // 2), "no frame", fill="white", font=font)
        d = ImageDraw.Draw(im); lab = f"{t:.2f}"
        bw = int(d.textlength(lab, font=font)) + 8
        d.rectangle((0, 0, bw, max(14, w // 10) + 6), fill="black"); d.text((4, 2), lab, fill="yellow", font=font)
        ims.append(im)
    if all(im.getpixel((w // 2, h // 2)) == (40, 0, 0) for im in ims):
        raise DirectorError(f"no frame could be decoded from {a.video} between {a.t0} and {a.t1} s (duration {dur:.2f} s)")
    cols = min(a.cols, len(ims)); rows = -(-len(ims) // cols)
    c = Image.new("RGB", (cols * w, rows * h))
    for i, im in enumerate(ims):
        c.paste(im, ((i % cols) * w, (i // cols) * h))
    c.save(out)
    print(f"{len(ims)} tiles {w}x{h} -> {out}")


if __name__ == "__main__":
    config.main_guard(_cli)
