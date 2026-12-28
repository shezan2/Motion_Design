"""The loading bar: liquid chrome in a glass tube. Builds any frame of the 12 s loop. Lights, materials and tone come from ../ozen-six-materials/scene.py."""
import sys, os, math, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../ozen-six-materials')); import scene as S
from scene import U, Vector, Matrix, N, NT, place, P, WHITE, ICE, WARM, hexc, bpy, cy, r, sc, mesh, link, marching_cubes
FPS, TOTAL = 30, 360
S1, S2, S3, S4, S5, S6 = 0, 66, 111, 150, 225, 318                       # wide, chase, end-on, stuck, payoff, rewind
XL, XR, RO, RI, RL = -212., 212., 58., 50.5, 49.5                          # tube ends, outer / inner glass radius, liquid radius
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
eo = lambda a, b, x, p=3.: 1 - (1 - np.clip((x - a) / (b - a), 0, 1)) ** p
# --- the number: surges and pauses, like something being pumped
def target(f):
    f = f % TOTAL
    if f < S2: return 3 + 8 * eo(2, 17, f) + 13 * eo(27, 46, f) + 3 * ss(50, 66, f)
    if f < S3: return 27 + 33 * ss(S2 - 22, S3 + 12, f) / 1.
    if f < S4: return 58 + 41 * np.clip((f - S3) / (143 - S3), 0, 1) ** 1.35
    if f < S5: return 99
    if f < S6: return 100
    return 3 + 97 * (1 - ss(S6 + 3, S6 + 27, f))
PCT = np.array([target(f) for f in range(TOTAL)])
NUM = np.minimum(np.round(PCT), 100).astype(int); NUM[S4 - 7:S5] = 99
xof = lambda p: XL + 6 + np.where(p >= 100, 412., 58 + (p - 3) * (330 / 96))
# the front follows the number on a spring, so it overshoots and sloshes; run a few loops until it repeats
def sim():
    T = xof(PCT).astype(float); T[S5 - 1] = xof(99.6); q, v, X, V = T[0], 0., np.zeros(TOTAL), np.zeros(TOTAL); w, z = 2 * math.pi * 3.1, .30
    for f, a in ((S4 + 24, 7), (S4 + 47, 11)): T[f:f + 5] += a * np.sin(np.linspace(.4, math.pi - .3, 5)) * 2.0      # two attempts at the last percent
    for _ in range(3):
        for f in range(TOTAL):
            if f in (S4, S5): q, v = T[f] - (0 if f == S5 else 9), 0.                                # cuts
            for _s in range(20): v += (w * w * (T[f] - q) - 2 * z * w * v) / 600; q += v / 600
            X[f], V[f] = min(q, XR - 6), v
    return X, V
FX, FV = sim(); AMP = np.zeros(TOTAL); a = 0.
for _ in range(3):
    for f in range(TOTAL): a = max(a * .90, min(1., abs(FV[f]) / 520)); AMP[f] = a
BEADS = [(-84, 9.5), (-34, 6), (8, 12), (56, 5), (98, 8.5), (138, 4.6)]                                            # stray beads lying in the tube, swallowed as the front arrives
ax = np.random.default_rng(4); SPL = [(ax.uniform(-185, 185), ax.uniform(0, 2 * math.pi), ax.uniform(45, 175), 4.5 + 17 * ax.random() ** 2.2, ax.uniform(.7, 1.2)) for _ in range(30)]
def smax(a, b, k): h = np.clip(.5 + .5 * (a - b) / k, 0, 1); return b * (1 - h) + a * h + k * h * (1 - h)
def smin(a, b, k): return -smax(-a, -b, k)
def grid(x0, x1, y1, z1, st): return [np.arange(p, q + st, st, 'f4') for p, q in ((x0, x1), (-y1, y1), (-z1, z1))]
def surf(f, ax_, st, mat, soft=.6):
    f = N.gaussian_filter(f, soft); v, t, n, _ = marching_cubes(f, 0., gradient_direction='ascent'); v = v * st + [a_[0] for a_ in ax_]
    fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); n = n if (fn * n[t].sum(1)).sum() > 0 else -n
    vol = (np.einsum('ij,ij->i', fn, v[t].mean(1))).sum()                                                              # outward faces enclose positive volume
    if vol < 0: t = t[:, ::-1]; n = -n
    return link('liquid', mesh('liquid', v, t, n, mat))
