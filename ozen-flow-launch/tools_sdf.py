"""Bakes storyboard/chrome-data.js: signed distance fields of the O, one dash and ZEN, from the website logo PNGs.
Outlines are pulled out of the antialiased edge at sub-pixel precision and smoothed along their length (hard on
long curves, barely at corners), because a mirror surface shows every wobble.
Usage: python tools_sdf.py icon.png ozen-title-logo.png storyboard/chrome-data.js [storyboard/logo.js]   (needs numpy, scipy, pillow, scikit-image)"""
import sys, gzip, base64, numpy as np
from PIL import Image
from scipy import ndimage as N
from scipy.spatial import cKDTree
from skimage.measure import find_contours
STEP = .05
def alpha(f): return np.array(Image.open(f).convert('RGBA').split()[3]).astype('f8') / 255
def resample(p, step):
    p = np.vstack([p, p[:1]]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; n = int(s[-1] / step); t = np.linspace(0, s[-1], n, endpoint=False)
    return np.stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])], 1)
def outlines(a, big, small, r0):
    out = []
    for c in find_contours(np.pad(N.gaussian_filter(a, .45), 3), .5):
        p = c[:-1, ::-1] - 3 + .5                                    # x, y with pixel centres at .5
        if len(p) < 40: continue
        p = resample(p, STEP); g = lambda s, v=p: N.gaussian_filter1d(v, s / STEP, axis=0, mode='wrap')
        q = g(1.8); d1 = np.gradient(q, STEP, axis=0); d2 = np.gradient(d1, STEP, axis=0); k = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) / np.hypot(*d1.T) ** 3
        cor = k * r0 > 1; n = len(p)                                  # smoothing grows with the distance from the nearest corner
        dist = N.distance_transform_edt(np.tile(~cor, 3))[n:2 * n] * STEP if cor.any() else np.full(n, 1e3)
        if cor.any():                                                 # wide corners take more smoothing than tight tips
            near = N.distance_transform_edt(np.tile(~cor, 3), return_distances=False, return_indices=True)[0][n:2 * n] % n
            tight = 1 / N.maximum_filter1d(k, int(9 / STEP), mode='wrap')[near]; floor = np.clip(.3 * tight, small, 2.6)
        else: floor = small
        sg = N.gaussian_filter1d(np.clip(dist / 2.0, floor, big), 2.5 / STEP, mode='wrap'); lv = np.geomspace(small, big, 9); st = np.stack([g(v) for v in lv]); u = np.interp(np.log(sg), np.log(lv), np.arange(9)); i = np.minimum(u.astype(int), 7); w = (u - i)[:, None]; j = np.arange(n)
        out.append(resample(st[i, j] * (1 - w) + st[i + 1, j] * w, STEP))
    return out
def field(cs, box, s):
    P = np.vstack(cs); T = np.vstack([np.roll(c, -1, 0) - np.roll(c, 1, 0) for c in cs]); T /= np.hypot(*T.T)[:, None]
    w, h = round((box[2] - box[0]) * s), round((box[3] - box[1]) * s); y, x = np.mgrid[0:h, 0:w]; Q = np.stack([box[0] + (x.ravel() + .5) / s, box[1] + (y.ravel() + .5) / s], 1)
    d, i = cKDTree(P).query(Q, workers=-1); v = Q - P[i]; t = (v * T[i]).sum(1); d = np.sqrt(np.maximum(d * d - t * t, 0)) if False else d
    return (d * np.sign(T[i][:, 0] * v[:, 1] - T[i][:, 1] * v[:, 0])).reshape(h, w)
ic, lo = alpha(sys.argv[1]), alpha(sys.argv[2]); parts = {}
O = ic.copy(); O[:110] = 0; box = (52, 109, 448, 429); co = outlines(O, 7., .8, 34); parts['O'] = (field(co, box, 3), box, 3)
if len(sys.argv) > 4:                                                # optional: also write the cleaned outline of the O into logo.js
    import re; d = ''.join('M' + 'L'.join('%.2f %.2f' % tuple(p) for p in c[::14]) + 'Z' for c in co); t = open(sys.argv[4]).read(); t, n = re.subn(r'O:"[^"]*"', lambda m: 'O:"' + d + '"', t, count=1); assert n == 1; open(sys.argv[4], 'w').write(t)
V = np.array([[230.5, 85.2], [294.4, 85.2], [272.2, 101.2], [208.4, 101.2]]); box = (194.5, 72.2, 308.5, 114.2)     # the dash as exact geometry
yy, xx = np.mgrid[0:252, 0:684]; px, py = box[0] + (xx + .5) / 6, box[1] + (yy + .5) / 6; dd = np.full(px.shape, 1e9); inside = np.ones(px.shape, bool); hp = np.full(px.shape, 1e9)
for i in range(4):
    a, b = V[i], V[(i + 1) % 4]; e = b - a; L = np.hypot(*e); t = np.clip(((px - a[0]) * e[0] + (py - a[1]) * e[1]) / (L * L), 0, 1); dd = np.minimum(dd, np.hypot(px - a[0] - t * e[0], py - a[1] - t * e[1])); c = (e[0] * (py - a[1]) - e[1] * (px - a[0])) / L; hp = np.minimum(hp, c)
parts['D'] = (np.where(hp > 0, hp, -dd) + 3., box, 6)
lab, n = N.label(lo > .5); keep = np.isin(lab, [i for i in range(1, n + 1) if np.where(lab == i)[1].max() > 400]); Z = np.pad(lo * N.binary_dilation(keep, iterations=2), 10); box = (226, -10, 1034, 274)
cs = [c - 10 for c in outlines(Z, 5., .6, 26)]; parts['Z'] = (field(cs, box, 2), box, 2)
for k, (d, b, s) in parts.items():                                 # orientation: inside is positive
    if k != 'D' and d[0, 0] > 0: parts[k] = (-d, b, s)
W = max(p[0].shape[1] for p in parts.values()); H = sum(p[0].shape[0] for p in parts.values()); im = np.full((H, W), 0, 'i8'); y = 0
for k, (d, b, s) in parts.items():
    v = np.round((np.clip(d, -4, 60) + 4) / 64 * 65535).astype('i8'); h, w = d.shape; im[y:y + h, :w] = v; print(k, dict(y=y, w=w, h=h, box=b, s=s), 'depth %.1f' % d.max()); y += h
e = np.diff(np.diff(im, axis=1, prepend=0), axis=1, prepend=0) & 65535          # second difference compresses best
raw = np.concatenate([(e >> 8).astype('u1').ravel(), (e & 255).astype('u1').ravel()]).tobytes()
open(sys.argv[3], 'w').write('// Baked by ../tools_sdf.py: signed distance fields of the logo, 16-bit, gzip, base64\nconst CHROME_DATA={w:%d,h:%d,z:"%s"};\n' % (W, H, base64.b64encode(gzip.compress(raw, 9, mtime=0)).decode()))
