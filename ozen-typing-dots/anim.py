"""python anim.py OUTDIR FONT.ttf [--frames 0:360] [--step 1] [--list 0,54] [--pct 100] [--samples 20]   (SHAPES=shapes.npz)  One PNG per frame; finished frames are kept."""
import argparse, os, time, math, numpy as np, dots as D, moves as M
from dots import bpy, sc, r, S, FL, hexc, place, P, WHITE, link, mesh, marching_cubes, NT
from moves import CUT, X, ss, cl, out, spring
def key(o, fn, t):                                                       # fn(t) -> location, scale, rotation; keyed either side so motion blur is real
    for k in (-1, 0, 1):
        l, s, q = fn(t + k / 30); o.location, o.scale, o.rotation_euler = l, s, q
        for c in ('location', 'scale', 'rotation_euler'): o.keyframe_insert(c, frame=k)
Z = (0, 0, 0)
def balls(t, fn, rr=27.): [key(D.ball(0, 0, 0, 1), (lambda q, i=i: (lambda p, s, g: (p, (rr * g / math.sqrt(s), rr * g * s, rr * g / math.sqrt(s)), Z))(*fn(q, i))), t) for i in range(3)]
def keep(name, make):                                                    # slow shapes are built once
    me = bpy.data.meshes.get('keep_' + name)
    if me: return link(name, me)
    o = make(); o.data.name = 'keep_' + name; o.data.use_fake_user = True
    for m in o.data.materials: m.name = 'keep_' + m.name; m.use_fake_user = True
    return o
def bub(t, fn): key(keep('bubble', lambda: D.bubble(D.COB)), fn, t)
def bigk(font):
    m = bpy.data.materials.get('keep_stone')
    def make(): st = D.stone(); st.name = 'stone'; o = D.bigk(font, st); o.data['low'], o.data['mid'] = o['low'], o['mid']; return o
    o = keep('k', make); return o, o.data['low'], o.data['mid']
def blob(t):                                                             # three balls flow into one
    u = (t - CUT['s6']) / (M.MERGE - CUT['s6']); e = ss(u) ** 1.3; st = 4.; g = [np.arange(a, b, st) for a, b in ((-250, 250), (-120, 230), (-120, 120))]; A, B, C = np.meshgrid(*g, indexing='ij'); d = None; k = 46.
    for i in range(3): p = np.array(M.frenzy(CUT['s6'], i)) * [1.2, 1, 1]; p = p * (1 - e) + np.array((0, 44, 0)) * e; q = np.sqrt((A - p[0]) ** 2 + (B - p[1]) ** 2 + (C - p[2]) ** 2) - (36 + 30 * e); h = 0 if d is None else np.clip(.5 + .5 * (q - d) / k, 0, 1); d = q if d is None else q * (1 - h) + d * h - k * h * (1 - h)
    v, f, n, _ = marching_cubes(-d.astype('f4'), 0., gradient_direction='ascent'); v = v * st + [x[0] for x in g]; fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); c = np.array([0, 44, 0]); n = -n if (n * (v - c)).sum() < 0 else n
    if (fn * n[f].sum(1)).sum() < 0: f = f[:, ::-1]
    link('blob', mesh('blob', v, f, n, NT('chrome').set(Metallic=1., Base_Color=(.93, .935, .945, 1), Roughness=.012).m))
RG = np.random.default_rng(11); CH = [dict(a=RG.uniform(0, 2 * math.pi), s=(1.8 + 8.5 * RG.random() ** 3) if i < 190 else RG.uniform(.6, 1.5), v=RG.uniform(120, 640), up=80 + 760 * RG.random() ** 1.5, r=RG.uniform(0, 6, 3), w=RG.uniform(-9, 9, 3), m=int(RG.integers(6)), k=RG.uniform(.55, 1.)) for i in range(380)]
def chips(t, mat):
    import bmesh; ms = []
    for i in range(6):
        g = np.random.default_rng(i); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1); [setattr(q, 'co', q.co * float(g.uniform(.7, 1.2))) for q in bm.verts]; me = bpy.data.meshes.new('chip'); bm.to_mesh(me); bm.free(); me.materials.append(mat); ms.append(me)
    if t < M.LAND: return
    def pos(c, q):
        u = M.slow(q - M.LAND); g = 1500.; y0 = FL + c['s'] * .7; tl = 2 * c['up'] / g; w = min(u, tl); d = 90 * c['k'] + c['v'] * w * (1 + 0) + (c['v'] * .05 * (1 - math.exp(-8 * (u - tl))) if u > tl else 0); return ((math.cos(c['a']) * d * 1.1, y0 + max(0., c['up'] * w - g / 2 * w * w), math.sin(c['a']) * d * .8 + 20), (c['s'], c['s'] * .8, c['s']), tuple(c['r'] + c['w'] * w))
    for c in CH: key(link('chip', ms[c['m']]), lambda q, c=c: pos(c, q), t)