def add_drop(f, axs, x, y, z, rr, k):                                    # melt a sphere into the field, touching only the cells near it
    m = rr + k * 2 + 4; ix = [slice(max(0, np.searchsorted(a_, c - m)), np.searchsorted(a_, c + m)) for a_, c in zip(axs, (x, y, z))]
    if any(s.stop - s.start < 2 for s in ix): return
    X, Y, Q = np.meshgrid(*[a_[s] for a_, s in zip(axs, ix)], indexing='ij'); g = rr - np.sqrt((X - x) ** 2 + (Y - y) ** 2 + (Q - z) ** 2); f[tuple(ix)] = smax(g, f[tuple(ix)], k)
def fluid(X, Y, Q, fr, st):                                              # bar of liquid: tube wall on the outside, a rolling convex front
    t = fr / FPS; w = 2 * math.pi / 12; A = AMP[fr % TOTAL]; xf = FX[fr % TOTAL]; v = np.clip(FV[fr % TOTAL] / 600, -1, 1); rho2 = Y * Y + Q * Q
    d = np.sqrt((X - np.clip(X, XL + RO, XR - RO)) ** 2 + rho2); near = np.exp(-np.clip(xf - X, 0, None) / 70)
    rip = np.sin(X * .085 - t * w * 31) * .5 + np.sin(X * .047 + Q * .05 + t * w * 19) * .5; rad = RL - (1 - rip) * (.25 + 2.6 * A) * (.35 + near) - 1.5 * near * A
    sway = 7 * A * np.sin(Y * .06 + t * w * 23) + 5 * A * np.sin(Q * .07 - t * w * 17) + .9 * np.sin(Y * .05 + t * w * 9)
    nose = xf - X + sway - rho2 / (2 * 84) * (1 + .7 * v)
    return smin(rad - d, nose, 9. if xf < XR - 12 else 1.)
PU, GX, GY, GS = N.spline_filter(N.gaussian_filter(S.PU, 1.), 3), S.GX, S.GY, S.GS
def ofield(X, Y, Q, wob, tt):
    dx = wob * 2.4 * np.sin(Y * .05 + tt * 11); dy = wob * 2.4 * np.sin(X * .055 - tt * 9); dz = wob * 2.6 * np.sin(np.hypot(X, Y) * .08 - tt * 13)
    u = N.map_coordinates(PU, [(250 - Y + dy - GY) / GS, (X + 250 + dx - GX) / GS], order=3, prefilter=False, mode='nearest') * 1.05; g = u - (Q + dz) ** 2; return g / np.sqrt(4 * np.abs(u) + 4 * (Q + dz) ** 2 + 60)
# payoff clock: a fast hit, a slow hang, then the snap. The rewind plays the same clock backwards.
def burst(f):                                                            # -> how far the explosion has travelled (0..1 hang, up to 3 gone), how much of the logo has formed, its wobble
    if S5 <= f < S6 + 4:
        q = f - S5; b = .62 * eo(1, 7, q, 2.4) + .46 * np.clip((q - 4) / 19, 0, 1) + 2.4 * np.clip((q - 21) / 12, 0, None) ** 1.5; lg = ss(19, 28, q); w = 1.7 * math.exp(-max(0, q - 26) / 7.) if q > 22 else 0
        if f >= S6 - 6: w += .9 * ss(S6 - 6, S6 + 4, f)
        return b if q < 60 else 9., lg, w
    if S6 + 4 <= f < S6 + 26: k = (f - S6 - 4) / 17; return max(0., 1.9 * (1 - k) ** 1.3 if k < 1 else 0.), 1 - ss(0, .62, k), .9
    return 0., 0., 0.
