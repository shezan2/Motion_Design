"""BIBLIOTHEK (what-if): drei Flug-Bausteine aus Projekt What If/eigen/scene3_end.py (Stand v61), herausgelöst und
parametrisiert. Mathe 1:1 aus dem Projekt; geändert sind nur die Eingänge (statt globaler Projektzustand Argumente).

  fly_to_object()     aus dem Weiß taucht eine Welt auf, ein Objekt (Laptop) ganz weit hinten, die Kamera fliegt drauf zu
                      (F69/F70/F79). Log-Größe klingt exponentiell ab, Radial-Zoom-Blur am Rand = Fluggeschwindigkeit.
  zoom_through()      Kamera fliegt DURCH eine Bildstelle ins Weiß (F81): beschleunigter Log-Zoom p^3 auf x40,
                      Ankerpunkt wandert in die Mitte, Unterbilder aus der Zoomrate, ab x8 Überblendung nach Weiß.
  phone_fly_in()      Handy fliegt aus gemessenen 3D-Posen (phone3d_poses.json, PnP aus Nutzer-Motion-Showvideo) groß und
                      schief von vorn rein, Blur 22->0, wird auf die Lese-Position gezogen (F76).

BRAUCHT: numpy, opencv-python (cv2). Bild 1920x1080, 30 fps, Werte float 0..255.
"""
import json, math, os
import numpy as np
import cv2

W, H, FPS = 1920, 1080, 30
def clamp(x, a=0., b=1.): return max(a, min(b, x))


def _soft():
    l = math.log(0.035); z = -l / math.sqrt(math.pi ** 2 + l * l)
    wn = 5.5 / z; wd = wn * math.sqrt(1 - z * z); c = z / math.sqrt(1 - z * z)
    return lambda u: 0. if u <= 0 else 1. if u >= 1 else 1 - math.exp(-z * wn * u) * (math.cos(wd * u) + c * math.sin(wd * u))
SOFT = _soft()


# ---------------------------------------------------------------- 1) Flug aus dem Weiß auf ein Objekt
LAM0, FTAU, BETA = .035, .21, .20          # Start-Größe des Objekts, Zeitkonstante des Flugs (F79: .30 -> .21), Hintergrund-Parallaxe


def flight_L(t, tw, lam0=LAM0, ftau=FTAU):
    """log-Größe des Objekts: ln(lam0)·e^(-(t-tw)/ftau) -> 0 (= volle Größe)."""
    u = max(0., t - tw); return math.log(lam0) * math.exp(-u / ftau)


