"""The recap, frame by frame. python anim.py OUTDIR TEXDIR FONT.ttf [--frames 0:720] [--step 1] [--list 0,54] [--pct 100] [--samples 16]  (SHAPES=shapes.npz)  One PNG per frame; finished frames are kept."""
import argparse, os, time, math, numpy as np, recap as R
from recap import bpy, S, D, sc, r, U, P, place, NT, link, mesh, hexc, WHITE, WARM, ICE, slab, mat, gold, chrome, picture
from mathutils import Matrix, Vector, Euler
from beats import *
Z = (0, 0, 0); rad = lambda a: tuple(math.radians(x) for x in a); lerp = lambda a, b, k: tuple(x + (y - x) * k for x, y in zip(a, b)); STORE = {}
def kept(name, make):                                                    # slow objects are built once, then copied into each frame
    if name not in STORE:
        STORE[name] = []
        for i, o in enumerate(make()):
            o.data.name = f'keep_{name}_{i}'; o.data.use_fake_user = True
            for m in o.data.materials:
                if not m.name.startswith('keep'): m.name = 'keep_' + m.name
                m.use_fake_user = True
            STORE[name].append((o.data.name, tuple(o.location), tuple(o.rotation_euler), tuple(o.scale))); bpy.data.objects.remove(o)
    out = []
    for n, l, q, s in STORE[name]: o = link(name, bpy.data.meshes[n]); o.location, o.rotation_euler, o.scale = l, q, s; out.append(o)
    return out
def move(objs, t, fn):                                                   # fn(t) -> place, turn in degrees, size; keyed either side so motion blur is real
    e = bpy.data.objects.new('grp', None); sc.collection.objects.link(e); e['rig'] = 1; [setattr(o, 'parent', e) for o in objs]
    for k in (-1, 0, 1):
        l, q, s = fn(t + k / 30); e.location, e.rotation_euler, e.scale = l, rad(q), (max(.001, s),) * 3 if np.isscalar(s) else s
        for c in ('location', 'rotation_euler', 'scale'): e.keyframe_insert(c, frame=k)
    return e
def toward(cam, z, x=0, y=0):                                            # a point on the lens axis, z units from the aim, and the turn that faces the camera
    W_, D_, tilt, yaw, aim, py = cam; q = Matrix.Rotation(math.radians(-yaw), 3, 'Y') @ Matrix.Rotation(math.radians(-tilt), 3, 'X'); return tuple(Vector(aim) + q @ Vector((x, y, z))), tuple(math.degrees(a) for a in q.to_euler())
