# BIBLIOTHEK (what-if): Schritt 5 des Ausschnitt-Renders. Kopie aus Projekt What If/blender, Bildbereich per FR=a-b.
# Setzt nur die Render-Border (3 px eingerückt, 5-px-Box-Weichzeichnung der Kante) in Kopien der Vollrender-Bilder;
# druckt je Bild Median-Abweichung und Zahl geänderter Pixel (>8/255) zur Kontrolle (L0227: unveränderte Pixel < 2/255).
"""Setzt die Ausschnitt-Renders (out_patch/p_####.png) in Kopien der Originalbilder (out/b_####.png -> out_mod/)."""
import json, os, shutil, numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter
D = os.path.dirname(os.path.abspath(__file__)); B = json.load(open(D + "/borders.json"))
os.makedirs(D + "/out_mod", exist_ok=True)
F0, F1 = map(int, os.environ.get("FR", "15-104").split("-"))
for f in range(F0, F1 + 1):
    src = f"{D}/out/b_{f:04d}.png"; dst = f"{D}/out_mod/b_{f:04d}.png"
    p = f"{D}/out_patch/p_{f:04d}.png"
    if str(f) not in B or not os.path.exists(p): shutil.copyfile(src, dst); continue
    o = np.asarray(Image.open(src).convert("RGB"), np.float32); n = np.asarray(Image.open(p).convert("RGB"), np.float32)
    x0, y1b, x1, y0b = B[str(f)]; X0, X1 = int(x0 * 1920) + 3, int(x1 * 1920) - 3; Y0, Y1 = int((1 - y0b) * 1080) + 3, int((1 - y1b) * 1080) - 3
    m = np.zeros((1080, 1920), np.float32); m[Y0:Y1, X0:X1] = 1; m = uniform_filter(m, 5)[..., None]
    out = o * (1 - m) + n * m
    d = np.abs(n - o).max(2)[Y0:Y1, X0:X1]
    print(f, "Ausschnitt", X1 - X0, "x", Y1 - Y0, "Median-Abw.", round(float(np.median(d)), 2), "geändert >8:", int((d > 8).sum()))
    Image.fromarray(np.clip(out + .5, 0, 255).astype(np.uint8)).save(dst)
