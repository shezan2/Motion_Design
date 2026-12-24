"""Inflate the traced logos into pillowed meshes, so chrome gets a bright rim and moving bands instead of one flat tone."""
import json, os, sys, numpy as np, cv2
from scipy.spatial import Delaunay
from scipy.ndimage import map_coordinates
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'brand')
def sample(p, step=.7):
    pts = [np.array(p['start'], float)]
    for g in p['segs']:
        a = pts[-1]; n = max(2, int(np.linalg.norm(np.array(g[-1]) - a) / step) + 1); t = np.linspace(0, 1, n)[1:, None]
        if g[0] == 'L': q = a + (np.array(g[1]) - a) * t
        else: b, c, d = (np.array(x, float) for x in g[1:]); q = (1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d
        pts += list(q)
    P = np.array(pts); keep = np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > .2]; return P[keep][:-1]
def heal(q, tips, R=17):
    for p in tips:          # redraw the few points around each scar as one smooth curve between its clean neighbours
        d = np.linalg.norm(q - p, axis=1); i = int(d.argmin())
        if d[i] > 8: continue
        q = np.roll(q, len(q) // 2 - i, 0); d = np.linalg.norm(q - p, axis=1); m = len(q) // 2; a = m; b = m
        while d[a] < R: a -= 1
        while d[b] < R: b += 1
        A, D = q[a], q[b]; L = np.linalg.norm(D - A); ta = q[a] - q[a - 6]; tb = q[b + 6] - q[b]; ta /= np.linalg.norm(ta); tb /= np.linalg.norm(tb); t = np.linspace(0, 1, b - a + 1)[:, None]; q[a:b + 1] = (1 - t) ** 3 * A + 3 * (1 - t) ** 2 * t * (A + ta * L / 3) + 3 * (1 - t) * t * t * (D - tb * L / 3) + t ** 3 * D
    return q
def arcs():
    """The two arcs of the mark without the star: cut the star's points off where they touch, then smooth the scar."""
    j = json.load(open(f'{B}/mark.json')); k = 8; m = np.zeros((j['h'] * k, j['w'] * k), np.uint8); cv2.fillPoly(m, [np.round(sample(p) * k).astype(np.int32) for p in j['paths']], 255); m[:int(110 * k)] = 0     # above this are the dashes
    T = np.array([[299, 163], [360, 270], [200, 382], [140, 264]], float); w = np.array([[289, 243], [267, 297], [212, 293], [232, 242]], float); c = (T.mean(0) + w.mean(0)) / 2; pol = np.array([q for a, b, cut in zip(T, w, (1.06, .97, 1.06, .97)) for q in (c + (a - c) * cut, c + (b - c) * 1.25)]); e = np.zeros_like(m); cv2.fillPoly(e, [np.round(pol * k).astype(np.int32)], 255); m[cv2.dilate(e, np.ones((3 * k, 3 * k), np.uint8)) > 0] = 0
    o = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7 * k + 1,) * 2); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, o); m = (cv2.GaussianBlur(m, (0, 0), 2.2 * k) > 127).astype(np.uint8); L = [q[:, 0].astype(float) for q in cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0] if len(q) > 300 * k / 4]; out = []
    for q in L: g = np.exp(-.5 * (np.arange(-3 * k, 3 * k + 1) / k) ** 2); g /= g.sum(); q = np.stack([np.convolve(np.r_[q[-3 * k:, a], q[:, a], q[:3 * k, a]], g, 'valid') for a in (0, 1)], 1); q = q[::max(1, int(.7 * k))] / k; out.append(heal(q, T[[1, 3]]))
    return out
def build(name, rim, broad, depth, grid=1.7, k=6, pad=12, L=None, save=None, rings=()):
    j = json.load(open(f'{B}/{name}.json')); full = np.concatenate([sample(p) for p in j['paths']]); L = L or [sample(p) for p in j['paths']]; m = np.zeros(((j['h'] + 2 * pad) * k, (j['w'] + 2 * pad) * k), np.uint8); cv2.fillPoly(m, [np.round((l + pad) * k).astype(np.int32) for l in L], 255)
    sd = cv2.distanceTransform(m, cv2.DIST_L2, 5) / k; soft = cv2.GaussianBlur(sd, (0, 0), 3.0 * k); at = lambda f, P: map_coordinates(f, [(P[:, 1] + pad) * k, (P[:, 0] + pad) * k], order=1)
    X, Y = np.meshgrid(np.arange(0, j['w'], grid), np.arange(0, j['h'], grid)); X[1::2] += grid / 2; G = np.c_[X.ravel(), Y.ravel()]; G = G[at(sd, G) > .9]; E = np.concatenate(L); RD = np.zeros(0)
    if rings:      # rows of points that follow the outline, so the bevel stays clean when it fills the screen
        G = G[at(sd, G) > rings[-1] + .6]; R = []
        for l in L:
            tg = np.roll(l, -3, 0) - np.roll(l, 3, 0); nr = np.c_[-tg[:, 1], tg[:, 0]] / np.linalg.norm(tg, axis=1)[:, None]; nr *= 1 if np.median(at(sd, l + nr * 1.5)) > .5 else -1
            for h in rings: q = l + nr * h; ok = at(sd, q) > h - .12; R.append(np.c_[q[ok], np.full(ok.sum(), h)])
        R = np.concatenate(R); G = np.r_[R[:, :2], G]; RD = R[:, 2]
    V = np.r_[E, G]; F = Delaunay(V).simplices; c = V[F].mean(1); F = F[at(sd, c) > .04]
    d = at(sd, V); d[:len(E)] = 0; d[len(E):len(E) + len(RD)] = RD; u = np.clip(d / rim, 0, 1); z = rim * .85 * np.sqrt(1 - (1 - u) ** 2) + broad * (1 - np.exp(-at(soft, V) / 16.)) * u
    n = len(V); bk = np.arange(len(E)); V3 = np.r_[np.c_[V, z], np.c_[E, np.full(len(E), -depth)]]; Q = []; o = 0
    for l in L: i = np.arange(len(l)); nx = (i + 1) % len(l); Q.append(np.c_[o + i, o + nx, n + o + nx, n + o + i]); o += len(l)
    ctr = (full.min(0) + full.max(0)) / 2; V3[:, 0] -= ctr[0]; V3[:, 1] = -(V3[:, 1] - ctr[1]); np.savez_compressed(f'{B}/{save or name}.npz', v=(V3 / 100).astype('f4'), tri=F, quad=np.concatenate(Q)); print(name, len(V3), len(F))
build('mark', 6, 15, 14); A_ = arcs(); print('arcs', [len(a) for a in A_]); build('mark', 6, 15, 14, grid=1.2, L=A_, save='arcs', rings=(.12, .35, .7, 1.2, 1.8, 2.5, 3.3, 4.2, 5.1, 6., 7.)); build('wordmark', 3.2, 9, 9, grid=1.4)