def liquid(fr, mat, st, win=None):
    b, lg, w = burst(fr); xf = FX[fr % TOTAL]
    if b <= 0 and lg <= 0:
        a_ = grid(max(XL, win[0]) if win else XL, min(XR, win[1]) if win else min(XR, max(xf + 26, XL + 60)), RL + 3, RL + 3, st); X, Y, Q = np.meshgrid(*a_, indexing='ij'); f = fluid(X, Y, Q, fr, st); xs = [(x, rr) for x, rr in BEADS if xf < x + 22]
        o = surf(np.pad(f, 1, constant_values=-5)[tuple([slice(None)] * 3)], [x_ - st for x_ in a_], st, mat); t = fr / FPS
        for i, (x, rr) in enumerate(xs):                                 # beads: flattened, shivering as the front gets close
            c = math.exp(-max(0, x - xf - 10) / 45); bx = x + c * 5 + math.sin(t * 2 * math.pi * 3 + i * 2) * .5 * c; me = bpy.data.meshes.new('bead'); import bmesh; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=1); [setattr(q, 'smooth', True) for q in bm.faces]; bm.to_mesh(me); bm.free(); me.materials.append(mat); q = link('bead', me); q.parent = o; sx = 1 + .12 * c * math.sin(t * 2 * math.pi * 5 + i); q.scale = (rr * sx * 1.06, rr * .86 / sx, rr * 1.06); q.location = (bx, -math.sqrt(max(0, RI ** 2)) + rr * .86 + .3, 0)
        return o
    if lg >= 1:                                                          # the finished logo: a finer mesh, because its rim catches thin highlights
        st = st * .62; a_ = grid(-208, 208, 196, 34, st); X, Y = np.meshgrid(a_[0], a_[1], indexing='ij'); f = np.stack([ofield(X, Y, np.full_like(X, z), w, fr / FPS) for z in a_[2]], 2).astype('f4'); return surf(f, a_, st, mat, 1.3)
    a_ = grid(-240, 240, 212, 104, st); X, Y, Q = np.meshgrid(*a_, indexing='ij'); t = fr / FPS; e = min(b, 1.25) * (1 - ss(.35, 1, lg)); Y2 = Y - e * (26 * np.sin(X * .021 + .6) + 13 * np.sin(X * .049 + 2.1)); Q2 = Q - e * 18 * np.sin(X * .031 + 1.); d = np.sqrt((X - np.clip(X, XL + RO, XR - RO)) ** 2 + Y2 * Y2 + Q2 * Q2)
    bar = RL * (1 - .42 * min(1, e)) - d + e * (12 * np.sin(X * .044 + 1) * np.sin(np.arctan2(Q2, Y2) * 2 + X * .03) + 8 * np.sin(X * .083 + Y * .05) + 4 * np.sin(Q * .09 - X * .06 + 2))
    if fr >= S6: xb = FX[fr % TOTAL]; bar = smin(bar, xb - X - (Y * Y + Q * Q) / 168, 9.)
    f = bar if lg <= 0 else bar * (1 - lg) + (ofield(X, Y, Q, w, t) if lg > 0 else 0) * lg
    if e > .02:
        for x, th, far, rr, sp in SPL:                                   # thrown drops on fraying threads, pulled home as the logo forms
            q = e ** .8 * sp
            for j, u in enumerate((1., .80, .62, .46, .31, .18)): h = RL * .6 + far * q * u; rj = rr * (1, .5, .36, .36, .5, .8)[j] * min(1, e * 3) * (1 - .5 * max(0, q - .9) * (j > 0)); add_drop(f, a_, x * (1 + .10 * q * u), math.cos(th) * h * .95 - 14 * q * q * u, np.clip(math.sin(th) * h, -86, 86), rj, 11. if j else 8.)
    f = np.pad(f, 1, constant_values=-5); return surf(f, [x_ - st for x_ in a_], st, mat)
