# BIBLIOTHEK (what-if): Schritt 1 des Ausschnitt-Renders = BEISPIEL. Ändert NUR die Bildschirm-Textur der fertigen Fahrt
# (seq2 -> seq2_mod) und schreibt dazu eine grüne Maske (seq2_mask) überall, wo sich etwas ändert. Der Inhalt hier
# (Claude-Maskottchen-Sprites + Cursor im Claude-Fenster) ist projektgebunden und NICHT teilbar; das Muster
# (gleiche Fenster-Transformation wie die Previz, Maske mit 6 px Rand) ist der Baustein. BRAUCHT: numpy, Pillow.
"""Nutzer 26.11.: Claude-Männchen holt kurz einen Laptop raus und tippt + blinkender Cursor im Eingabefeld (wie in seiner Aufnahme).
Ändert NUR die Bildschirm-Textur (seq2 -> seq2_mod, gleiche Geometrie wie mac.js) und eine Maske (seq2_mask) für den Ausschnitt-Render.
Sprites: assets/mascot_laptop/m0935..m1093 (Aufnahme 60 fps, Ausschnitt ab (1880,730), liegt bei uns auf (1884,724) in 1x)."""
import numpy as np, os, math
from PIL import Image
R = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(R)
SRC, DST, MSK = R + "/seq2", R + "/seq2_mod", R + "/seq2_mask"
for d in (DST, MSK): os.makedirs(d, exist_ok=True)
FPS, kk = 30, 3024 / 2000
clamp = lambda x, a=0, b=1: max(a, min(b, x)); P = lambda t, a, d: clamp((t - a) / d)
eio = lambda u: (lambda u: 4 * u ** 3 if u < .5 else 1 - (-2 * u + 2) ** 3 / 2)(clamp(u))
WIN = [v * kk for v in (160, 52, 1745, 1200)]; wcx, wcy = (WIN[0] + WIN[2]) / 2, (WIN[1] + WIN[3]) / 2
K = np.array([1.034, 1.165, 1.21])                                     # Farbe der Bildschirmaufnahme -> unsere Textur (Hintergrund 22->25, Orange gemessen)
T0 = 1.55                                                               # Männchen startet, sobald das Fenster nach vorne kommt
def rec_frame(t):
    u = t - T0
    if u < 0: return None
    r = 935 + u * 60 * 1.4                                              # Umdrehen + Laptop rausholen 1,4x schneller (kleines Extra)
    if r < 974: return int(r)
    return 974 + int(((u - 39 / 84) * 60) % 75)                         # Tipp-Schleife (3 Posen à 5 Bilder) in Originaltempo
def sprite(i):
    a = np.asarray(Image.open(f"{ROOT}/assets/mascot_laptop/m{i:04d}.png").convert("RGB"), np.float32)[:86]
    return np.clip(25 + (a - 22) * K, 0, 255)
def blink(t):                                                           # wie in der Aufnahme an/aus ~0,3 s; ab 1,97 s tippen = Strich steht
    return t >= 1.72 or ((t - 1.16) % .56) < .30
def win_xf(t):
    sel = eio(P(t, 1.50, .34)); s = .80 + .20 * sel; oy = 70 * (1 - sel)
    return s, oy, eio(P(t, 1.16, .32))
def place(tex, msk, patch, x1, y1, t):
    """patch (1x-Pixel, linke obere Ecke x1,y1 im Fenster-System) mit Fenster-Transformation in die 2x-Textur legen"""
    s, oy, mc = win_xf(t)
    h, w = patch.shape[:2]; X0 = (wcx + (x1 - wcx) * s) * 2; Y0 = (wcy + oy + (y1 - wcy) * s) * 2; sc = 2 * s
    W2, H2 = max(1, round(w * sc)), max(1, round(h * sc))
    im = Image.fromarray(patch.astype(np.uint8)).resize((W2, H2), Image.NEAREST if abs(sc - 2) < 1e-3 else Image.BILINEAR)
    xi, yi = int(round(X0)), int(round(Y0)); p = np.asarray(im, np.float32)
    if h > 50:                                                          # Sprite: Reste des stehenden Männchens (Füße unter dem Ausschnitt) entfernen
        e = tex[yi:yi + H2 + int(8 * sc), xi:xi + W2]; o = (e[..., 0] - e[..., 2] > 8); e[o] = e[o] * (1 - mc) + 25 * mc
    tex[yi:yi + H2, xi:xi + W2] = tex[yi:yi + H2, xi:xi + W2] * (1 - mc) + p * mc
    msk[max(0, yi - 6):yi + H2 + int(8 * sc) + 6, max(0, xi - 6):xi + W2 + 6] = (0, 255, 0)
changed = []
for n in range(135):
    t = n / FPS; f = n + 1; src = f"{SRC}/s{f:04d}.png"; dst = f"{DST}/s{f:04d}.png"; mk = f"{MSK}/s{f:04d}.png"
    rf = rec_frame(t); car = 1.16 <= t < 1.97
    if rf is None and not car:
        if not os.path.exists(dst): os.link(src, dst)
        if not os.path.exists(mk): Image.new("RGB", (6048, 3928), 0).save(mk)
        continue
    tex = np.asarray(Image.open(src).convert("RGB"), np.float32).copy(); msk = np.zeros_like(tex)
    if rf is not None and rf <= 1093: place(tex, msk, sprite(rf), 1884, 724, t)
    if car and blink(t):
        x, y = 688 * kk, 1120 * kk; c = np.full((38, 3, 3), 236, np.float32)
        place(tex, msk, c, x + 3, y - 19, t)
    if os.path.exists(dst): os.remove(dst)
    Image.fromarray(tex.astype(np.uint8)).save(dst); Image.fromarray(msk.astype(np.uint8)).save(mk); changed.append(f)
print("geändert:", changed[0], "-", changed[-1], len(changed))
