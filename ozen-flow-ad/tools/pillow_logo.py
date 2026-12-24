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
def build(name, rim, broad, depth, grid=1.7, k=6, pad=12):
    j = json.load(open(f'{B}/{name}.json')); L = [sample(p) for p in j['paths']]; m = np.zeros(((j['h'] + 2 * pad) * k, (j['w'] + 2 * pad) * k), np.uint8); cv2.fillPoly(m, [np.round((l + pad) * k).astype(np.int32) for l in L], 255)
    sd = cv2.distanceTransform(m, cv2.DIST_L2, 5) / k; soft = cv2.GaussianBlur(sd, (0, 0), 3.0 * k); at = lambda f, P: map_coordinates(f, [(P[:, 1] + pad) * k, (P[:, 0] + pad) * k], order=1)
    X, Y = np.meshgrid(np.arange(0, j['w'], grid), np.arange(0, j['h'], grid)); X[1::2] += grid / 2; G = np.c_[X.ravel(), Y.ravel()]; G = G[at(sd, G) > .9]; E = np.concatenate(L); V = np.r_[E, G]; F = Delaunay(V).simplices; c = V[F].mean(1); F = F[at(sd, c) > .04]
    d = at(sd, V); d[:len(E)] = 0; u = np.clip(d / rim, 0, 1); z = rim * .85 * np.sqrt(1 - (1 - u) ** 2) + broad * (1 - np.exp(-at(soft, V) / 16.)) * u
    n = len(V); bk = np.arange(len(E)); V3 = np.r_[np.c_[V, z], np.c_[E, np.full(len(E), -depth)]]; Q = []; o = 0
    for l in L: i = np.arange(len(l)); nx = (i + 1) % len(l); Q.append(np.c_[o + i, o + nx, n + o + nx, n + o + i]); o += len(l)
    ctr = (E.min(0) + E.max(0)) / 2; V3[:, 0] -= ctr[0]; V3[:, 1] = -(V3[:, 1] - ctr[1]); np.savez_compressed(f'{B}/{name}.npz', v=(V3 / 100).astype('f4'), tri=F, quad=np.concatenate(Q)); print(name, len(V3), len(F))
build('mark', 6, 15, 14); build('wordmark', 3.2, 9, 9, grid=1.4)
