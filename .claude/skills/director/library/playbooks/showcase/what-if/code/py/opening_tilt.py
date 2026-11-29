"""BIBLIOTHEK (what-if): Opening „Kamera kippt runter + What if…" + Lichtkugel -> Weiß -> „Claude".
Kopie von Projekt What If/eigen/opening.py (Stand v61). Geändert nur: Pfade/Schrift per Umgebungsvariable, die
alte Berg-Fassung (3 Ebenen, world_berge) entfernt, weil sie drei weitere Bilder braucht.
BRAUCHT: Python 3, numpy, scipy, Pillow.
  WHATIF_BG    hohes Hintergrundbild (im Projekt: Dünen 1792 px breit, Horizont bei y=1266 im Original)
  WHATIF_HOR   Horizont-y im Originalbild (Default 1266) und WHATIF_BG_W Originalbreite (Default 1792)
  WHATIF_FONT  TTF für den Titel (im Projekt Helvetica Now Display Bold = kommerziell, NICHT mitgeliefert)
  WHATIF_OUT   Ausgabeordner für f###.png
Aufruf: python3 opening_tilt.py [--from N] [--to N]   (30 fps, 1920x1080, 72 Bilder)
Originaltext des Projekts:
What If – v1 Anfang (0–2,4 s), 1920x1080 @30.
Kamera neigt über drei Ebenen nach unten (Himmel 1,0 · Wolken 1,25 · Bergkamm 1,6 = Parallaxe), easeInOut über 1,45 s
+ Kriechen ab Bild 0 (eine durchgehende Kurve), echtes Motion-Blur (6 Unterbilder, 180°-Verschluss), Schärfe zieht nach.
„What if" blendet unscharf auf dem Wort ein (0,12), Punkte tippen in der Pause, ab 1,15 wächst aus dem Text eine
türkis-weiße Lichtkugel -> weiß auf „Claude" (1,52) -> heller Pastell-Verlauf, „Claude" blendet unscharf ein."""
import math, sys, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter
import os
OUT = Path(os.environ.get("WHATIF_OUT", "out/frames")); OUT.mkdir(parents=True, exist_ok=True)
W, H, FPS = 1920, 1080, 30
N = int(2.4 * FPS)
FONT = os.environ.get("WHATIF_FONT", str(Path.home() / "Library/Fonts/HelveticaNowDisplay-Bold.ttf"))
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
clamp = lambda x, a=0., b=1.: max(a, min(b, x))
P = lambda t, a, d: clamp((t - a) / d)
eio = lambda u: u * u * (3 - 2 * u) if u < 1 else 1.
def ease_io(u):                                   # langsam -> schnell -> langsam (Geschwindigkeit 0 an beiden Enden)
    u = clamp(u); return u * u * u * (u * (6 * u - 15) + 10)

# ---------- Bild laden ----------
def load(p, w):
    im = Image.open(p).convert("RGB"); s = w / im.width
    return np.asarray(im.resize((int(w), int(round(im.height * s))), Image.LANCZOS), np.float32)

# ---------- Kamera ----------
# Kamera 1:1 aus Director-Video 1 (Director Showcase/html/scene.js camBase, von Nutzer abgenommen):
# Kurve settle(0.035) über 0,95*1,35 s (Federantwort aus der Ruhe, 3,5 % Nachfedern), gleichzeitig Zoom 1,25 -> 1,0,
# dazu Kriechen (Zoom +1,8 %/s, -6 px/s), damit nie etwas steht.
def settle(os):
    l = math.log(os); z = -l / math.sqrt(math.pi ** 2 + l * l)
    wn = 5.5 / z; wd = wn * math.sqrt(1 - z * z); c = z / math.sqrt(1 - z * z)
    return lambda u: 0. if u <= 0 else 1. if u >= 1 else 1 - math.exp(-z * wn * u) * (math.cos(wd * u) + c * math.sin(wd * u))