buoy = lambda: kept('buoy', R.buoy); key = lambda: kept('key', lambda: R.key(gold())); ball = lambda: kept('ball', lambda: R.football(60)); pad = lambda: kept('pad', pad_)
def pad_(): o = R.scale(FONT); bpy.data.objects.remove(o.pop(1)); return o
def digits(s, glow=1.):                                                  # the number on the scale
    t = NT('lcd'); t.set(Base_Color=(0, 0, 0, 1), Emission_Color=(.85, 1., .95, 1), Emission_Strength=1.1 * glow); c = bpy.data.curves.new('n', 'FONT'); c.body = s; c.font = bpy.data.fonts.load(FONT, check_existing=True); c.size = 40; c.align_x = 'CENTER'; n = link('n', c); bpy.context.view_layer.update(); q = bpy.data.meshes.new_from_object(n.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(n); q.materials.clear(); q.materials.append(t.m); n = link('n', q); n.location = (0, 40, 7); return n
def scroll(objs, px, H):                                                 # move a tall page inside the phone; px = page pixels scrolled, H = page height
    m = objs[2].data.materials[0]; q = next(n for n in m.node_tree.nodes if n.type == 'MAPPING'); s = 844 / H; h = q.get('h') or 1 / q.inputs['Scale'].default_value[1]; q['h'] = h; q.inputs['Scale'].default_value[1] = s / h; q.inputs['Location'].default_value[1] = .5 * s + 1 - s - px / H
# --- water: a dark, glossy surface with rings running out from each splash
WL = -94.
def height(x, z, t):
    h = 1.1 * np.sin(x * .021 + t * 1.7) * np.sin(z * .017 - t * 1.3) + .6 * np.sin(x * .05 - z * .034 + t * 2.3)
    for t0, a, w in ((SPLASH, 15., 38.), (RISE + .12, 7., 26.), (SPLASH + .34, 5., 30.), (NUDGE, 6., 26.)):
        u = t - t0
        if u > 0: q = np.hypot(x, z * 1.05); f = 430 * u; h = h + a * np.sin((q - f) / w * 2.2) * np.exp(-((q - f) / (60 + 120 * u)) ** 2) * math.exp(-1.35 * u) * min(1, u * 12) - (a * 1.6 * np.exp(-(q / 70) ** 2) * math.sin(u * 13) * math.exp(-3.2 * u))
    return h
def water(t):
    x, z = np.linspace(-620, 620, 380), np.linspace(-490, 620, 340); X, Q = np.meshgrid(x, z, indexing='ij'); H = height(X, Q, t); V = np.stack([X, WL + H, Q], -1).reshape(-1, 3); gx, gz = np.gradient(H, x, z); Nn = np.stack([-gx, np.ones_like(H), -gz], -1).reshape(-1, 3); Nn /= np.linalg.norm(Nn, axis=1)[:, None]; i, j = np.meshgrid(np.arange(379), np.arange(339), indexing='ij'); a = (i * 340 + j).ravel(); F = np.concatenate([np.stack([a, a + 1, a + 341], 1), np.stack([a, a + 341, a + 340], 1)])
    o = link('water', mesh('water', V, F, Nn, mat('water', hexc('#050B26'), .045, 0., 1., .8))); return o
RG = np.random.default_rng(8); DR = [(RG.uniform(0, 6.283), RG.uniform(50, 300), RG.uniform(230, 760), 1.4 + 7 * RG.random() ** 3, RG.random()) for _ in range(120)]
def spray(t, t0, n, k, r0):                                              # drops thrown up by a splash
    if not t0 < t < t0 + 1.4: return
    me = bpy.data.meshes.get('keep_drop')
    if not me: import bmesh; me = bpy.data.meshes.new('keep_drop'); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=14, radius=1); [setattr(q, 'smooth', True) for q in bm.faces]; bm.to_mesh(me); bm.free(); m = chrome(); m.name = 'keep_drop'; me.materials.append(m)
    for a, v, up, s, w in DR[:n]:
        def f(q): u = max(0, q - t0); return ((math.cos(a) * (r0 + v * u * k), WL - 8 + up * k * u - 900 * u * u, math.sin(a) * (r0 + v * u * k) * .7), Z, s)
        if f(t)[0][1] > WL - 14: move([link('drop', me)], t, f)
# --- the receipt, fed out of its slot
def receipt(e, t, w=190, h=294):                                         # e = how much paper is out
    nx, ny = 97, 120; x = np.linspace(-w / 2, w / 2, nx); V, T = [], []
    for j in range(ny):
        for i in range(nx):
            zig = 7 * abs(((i / 8) % 1) * 2 - 1); m = j / (ny - 1) * h + (zig if j == ny - 1 else zig - 7 if j == 0 else 0); y = m - h + e; v = max(0, y) / h; V.append((x[i], y, 26 * math.sin(v * 2.6) - 34 * v * v + 2.2 * v * math.sin(t * 9 + v * 3))); T.append((x[i], m))
    F = [q for j in range(ny - 1) for i in range(nx - 1) for a in [j * nx + i] for q in ((a, a + 1, a + nx + 1), (a, a + nx + 1, a + nx))]
    m = bpy.data.materials.get('keep_paper')
    if not m: m = picture('receipt.png', w, h, paper=True); m.name = 'keep_paper'; m.use_fake_user = True; nt = m.node_tree; mp = next(n for n in nt.nodes if n.type == 'MAPPING'); at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'uvp'; nt.links.new(at.outputs['Vector'], mp.inputs[0]); mp.inputs['Location'].default_value = (.5, 0, 0); mp.inputs['Scale'].default_value = (1 / w, 1 / (h + 7), 1)
    o = link('paper', mesh('paper', np.array(V), np.array(F), None, m)); [setattr(f, 'use_smooth', True) for f in o.data.polygons]; a = o.data.attributes.new('uvp', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.array([(p, q + 7 * (q < 0), 0) for p, q in T], 'f4').ravel()); return o