def prof(R, n=260):                                                       # capsule outline: x and radius along its length, with normals
    c = R - 0.; s = np.linspace(0, 1, n); L = XR - XL - 2 * RO; arc = math.pi / 2 * c; T = L + 2 * arc; d = s * T; x, y, nx, ny = [np.zeros(n) for _ in range(4)]
    for i, q in enumerate(d):
        if q < arc: a_ = q / c; x[i], y[i], nx[i], ny[i] = XL + RO - c * math.cos(a_), c * math.sin(a_), -math.cos(a_), math.sin(a_)
        elif q < arc + L: x[i], y[i], nx[i], ny[i] = XL + RO + q - arc, c, 0, 1
        else: a_ = (q - arc - L) / c; x[i], y[i], nx[i], ny[i] = XR - RO + c * math.sin(a_), c * math.cos(a_), math.sin(a_), math.cos(a_)
    return x, y, nx, ny
def lathe(R, m=160, n=260):
    x, y, nx, ny = prof(R, n); th = np.arange(m) / m * 2 * math.pi; V = np.stack([np.repeat(x, m), np.outer(y, np.cos(th)).ravel(), np.outer(y, np.sin(th)).ravel()], 1); Nn = np.stack([np.repeat(nx, m), np.outer(ny, np.cos(th)).ravel(), np.outer(ny, np.sin(th)).ravel()], 1)
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m), indexing='ij'); i, j = i.ravel(), j.ravel(); k = (j + 1) % m; a_, b_, c, d = i * m + j, i * m + k, (i + 1) * m + k, (i + 1) * m + j; return V, Nn, np.stack([a_, b_, c, d], 1)
def glass():
    t = NT('glass'); L = t.nt.links.new; gl = t.n('BsdfGlass', IOR=1.46, Roughness=0., Color=(.975, .99, 1, 1)); mx = t.n('MixShader'); L(t.n('LightPath').outputs['Is Shadow Ray'], mx.inputs[0]); L(gl.outputs[0], mx.inputs[1]); L(t.n('BsdfTransparent', Color=(.86, .9, .97, 1)).outputs[0], mx.inputs[2]); L(mx.outputs[0], t.out.inputs[0]); return t.m
def tri(q): return np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
def orient(V, F, Nn): fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); bad = (fn * Nn[F].sum(1)).sum(1) < 0; F = F.copy(); F[bad] = F[bad][:, ::-1]; return F
def tube(mat):
    Vo, No, q = lathe(RO); Vi, Ni, _ = lathe(RI); V = np.vstack([Vo, Vi]); n = np.vstack([No, -Ni]); F = np.vstack([tri(q), tri(q) + len(Vo)]); return [link('tube', mesh('tube', V, orient(V, F, n), n, mat))]