CAM_SETTLE, SETTLE = settle(0.035), settle(0.08)
TILT, Z_SKY = 0.95, 1.25
VO_OFF = 0.0
DUNE = load(os.environ["WHATIF_BG"], W)                          # Nutzer 25.11.: Dünen statt Berge (1920 x 2571)
HOR = float(os.environ.get("WHATIF_HOR", "1266")) * DUNE.shape[1] / float(os.environ.get("WHATIF_BG_W", "1792"))                                       # Horizontlinie im Bild
SKY_Y1 = HOR - H * .62; SKY_Y0 = 0.                                     # Endbild: Horizont bei 66 % der Höhe; Start ganz oben
def cam(t): return CAM_SETTLE(P(t, 0, TILT * 1.35))
def zoom(t): return (Z_SKY + (1 - Z_SKY) * cam(t)) * (1 + .018 * t)
D = SKY_Y1 - SKY_Y0
def paste(dst, src, x, y, alpha=None, mode="over", gain=1.):
    h, w = src.shape[:2]; x, y = int(round(x)), int(round(y))
    xa, ya, xb, yb = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if xa >= xb or ya >= yb: return dst
    s = src[ya - y:yb - y, xa - x:xb - x] * gain
    if mode == "screen":
        d = dst[ya:yb, xa:xb] / 255; s = s / 255
        dst[ya:yb, xa:xb] = (1 - (1 - d) * (1 - s)) * 255
    else:
        a = alpha[ya - y:yb - y, xa - x:xb - x, None]
        dst[ya:yb, xa:xb] = dst[ya:yb, xa:xb] * (1 - a) + s * a
    return dst

def world(t):
    y = -(SKY_Y0 + D * cam(t))
    i = int(math.floor(y)); f = y - i
    a = DUNE[-i:-i + H + 1] if i <= 0 else None
    out = a[:H] * (1 - f) + a[1:H + 1] * f if a is not None and a.shape[0] == H + 1 else DUNE[:H]
    # Sonne rechts am Horizont atmet leicht
    sy = HOR + y; g = np.exp(-(((XX - W * .97) / 380) ** 2 + ((YY - sy) / 170) ** 2)) * (.10 + .03 * math.sin(t * 3))
    return over(out, g, (255, 240, 215))

# ---------- Text ----------
def tmask(s, size, cx, cy):
    f = ImageFont.truetype(FONT, int(size)); im = Image.new("L", (W, H), 0)
    ImageDraw.Draw(im).text((cx, cy), s, font=f, fill=255, anchor="mm")
    return np.asarray(im, np.float32) / 255
def over(out, m, col): return out * (1 - m[..., None]) + np.asarray(col, np.float32) * m[..., None]

WORD = (0.12, 0.40)          # „What if" (Scribe)
CLAUDE = 1.52 + VO_OFF
TX, TYEND = W / 2, H * .50
def ty(t):
    """Nutzer F02: 'What if' steht IN der Welt knapp über dem Kamm; die Kamera fährt von oben herunter und findet ihn
    (Tiefe 0,45 = weit hinten, damit er schon auf dem Wort von unten ins Bild kommt)."""
    return TYEND                                                        # Nutzer F03: Text steht an EINER Stelle
B_WHAT, B_IF = 0.12, 0.32                                               # Scribe-Wortanfänge
SIZE = 120
_F = ImageFont.truetype(FONT, SIZE)
_wW, _wI, _wD = _F.getlength("What "), _F.getlength("if"), _F.getlength(".") * 1.05
_X0 = TX - (_wW + _wI + 3 * _wD) / 2
def text_y(t): return TYEND + D * (1 - cam(t))                         # in der Welt verankert (fährt mit dem Himmel hoch)
def _glyph(txt, x, y):
    im = Image.new("L", (W, H), 0); ImageDraw.Draw(im).text((x, y), txt, font=_F, fill=255, anchor="ls")
    return np.asarray(im, np.float32) / 255
def what_if(out, t):
    base = text_y(t) + SIZE * .27; em = SIZE; m = np.zeros((H, W), np.float32)
    parts = [("What", _X0, B_WHAT - .06, "w"), ("if", _X0 + _wW, B_IF - .06, "w")]
    parts += [(".", _X0 + _wW + _wI + k * _wD, B_IF + .3 + k * .14, "d") for k in range(3)]
    for txt, x, t0, kind in parts:
        u = t - t0
        if u <= 0: continue
        if kind == "w":
            dy = 1.4 * em * (1 - SETTLE(min(1, u / .55)))                 # steigt 1,4 em, 8 % Nachfedern
            a = min(1, .8 * min(1, u / .023) + .2 * min(1, u / .25))
            bl = 8 * math.exp(-u / .06)
        else:
            dy = .35 * em * (1 - SETTLE(min(1, u / .4))); a = min(1, u / .1); bl = 0
        g = _glyph(txt, x, base + dy)
        if bl > .3: g = gaussian_filter(g, bl)
        m = np.maximum(m, g * a)
    out = over(out, gaussian_filter(m, 10) * .38, (70, 52, 90))       # Nutzer: weiße Schrift; weicher lila Schatten trennt sie vom hellen Himmel
    return over(out, m, (255, 255, 255))

