"""Turns the logo's baked distance fields (../../storyboard/chrome-data.js) into real solids for the ray tracer: a hollow-ground
blade cut with a polished, rounded edge and ridge, plus side walls and back. Writes OUT.npz with verts, faces, normals per part.
python mesh.py OUT.npz"""
import sys, re, gzip, base64, os, numpy as np
from scipy import ndimage as N
from scipy.spatial import Delaunay
from skimage.measure import find_contours
HERE = os.path.dirname(os.path.abspath(__file__)); META = {'O': (0, 1188, 960, (52, 109, 448, 429), 3), 'D': (960, 684, 252, (194.5, 72.2, 308.5, 114.2), 6), 'Z': (1212, 1616, 568, (226, -10, 1034, 274), 2)}
s = open(f'{HERE}/../../storyboard/chrome-data.js').read(); w, h, z = re.search(r'w:(\d+),h:(\d+),z:"([^"]+)"', s).groups(); w, h = int(w), int(h)
b = np.frombuffer(gzip.decompress(base64.b64decode(z)), 'u1'); d = (b[:w * h].astype('i8') << 8 | b[w * h:]).reshape(h, w); F = (np.cumsum(np.cumsum(d, 1) & 65535, 1) & 65535) / 65535 * 64 - 4
def profile(D, k):                                    # height of the polished face at distance D from the outline (k = size of the part)
    r = 1.5 * k; e = np.linspace(0, 64, 12801); sl = np.where(e < r, np.minimum((r - e) / np.sqrt(np.maximum(1e-9, r * r - (r - e) ** 2)), 9) * .75, 0)     # rounded rim
    t = lambda a, c: np.clip((e - a) / (c - a), 0, 1) ** 2 * (3 - 2 * np.clip((e - a) / (c - a), 0, 1))
    sl += .62 * t(.5 * r, r) * (1 - t(3.2 * k, 4.3 * k)) + t(3.4 * k, 4.6 * k) * (.17 + .50 * t(4 * k, 31 * k))                                           # bevel, then the hollow-ground face
    return np.interp(D, e, np.cumsum(sl) * (e[1] - e[0]))