_sh = None
def shards(mat, b, fr, vb):                                               # the tube, broken into curved pieces along jagged cracks
    global _sh
    if _sh is None:
        rg = np.random.default_rng(21); Vo, No, q = lathe(RO, 240, 460); Vi, _, _ = lathe(RI, 240, 460); c = Vo[q].mean(1); k = 46; sx = rg.uniform(XL, XR, k); st = rg.uniform(0, 2 * math.pi, k); sd = np.stack([sx, RO * np.cos(st), RO * np.sin(st)], 1); w = c + np.stack([4 * np.sin(c[:, 1] * .23 + c[:, 2] * .31), 4 * np.sin(c[:, 0] * .27), 4 * np.sin(c[:, 0] * .21 + 2)], 1); own = np.argmin(((w[:, None] - sd[None]) ** 2).sum(2), 1); _sh = []
        for s in range(k):
            Q = q[own == s]
            if len(Q) < 12: continue
            u, inv = np.unique(Q, return_inverse=True); Q = inv.reshape(-1, 4); m = len(u); A, B = Vo[u], Vi[u]; e = np.vstack([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]]); _, i, cn = np.unique(np.sort(e, 1), axis=0, return_index=True, return_counts=True); rim = e[i[cn == 1]]; A, B = A.copy(), B.copy()
            for _ in range(14):                                          # ease the stair-steps of the mesh into a clean break
                for P_, rad in ((A, RO), (B, RI)): ac = np.zeros_like(P_); ct = np.zeros(m); [(np.add.at(ac, rim[:, a_], P_[rim[:, 1 - a_]]), np.add.at(ct, rim[:, a_], 1)) for a_ in (0, 1)]; h = ct == 2; P_[h] = P_[h] * .5 + ac[h] / 2 * .5; ax_ = np.clip(P_[:, 0], XL + RO, XR - RO); q_ = P_ - np.stack([ax_, 0 * ax_, 0 * ax_], 1); P_[:] = P_ - q_ + q_ / np.linalg.norm(q_, axis=1)[:, None] * rad
            cc = A.mean(0)
            a0, a1, b0, b1 = A[rim[:, 0]], A[rim[:, 1]], B[rim[:, 0]], B[rim[:, 1]]; R4 = np.stack([a0, a1, b1, b0], 1).reshape(-1, 3); nn = np.cross(a1 - a0, b0 - a0); nn /= np.maximum(np.linalg.norm(nn, axis=1), 1e-9)[:, None]; sg = np.sign(((a0 + a1) / 2 - cc)[:, None] @ nn[:, :, None])[:, 0]; nn *= np.where(sg == 0, 1, sg); ac = np.zeros((m, 3)); [np.add.at(ac, rim[:, a_], nn) for a_ in (0, 1)]; ac /= np.maximum(np.linalg.norm(ac, axis=1), 1e-9)[:, None]; n4 = np.stack([ac[rim[:, 0]], ac[rim[:, 1]], ac[rim[:, 1]], ac[rim[:, 0]]], 1).reshape(-1, 3); base = 2 * m + np.arange(len(rim))[:, None] * 4; Qs = base + np.arange(4)
            V = np.vstack([A, B, R4]) - cc; nr = np.vstack([No[u], -No[u], n4]); F = orient(V, np.vstack([tri(Q), tri(Q) + m, tri(Qs)]), nr); out = np.array([cc[0] * .012, cc[1], cc[2]]) / RO; vel = out * rg.uniform(60, 150) + np.array([cc[0] * .28, 0, rg.uniform(10, 70)]) + rg.normal(0, 16, 3); _sh.append((V, F, nr, cc, vel, rg.uniform(-1, 1, 3) * 2.1))
    res = []
    for V, F, nr, cc, vel, spin in _sh:
        o = link('shard', mesh('shard', V, F, nr, mat)); o.rotation_mode = 'XYZ'
        for k_, bb in ((0, b), (1, vb)): bb = max(bb, 0); p = cc + vel * bb * 1.15 + np.array([0, -26, 0]) * bb * bb * .6; o.location = tuple(p); o.rotation_euler = tuple(spin * bb); o.keyframe_insert('location', frame=k_); o.keyframe_insert('rotation_euler', frame=k_)
        res.append(o)
    return res
def chrome():
    t = NT('chrome'); t.set(Metallic=1., Base_Color=(.93, .935, .945, 1), Roughness=.012); return t.m
