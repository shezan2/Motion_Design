"""Builds the logo's solids for the six materials. python shapes.py METAL.npz OUT.npz
METAL.npz comes from ../ozen-flow-launch/film/metal/mesh.py. Blade = the sharp hollow-ground form closed front and back; Puff = the inflated form as a smooth field."""
import sys, re, gzip, base64, os, numpy as np
from scipy import ndimage as N
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu
from skimage.measure import marching_cubes
HERE = os.path.dirname(os.path.abspath(__file__)); Z = np.load(sys.argv[1]); out = {}
def blade(p, T, k=1.):                                 # mirror the cut face to the back, then join the two with a wall: watertight, so glass bends light properly
    v, n, f = Z[p + 'v'], Z[p + 'n'], Z[p + 'f']; fr = (v[f][..., 2] > -1e-3).all(1) & (n[f][..., 2] > .02).all(1); f = f[fr]; u, inv = np.unique(f, return_inverse=True); f = inv.reshape(-1, 3); v, n = v[u].copy(), n[u].copy(); v[:, 2] *= k
    # weld coincident points so that only the true outline is a border
    key = np.round(v, 3); _, a, b = np.unique(key, axis=0, return_index=True, return_inverse=True); v, n = v[a], n[a]; f = b.ravel()[f]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); s = np.sort(e, 1); _, i, c = np.unique(s, axis=0, return_index=True, return_counts=True); rim = e[i[c == 1]]; m = len(v)
    V = np.vstack([v, v * [1, 1, -1] - [0, 0, T]]); Nn = np.vstack([n, n * [1, 1, -1]]); F = [f, f[:, ::-1] + m]
    d = v[rim[:, 1], :2] - v[rim[:, 0], :2]; o = np.zeros((m, 2)); q = np.stack([d[:, 1], -d[:, 0]], 1); np.add.at(o, rim[:, 0], q); np.add.at(o, rim[:, 1], q); r = np.unique(rim); o = o[r] / np.maximum(np.linalg.norm(o[r], axis=1), 1e-9)[:, None]; pos = np.full(m, -1); pos[r] = np.arange(len(r)); b0 = len(V); W = np.c_[o, np.zeros(len(r))]
    V = np.vstack([V, v[r], v[r] * [1, 1, -1] - [0, 0, T]]); Nn = np.vstack([Nn, W, W]); A, B = b0 + pos[rim[:, 0]], b0 + pos[rim[:, 1]]; k_ = len(r); F += [np.stack([B, A, A + k_], 1), np.stack([B, A + k_, B + k_], 1)]
    F = np.vstack(F); print(p, 'blade', len(V), len(F), 'outline', len(rim)); return V.astype('f4'), Nn.astype('f4'), F.astype('i4')
for p in 'OD': out[p + 'bv'], out[p + 'bn'], out[p + 'bf'] = blade(p, {'O': 16, 'D': 12}[p])
# --- inflated form: solve the pressure equation inside the outline, like blowing up a balloon; f = z^2 - u is smooth across the seam
s = open(f'{HERE}/../ozen-flow-launch/storyboard/chrome-data.js').read(); w, h, z = re.search(r'w:(\d+),h:(\d+),z:"([^"]+)"', s).groups(); w, h = int(w), int(h)
b = np.frombuffer(gzip.decompress(base64.b64decode(z)), 'u1'); d = (b[:w * h].astype('i8') << 8 | b[w * h:]).reshape(h, w); F = (np.cumsum(np.cumsum(d, 1) & 65535, 1) & 65535) / 65535 * 64 - 4
x0, y0, x1, y1 = 40, 50, 460, 440; st = 1.; X, Y = np.meshgrid(np.arange(x0, x1, st), np.arange(y0, y1, st)); D = np.full(X.shape, -4.)
O = F[1188 - 0 - 1188:960, :1188] if False else F[0:960, :1188]; DD = F[960:960 + 252, :684]
def put(src, box, res, dx=0):
    u, v_ = (X - dx - box[0]) * res - .5, (Y - box[1]) * res - .5; g = N.map_coordinates(src, [v_, u], order=1, mode='constant', cval=-4.); np.maximum(D, g, out=D)
put(O, (52, 109), 3)
DX = sorted({round(float(a), 2) for a in (-61, 61)}); [put(DD, (194.5, 72.2), 6, a) for a in map(float, os.environ.get('DASH', '-61,61').split(','))]
D = N.gaussian_filter(D, .8); I = D > 0; idx = np.full(D.shape, -1); idx[I] = np.arange(I.sum()); n = I.sum(); jj, ii = np.nonzero(I); r, c, vv = [np.arange(n)], [np.arange(n)], [np.full(n, 4. + .0012)]
for a, b_ in ((0, 1), (0, -1), (1, 0), (-1, 0)): q = idx[jj + a, ii + b_]; k = q >= 0; r.append(np.arange(n)[k]); c.append(q[k]); vv.append(np.full(k.sum(), -1.))
u = np.zeros(D.shape); u[I] = splu(coo_matrix((np.concatenate(vv), (np.concatenate(r), np.concatenate(c))), shape=(n, n)).tocsc()).solve(np.ones(n)); edt = N.distance_transform_edt(~I); u = np.where(I, u, -9. * edt); u = N.gaussian_filter(u, 1.6)
out['pu'] = u.astype('f4'); out['pg'] = np.array([x0, y0, st]); print('puff', u.shape, 'half depth %.1f' % np.sqrt(u.max())); np.savez(sys.argv[2], **out)
