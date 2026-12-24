# Draws the dense report page the lighthouse beam reads. All figures are abstract marks: no real data, no fake claims.
from PIL import Image, ImageDraw
import numpy as np, sys
R = np.random.default_rng(7); W, H = 2400, 1500
INK, MID, PALE, CLAY, BLUE, GREEN = '#2b2a27', '#8d8a80', '#d6d2c4', '#D97757', '#6A9BCC', '#788C5D'
im = Image.new('RGB', (W, H), '#FAF9F5'); d = ImageDraw.Draw(im)
def words(x, y, w, h=9, col=MID):
    e = x + w
    while x < e - 20:
        k = int(R.integers(16, 70)); k = min(k, e - x); d.rounded_rectangle((x, y, x + k, y + h), 4, fill=col); x += k + 11
def para(x, y, w, n, gap=24):
    for i in range(n): words(x, y + i * gap, w if i < n - 1 else w * 0.6)
words(90, 80, 760, 26, INK); words(90, 128, 520, 14)
# top left: many-line chart
def axes(x, y, w, h):
    for i in range(7): d.line((x, y + h * i / 6, x + w, y + h * i / 6), fill=PALE, width=2)
    for i in range(25): d.line((x + w * i / 24, y + h, x + w * i / 24, y + h + 10), fill=MID, width=2)
    d.line((x, y, x, y + h, x + w, y + h), fill=INK, width=3)
axes(90, 200, 980, 400)
for k in range(9):
    v = np.cumsum(R.normal(0.01 * k, 0.09, 90)); v = 0.15 + 0.7 * (v - v.min()) / (np.ptp(v) + 1e-6) * (0.5 + 0.06 * k); c = [CLAY, BLUE, GREEN, MID, PALE][k % 5]
    d.line([(90 + 980 * i / 89, 600 - 400 * a) for i, a in enumerate(v)], fill=c, width=6 if k < 3 else 3, joint='curve')
# top middle: scatter
axes(1170, 200, 560, 400)
for i in range(420):
    x, y = R.beta(2, 2), 0; y = np.clip(0.75 * x + R.normal(0.1, 0.13), 0.02, 0.98); r = R.integers(3, 11); X, Y = 1170 + 560 * x, 600 - 400 * y; c = [CLAY, BLUE, GREEN, INK][R.integers(4)]
    d.ellipse((X - r, Y - r, X + r, Y + r), outline=c, width=3)
# top right: heat table
for i in range(12):
    for j in range(14):
        a = R.beta(1.4, 2.2); c = tuple(int(250 - a * (250 - q)) for q in (217, 119, 87)); d.rectangle((1830 + j * 35, 200 + i * 33, 1861 + j * 35, 229 + i * 33), fill=c)
# bottom band: left clear for the row of bars that stands up out of the page, only ticks and labels printed
axes(90, 760, 2220, 420)
for i in range(74): d.line((90 + 30 * i, 1180, 90 + 30 * i, 1196 if i % 5 else 1206), fill=INK, width=2)
for c in range(5): para(90 + c * 455, 1240, 400, 9)
words(90, 700, 640, 16, INK)
im.save(sys.argv[1])
