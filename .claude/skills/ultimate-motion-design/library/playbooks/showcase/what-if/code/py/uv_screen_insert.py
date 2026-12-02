"""BIBLIOTHEK (what-if): Bildschirm-Inhalt PRO BILD in Python einsetzen, ohne Blender neu zu rendern.
Aus Projekt What If/eigen/scene2.py lap_layer() (Block „I dropped it into Claude Code", F48), herausgelöst.
Voraussetzung: zwei Renders aus blender/laptop_clouds.py
  MODE=beauty -> l_####.png  RGBA, Bildschirm = schwarzes Glas, Hintergrund transparent (Film transparent)
  MODE=uv     -> u_####.exr  alles Holdout, nur die Displayfläche strahlt ihre UV-Koordinaten als Emission aus
                (16 Samples, Box-Filter 1,0, kein Denoise, 32-bit EXR)
Dann ist der Bildschirm eine beliebige Textur, die pro Bild neu gezeichnet werden darf (Drag & Drop, Tippen, Klicks)
und trotzdem perspektivisch, mit Bewegungsunschärfe-Kante und Glas-Reflex des Beauty-Passes sitzt.
Zusätzlich wird eine Homographie Textur->Bild geschätzt (für scharfe Nahaufnahmen per warpPerspective, siehe zoom_view
im Projekt) und der Bildpunkt eines Textur-Punkts gesucht (Ziel für ein gezogenes Objekt).
BRAUCHT: numpy, opencv-python mit OPENCV_IO_ENABLE_OPENEXR=1.
"""
import os
os.environ.setdefault("OPENCV_IO_ENABLE_OPENEXR", "1")
import numpy as np
import cv2

W, H = 1920, 1080


def load_pass(beauty_png, uv_exr):
    l = cv2.cvtColor(cv2.imread(beauty_png, cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA).astype(np.float32)
    u = cv2.imread(uv_exr, cv2.IMREAD_UNCHANGED)[..., [2, 1, 0, 3]]
    return l, u


def insert(bg, l, u, screen_tex, M=None, target_uv=None):
    """bg: Hintergrund HxWx3 float. l/u: Beauty RGBA + UV-EXR (gleiches Bild). screen_tex: TXH x TXW x 3 float.
    M: optionale 2x3-Affine (z. B. Kriech-Zoom + Zwischenbild-Versatz, im Projekt zc = e^(ln1,05·(t-TL0)) + dy).
    Rückgabe: (bild, H_tex_to_img, punkt_im_bild_fuer_target_uv)."""
    TXH, TXW = screen_tex.shape[:2]
    if M is not None:
        l = cv2.warpAffine(l, M, (W, H), flags=cv2.INTER_LINEAR); u = cv2.warpAffine(u, M, (W, H), flags=cv2.INTER_LINEAR)
    la = l[..., 3:] / 255; out = bg * (1 - la) + l[..., :3] * la
    ua = u[..., 3]; m = ua > .002
    U = np.where(m, u[..., 0] / np.maximum(ua, 1e-4), 0).astype(np.float32); V = np.where(m, u[..., 1] / np.maximum(ua, 1e-4), 0).astype(np.float32)
    scr = cv2.remap(screen_tex.astype(np.float32), U * (TXW - 1), (1 - V) * (TXH - 1), cv2.INTER_LINEAR)
    out = out * (1 - ua[..., None]) + (scr + l[..., :3]) * ua[..., None]          # Glas-Reflex des Beauty-Passes addiert
    ys_, xs_ = np.nonzero(m); Hm = None
    if len(xs_) >= 4:
        sel = np.linspace(0, len(xs_) - 1, min(4000, len(xs_))).astype(int)
        src = np.stack([U[ys_[sel], xs_[sel]] * (TXW - 1), (1 - V[ys_[sel], xs_[sel]]) * (TXH - 1)], 1)
        Hm, _ = cv2.findHomography(src, np.stack([xs_[sel], ys_[sel]], 1).astype(np.float32), 0)
    pt = None
    if target_uv is not None:
        d2 = (U - target_uv[0]) ** 2 + (V - target_uv[1]) ** 2 + (~m) * 9
        iy, ix = np.unravel_index(np.argmin(d2), d2.shape); pt = (float(ix), float(iy))
    return out, Hm, pt
