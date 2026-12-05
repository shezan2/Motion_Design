"""Finishing pass for the Outtakes film (v2): grade, bloom, flash frames, impact shake, whiteout, grain, CTA.

Reads Blender's 16-bit PNG frames (any scale; upscaled with Lanczos), writes H.264 via ffmpeg, or single stills.
All timings come from ../timeline.json (flash, shake, whiteout, cta).

  python3 comp.py --format portrait --frames DIR --out film.mp4 [--audio mix.wav] [--range A-B] [--crf 16]
  python3 comp.py --format portrait --still IN.png --frame N --out OUT.png
"""
import argparse
import json
import math
import os
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
TL = json.load(open(os.path.join(HERE, "..", "timeline.json")))
FONTS = os.path.join(HERE, "..", "brand", "fonts")
BODY = os.path.join(FONTS, "Archivo-SemiBold.ttf")
GREEN = (148, 255, 131)  # site accent #94FF83


def clamp01(x):
    return min(max(x, 0.0), 1.0)


def out_cubic(u):
    u = clamp01(u)
    return 1 - (1 - u) ** 3


# ------------------------------------------------------------------------------------------------ grade
def grade(x, W, H):
    """x: float32 sRGB 0..1 from Blender (Standard view) -> graded sRGB 0..1."""
    lum = x @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    # bloom: highlights spread at three radii (flood heads, flashes, the badge rim, white type edges)
    hi = np.clip((lum - 0.86) / 0.14, 0, 1)[..., None] * x
    small = cv2.resize(hi, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    bloom = np.zeros_like(small)
    for sig, w in ((2.0, 0.34), (8, 0.26), (24, 0.22)):
        bloom += w * cv2.GaussianBlur(small, (0, 0), sig)
    x = x + cv2.resize(bloom, (W, H), interpolation=cv2.INTER_LINEAR) * np.array([0.95, 1.0, 1.03], np.float32)
    # contrast: firm S-curve, shoulder roll-off, blacks resting on a deep tint (never #000)
    x = np.clip(x, 0, None)
    x = x / (1 + 0.12 * x) * 1.12
    x = np.clip(0.5 + (x - 0.5) * 1.12, 0, None)
    toe = np.array([0x07, 0x0a, 0x0c], np.float32) / 255.0
    x = toe + np.clip(x, 0, 1) * (1 - toe)
    l2 = (x @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    x = x + (1 - l2) * np.array([-0.003, 0.001, 0.008], np.float32) + l2 * np.array([0.006, 0.002, -0.006], np.float32)
    x = l2 + (x - l2) * 1.06
    yy, xx = np.ogrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 * (W / max(W, H)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2 * (H / max(W, H)) ** 2)
    vig = 1 - 0.28 * np.clip((r - 0.5) / 0.7, 0, 1) ** 1.7
    return np.clip(x * vig[..., None].astype(np.float32), 0, 1)


def grain(x, f, H, W, amt=0.02):
    rng = np.random.default_rng(1000 + f)
    n = rng.standard_normal((H // 2, W // 2), dtype=np.float32)
    n = cv2.resize(n, (W, H), interpolation=cv2.INTER_LINEAR)
    l = (x @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    return np.clip(x + n[..., None] * amt * (1 - 0.6 * l), 0, 1)


# ------------------------------------------------------------------------------------------------ impacts
def shake_offset(f):
    dx = dy = 0.0
    for t0, k in TL.get("shake", []):
        u = f - t0
        if 0 <= u < 10:
            a = k * 14.0 * math.exp(-u / 3.0)
            rng = np.random.default_rng(int(t0 * 31 + u))
            dx += a * rng.uniform(-1, 1)
            dy += a * rng.uniform(-1, 1)
    return dx, dy


def apply_shake(x, f, W, H):
    dx, dy = shake_offset(f)
    if abs(dx) < 0.05 and abs(dy) < 0.05:
        return x
    s = 1.025
    M = np.float32([[s, 0, (1 - s) * W / 2 + dx], [0, s, (1 - s) * H / 2 + dy]])
    y = cv2.warpAffine(x, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    # a touch of channel split on the hit
    amp = min(1.0, math.hypot(dx, dy) / 10.0)
    if amp > 0.1:
        sh = int(round(3 * amp))
        y[..., 0] = np.roll(y[..., 0], sh, axis=1)
        y[..., 2] = np.roll(y[..., 2], -sh, axis=1)
    return y


def flash_level(f):
    v = 0.0
    for t0, k, n in TL.get("flash", []):
        if n and 0 <= f - t0 < n:
            v = max(v, k * (1 - (f - t0) / float(n)) ** 1.6)
    return v


def whiteout(f):
    a, b = TL["whiteout"]
    if a <= f < b:
        u = (f - a) / float(b - a - 1)
        return clamp01(u) ** 2.2
    return 0.0


# ------------------------------------------------------------------------------------------------ CTA
class CTA:
    def __init__(self, P, W, H):
        self.P, self.W, self.H = P, W, H
        self.size = 54 if P else 46
        self.cy = 1440 if P else 905   # portrait: above the bottom 380 px Reels/TikTok UI zone
        self.font = ImageFont.truetype(BODY, self.size)
        a, b = TL["cta"]["parts"]
        w0, w1 = self.font.getlength(a), self.font.getlength(b)
        x0 = W / 2 - (w0 + w1) / 2
        lay = Image.new("RGBA", (W, int(self.size * 2.4)), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        d.text((x0, self.size * 0.5), a, font=self.font, fill=(236, 238, 240, 255))
        d.text((x0 + w0, self.size * 0.5), b, font=self.font, fill=GREEN + (255,))
        self.lay = np.asarray(lay).astype(np.float32) / 255.0
        sl = Image.new("L", lay.size, 0)
        ImageDraw.Draw(sl).text((x0, self.size * 0.5), a + b, font=self.font, fill=255, stroke_width=int(self.size * 0.3), stroke_fill=255)
        self.sh = np.asarray(sl.filter(ImageFilter.GaussianBlur(self.size * 0.45))).astype(np.float32) / 255.0 * 0.7

    def apply(self, x, f):
        t0 = TL["cta"]["in"]
        if f < t0:
            return x
        u = out_cubic((f - t0) / 14.0)
        dy = int(round((1 - u) * 16))
        y0 = int(self.cy - self.size * 1.2) + dy
        h = self.lay.shape[0]
        reg = x[y0:y0 + h]
        s = self.sh[..., None] * u
        reg = reg * (1 - s) + np.array([0.01, 0.015, 0.02], np.float32) * s
        a = self.lay[..., 3:4] * u
        reg = reg * (1 - a) + self.lay[..., :3] * a
        x[y0:y0 + h] = reg
        return x


# ------------------------------------------------------------------------------------------------ io
def load(path, W, H):
    im = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if im is None:
        raise FileNotFoundError(path)
    im = cv2.cvtColor(im, cv2.COLOR_BGR2RGB).astype(np.float32)
    im /= 65535.0 if im.max() > 255.5 else 255.0
    if im.shape[1] != W or im.shape[0] != H:
        im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4)
    return im


def process(path, f, cta, W, H):
    x = load(path, W, H)
    x = grade(x, W, H)
    x = apply_shake(x, f, W, H)
    fl = flash_level(f)
    if fl > 0:
        x = x + (1 - x) * fl
    wo = whiteout(f)
    if wo > 0:
        x = x + (np.array([0.97, 0.985, 1.0], np.float32) - x) * wo
    x = cta.apply(x, f)
    x = grain(x, f, H, W)
    x = x * 255.0 + np.random.default_rng(f).uniform(-0.5, 0.5, x.shape).astype(np.float32)
    return np.clip(x, 0, 255).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--format", default="portrait")
    ap.add_argument("--frames")
    ap.add_argument("--still")
    ap.add_argument("--frame", type=int)
    ap.add_argument("--out", required=True)
    ap.add_argument("--audio")
    ap.add_argument("--range", default=None)
    ap.add_argument("--crf", default="16")
    ap.add_argument("--size", default=None, help="override output size WxH (previews)")
    a = ap.parse_args()
    P = a.format == "portrait"
    W, H = (1080, 1920) if P else (1920, 1080)
    cta = CTA(P, W, H)
    if a.still:
        Image.fromarray(process(a.still, a.frame, cta, W, H)).save(a.out)
        return
    r0, r1 = (0, TL["frames"] - 1) if not a.range else map(int, a.range.split("-"))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(TL["fps"]), "-i", "-"]
    if a.audio:
        cmd += ["-ss", str(r0 / TL["fps"]), "-i", a.audio]
    vf = ["-vf", f"scale={a.size.replace('x', ':')}:flags=lanczos"] if a.size else []
    cmd += vf + ["-c:v", "libx264", "-preset", "slow", "-crf", a.crf, "-maxrate", "20M", "-bufsize", "40M", "-pix_fmt", "yuv420p",
                 "-profile:v", "high", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart"]
    if a.audio:
        cmd += ["-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-shortest"]
    cmd += [a.out]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(r0, r1 + 1):
        pr.stdin.write(process(os.path.join(a.frames, f"f_{f:04d}.png"), f, cta, W, H).tobytes())
        if f % 100 == 0:
            print("comp", f, flush=True)
    pr.stdin.close()
    pr.wait()
    print("wrote", a.out)


if __name__ == "__main__":
    main()
