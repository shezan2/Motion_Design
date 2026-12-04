"""Finishing pass for the Outtakes 3D film: grade, bloom, vignette, grain and the type, per frame.

Reads Blender's 16-bit PNG frames, writes graded RGB frames to ffmpeg (or single stills for look checks).
Type uses the live site's faces: Barlow Condensed Black Italic (display) and Archivo (body). Timing: ../timeline.json.

  python3 comp.py --format portrait --frames DIR --out film.mp4 [--audio sfx.wav]
  python3 comp.py --format portrait --still IN.png --frame N --out OUT.png
"""
import argparse
import json
import math
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
TL = json.load(open(os.path.join(HERE, "..", "timeline.json")))
FONTS = os.path.join(HERE, "..", "brand", "fonts")
DISPLAY = os.path.join(FONTS, "BarlowCondensed-BlackItalic.ttf")
BODY = os.path.join(FONTS, "Archivo-Medium.ttf")
GREEN = (148, 255, 131)  # site accent #94FF83
WHITE = (255, 255, 255)


# ------------------------------------------------------------------------------------------------ eases
def bez(p1x, p1y, p2x, p2y):
    def f(u):
        u = min(max(u, 0.0), 1.0)
        lo, hi = 0.0, 1.0
        for _ in range(30):
            s = (lo + hi) / 2
            x = 3 * (1 - s) ** 2 * s * p1x + 3 * (1 - s) * s ** 2 * p2x + s ** 3
            lo, hi = (s, hi) if x < u else (lo, s)
        s = (lo + hi) / 2
        return 3 * (1 - s) ** 2 * s * p1y + 3 * (1 - s) * s ** 2 * p2y + s ** 3
    return f


softLand = bez(0.28, 1.00, 0.72, 0.93)
accelExit = bez(0.40, 0.00, 0.67, 0.16)
glide = bez(0.40, 0.67, 0.76, 1.00)


def prog(f, a, b, ease):
    return ease(min(max((f - a) / float(b - a), 0.0), 1.0))