# --- the objects' resting places in the first and seventh shots
HOME = dict(buoy=((-92, 92, 10), (12, 26, 8), .84), key=((104, 118, 0), (8, -24, -24), .74), ball=((-88, -84, 40), (20, 30, 10), 1.02), pad=((92, -78, 20), (-38, -18, 10), .70))
ORB = dict(buoy=((-176, 128, -60), (30, 40, 0), .5), key=((168, 150, -60), (0, -20, -40), .44), ball=((-178, -118, 60), (0, 0, 20), .52), pad=((160, -128, 40), (-50, -20, 20), .36))
OBJ = dict(buoy=buoy, key=key, ball=ball, pad=lambda: pad() + [digits('72.4')]); ORDER = ('buoy', 'ball', 'key', 'pad')
def build(f):                                                            # -> exposure
    t = f / 30; n = shot(f); D.clear(); r.use_motion_blur = True; u = t - CUT[n - 1]; D.FL = {1: -215, 2: -118, 3: -123, 4: -124, 5: -330, 7: -215}.get(n, -92); push = lambda d, k: d * (1 - k * ss(u / 3.2))
    if n == 1:
        cam = [1100, 480, 4, 0, (0, 12, 0), 975]; D.cyc(R.COB, .45); R.day(.35); place(P('front', .4), 150, 34, 1000, 420, 420, WHITE, .7)
        for i, k in enumerate(ORDER):
            p, q, s = HOME[k]; th = SPIN[i]; ax = {'buoy': 1, 'ball': 0, 'key': 1, 'pad': 2}[k]
            def fn(x, k=k, p=p, q=q, s=s, th=th, ax=ax, i=i):
                a = sp(x - th, 13, 8); tw = [0, 0, 0]; tw[ax] = 360 * a if x > th else 0; b = 1 + .20 * math.exp(-9 * max(0, x - th)) * (x > th); y = 2.5 * math.sin(x * 2.6 + i * 1.7); g = ((x - GO) / (CUT[1] - GO)) if x > GO else 0
                l = (p[0], p[1] + y, p[2]); q2 = tuple(c + d for c, d in zip(q, tw)); s2 = s * b
                if g > 0 and k == 'buoy': to, face = toward(cam, 1092 * g ** 1.35); m = ss(g / .62); l = tuple(a_ * (1 - m) + b_ for a_, b_ in zip(tuple(c - o for c, o in zip(l, (0, 12, 0))), to)); q2 = lerp(q, face, m); s2 = s
                elif g > 0: v = g ** 1.8 * 620; d = math.hypot(p[0], p[1]); l = (l[0] + p[0] / d * v, l[1] + p[1] / d * v, l[2] + 120 * g)
                return l, q2, s2
            o = OBJ[k]()
            if k == 'buoy' and t > GO + .02: d = kept('disc', lambda: [slab(96, 96, 47.9, 0, 0, mat('hole', hexc('#04081C'), .9))])[0]; d.scale = (sp(t - GO, 20, 14),) * 3; o.append(d)
            move(o, t, fn)
        e = 1.
    if n == 2:
        D.cyc(R.NAVY, .4); water(t); cam = [900, push(480, .07), 8, 0, (0, 28, 0), 960]
        def bob(x): v = x - SPLASH; return 0 if v < 0 else -34 * math.exp(-3.4 * v) * math.sin(11 * v) + 2.4 * math.sin(2.2 * v) * min(1, v)
        def fb(x):
            v = x - SPLASH; tilt = -68 - (14 * math.exp(-2.6 * v) * math.sin(9 * v) if v > 0 else 0); return (0, -52 + (bob(x) if v >= 0 else 2300 * -v * (1 - .25 * v)), 0), ((tilt, 0, 14 + 5 * math.sin(max(0, v) * 1.3)) if v >= 0 else (-68 + 150 * v, 0, 14 + 60 * v)), 1.08
        by = kept('buoy2', lambda: R.buoy(104, 30))
        for o in by:                                                     # it turns on its own axis, floating
            for k in (-1, 0, 1): o.rotation_euler.z = math.pi * sp(t + k / 30 - NUDGE, 6, 5); o.keyframe_insert('rotation_euler', frame=k)
        move(by, t, fb); spray(t, SPLASH, 120, 1., 90); spray(t, RISE + .14, 60, .62, 50)
        if t > RISE: move(kept('p_resq', lambda: R.phone('resq.png', 330)), t, lambda x: ((0, 34 - 350 * (1 - sp(x - RISE, 8, 8.5)) + bob(x) * .35, 0), (-4 + 9 * math.exp(-3 * max(0, x - RISE)), -16 + 46 * (1 - sp(x - RISE, 8, 5)), 3), 1.))
        place(P('top', .15, .35), 118 + 10 * u, 60, 1000, 220, 360, (1., .80, .5), 11.); place(P('left', .2), 188, 40, 1000, 60, 520, (1., .62, .25), 9., 8); place(P('right', .3), -8, 50, 1000, 60, 460, (.45, .6, 1.), 8.); S.world(.20, (.6, .7, 1.)); e = 1.
    if n == 3:
        D.cyc(R.CREAM, .5); cam = [900, push(470, .06), 7, 0, (-6, 36, 0), 950]; o = kept('p_cp', lambda: R.phone('cptall.png', 318)); scroll(o, 560 * SCR(t), 1404)
        for q in o: q.location.x -= 80
        move(o, t, lambda x: ((132, 46, -30), (0, 104 - 124 * sp(x - DOOR, 8.5, 5.), 3 * sp(x - DOOR, 8, 6)), 1.))
        kx = lambda x: sp(x - CUT[2], 12, 9); move(key(), t, lambda x: ((-108 - 330 * (1 - kx(x)), 62 + 2 * math.sin(x * 2.4), 60), (6, 28 + 180 * sp(x - TURN, 15, 9), 14 - 50 * (1 - kx(x))), 1.04)); R.day(); place(P('front', .4), 4, 54, 1000, 520, 700, (1., .88, .66), 2.6); e = 1.
    if n == 4:
        D.cyc(R.PALE, .5); w = t - KICK; cam = [900, push(470, .05), 6, 0, (6 + 5 * math.exp(-9 * max(0, w)) * math.sin(60 * w) * (w > 0), 32, 0), 950]
        rk = lambda x: math.exp(-4.2 * (x - KICK)) * math.sin(13 * (x - KICK)) if x > KICK else 0
        move(kept('p_out', lambda: R.phone('out.png', 318)), t, lambda x: ((-62, 40 + 3 * abs(rk(x)), -40 - 34 * rk(x)), (-13 * rk(x), 20 + 7 * rk(x), -4), 1.))
        def fb(x):
            v = x - KICK
            if v < 0: k = 1 + v / .30; return (330 - 372 * k, -30 + 50 * k, 420 - 390 * k), (700 * v, 300 * v, 0), 1.2
            a, b = .42, .24
            if v < a: k = v / a; return (-42 + 130 * k, 20 - 72 * k + 4 * 62 * k * (1 - k), 30 + 40 * k), (25 + 300 * (k - 1), 10, 30 - 240 * (1 - k)), 1.2
            k = min(1, (v - a) / b); return (88, -52 + 4 * 13 * k * (1 - k), 70), (25 + 46 * (1 - math.exp(-3 * (v - a))), 10, 30), 1.2
        move(ball(), t, fb)
        for i, (c, w_, h_, t0, l1, q1, l2) in enumerate((('hoop', 90, 137, 0., (112, 118, 0), (4, -22, 7), None), ('blur', 130, 98, .07, (-150, 60, 560), (30, 60, -40), 1), ('back', 86, 129, .13, (190, -70, 640), (-40, -50, 60), 1), ('boots', 128, 85, .19, (30, -330, 420), (70, 20, 30), 1))):
            t1 = KICK + .04 + t0
            if t <= t1 or (l2 and t > t1 + .62): continue
            def fc(x, t1=t1, l1=l1, q1=q1, l2=l2): g = max(0, x - t1); a = sp(g, 9, 7) if not l2 else (g / .55) ** 1.15; return lerp((-62, 60, -20), l1, a), lerp((0, 20, -4 - 120 * (not l2)), q1, a), min(1., .25 + 4 * g) if l2 else .25 + .75 * a
            if i == 0 and t >= FLIP:                                     # the photo turns over and becomes the next one
                fl = lambda x: 180 * sp(x - FLIP, 11, 8); half = fl(t) > 90; c = 'back' if half else c; w_, h_ = (91, 136) if half else (w_, h_); fc = lambda x, l1=l1, q1=q1, half=half: (l1, (q1[0], q1[1] + fl(x) - 180 * half, q1[2]), 1.)
            move(shot_card(c, w_, h_), t, fc)
        R.day(.6); e = 1.
    if n == 5:
        D.cyc(hexc('#0B0D0C'), .35); w = [t - a for a in SNAP + MORE if a <= t]; v = min(w) if w else 9.; big = t < MORE[0]; cam = [900, 470 - 8 * math.exp(-10 * v) + 26 * ss((t - MORE[0]) / .7), 5, 0, (0, 10, 0), 950]
        L = [('rugby', 230, 153, (0, 88, 0), (0, 0, -3)), ('boots', 190, 127, (-84, -72, 50), (0, 14, 5)), ('hoop', 118, 180, (112, -66, 66), (0, -14, -6))]; B = [('back', 86, 129, (-188, 40, -50), (0, 18, 7)), ('blur', 130, 98, (190, 40, -60), (0, -16, 5)), ('boots', 120, 80, (-156, 146, -90), (0, 10, -8)), ('hoop', 80, 122, (166, 168, -110), (0, -8, -5)), ('rugby', 130, 87, (10, -196, 40), (0, 4, 3))]
        for (c, w_, h_, p, q), a in list(zip(L, SNAP)) + list(zip(B, MORE)):
            if t >= a: move(shot_card(c, w_, h_), t, lambda x, a=a, p=p, q=q: ((p[0], p[1] + 2 * math.sin(x * 1.8 + p[0]), p[2] + 260 * (1 - sp(x - a + .034, 16, 13))), (q[0], q[1], q[2] + 16 * (1 - sp(x - a + .034, 14, 10))), 1.))
        fl = math.exp(-13 * v); place(P('flash', .02), 80, 28, 900, 120, 90, WHITE, 14. + 260. * fl); place(P('g1', .2), 186, 30, 1000, 70, 520, hexc('#8CFF7A')[:3], 14.); place(P('g2', .2), -6, 30, 1000, 70, 520, hexc('#8CFF7A')[:3], 10.); S.world(.10 + .5 * fl); e = 1 + .55 * fl
    if n == 6:
        D.cyc(R.GREEN, .4); cam = [900, push(455, .06), 14, -10 + 7 * ss(u / 3.6), (0, 36, 0), 950]; on = cl((t - WAKE) / .12); o = pad()
        if t >= WAKE: o.append(digits('%.1f' % (72.4 * out((t - WAKE) / .55)), on * (.25 if f - round(WAKE * 30) in (1, 2) else 1.)))
        move(o, t, lambda x: ((0, -76, 50), (-84, 0, 0), 1.02 * (1 + .05 * math.exp(-10 * max(0, x - WAKE)) * (x > WAKE))))
        if t >= OPEN: 
            k = '%03d' % min(FILM, 1 + int(round((t - OPEN) * 30))); a = kept('frame', lambda: [slab(338, 193, 12, 12, 4, mat('titan', (.2, .21, .22, 1), .25, 1.))]); p = slab(326, 181, 6, 0, 0, picture(f'film/{k}.png', 326, 181.5, 1. + 2.5 * math.exp(-14 * (t - OPEN))), 'photo'); p.location.z = 6.6
            move(a + [p], t, lambda x: ((0, 96, -40), (-3, 0, 0), (min(1., .35 + sp(x - OPEN + .04, 20, 15)), max(.012, sp(x - OPEN - .02, 15, 11)), 1.)))
        dim = .16 + .84 * ss((t - WAKE) / .3); place(P('top', .15, .35), 110, 62, 1000, 260, 340, (.8, 1., .93), 9. * dim); place(P('left', .2), 188, 40, 1000, 60, 520, (1., .45, .2), 8. * dim, 8); place(P('right', .3), -8, 40, 1000, 60, 460, (.25, .85, 1.), 9.); S.world(.22 * dim, (.75, 1., .9)); e = 1.
    if n == 7:
        D.cyc(R.COB, .4); w = t - HIT; sh = math.exp(-8 * max(0, w)) * (w > 0); cam = [1100, push(470, .05) - 16 * sh, 5, 0, (5 * sh * math.sin(70 * w), 5 * sh * math.sin(83 * w), 0), 900]; R.day(.55, 1.05)
        for i, k in enumerate(ORDER):
            p, q, s = ORB[k]
            def fn(x, p=p, q=q, s=s, i=i):
                if x < HIT: g = cl((x - CUT[6] - .02 * i) / (HIT - CUT[6] - .02 * i)); a = 1 - g ** 1.7; return (p[0] * 1.25 * a, p[1] * 1.5 * a, p[2] * a + 40), tuple(c + 420 * (1 - g) for c in q), s * (1.5 - .9 * g ** 3)
                a = sp(x - HIT, 7.5, 6.); return (p[0] * a, p[1] * a + 3 * math.sin(x * 2 + i * 1.6), 40 * (1 - a) + p[2] * a), tuple(c + 300 * math.exp(-3.2 * (x - HIT)) + 7 * math.sin(x * 1.1 + i) for c in q), s * min(1, .5 + a)
            move(OBJ[k](), t, fn)
        if t >= HIT: move(kept('logo', lambda: [S.puff(chrome(), 1.15, None, (), 1.6)]), t, lambda x: ((0, 6, 0), (0, -14 + 24 * ss((x - HIT - .5) / 2) - 200 * math.exp(-6.5 * max(0, x - HIT)), 0), .78 * sp(x - HIT + .035, 15, 10)))
        e = 1. + .5 * sh
    if n == 8:
        D.cyc(R.PALE, .5); cam = [900, 475 + 20 * (1 - ss((t - PRINT[0]) / 1.3)), 9, 10, (12, 44, 0), 960]; steps = [t - a for a in PRINT if a <= t]; jit = math.exp(-26 * steps[-1]) if steps else 0
        b = kept('printer', lambda: [slab(290, 86, 22, 130, 12, mat('printer', hexc('#1C1E24'), .38, 0, .4))]); sl = kept('slot', lambda: [slab(222, 9, 4, 4, 1, mat('slot', (0, 0, 0, 1), .6))]); move(b, t, lambda x: ((0, -96 - 1.6 * jit, 0), Z, 1.)); move(sl, t, lambda x: ((0, -52.6 - 1.6 * jit, 6), (-90, 0, 0), 1.))
        fed = lambda x: 294 * sum(out((x - a) / .075) for a in PRINT) / len(PRINT); pp = lambda x: ((0, -56, 6), (-6, 0, 0), 1.)
        if t > RIP: pp = lambda x: (lambda g: ((-60 * g - 900 * g * g, -56 + 160 * g + 3400 * g * g, 6 + 240 * g), (-6 - 60 * g, 40 * g, 9 * out(g / .09) + 130 * g), 1.))(max(0, x - RIP))
        if t < RIP + .5: move([receipt(max(4., fed(t)) + (2 if t > RIP else 0), t)], t, pp)
        def fi(x):
            a = sp(x - ICON, 12, 8); g = cl((x - RUSH) / (END - 1 / 30 - RUSH)); l, q, s = (150, 26 + 3 * math.sin(x * 2.4), 60), (0, -26 + 200 * (1 - a), 10), a
            if g > 0: to, face = toward(cam, 862 * g ** 1.25); m = ss(g / .7); l = tuple(c * (1 - m) + d - o * (1 - m) for c, d, o in zip(l, to, (12, 44, 0))); q = lerp(q, face, m)
            return l, q, s
        if t > ICON:                                                     # as it fills the lens it settles into the flat blue of the first shot
            ic = kept('icon', lambda: [slab(84, 84, 20, 22, 6, mat('blue', hexc('#2A3BF0'), .2, 0, 1.))]); b_ = ic[0].data.materials[0].node_tree.nodes['Principled BSDF'].inputs; k = ss((t - RUSH - .12) / .28)
            b_['Base Color'].default_value = tuple(c * (1 - k) for c in hexc('#2A3BF0')[:3]) + (1,); b_['Coat Weight'].default_value = 1 - k; b_['Specular IOR Level'].default_value = .5 * (1 - k); b_['Emission Color'].default_value = hexc('#2A48DC'); b_['Emission Strength'].default_value = k; move(ic, t, fi)
        R.day(.62); e = 1.
    D.rig(cam[0], *cam[1:]); sc.frame_set(0); r.motion_blur_shutter = .5; r.motion_blur_position = 'CENTER'; return e