def cracked(col, u):                                                     # the floor breaks outwards from the landing
    o = D.cyc(col, .7)
    if u <= 0: return
    t = NT('set2'); tc = t.n('TexCoord').outputs['Object']; mp = t.n('VectorMath', operation='MULTIPLY'); t.nt.links.new(tc, mp.inputs[0]); mp.inputs[1].default_value = (1, 0, 1); flat = mp.outputs[0]; wob = t.n('VectorMath', operation='ADD'); t.nt.links.new(flat, wob.inputs[0]); nz = t.n('TexNoise'); nz.inputs['Scale'].default_value = .03; nz.inputs['Detail'].default_value = 6; t.nt.links.new(flat, nz.inputs['Vector']); sc_ = t.n('VectorMath', operation='SCALE'); t.nt.links.new(nz.outputs['Color'], sc_.inputs[0]); sc_.inputs['Scale'].default_value = 34; t.nt.links.new(sc_.outputs[0], wob.inputs[1])
    vo = t.n('TexVoronoi', feature='DISTANCE_TO_EDGE'); vo.inputs['Scale'].default_value = .0125; t.nt.links.new(wob.outputs[0], vo.inputs['Vector']); ln = t.n('VectorMath', operation='LENGTH'); t.nt.links.new(flat, ln.inputs[0]); R = 250 * out(u / .10); near = t.n('MapRange', From_Min=R * .35, From_Max=R, To_Min=.034, To_Max=0., Value=ln.outputs['Value']).outputs[0]
    cmp_ = t.n('MapRange', From_Min=0., To_Min=1., To_Max=0., Value=vo.outputs['Distance']); t.nt.links.new(t.add(near, .0004), cmp_.inputs['From Max']); gate = t.n('MapRange', From_Min=R * .8, From_Max=R, To_Min=1., To_Max=0., Value=ln.outputs['Value']).outputs[0]; c = t.mul(cmp_.outputs[0], gate); mx = t.n('Mix', data_type='RGBA'); t.nt.links.new(c, mx.inputs[0]); mx.inputs[6].default_value = col; mx.inputs[7].default_value = tuple(x * .07 for x in col[:3]) + (1,); t.set(Base_Color=mx.outputs[2], Roughness=.7, Specular_IOR_Level=.3, Normal=t.bump(t.mul(c, -1.), .9, 6.)); o.data.materials.clear(); o.data.materials.append(t.m)
def popped(t):                                                           # what is left of the bubble
    g = np.random.default_rng(4); u = t - 1.86
    if not 0 <= u < .5: return
    m = NT('drop'); m.set(Base_Color=D.COB, Roughness=.16, Coat_Weight=1.)
    for _ in range(26):
        a = g.uniform(0, 2 * math.pi); p = np.array([math.cos(a) * 150, 22 + math.sin(a) * 70, -30]); v = np.array([math.cos(a) * g.uniform(120, 520), math.sin(a) * g.uniform(80, 420) + 90, g.uniform(-60, 340)]); s = g.uniform(3, 9); o = D.ball(0, 0, 0, 1); o.data.materials.clear(); o.data.materials.append(m.m); f = lambda q, p=p, v=v, s=s: (tuple(p + v * max(0, q - 1.86) + np.array([0, -900, 0]) * max(0, q - 1.86) ** 2), (max(.01, s * (1 - cl((q - 1.86) / .42) ** 2)),) * 3, Z); key(o, f, t)
