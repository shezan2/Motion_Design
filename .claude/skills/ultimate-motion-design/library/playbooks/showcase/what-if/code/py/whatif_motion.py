"""BIBLIOTHEK (what-if): Kurven + Textsystem + UI-Gesten aus dem Projekt What If, als eigenständiges Modul.
Jede Funktion ist wörtlich aus dem Projekt übernommen (Quelle steht dabei), nur aus den Szenen-Dateien herausgelöst,
damit man sie ohne Claude-Assets, Blender-Renders oder Schriften des Projekts benutzen kann.
BRAUCHT: Python 3, numpy, scipy, Pillow. Schrift: beliebige TTF (im Projekt Helvetica Now Display = kommerziell).
Zeiten in Sekunden, Bild 1920x1080.
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter

W, H, FPS = 1920, 1080, 30


def clamp(x, a=0., b=1.): return max(a, min(b, x))
def P(t, a, d): return clamp((t - a) / d)                              # Fortschritt 0..1 ab a über d Sekunden


# ---------- Kurven (opening.py / scene2.py) ----------
def settle(os_):
    """Federantwort aus der Ruhe mit exakt os_ Überschwinger, bei u=1 ausgeschwungen (= runtime/curves.py settle).
    settle(0.035) = Kamerakurve aus Director-Video 1 (CAM/SOFT), settle(0.08) = Wort-Landung (SETTLE)."""
    l = math.log(os_); z = -l / math.sqrt(math.pi ** 2 + l * l)
    wn = 5.5 / z; wd = wn * math.sqrt(1 - z * z); c = z / math.sqrt(1 - z * z)
    return lambda u: 0. if u <= 0 else 1. if u >= 1 else 1 - math.exp(-z * wn * u) * (math.cos(wd * u) + c * math.sin(wd * u))


SOFT, SETTLE = settle(0.035), settle(0.08)
def eic(u): u = clamp(u); return u ** 3                                # ease-in cubic (Ausgänge)
def eioc(u): u = clamp(u); return 4 * u ** 3 if u < .5 else 1 - (-2 * u + 2) ** 3 / 2   # easeInOutCubic
def eios(u): u = clamp(u); return .5 - .5 * math.cos(math.pi * u)      # easeInOutSine
def mjerk(u): u = clamp(u); return u ** 3 * (10 - 15 * u + 6 * u * u)  # Minimum-Jerk (Mauszeiger)


def spring_ui(u, z=.76, w=18.):
    """gedämpfte Feder 0->1, u in Sekunden (scene2.py spring_ui): Pillen (.8, 14), Datei-Kachel (.8, 16)."""
    if u <= 0: return 0.
    wd = w * math.sqrt(1 - z * z); return 1 - math.exp(-z * w * u) * (math.cos(wd * u) + z * w / wd * math.sin(wd * u))


def crit(u, tau):
    """kritisch gedämpft aus der Ruhe (scene2.py zoom_view k): 1 - e^(-u/tau)(1 + u/tau). Typing-Zoom tau 0,14 s."""
    if u <= 0: return 0.
    return 1 - math.exp(-u / tau) * (1 + u / tau)


# ---------- Wort-Auftritte (scene2.py rise/slide) ----------
def rise(t, t0, em, dist=1.4, dur=.55, blur0=8.):
    """Wort steigt dist·em von unten, SETTLE (8 % Nachfedern) über dur, Deckkraft 80 % in 0,023 s + 20 % über 0,25 s,
    Unschärfe blur0·e^(-u/0,06). Rückgabe (dy, alpha, blur) oder None vor t0. Startzeit = Wortanfang - 0,06 s."""
    u = t - t0
    if u <= 0: return None
    dy = dist * em * (1 - SETTLE(min(1, u / dur)))
    a = min(1, .8 * min(1, u / .023) + .2 * min(1, u / .25))
    return dy, a, blur0 * math.exp(-u / .06)


def slide(t, t0, dist=700., dur=.62, blur0=10.):
    """Horizontaler Auftritt, kritisch gedämpft (tau 0,075 s, kein Überschwinger). Im Projekt definiert, im
    abgenommenen Stand aber NICHT benutzt (dort: rise()-Versatz als x, siehe PLAYBOOK)."""
    u = t - t0
    if u <= 0: return None
    k = u / .075; dx = dist * math.exp(-k) * (1 + k)
    a = min(1, .85 * min(1, u / .03) + .15 * min(1, u / .2))
    return dx, a, blur0 * math.exp(-u / .09)


def over(out, m, col): return out * (1 - m[..., None]) + np.asarray(col, np.float32) * m[..., None]


class Layer:
    """sammelt Text-Masken einer Farbe, wird am Ende einmal über das Bild gelegt (scene2.py Layer).
    font_fn(weight, size) -> ImageFont; im Projekt Helvetica Now Display (Bold/Medium)."""
    def __init__(self, font_fn): self.m = {}; self.font = font_fn
    def text(self, txt, w, s, x, y, col, a=1., blur=0., anchor="ls"):
        if a <= .003: return
        im = Image.new("L", (W, H), 0); ImageDraw.Draw(im).text((x, y), txt, font=self.font(w, s), fill=255, anchor=anchor)
        m = np.asarray(im, np.float32) / 255
        if blur > .3: m = gaussian_filter(m, blur)
        self.add(m * a, col)
    def add(self, m, col):
        self.m[col] = np.maximum(self.m[col], m) if col in self.m else m
    def draw(self, out):
        for col, m in self.m.items():
            out = over(out, gaussian_filter(m, 10) * .10, (60, 50, 90))   # weicher Schatten
            out = over(out, m, col)
        return out


def strike(L, t, tstrike, x, wtxt, y_base, size, col, a=1., bl=0., dur=.22):
    """Durchstreichen von links nach rechts (scene2.py): eioc über dur ab tstrike, Balken 12 px hoch bei
    Grundlinie - 0,34·size, 8 px Überstand je Seite."""
    k = eioc(P(t, tstrike, dur))
    if k <= 0: return
    ys = y_base - size * .34; m = np.zeros((H, W), np.float32)
    x1 = int(x - 8); x2 = int(x1 + (wtxt + 16) * k)
    m[int(ys - 6):int(ys + 6), max(0, x1):min(W, x2)] = 1
    L.add(gaussian_filter(m, .8 + bl) * a, col)


# ---------- Mauszeiger (scene2.py mouse/press/grab, F58/F90) ----------
def mouse_path(t, t_start, t_arrive, hx, hy):
    """Anflug von rechts außerhalb (W+40, hy+150) im Bogen (Bezier, Mitte +70 px tiefer) auf (hx, hy), Minimum-Jerk.
    Im Projekt: t_arrive - t_start = 0,46 s."""
    if t >= t_arrive: return hx, hy
    u = mjerk(P(t, t_start, t_arrive - t_start))
    p0 = np.array([W + 40., hy + 150.]); p2 = np.array([hx, hy]); p1 = (p0 + p2) / 2 + np.array([0., 70.])
    q = (1 - u) ** 2 * p0 + 2 * u * (1 - u) * p1 + u * u * p2
    return q[0], q[1]


def press(t, ta):
    """Klick: sin-Puls über 0,16 s ab ta+0,01 -> Zeiger-Skala 1 - 0,14·press."""
    return math.sin(math.pi * P(t, ta + .01, .16)) if ta + .01 < t < ta + .17 else 0.


def grab(t, ta):
    """gepacktes Objekt: kurz größer (+8 % sin über 0,30 s) und setzt sich auf +5 % (Feder z .62, w 22)."""
    return 1 + .05 * spring_ui(t - (ta + .03), .62, 22.) + .08 * math.sin(math.pi * P(t, ta + .03, .30))


CURSOR = [(0, 0), (0, 25), (6, 19), (10.5, 29), (14.5, 27.5), (10.2, 18), (18, 18)]   # Pfeil-Polygon (eigene Zeichnung)
def cursor(img, x, y, a, sc=1.):
    if a <= .01: return img
    d = ImageDraw.Draw(img, "RGBA"); s_ = 1.6 * sc
    d.polygon([(x + px * s_, y + py * s_) for px, py in CURSOR], fill=(255, 255, 255, int(255 * a)), outline=(0, 0, 0, int(255 * a)), width=2)
    return img


# ---------- Enter-Klick (scene2.py screen_tex, F56/F60) ----------
def enter_click_state(t, ty1, ten):
    """Zustände des Enter-Klicks: Zeiger fliegt 0,40 s (mjerk) ab ty1+0,05, Hover ab ty1+0,38 (0,10 s), Taste drückt
    -18 % (sin über 0,18 s ab ten-0,03), Akzent-Blitz, zwei Ringe 30->125 px über 0,50 s (zweiter 0,12 später).
    Kamera-Punch: 1 + 0,045·(u/0,07)·e^(1-u/0,07), u = t - ten - 0,02."""
    uC = mjerk(P(t, ty1 + .05, .40)); hv = SOFT(P(t, ty1 + .38, .10))
    pr = math.sin(math.pi * P(t, ten - .03, .18)) if ten - .03 < t < ten + .15 else 0.
    fo = SOFT(P(t, ten - .02, .05)) * (1 - SOFT(P(t, ten + .34, .22)))
    rp = P(t, ten, .50) if t > ten else 0.
    rings = []
    for dl, wd in ((0., 4), (.12, 2)):
        q = clamp((rp - dl) / (1 - dl)) if rp > dl else 0.
        if 0 < q < 1: rings.append((30 + 95 * (1 - (1 - q) ** 3), 230 * (1 - q) ** 1.5, wd))   # (Radius, Alpha, Linienbreite)
    uk = t - ten - .02; punch = 1 + .045 * ((uk / .07) * math.exp(1 - uk / .07) if uk > 0 else 0.)
    return dict(cursor_u=uC, hover=hv, press=pr, flash=fo, rings=rings, key_scale=1 - .18 * pr, cam_punch=punch)


# ---------- Glas-Pille (scene2.py pills / scene3_end.py pill) ----------
def glass_pill(out, cx, cy, pw, ph, a):
    """Milchglas-Pille: Blur 18 px · 0,55 + Weiß 0,45, weicher Schatten 0,14, 1,5-px-Lichtkante. pw/ph schon skaliert
    (Projekt: Größe .86 + .14·spring_ui(t - (Wort-0,16), .8, 14))."""
    import cv2
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rounded_rectangle([cx - pw / 2, cy - ph / 2, cx + pw / 2, cy + ph / 2], ph / 2, fill=255)
    mm = np.asarray(m, np.float32) / 255 * a
    g = cv2.GaussianBlur(np.ascontiguousarray(out, np.float32), (0, 0), 18) * .55 + 255 * .45
    out = over(out, gaussian_filter(mm, 16) * .14, (60, 50, 90))
    out = out * (1 - mm[..., None]) + g * mm[..., None]
    return over(out, np.clip(mm - gaussian_filter(mm, 1.5), 0, 1) * 1.5, (255, 255, 255))


def subframes(scene_fn, n, sub=6, shutter=.5, grain=2.2):
    """Bewegungsunschärfe wie im Projekt: sub Unterbilder über shutter·(1/FPS) (0,5 = 180°), in float gemittelt,
    danach Korn N(0, grain) gegen Banding. scene_fn(t) -> float-Array HxWx3."""
    t = n / FPS; acc = np.zeros((H, W, 3), np.float64)
    for s in range(sub): acc += scene_fn(t + (s / sub - .5) * shutter / FPS)
    out = acc / sub + np.random.default_rng(n).normal(0, grain, (H, W, 3))
    return np.clip(out, 0, 255).astype(np.uint8)
