"""BIBLIOTHEK (what-if): Schritt 3 des Ausschnitt-Renders – aus den Masken-Renders (25 %, 1 Sample, grüne Maske auf dem
Bildschirm) je Bild eine Render-Border für Blender (borders.json).
REKONSTRUIERT aus dem Session-Protokoll vom 26.11. (letzte, benutzte Fassung; im Projektordner liegt nur das Ergebnis
borders.json). Tracking statt reiner Bounding-Box: Firefly-Rauschen erzeugt einzelne grüne Pixel; es werden nur
Komponenten nahe der zuletzt gefundenen Position je Ziel behalten (car = Cursor, mas = Maskottchen ab Bild 48).
BRAUCHT: numpy, scipy, Pillow.   Aufruf: python3 mask_to_borders.py out_mask borders.json 36 102
"""
import sys, json, numpy as np
from PIL import Image
from scipy.ndimage import label

MD, OUTJ, F0, F1 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
TRACK = {'car': (190, 217), 'mas': (271, 125)}        # Startpositionen der Ziele im 480x270-Maskenbild (Projektwerte)
START = {'mas': 48}                                    # Ziel erst ab diesem Bild suchen
W, H, MG, NEAR = 480, 270, 6, 60
B, rows = {}, []
for f in range(F0, F1 + 1):
    a = np.asarray(Image.open(f'{MD}/m_{f:04d}.png').convert('RGB')).astype(int)
    m = (a[..., 1] > 60) & (a[..., 1] - a[..., 0] > 35) & (a[..., 1] - a[..., 2] > 35)
    lab, k = label(m); comps = []
    for i in range(1, k + 1):
        ys, xs = np.where(lab == i)
        if len(xs) >= 3: comps.append((xs, ys, xs.mean(), ys.mean()))
    keep = []
    for key, (px, py) in list(TRACK.items()):
        if f < START.get(key, -1): continue
        near = [c for c in comps if abs(c[2] - px) < NEAR and abs(c[3] - py) < NEAR]
        if near:
            c = max(near, key=lambda c: len(c[0])); keep.append(c); TRACK[key] = (c[2], c[3])
            keep += [d for d in near if d is not c]
    if not keep: continue
    xs = np.concatenate([c[0] for c in keep]); ys = np.concatenate([c[1] for c in keep])
    x0, x1 = max(0, xs.min() - MG), min(W, xs.max() + 1 + MG); y0, y1 = max(0, ys.min() - MG), min(H, ys.max() + 1 + MG)
    B[str(f)] = [x0 / W, 1 - y1 / H, x1 / W, 1 - y0 / H]          # Blender-Border: y von unten
    rows.append(f'{f}:{x0},{y0}-{x1},{y1}')
json.dump(B, open(OUTJ, 'w')); print(' '.join(rows)); print(len(B), 'Bilder, mittlere Fläche', np.mean([(b[2] - b[0]) * (b[3] - b[1]) for b in B.values()]).round(3))
