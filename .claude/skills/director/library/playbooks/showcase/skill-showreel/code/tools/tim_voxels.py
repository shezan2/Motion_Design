# Bibliotheks-Kopie aus Skill Showreel (Stand 27.10.2026), Playbook playbooks/showcase/skill-showreel.
# Braucht: Pillow, numpy, ein EIGENES Pixel-Sprite unter remotion/public/tim_pixel.png. c (Zellgroesse 32,4 px) und o (Rand 15,8 px) passen nur auf Nutzer-Sprite: fuer ein anderes Sprite neu messen.
# Pfade: aus dem Projektordner starten oder SHOWREEL_PROJ=/pfad/zum/projekt setzen.
"""Pixel-Nutzer (remotion/public/tim_pixel.png, 32,4 px pro Pixel) → Raster 40×59 → remotion/src/scenes/timVoxels.ts
Jede deckende Zelle wird ein Wuerfel; Tiefe nach hinten = Abstand zum Rand (Kissenform), Front bleibt flach."""
import os as _os; _os.chdir(_os.environ.get('SHOWREEL_PROJ', '.'))
from PIL import Image
import numpy as np
from collections import deque
im = np.array(Image.open('remotion/public/tim_pixel.png')).astype(int)
H, W = im.shape[:2]; c, o = 32.4, 15.8
xs = (o + c / 2 + np.arange(int((W - o) / c)) * c).astype(int); ys = (o + c / 2 + np.arange(int((H - o) / c)) * c).astype(int)
xs = xs[xs < W]; ys = ys[ys < H]
g = im[ys][:, xs]; op = g[..., 3] > 128
h, w = op.shape
d = np.full(op.shape, 99); q = deque()
for y in range(h):
    for x in range(w):
        if not op[y, x]: d[y, x] = 0; q.append((y, x))
        elif x in (0, w - 1) or y in (0, h - 1): d[y, x] = 1; q.append((y, x))
while q:
    y, x = q.popleft()
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        yy, xx = y + dy, x + dx
        if 0 <= yy < h and 0 <= xx < w and d[yy, xx] > d[y, x] + 1: d[yy, xx] = d[y, x] + 1; q.append((yy, xx))
cells = [f"{x},{y},{min(int(d[y, x]), 5)},{g[y, x, 0]:02x}{g[y, x, 1]:02x}{g[y, x, 2]:02x}" for y in range(h) for x in range(w) if op[y, x]]
open('remotion/src/scenes/timVoxels.ts', 'w').write(
    f"// erzeugt von tools/tim_voxels.py — x,y,tiefe,farbe pro deckendem Pixel ({len(cells)} Zellen)\n"
    f"export const TIM_W = {w}, TIM_H = {h};\nexport const TIM_CELLS = '{';'.join(cells)}';\n")
print(w, h, len(cells))