out = {}
for part, (y0, W, H, box, res) in META.items():
    D = F[y0:y0 + H, :W]; k = {'O': 1, 'D': .8, 'Z': .72}[part]; sg = {'O': 1.25, 'D': .5, 'Z': .7}[part] * res
    D = N.gaussian_filter(D, .7) ; hh = profile(np.maximum(D, 0), k); soft = N.gaussian_filter(profile(np.abs(D), k) , sg); m = np.clip((D - 4 * k) / (4 * k), 0, 1); m = m * m * (3 - 2 * m); hh = hh * (1 - m) + soft * m      # ridge polished round, rim untouched
    st = {'O': 2, 'D': 2, 'Z': 1}[part]; jj, ii = np.mgrid[0:H:st, 0:W:st]; keep = D[jj, ii] > 5.2 * k; P = [np.stack([ii[keep], jj[keep]], 1).astype('f8')]; rim = []
    for lv in np.r_[0, .06, .16, .32, .55, .85, 1.2, 1.6, 2.1, 2.7, 3.3, 3.8, 4.3, 4.8] * k:
        for c in find_contours(D, max(lv, 1e-6)):
            c = c[:-1, ::-1]
            if len(c) < 12: continue
            L = np.r_[0, np.cumsum(np.hypot(*np.diff(np.vstack([c, c[:1]]), axis=0).T))]; n = max(24, int(L[-1] / (1.1 if part != 'D' else .9))); u = np.linspace(0, L[-1], n, endpoint=False); q = np.vstack([c, c[:1]]); c = np.stack([np.interp(u, L, q[:, i]) for i in (0, 1)], 1); P.append(c)
            if lv == 0: rim.append(c)
    P = np.vstack(P); P += np.random.default_rng(1).normal(0, 1e-4, P.shape); T = Delaunay(P).simplices; ce = P[T].mean(1); T = T[N.map_coordinates(D, ce[:, ::-1].T, order=1) > .02 * k]
    a = P[T]; u, v = a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]; area = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]; T = T[abs(area) > 1e-6]; area = area[abs(area) > 1e-6]; T[area > 0] = T[area > 0][:, ::-1]
    at = lambda f, p, o=3: N.map_coordinates(f, p[:, ::-1].T, order=o, mode='nearest'); d_ = at(D, P); gx, gy = at(N.gaussian_filter(D, 1.0, order=(0, 1)), P) * res, at(N.gaussian_filter(D, 1.0, order=(1, 0)), P) * res; g = np.maximum(np.hypot(gx, gy), 1e-6)
    eps = .01; slope = (profile(np.maximum(d_, 0) + eps, k) - profile(np.maximum(d_, 0), k)) / eps; hz = np.where(d_ < 4 * k, profile(np.maximum(d_, 0), k), at(hh, P, 1)); m = np.clip((d_ - 4 * k) / (3 * k), 0, 1)[:, None]
    n1 = np.stack([-gx / g * slope, -gy / g * slope, np.ones_like(g)], 1); n1 /= np.linalg.norm(n1, axis=1)[:, None]; n2 = np.stack([-at(N.gaussian_filter(hh, .8, order=(0, 1)), P) * res, -at(N.gaussian_filter(hh, .8, order=(1, 0)), P) * res, np.ones_like(g)], 1); n2 /= np.linalg.norm(n2, axis=1)[:, None]; nn = n1 * (1 - m) + n2 * m; nn /= np.linalg.norm(nn, axis=1)[:, None]
    xy = lambda p: np.stack([box[0] + (p[:, 0] + .5) / res, box[1] + (p[:, 1] + .5) / res], 1); V = [np.c_[xy(P), hz]]; Nn = [nn]; Fc = [T]; base = len(P)
    for c in rim:                                     # side walls with a rounded lower edge, then the back is closed by a dark cap
        n = len(c); gx, gy = at(N.gaussian_filter(D, 1.6, order=(0, 1)), c), at(N.gaussian_filter(D, 1.6, order=(1, 0)), c); o = -np.stack([gx, gy], 1) / np.maximum(np.hypot(gx, gy), 1e-6)[:, None]; rows = [(0, 0, .55), (0, -.8, .12), (0, -2, 0), (0, -22.5, 0), (-.5, -23.6, -.6), (-1.5, -24, -3)]
        for off, zz, nz in rows: v = xy(c) + o * off * k; V.append(np.c_[v, np.full(n, zz * 1.)]); q = np.c_[o, np.full(n, nz)]; Nn.append(q / np.linalg.norm(q, axis=1)[:, None])
        i = np.arange(n); j = (i + 1) % n; p, q = c, c[j]; ccw = np.sum(p[:, 0] * q[:, 1] - q[:, 0] * p[:, 1]) > 0
        for r_ in range(len(rows) - 1): A, B = base + r_ * n, base + (r_ + 1) * n; Fc += [np.stack([A + i, B + i, A + j], 1), np.stack([A + j, B + i, B + j], 1)]
        base += n * len(rows)
    V, Nn, Fc = np.vstack(V), np.vstack(Nn), np.vstack(Fc); V[:, 1] *= -1; V = V * 1.278 * [1, 1, .8] + [62.5, -82, 0] if part == 'Z' else V; Nn[:, 1] *= -1      # y up
    fn = np.cross(V[Fc[:, 1]] - V[Fc[:, 0]], V[Fc[:, 2]] - V[Fc[:, 0]]); flip = (fn * Nn[Fc].sum(1)).sum(1) < 0; Fc[flip] = Fc[flip][:, ::-1]
    out[part + 'v'], out[part + 'n'], out[part + 'f'] = V.astype('f4'), Nn.astype('f4'), Fc.astype('i4'); print(part, len(V), len(Fc), 'height %.1f' % V[:, 2].max())
np.savez(sys.argv[1], **out)