SKIN, MOLTEN, BG = os.environ.get('LOOK') == 'spectra', os.environ.get('LOOK') == 'molten', os.environ.get('BG', 'black')   # LOOK=spectra: a heat-map skin on a plain black or white set
CYCLE = ['#04040F', '#0B2BD6', '#12A8F0', '#2BE3B0', '#8CEB2E', '#F5E14A', '#F59A1F', '#F2443A', '#E04BD8', '#5A1FC0']
def skin(f):                                                               # colour follows which way the surface faces, and slides through the spectrum over time
    t = NT('skin'); L = t.nt.links.new; vt = t.n('VectorTransform', Vector=t.n('NewGeometry').outputs['Normal']); vt.vector_type, vt.convert_from, vt.convert_to = 'NORMAL', 'WORLD', 'CAMERA'; sx = t.n('SeparateXYZ', Vector=vt.outputs[0]); z = t.n('Math', operation='ABSOLUTE'); L(sx.outputs[2], z.inputs[0])
    n1 = t.n('TexNoise', Vector=t.obj(), Scale=.011, Detail=.6, Roughness=.4, Distortion=.4).outputs[0]; ph = t.add(t.add(t.mul(z.outputs[0], -.62), t.add(t.mul(sx.outputs[1], .20), t.mul(sx.outputs[0], .13))), t.add(t.mul(n1, .75), 2. * f / TOTAL + .30)); fr = t.n('Math', operation='FRACT'); L(ph, fr.inputs[0]); k = len(CYCLE)
    em = t.n('Emission', Color=t.ramp(fr.outputs[0], *[(i / k, hexc(CYCLE[i % k])) for i in range(k + 1)], mode='EASE'), Strength=1.25); gl = t.n('BsdfGlossy', Color=(1, 1, 1, 1), Roughness=.25); mx = t.n('MixShader'); mx.inputs[0].default_value = .025; L(em.outputs[0], mx.inputs[1]); L(gl.outputs[0], mx.inputs[2]); L(mx.outputs[0], t.out.inputs[0]); return t.m
def molten(f):                                                             # LOOK=molten: liquid metal, white-hot inside with a darker skin drifting over it; the logo lands glowing and cools to polished metal
    t = NT('molten'); L = t.nt.links.new; f = f % TOTAL; w = 2 * math.pi * f / TOTAL; cool = ss(S5 + 30, S6 - 22, f) * (1 - ss(S6 - 10, S6 + 8, f))
    vt = t.n('VectorTransform', Vector=t.n('NewGeometry').outputs['Normal']); vt.vector_type, vt.convert_from, vt.convert_to = 'NORMAL', 'WORLD', 'CAMERA'; sx = t.n('SeparateXYZ', Vector=vt.outputs[0]); z = t.n('Math', operation='ABSOLUTE'); L(sx.outputs[2], z.inputs[0])
    def noise(scale, detail, dist, k): x = t.n('TexNoise', Vector=t.obj(), Scale=scale, Detail=detail, Roughness=.55, Distortion=dist); x.noise_dimensions = '4D'; x.inputs['W'].default_value = k * math.sin(w) + .6 * k * math.cos(2 * w); return x.outputs[0]
    heat = t.add(t.add(t.mul(noise(.013, 1., 1.6, 1.4), 1.9 - 1.5 * cool), t.mul(noise(.034, 1., 2.4, 1.8), .30 * (1 - cool))), t.add(t.mul(z.outputs[0], .46), -.86 - .10 * cool))
    col = t.ramp(heat, (0., (0., 0., 0., 1)), (.16, hexc('#1A0200')), (.34, hexc('#8E1400')), (.52, hexc('#F04A00')), (.70, hexc('#FF9A1C')), (.88, hexc('#FFDC7A')), (1., hexc('#FFF4D8'))); k = .55 + .38 * cool
    t.set(Metallic=1., Base_Color=(k, k * .98, k * .96, 1), Roughness=.07 - .04 * cool, Emission_Color=col, Emission_Strength=2.1); return t.m