def build(f, font):                                                      # -> exposure
    t = f / 30; n = M.shot(f); D.clear(); D.r.use_motion_blur = True; u = t - CUT[f's{n}']; cam = [1100, 410, 9, -5, [4, 34, 0], 760]; e = 1.
    typing = lambda q, i: ((X[i], M.calm(q, i)[0], 26), M.calm(q, i)[1], 1.); full = lambda q: ((0, 22, -34), (1, 1, 1), Z)
    if n == 1: D.cyc(D.CREAM); bub(t, full); balls(t, typing); e = D.light('day')
    if n == 2:
        D.cyc(D.CREAM); balls(t, lambda q, i: (M.fall(q, i), 1., 1.)); popped(t); k = ss((u - .05) / .55); cam = [1100, 410 - 10 * k, 9, -5 + 5 * k, [4 - 4 * k, 34 - 74 * k, 0], 760]; e = D.light('day') * (1 - .34 * ss((u - .15) / .5))
        if u < .085: bub(t, lambda q: ((0, 22, -34), (1 + 1.6 * max(0, q - 1.8),) * 3, Z))
    if n == 3:
        D.cyc(D.HEAT, .4); hit = [t - a for a, _ in M.TAPS3 if a <= t]; h = min(hit) if hit else 9.; sq = 1 - .07 * math.exp(-14 * h) * math.cos(40 * h); bub(t, lambda q: ((0, 22 - 160 * (1 - sq), -34), (2 - sq, sq, 1), Z)); balls(t, lambda q, i: ((X[i], M.angry(q, i)[0], 30), M.angry(q, i)[1], 1.)); e = D.light('heat'); a, b = M.shake(h, 1.6); cam = [520, 262 - 26 * out(u / 1.3), 6, 36 - 6 * out(u / 1.3), [34 + a, 34 + b, 20], 700]
    if n == 4:
        D.cyc(D.NIGHT, .5); tr = lambda q: ss((q - 5.18) / .06) * (1 - ss((q - 5.52) / .12)); balls(t, lambda q, i: ((X[i] + (2.1 * tr(q) * math.sin(2 * math.pi * 14 * q) if i == 1 else 0), FL + 27, 20), 1., 1.)); e = D.light('spot') * (.12 if f - 132 in (0, 1, 3) else 1.); cam = [1100, 352 - 22 * ss(u / 1.6), 15, 0, [0, -46, 0], 760]
    if n == 5:
        D.cyc(D.HEAT, .4); balls(t, lambda q, i: (M.frenzy(q, i), 1., 1.)); e = D.light('heat'); h = min([t - a for a, _ in M.hits5() if a <= t] or [9.]); a, b = M.shake(h, 1.5 + 2.5 * u); cam = [480, 400 - 74 * (u / 1.2) ** 1.4, -3, -18 + 12 * u / 1.2, [a, 18 + b, 0], 760]
    if n == 6:
        D.cyc(D.HEAT, .4); e = D.light('heat'); place(P('front', .4), 70, 30, 1000, 420, 200, (.35, .5, 1.), .8); a, b = M.shake(t - M.MERGE, 7.); cam = [1100, 480, 5, 0, [a, 20 + b, 0], 760]
        if t < M.MERGE - .01: blob(t)
        else: key(D.ball(0, 0, 0, 1), lambda q: (lambda s: ((0, s[2], 0), (s[0], s[1], s[0]), Z))(M.big(max(q, M.MERGE))), t)
    if n == 7:
        D.cyc(D.NIGHT, .5); e = D.light('spot'); o, low, mid = bigk(font); g = lambda q: .03 + 1.2 * cl((q - CUT['s7'] - .2) / .78) ** 2.3; key(o, lambda q: ((-mid * g(q), 470, 10), (g(q), g(q), g(q) * 1.35), Z), t); cam = [1500, 480, 34, 0, [0, -60, 10], 760]
    if n == 8:
        o, low, mid = bigk(font); w = t - M.LAND; cracked(D.HEAT, w); key(o, lambda q: ((-mid, FL - low - 6 + 2900 * max(0, M.LAND - q), 0), (1, 1, 1), (0, 0, math.radians(-3 + (2.2 * math.exp(-10 * (q - M.LAND)) * math.cos(38 * (q - M.LAND)) if q > M.LAND else 2.2)))), t); chips(t, o.data.materials[0]); place(P('sun', .05), 132, 58, 1500, 60, 60, (1., .84, .64), 950.); place(P('sky', .5), 60, 40, 1500, 900, 900, (1., .62, .38), .5); S.world(.12, (1., .75, .6)); e = 1.; a, b = M.shake(w, 15.); k = ss((w - .1) / 1.6); cam = [640, 440 - 28 * k - 26 * math.exp(-7 * max(0, w)), 5, -16 + 9 * k, [a * .7, 38 + b, 0], 760]
    if n == 9:
        D.cyc(D.CREAM); e = D.light('day')
        if t < M.UP + .42: o, low, mid = bigk(font); key(o, lambda q: ((-mid, FL - low - 6 + M.scroll(q), 0), (1, 1, 1), (0, 0, math.radians(-3 * (1 - ss((q - M.UP) / .2))))), t)
        if t >= M.POP: bub(t, lambda q: ((0, 22 - 40 * (1 - spring(q - M.POP, 24, 11)), -34), (max(.01, spring(q - M.POP, 24, 11)),) * 3, Z))
        if t >= M.POP + .08: balls(t, lambda q, i: ((X[i], M.calm(q, i)[0], 26), M.calm(q, i)[1], max(.001, spring(q - M.POP - .06 - .05 * i, 24, 12))))
    D.rig(*cam); sc.frame_set(0); r.motion_blur_shutter = .55; r.motion_blur_position = 'CENTER'; return e
BOX = {1: (180, 1300), 2: (120, 1300), 3: (0, 1440), 4: (380, 1280), 5: (120, 1300), 6: (0, 1300), 7: (420, 1340), 8: None, 9: (0, 1300)}   # rows rendered at full detail; the rest is a plain gradient
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); A = ap.add_argument; A('out'); A('font'); A('--frames', default='0:360'); A('--list'); A('--pct', type=int, default=100); A('--samples', type=int, default=20); A('--step', type=int, default=1); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    for f in ([int(x) for x in a.list.split(',')] if a.list else range(*map(int, a.frames.split(':')), a.step)):
        p = f'{a.out}/{f:04d}.png'
        if os.path.exists(p): continue
        q = time.time(); e = build(f, a.font); w = time.time(); S.shoot(p, e, a.samples, a.pct, (150, 1480) if 264 <= f < 304 else BOX[M.shot(f)]); print('FRAME', f, 'build %.1f render %.1f' % (w - q, time.time() - w), flush=True)
