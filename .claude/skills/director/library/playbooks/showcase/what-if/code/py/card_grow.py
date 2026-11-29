"""BIBLIOTHEK (what-if): Karte mit Bild kommt von rechts, das Blatt darauf dreht sich auf, dann WÄCHST die Karte bis
über den Bildrand, das Blatt bleibt gleich groß und gleitet zur Mitte (a 3D-world creator-Stil, F43/F47/F54, L0228/L0230).
Generische Fassung der Mathe aus Projekt What If/eigen/scene2.py (card_img, _quad, card_xf, card_zoom). Die Projekt-
Fassung hängt am Kriech-Zoom der ganzen Szene (+3 %/s) und an Claude-Assets; hier ist beides herausgenommen.
BRAUCHT: numpy, Pillow.
"""
import math
import numpy as np
from PIL import Image, ImageDraw

W, H = 1920, 1080
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def eioc(u): u = clamp(u); return 4 * u ** 3 if u < .5 else 1 - (-2 * u + 2) ** 3 / 2


def card_offset_x(uc, d0=848.):
    """Eingang von rechts: Versatz d0·e^(-u/0,10) (Referenz gemessen: 848 -> 0, Faktor ~0,72 pro Bild).
    Start 2 Bilder nach dem Wort, das die Karte auslöst."""
    return d0 * math.exp(-max(0., uc) / .10)


def paper_quad(u, pw, ph, cxp, cyp, f=1500.):
    """Blatt-Viereck auf der Karte: Gierwinkel 10° + 55°·e^(-u/0,11), Rollen -2,5°, Lochkamera f=1500."""
    yaw = math.radians(10 + 55 * math.exp(-u / .11)); roll = math.radians(-2.5); q = []
    for x, y in ((-pw / 2, -ph / 2), (pw / 2, -ph / 2), (pw / 2, ph / 2), (-pw / 2, ph / 2)):
        x, y = x * math.cos(roll) - y * math.sin(roll), x * math.sin(roll) + y * math.cos(roll)
        X, Z = x * math.cos(yaw), x * math.sin(yaw); z = f + Z
        q.append((cxp + X * f / z, cyp + y * f / z))
    return q, 1 - .12 * (yaw - math.radians(10)) / math.radians(55)       # zweiter Wert = Schattierung (schräg dunkler)


def grow_state(t, tz0, card_rect, img_scale0, img_c0, img_scale1, img_c1, paper_c, tzd=.64, crawl=math.log(1.05), radius=30.):
    """Zustand der wachsenden Karte zum Zeitpunkt t.
    card_rect = (x0, y0, x1, y1) auf dem Schirm vor dem Wachsen; Ziel = (-30, -30, W+30, H+30).
    Bild in der Karte: Maßstab im LOG-Raum von img_scale0 nach img_scale1, Mitte linear von img_c0 nach img_c1,
    beides mit eioc über tzd (F54: 0,64 s = 19 Bilder @30, vorher 0,46 s abgelehnt). Danach Kriechen e^(crawl·(t-Ende)).
    paper_c = Blatt-Mitte auf dem Schirm; das Blatt behält seine Größe und gleitet mit k zur Bildmitte."""
    k = eioc((t - tz0) / tzd)
    s = math.exp(math.log(img_scale0) + (math.log(img_scale1) - math.log(img_scale0)) * k)
    s *= math.exp(crawl * max(0., t - (tz0 + tzd)))
    c = (img_c0[0] + (img_c1[0] - img_c0[0]) * k, img_c0[1] + (img_c1[1] - img_c0[1]) * k)
    X0, Y0, X1, Y1 = card_rect
    rect = (X0 + (-30 - X0) * k, Y0 + (-30 - Y0) * k, X1 + (W + 30 - X1) * k, Y1 + (H + 30 - Y1) * k)
    shift = ((960 - paper_c[0]) * k, (540 - paper_c[1]) * k)
    return dict(k=k, img_scale=s, img_center=c, rect=rect, radius=radius * (1 - k), paper_shift=shift, shadow=.22 * (1 - k))


def draw_card(out, src_img, st):
    """Bild (PIL RGB) mit Maßstab/Mitte aus grow_state in die gerundete Karte legen; out float HxWx3."""
    s, c = st["img_scale"], st["img_center"]
    a_ = (1 / s, 0, c[0] - 960 / s, 0, 1 / s, c[1] - 540 / s)
    bg = np.asarray(src_img.transform((W, H), Image.AFFINE, a_, Image.BICUBIC), np.float32)
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rounded_rectangle(list(st["rect"]), max(st["radius"], 0), fill=255)
    mm = np.asarray(m, np.float32)[..., None] / 255
    return out * (1 - mm) + bg * mm