def walls(z, dark=0.):                                                     # the glowing gradient gives the glass something to bend; dark = one pool of blue behind the last percent
    if SKIN or MOLTEN: t = NT('plain'); em = t.n('Emission', Color=hexc('#030306' if BG == 'black' else '#F6F6F4'), Strength=1. if BG == 'black' else 1.7); t.nt.links.new(em.outputs[0], t.out.inputs[0]); S.wall(t.m, z); return
    if not dark: S.wall(S.sunrise(), z); return
    t = NT('pool'); L = t.nt.links.new; sx = t.n('SeparateXYZ', Vector=t.obj()); dx, dy = t.add(sx.outputs[0], -30.), t.add(sx.outputs[1], 10.); g = t.n('Math', operation='EXPONENT'); L(t.mul(t.add(t.mul(dx, dx), t.mul(dy, dy)), -1 / 260. ** 2), g.inputs[0])
    em = t.n('Emission', Color=t.ramp(g.outputs[0], (0., hexc('#04050C')), (.45, hexc('#0B1546')), (.8, hexc('#2140B8')), (1., hexc('#5A74E6')), mode='EASE'), Strength=.9); L(em.outputs[0], t.out.inputs[0]); S.wall(t.m, z)
def camera(dist, width, py=760, lens_shift_x=0.):
    c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(c); sc.camera = c; c.location = (0, 0, dist * U); c.data.sensor_fit = 'HORIZONTAL'; c.data.sensor_width = 36; c.data.lens = dist * 36 / width; c.data.shift_y = -(960 - py) / 1080; c.data.clip_start = .05; c.data.clip_end = 1000; return c
def Rm(yaw, pitch, roll): return Matrix.Rotation(math.radians(pitch), 4, 'X') @ Matrix.Rotation(math.radians(yaw), 4, 'Y') @ Matrix.Rotation(math.radians(roll), 4, 'Z')
def rig(f):                                                               # where the tube sits in front of the lens: rotation, the point held at the centre, camera distance, frame width, height of centre
    f = f % TOTAL
    if f < S2: k = f / S2; return Matrix.Rotation(math.radians(15 - 4 * k), 4, 'Z') @ Rm(27 - 10 * k, 12 - 3 * k, 0), (-22 + 10 * k, 0, 0), 600, 420, 722
    if f < S3: k = (f - S2) / (S3 - S2); x = FX[min(TOTAL - 1, int(f))] * (1 - f % 1) + FX[min(TOTAL - 1, int(f) + 1)] * (f % 1); return Matrix.Rotation(math.radians(34), 4, 'Z') @ Rm(-34 + 14 * k, 12, 0), (x - 26 + 18 * k, 0, 0), 560, 232, 610
    if f < S4: k = (f - S3) / (S4 - S3); return Matrix.Rotation(math.radians(-14 + 6 * k), 4, 'Z') @ Rm(-62 - 6 * k, 13, 0), (XR - 34, 0, 0), 300 - 16 * k, 172, 690
    if f < S5: k = ss(0, 1, (f - S4) / (S5 - S4)); return Rm(-4 - 10 * k, 8, 0), (112 * k, 0, 0), 1100, 484 - 170 * k, 720
    if f < S6: k = (f - S5) / (S6 - S5); return Rm(-11 + 20 * k, 8 - 1.5 * k, 0), (0, 0, 0), 1300, 480, 760
    k = ss(S6 - 4, TOTAL, f); return Matrix.Rotation(math.radians(15 * k), 4, 'Z') @ Rm(9 + 18 * k, 6.5 + 5.5 * k, 0), (-22 * k, 0, 0), 1300 - 700 * k, 480 - 60 * k, 760 - 38 * k