def fly_to_object(t, tw, bg_full, fg, fg_alpha, beta=BETA, lam0=LAM0, ftau=FTAU, haze_row=(300, 420), white_in=.18):
    """bg_full: Hintergrund in Endgröße (HxWx3), fg/fg_alpha: Objekt-Ebene in Endgröße + Maske (HxW, 0..1).
    Das Objekt skaliert um seinen Schwerpunkt (Fluchtpunkt bleibt stehen), Hintergrund nur mit e^(beta·L)
    (Parallaxe), Dunst 0,55·(1-lam)^2 in der Himmelsfarbe, Radial-Blur am Rand ~ Fluggeschwindigkeit,
    in den ersten white_in s aus dem Weiß (SOFT).
    Einzige Abweichung vom Projekt: dort wird der Hintergrund aus dem großen Quellbild neu abgetastet (card_xf, Maßstab
    sc·e^(beta·L)); hier aus dem fertigen Endbild verkleinert, Rand gespiegelt. Bei beta 0,2 und lam0 0,035 ist der
    Hintergrund am Start auf e^(0,2·ln 0,035) = 0,51 verkleinert -> Quellbild mit >= 2x Rand liefern, wenn der Spiegelrand stört."""
    L = flight_L(t, tw, lam0, ftau); lam = math.exp(L); bl = math.exp(beta * L)
    cx0, cy0 = W / 2, H / 2
    bg = cv2.warpAffine(bg_full, np.float32([[bl, 0, cx0 * (1 - bl)], [0, bl, cy0 * (1 - bl)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    ys, xs = np.nonzero(fg_alpha > .5); cx, cy = (float(xs.mean()), float(ys.mean())) if len(xs) else (960., 540.)
    M = np.float32([[lam, 0, cx * (1 - lam)], [0, lam, cy * (1 - lam)]])
    ls = cv2.warpAffine(fg, M, (W, H), flags=cv2.INTER_AREA if lam < .7 else cv2.INTER_LINEAR)
    as_ = cv2.warpAffine(fg_alpha.astype(np.float32), M, (W, H), flags=cv2.INTER_LINEAR)[..., None]
    haze = .55 * (1 - lam) ** 2
    sky = bg[haze_row[0]:haze_row[1], :].reshape(-1, 3).mean(0)
    ls = ls * (1 - haze) + sky * haze
    out = bg * (1 - as_) + ls * as_
    v = abs(L) / ftau                                                    # log-Geschwindigkeit (1/s)
    ks = .55 * v / FPS
    if ks > .004:                                                        # F70: WIR fliegen -> Zoom-Blur am Rand, Mitte scharf
        acc = np.zeros_like(out); NS = 14
        for i in range(NS):
            z = 1 + ks * i / (NS - 1)
            acc += cv2.warpAffine(out, np.float32([[z, 0, cx * (1 - z)], [0, z, cy * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        acc /= NS
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        rr_ = np.sqrt(((xx - cx) / 960) ** 2 + ((yy - cy) / 540) ** 2); mk = np.clip((rr_ - .18) / .9, 0, 1) ** 1.3
        out = out * (1 - mk[..., None]) + acc * mk[..., None]
    wf = 1 - SOFT(clamp((t - tw) / white_in))
    return out * (1 - wf) + 255 * wf


# ---------------------------------------------------------------- 2) durch eine Bildstelle ins Weiß
def zoom_through(out, t, tz0, sx, sy, tzd=.50, zmax=40.):
    """F81: beschleunigter Zoom im Log-Raum (lz = ln(zmax)·p^3, endet mit voller Geschwindigkeit) auf (sx, sy);
    der Punkt wandert dabei per smoothstep in die Bildmitte. Unterbilder n = 1 + min(14, dl·60) aus der Log-Zoomrate
    pro Bild, Weiß blendet zwischen x8 und x40 ein (smoothstep). Nach tz0+tzd: reines Weiß."""
    p = clamp((t - tz0) / tzd); lz = math.log(zmax) * p ** 3
    if t >= tz0 + tzd: return np.full_like(out, 255.)
    sm = p * p * (3 - 2 * p); QX, QY = sx + (960 - sx) * sm, sy + (540 - sy) * sm
    def zoomed(l):
        zz = math.exp(l); return cv2.warpAffine(out, np.float32([[zz, 0, QX - zz * sx], [0, zz, QY - zz * sy]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    dl = math.log(zmax) * 3 * p ** 2 / (tzd * 30)
    n = 1 + int(min(14, dl * 60))
    base = sum(zoomed(lz + dl * (k / max(1, n - 1) - .5)) for k in range(n)) / n if lz > 1e-3 else out.copy()
    wf = clamp((lz - math.log(8)) / (math.log(zmax) - math.log(8))); wf = wf * wf * (3 - 2 * wf)
    return base * (1 - wf) + 255. * wf


# ---------------------------------------------------------------- 3) Handy-Einflug aus gemessenen Posen
_PJ = json.load(open(os.environ.get("PHONE_POSES", os.path.join(os.path.dirname(os.path.abspath(__file__)), "phone3d_poses.json"))))
_PK = sorted(float(k) for k in _PJ["poses"]); _PV = {float(k): v for k, v in _PJ["poses"].items()}; _PFL = _PJ["fl"]


def _pose_raw(u):
    u = min(max(u, _PK[0]), _PK[-1]); i = 0
    while i < len(_PK) - 2 and _PK[i + 1] < u: i += 1
    a, b = np.array(_PV[_PK[i]]), np.array(_PV[_PK[i + 1]]); f = (u - _PK[i]) / (_PK[i + 1] - _PK[i]); return a + (b - a) * f


def _pose(u):
    """Posen u 131..168 (Bilder @30 fps der Quelle), danach Restdrehung klingt mit tau 16 Bilder ab."""
    if u <= 168: return _pose_raw(u)
    a, v0, tau = _pose_raw(168), _pose_raw(165), 16.; e = tau * (1 - math.exp(-(u - 168) / tau))
    return a + (a - v0) / 3 * e * np.array([.3, .3, .3, .35, .35, .35])


def _rod(v):
    th = float(np.linalg.norm(v)) or 1e-9; k = v / th; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + math.sin(th) * K + (1 - math.cos(th)) * K @ K


def phone_fly_in(base, t, t0, phone_rgba, rest_quad):
    """base: Hintergrund (z. B. Weiß aus zoom_through). phone_rgba: HxWx4 float (Handy-Bild, Modell 470x1000-Verhältnis).
    rest_quad: 4 Bildpunkte der Lese-Position (o.l., o.r., u.r., u.l.). u = 131 + (t - t0)·30.
    Pose -> Viereck (Brennweite fl aus der JSON, Bildmitte 960/540); ab u 133 über 19 Bilder (SOFT) auf die
    Lese-Position gezogen, Drehung dabei auf 45 % reduziert; Deckkraft u 131,5-135; Blur 22->0 über u 132-139;
    Schlagschatten roll 30 px, blur 38, 0,55."""
    u = 131 + (t - t0) * 30
    if u < 131: return base
    ph, pw = phone_rgba.shape[:2]
    v = _pose(u); fr = SOFT(clamp((u - 133) / 19))
    R = _rod(v[:3] * (1 - .55 * fr)); tv = v[3:]
    Q = []
    for x, y in ((0, 0), (470, 0), (470, 1000), (0, 1000)):
        c = R @ np.array([x, y, 0.]) + tv; Q.append([960 + _PFL * c[0] / c[2], 540 + _PFL * c[1] / c[2]])
    Q = np.float32(Q); Rt = np.float32(rest_quad)
    area = lambda q: abs(cv2.contourArea(q)) ** .5
    Qa = Rt.mean(0) + (Q - Q.mean(0)) * (area(Rt) / area(Q))
    Qf = Q + (Qa - Q) * fr
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [pw, 0], [pw, ph], [0, ph]]), Qf)
    a = cv2.warpPerspective(phone_rgba.astype(np.float32), M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    o = clamp((u - 131.5) / 3.5); blr = 22 * (1 - clamp((u - 132) / 7))
    if blr > .3: a = cv2.GaussianBlur(a, (0, 0), blr)
    al = a[..., 3] / 255 * o
    from scipy.ndimage import gaussian_filter
    sh = gaussian_filter(np.roll(al, 30, 0), 38) * .55
    base = base * (1 - sh[..., None])
    rgb = a[..., :3] / np.maximum(a[..., 3:4] / 255, 1e-3) if blr > .3 else a[..., :3]
    return base * (1 - al[..., None]) + np.clip(rgb, 0, 255) * al[..., None]


def phone_zoom_after_tap(t, t0, t_tap, t_send):
    """Kamera aufs Kommentarfeld nach dem Tipp (scene3_end phone_cta): Zoom 1 + 0,80·zi, zi = 1-(1-x/0,38)^4,
    + Kriechen 1,2 %/s und 1,5 %/s; Fokus-y 669 -> 790 (Tipp) -> 560 (Senden, kritisch gedämpft tau 0,16) in
    Aufnahme-Pixeln (603x1311-Raster der IG-Aufnahme)."""
    uz = t - (t_tap - .04)
    zi = (1 - (1 - min(1., max(0., uz) / .38)) ** 4) if uz > 0 else 0.
    Z = (1 + .012 * max(0, t - t0 - .6)) * (1 + .80 * zi) * (1 + .015 * max(0, uz))
    us = t - (t_send + .10); ks = (1 - math.exp(-us / .16) * (1 + us / .16)) if us > 0 else 0.
    return Z, 669 + (790 - 669) * zi + (560 - 790) * ks