# ------------------------------------------------------------------------------------------------ grade
def grade(img, f, W, H):
    """img: float32 linear-ish sRGB 0..1 (Blender Standard output) -> graded float sRGB 0..1"""
    x = img
    # bloom: highlights spread at three radii (the floodlights, the badge glow, the flash)
    lum = x @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    hi = np.clip((lum - 0.93) / 0.07, 0, 1)[..., None] * x
    small = cv2.resize(hi, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    bloom = np.zeros_like(small)
    for sig, w in ((2.5, 0.45), (9, 0.32), (26, 0.26)):
        bloom += w * cv2.GaussianBlur(small, (0, 0), sig)
    bloom = cv2.resize(bloom, (W, H), interpolation=cv2.INTER_LINEAR)
    x = x + bloom * np.array([0.92, 0.97, 1.05], np.float32)
    # contrast: a gentle filmic S around the mids, blacks resting on a tinted night (#0b1013), highlights rolled off
    x = np.clip(x, 0, None)
    x = x / (1 + 0.18 * x)  # soft shoulder
    x = x / (1 / (1 + 0.18))
    s = 1.16
    x = np.clip(0.5 + (x - 0.5) * s, 0, None) * 0.98
    toe = np.array([0x0b, 0x10, 0x13], np.float32) / 255.0
    x = toe + x * (1 - toe)
    # split tone: cool shadows, faintly warm highlights
    l2 = (x @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    x = x + (1 - l2) * np.array([-0.004, 0.002, 0.012], np.float32) * 1.0 + l2 * np.array([0.010, 0.004, -0.010], np.float32)
    # saturation
    x = l2 + (x - l2) * 1.08
    # vignette
    yy, xx = np.ogrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 * (W / max(W, H)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2 * (H / max(W, H)) ** 2)
    vig = 1 - 0.32 * np.clip((r - 0.45) / 0.75, 0, 1) ** 1.6
    x = x * vig[..., None].astype(np.float32)
    return np.clip(x, 0, 1)


def grain(x, f, H, W):
    rng = np.random.default_rng(1000 + f)
    n = rng.standard_normal((H // 2, W // 2), dtype=np.float32)
    n = cv2.resize(n, (W, H), interpolation=cv2.INTER_LINEAR)
    l = (x @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    amt = 0.016 * (1 - 0.6 * l)  # grain lives in the mids and shadows
    return np.clip(x + n[..., None] * amt, 0, 1)


# ------------------------------------------------------------------------------------------------ type
class Type:
    def __init__(self, portrait, W, H):
        self.P, self.W, self.H = portrait, W, H
        self.cache = {}

    def font(self, path, size):
        k = (path, size)
        if k not in self.cache:
            self.cache[k] = ImageFont.truetype(path, size)
        return self.cache[k]

    def fit(self, lines, maxw, maxsize):
        size = maxsize
        while size > 20:
            ft = self.font(DISPLAY, size)
            if max(ft.getlength(l) for l in lines) <= maxw:
                return size
            size -= 2
        return size

    def line_layer(self, text, size, color, font=DISPLAY):
        ft = self.font(font, size)
        l, t, r, b = ft.getbbox(text)
        pad = int(size * 0.35)
        im = Image.new("RGBA", (r - l + 2 * pad, int(size * 1.25) + 2 * pad), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.text((pad - l, pad), text, font=ft, fill=color + (255,))
        return im, pad

    def statement(self, canvas, shadow, lines, f, t_in, t_out, cy, maxw, maxsize, line_gap=0.98, cx=None):
        size = self.fit(lines, maxw, maxsize)
        lh = int(size * line_gap)
        n = len(lines)
        top = cy - lh * n / 2
        for i, text in enumerate(lines):
            col = WHITE if i < n - 1 or n == 1 else GREEN
            a = t_in + i * 8
            u = prog(f, a, a + 15, softLand)
            if f < a:
                continue
            ex = 0.0
            if t_out is not None:
                e0 = t_out + i * 2
                ex = prog(f, e0, e0 + 10, accelExit)
                if ex >= 1:
                    continue
            im, pad = self.line_layer(text, size, col)
            drift = -0.35 * max(f - a, 0)  # living hold
            y_line = top + i * lh
            dy = (1 - u) * size * 0.55 + drift - ex * size * 0.7
            x = int((cx if cx else self.W / 2) - im.width / 2)
            # masked rise: the line is clipped to its own slot (rises from under a line)
            slot = Image.new("RGBA", im.size, (0, 0, 0, 0))
            off = int(round(dy))
            slot.paste(im, (0, off), im) if abs(off) < im.height else None
            m = Image.new("L", im.size, 0)
            ImageDraw.Draw(m).rectangle([0, pad - int(size * 0.12), im.width, pad + int(size * 1.08)], fill=255)
            alpha = np.array(slot.split()[3], np.float32) * (np.array(m, np.float32) / 255.0)
            alpha *= min(1.0, u * 1.6) * (1 - ex)
            slot.putalpha(Image.fromarray(alpha.astype(np.uint8)))
            pos = (x, int(y_line - pad))
            canvas.alpha_composite(slot, pos)
            shadow.alpha_composite(slot, pos)

    def cta(self, canvas, shadow, parts, f, t_in, cy, size):
        u = prog(f, t_in, t_in + 14, softLand)
        if f < t_in:
            return
        ft = self.font(BODY, size)
        w0 = ft.getlength(parts[0]); w1 = ft.getlength(parts[1])
        x0 = self.W / 2 - (w0 + w1) / 2
        lay = Image.new("RGBA", (self.W, int(size * 2.2)), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        d.text((x0, size * 0.4), parts[0], font=ft, fill=(236, 238, 240, 255))
        d.text((x0 + w0, size * 0.4), parts[1], font=ft, fill=GREEN + (255,))
        a = np.array(lay.split()[3], np.float32) * u
        lay.putalpha(Image.fromarray(a.astype(np.uint8)))
        y = int(cy - size * 1.1 + (1 - u) * 18)
        canvas.alpha_composite(lay, (0, y))
        # thin body copy needs a denser halo than the display type: shadow drawn with a wide stroke
        sl = Image.new("RGBA", lay.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(sl)
        sw = max(2, int(size * 0.28))
        sd.text((x0, size * 0.4), parts[0] + parts[1], font=ft, fill=(0, 0, 0, 255), stroke_width=sw, stroke_fill=(0, 0, 0, 255))
        sa = np.array(sl.split()[3], np.float32) * u
        sl.putalpha(Image.fromarray(sa.astype(np.uint8)))
        shadow.alpha_composite(sl, (0, y))

    def render(self, f):
        W, H, P = self.W, self.H, self.P
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for item in TL["text"]:
            if "lines" in item:
                lines = item["lines"]
                if not P and len(lines) == 2 and len(" ".join(lines)) <= 22:
                    pass
                if P:
                    cy = {"upper": 470, "lower": 1290}[item["slot"]]
                    maxw, maxsize = 900, 210
                    if item["slot"] == "lower":
                        maxsize = 150
                else:
                    cy = {"upper": 250, "lower": 790}[item["slot"]]
                    maxw, maxsize = 1250, 150
                    if item["slot"] == "lower":
                        lines = [" ".join(lines)]
                        maxsize = 118
                cx = item.get("land_x") if not P else None
                if cx:
                    maxw = 820
                self.statement(canvas, shadow, lines, f, item["in"], item["out"], cy, maxw, maxsize, cx=cx)
            else:
                if P:
                    self.cta(canvas, shadow, item["cta"], f, item["in"], 1440, 54)  # above the bottom 380 px Reels/TikTok UI zone
                else:
                    self.cta(canvas, shadow, item["cta"], f, item["in"], 905, 46)
        # soft dark halo under the type so it reads over light (never a box)
        sh = shadow.split()[3].filter(ImageFilter.GaussianBlur(28 if P else 22))
        sh = Image.fromarray((np.array(sh, np.float32) * 0.66).astype(np.uint8))
        return canvas, sh


def composite(rgb01, typ, f):
    canvas, sh = typ.render(f)
    x = rgb01
    s = np.array(sh, np.float32)[..., None] / 255.0
    x = x * (1 - s) + np.array([4, 6, 8], np.float32) / 255.0 * s
    c = np.array(canvas, np.float32) / 255.0
    a = c[..., 3:4]
    return x * (1 - a) + c[..., :3] * a


def load(path, W, H):
    im = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if im is None:
        raise FileNotFoundError(path)
    im = cv2.cvtColor(im, cv2.COLOR_BGR2RGB).astype(np.float32)
    im /= 65535.0 if im.max() > 255.5 else 255.0
    if im.shape[1] != W or im.shape[0] != H:
        im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4)
    return im


def process(path, f, typ, W, H):
    x = load(path, W, H)
    x = grade(x, f, W, H)
    x = composite(x, typ, f)
    x = grain(x, f, H, W)
    # dither to 8 bit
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
    a = ap.parse_args()
    P = a.format == "portrait"
    W, H = (1080, 1920) if P else (1920, 1080)
    typ = Type(P, W, H)
    if a.still:
        out = process(a.still, a.frame, typ, W, H)
        Image.fromarray(out).save(a.out)
        return
    r0, r1 = (0, TL["frames"] - 1) if not a.range else map(int, a.range.split("-"))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(TL["fps"]),
           "-i", "-"]
    if a.audio:
        cmd += ["-ss", str(r0 / TL["fps"]), "-i", a.audio]
    cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", a.crf, "-maxrate", "20M", "-bufsize", "40M", "-pix_fmt", "yuv420p", "-profile:v", "high",
            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart"]
    if a.audio:
        cmd += ["-c:a", "aac", "-b:a", "320k", "-shortest"]
    cmd += [a.out]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(r0, r1 + 1):
        path = os.path.join(a.frames, f"f_{f:04d}.png")
        pr.stdin.write(process(path, f, typ, W, H).tobytes())
        if f % 50 == 0:
            print("comp", f, flush=True)
    pr.stdin.close()
    pr.wait()
    print("wrote", a.out)


if __name__ == "__main__":
    main()