def lights(f):
    f = f % TOTAL; sh = lambda a, b: (f - a) / (b - a) - .5
    if S2 <= f < S3: k = sh(S2, S3); place(P('top', .1, .35), 110 + 50 * k, 48, 1000, 260, 700, WHITE, 7.); place(P('left', .2), 200, 64, 1000, 80, 620, ICE, 7., 8); place(P('low', .3), -70 + 30 * k, 62, 1000, 110, 560, WARM, 6.); S.world(.5, (.8, .86, 1.)); return 1., -520, 0
    if S3 <= f < S4: k = sh(S3, S4); place(P('top', .1, .35), 95 + 40 * k, 50, 1000, 300, 600, WHITE, 7.); place(P('left', .2), 185, 60, 1000, 90, 620, ICE, 7., 8); place(P('right', .3), -8, 62, 1000, 90, 520, WARM, 6.); S.world(.6, (.8, .86, 1.)); return 1., -620, 0
    if S4 <= f < S5: place(P('spot', .25), 92, 46, 1000, 210, 520, (1., .93, .82), 9.); place(P('strip', .3), -90, 58, 1000, 60, 620, (.35, .5, 1.), 5.); place(P('rim', .2), 192, 70, 1000, 70, 560, ICE, 5.); place(P('rim2', .2), -10, 66, 1000, 80, 420, ICE, 6.); place(P('front', .5), 60, 24, 1000, 500, 260, (.4, .55, 1.), .55); S.world(.16, (.5, .65, 1.)); return 1.15, -260, 1
    m = 1.; sw = (f if f < S2 else f - TOTAL if f >= S6 else 0) / 108. if not S5 <= f < S6 else sh(S5, S6)
    place(P('top', .1, .35), 84 + 40 * sw, 50, 1000, 330, 820, WHITE, 5.); place(P('left', .14), 180 + 24 * sw, 56, 1000, 150, 560, ICE, 3.8, 14); place(P('low', .4), -92 + 30 * sw, 62, 1000, 150, 620, (1., .72, .42), 2.4); place(P('right', .3, .4), -20 + 40 * sw, 58, 1000, 90, 560, WHITE, 5., -8); place(P('dusk', .5), -90, 26, 1000, 900, 420, (1., .62, .30), .02 + .62 * m); place(P('blue', .5), 90, 24, 1000, 1000, 420, (.22, .36, 1.), .02 + .75 * m); S.world(1.2 - .1 * m, (.8, .85, 1.)); return 1., -420, 0
def build(f, q=1.):                                                        # q: mesh fineness, 1 = final
    for col in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.worlds, bpy.data.cameras): [col.remove(x) for x in list(col)]
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces = 14, 2, 6, 12; cy.sample_clamp_direct = cy.sample_clamp_indirect = 5. if MOLTEN else 2.2; ch, gl = skin(f) if SKIN else molten(f) if MOLTEN else chrome(), glass(); b, lg, _ = burst(f); b1 = burst(f + 1)[0]; macro = S2 <= f < S4; R, p, D, W, py = rig(f)
    win = (FX[f] - 175, FX[f] + 45) if S2 <= f < S3 else ((XR - 290, XR) if S3 <= f < S4 else None); obs = [liquid(f, ch, (1.0 if macro else 1.15 if b <= 0 and lg <= 0 else 1.75) / q, win)]
    if b <= 0 and lg <= 0 and not S5 + 1 < f < S6: obs += tube(gl)
    elif b < 5: obs += shards(gl, b, f, b1)
    e, z, dark = lights(f); walls(z, dark); e0 = bpy.data.objects.new('rig', None); sc.collection.objects.link(e0); e0.rotation_mode = 'QUATERNION'
    for o in obs: o.parent = e0
    cam = camera(D, W, py)
    for k in (0, 1):
        R, p, D, W, py = rig(f + k if (f + k) % TOTAL not in (S2, S3, S4, S5) or k == 0 else f); M = R @ Matrix.Diagonal((U, U, U, 1)) @ Matrix.Translation([-c for c in p]); l, qn, s = M.decompose(); e0.location, e0.rotation_quaternion, e0.scale = l, qn, s; [e0.keyframe_insert(c, frame=k) for c in ('location', 'rotation_quaternion', 'scale')]
    sc.frame_set(0); r.use_motion_blur = bool(macro or 0 < b < 5); r.motion_blur_shutter = .5; r.motion_blur_position = 'START'; return e
def box(f):                                                               # rows that need full detail; the empty glow outside them is rendered small
    f = f % TOTAL
    return (330, 1130) if f < S2 or f >= S6 + 27 else None if f < S3 else (110, 1180) if f < S4 else (360, 1130) if f < S5 else (300, 1230) if 275 <= f < S6 - 6 else None