def orb(out, t):
    """Lichtkugel wie bei a 3D-world creator: klar begrenzte, leuchtende Kugel aus der Textmitte, wächst exponentiell -> Weiß."""
    t0 = 1.12 + VO_OFF
    if t < t0: return out
    u = P(t, t0, CLAUDE - .04 - t0)
    R = 26 * math.exp(math.log(1500 / 26) * u ** 1.15)
    y = H / 2 + (text_y(t) - H / 2) * zoom(t)                          # Textmitte auf dem gezoomten Bild
    d = np.sqrt((XX - TX) ** 2 + (YY - y) ** 2)
    edge = R * .22 + 6
    disk = np.clip((R - d) / edge + .5, 0, 1); disk = disk * disk * (3 - 2 * disk)
    glow = np.exp(-(np.maximum(d - R, 0) / (R * .45 + 20)) ** 2) * .55          # Halo um die Kugel
    tint = np.clip(d / (R + 1e-3), 0, 1)[..., None] * (1 - u ** 2.5)          # Mitte weiß, Rand türkis; zum Ende alles weiß (kein Farbsprung)
    col = np.array([255, 255, 255.]) * (1 - tint) + np.array([255, 214, 190.]) * tint   # warmer Rand (Morgenlicht)
    a = np.clip(disk + glow * (1 - disk), 0, 1) * min(1., u * 4)
    out = out * (1 - a[..., None]) + col * a[..., None]
    return out

def pastel(t):
    g = np.zeros((H, W, 3), np.float32) + np.array([244, 245, 252.])
    for cx, cy, r_, col, ph in ((.2, .25, .55, (210, 222, 255), 0), (.85, .8, .6, (236, 222, 250), 1.7), (.6, .1, .45, (225, 240, 255), 3.1), (.1, .9, .5, (250, 232, 242), 4.2)):
        x0 = W * (cx + .03 * math.sin(t * .7 + ph)); y0 = H * (cy + .03 * math.cos(t * .6 + ph))
        m = np.exp(-(((XX - x0) / (W * r_)) ** 2 + ((YY - y0) / (H * r_ * 1.4)) ** 2))
        g = over(g, m * .75, col)
    return g

def scene(t):
    if t < CLAUDE:
        out = world(t)
        df = 12 * (1 - (1 - (1 - P(t, 0, .7)) ** 3))                  # unscharf -> scharf bis 0,7 s (easeOutCubic)
        if df > .3: out = gaussian_filter(out, (df, df, 0))
        out = what_if(out, t)
        z = zoom(t)
        if abs(z - 1) > 1e-3:                                          # Zoom um die Bildmitte
            cw, ch = W / z, H / z
            im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
            out = np.asarray(im.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2)), np.float32)
        return orb(out, t)
    # Weiß -> Pastell, „Claude" unscharf rein
    u = P(t, CLAUDE, .32)
    out = pastel(t) * eio(u) + 255 * (1 - eio(u))
    v = P(t, CLAUDE + .02, .30)
    m = tmask("Claude", 118, W / 2, H * .5)
    m = gaussian_filter(m, 16 * (1 - v) ** 1.5 + .4) * v ** .7
    return over(out, m, (40, 42, 56))

SUB = 8
def frame(n):
    t = n / FPS
    acc = np.zeros((H, W, 3), np.float64)
    for s in range(SUB):                                               # 180°-Verschluss
        acc += scene(t + (s / SUB - .5) * .5 / FPS)               # 360°-Verschluss: durchgehende Wischspur, kein Stottern
    out = acc / SUB
    out += np.random.default_rng(n).normal(0, 2.2, out.shape)        # feines Korn gegen Banding
    return np.clip(out, 0, 255).astype(np.uint8)

if __name__ == "__main__":
    a = sys.argv
    n0 = int(a[a.index("--from") + 1]) if "--from" in a else 0
    n1 = int(a[a.index("--to") + 1]) if "--to" in a else N - 1
    for n in range(n0, n1 + 1):
        Image.fromarray(frame(n)).save(OUT / f"f{n:03d}.png")
    print("ok", n0, n1)