def shot_card(f, w, h): return kept(f'card_{f}{w}', lambda: R.card(f + '.png', w, h))
def box(f): t = f / 30; n = shot(f); return {1: (480, 1480) if t < GO else None, 2: (430, 1500) if t > SPLASH + 1.2 else None, 3: (470, 1420), 4: (470, 1420) if t > KICK + .85 else None, 5: None, 6: (520, 1420), 7: (430, 1360) if t > HIT + .4 else None, 8: (480, 1420) if t < RIP else None}[n]
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); A = ap.add_argument; A('out'); A('tex'); A('font'); A('--frames', default='0:720'); A('--list'); A('--pct', type=int, default=100); A('--samples', type=int, default=16); A('--step', type=int, default=1); a = ap.parse_args(); R.TEX, FONT = a.tex, a.font; os.makedirs(a.out, exist_ok=True)
    for f in ([int(x) for x in a.list.split(',')] if a.list else range(*map(int, a.frames.split(':')), a.step)):
        p = f'{a.out}/{f:04d}.png'
        if os.path.exists(p): continue
        q = time.time(); e = build(f); w = time.time(); S.shoot(p, e, a.samples, a.pct, box(f)); print('FRAME', f, 'build %.1f render %.1f' % (w - q, time.time() - w), flush=True)
