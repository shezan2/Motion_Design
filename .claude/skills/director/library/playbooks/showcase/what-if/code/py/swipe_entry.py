"""BIBLIOTHEK (what-if): Eingang eines Swipes nach rechts – die neue Szene schiebt sich von rechts rein.
Kopie von Projekt What If/eigen/whip_B.py (abgenommen v30, 26.11.). Geändert nur: Pfade/CUT/Bildbereich per Umgebungsvariable.
Der AUSGANG (Kamera reißt nach rechts) liegt in der 3D-Fahrt (html/mac.js pageCam: fx += 1400*PU*pw^3, yaw += 0,2*pw^3,
pw = P(t, cut-0,28, 0,28)), siehe PLAYBOOK.md und transitions/what-if-swipe-rechts-3d-zu-text.json.
BRAUCHT: numpy, scipy, Pillow.  WHIP_IN = Ordner mit den fertigen Bildern der neuen Szene (f###.png, 30 fps),
WHIP_OUT = Ausgabeordner, WHIP_CUT = Schnittbild (Default 102), WHIP_END = letztes Bild (Default 180), WHIP_AMP = Startversatz px (900).
"""
"""Version B: Swipe nach rechts aus der MacBook-Szene in Version A (ab 3,46 s).
Neue Szene schiebt sich von rechts rein (Offset klingt zweistufig ab), Bewegungsunschärfe horizontal.
Quelle der A-Bilder: frames_A, für Bilder in A2B_DIR (Nutzer 26.11.: „Not an editor" von rechts) diese."""
import numpy as np, math, os, sys
from PIL import Image
from scipy.ndimage import uniform_filter1d
D = os.environ.get('WHIP_OUT', 'out/frames_swipe/'); A = os.environ.get('WHIP_IN', 'out/frames_next/'); A2 = os.environ.get("A2B_DIR", "")
os.makedirs(D, exist_ok=True); D = os.path.join(D, ''); A = os.path.join(A, '')
CUT = int(os.environ.get('WHIP_CUT', '102')) / 30; AMP = float(os.environ.get('WHIP_AMP', '900'))   # Nutzer 26.11.: 2 Bilder früher, sonst sieht man den Sonnenfleck neben dem MacBook (b_0103/0104)
def srcA(n):
    p = os.path.join(A2, f'f{n:03d}.png') if A2 else ''
    return p if p and os.path.exists(p) else A + f'f{n:03d}.png'
for n in range(int(round(CUT * 30)), int(os.environ.get('WHIP_END', '180')) + 1):
    t = n / 30
    if t < CUT - 1e-6: continue
    a = np.asarray(Image.open(srcA(n)).convert('RGB'), np.float32)
    u = t - CUT
    off = AMP * (0.55 * math.exp(-u / 0.07) + 0.45 * math.exp(-u / 0.3))
    vx = AMP * (0.55 / 0.07 * math.exp(-u / 0.07) + 0.45 / 0.3 * math.exp(-u / 0.3))
    if off < 0.5: Image.fromarray(a.astype(np.uint8)).save(D + f'f{n:03d}.png'); continue
    base = a                                                            # abgenommene Fassung: links bleibt der Pastell-Hintergrund der neuen Szene (kein dunkler Streifen)
    o = int(round(off)); out = base.copy(); out[:, o:] = a[:, :1920 - o]; out[:, :o] = a[:, :1]   # links nur Hintergrund (Randspalte), kein zweites Wort
    L = int(vx * 0.5 / 30)
    if L > 1: out = uniform_filter1d(out, L, axis=1, mode='nearest')
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(D + f'f{n:03d}.png')
print('ok')
