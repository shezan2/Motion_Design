"""The perfect fit, frame by frame. python anim.py OUTDIR FONT.ttf METAL.npz [--frames 0:300] [--step 1] [--list 0,54] [--pct 100] [--samples 16]  (SHAPES=shapes.npz)  One PNG per frame; finished frames are kept."""
import argparse, os, time, math, numpy as np, fit as X
from fit import bpy, S, D, sc, r, cy, U, P, place, NT, link, mesh, hexc, WHITE, ICE, WARM
from mathutils import Matrix, Vector
from beats import *
rad = math.radians; G = {}
def setup(font):
    D.clear(); cy.max_bounces = 10; cy.glossy_bounces = 6; cy.sample_clamp_direct = cy.sample_clamp_indirect = 8; r.use_motion_blur = True; r.motion_blur_shutter = .5; r.motion_blur_position = 'CENTER'
    g = X.outlines(); G['g'] = g; m = S.NT('chrome').set(Metallic=1., Base_Color=(.93, .935, .945, 1), Roughness=.02).m; G['stone'], G['sun'] = X.stone(), X.stone(1.); G['block'] = X.block(list(g.values()), G['stone']); G['p'] = {k: X.piece(k, m) for k in ('O', 'D0', 'D1', 'Z')}; G["under"] = X.under(1., 40, 1420, -430, 130); G['flow'] = X.flow(font, 1.)
    G['seam'] = {k: X.seam(g[k], 0., 1.) for k in ('O', 'D0', 'D1')}; G['seamZ'] = X.seam(g['Z'], 0., 1., along=True)
    nt = G['flow'].data.materials[0].node_tree; t = NT.__new__(NT); t.nt, t.b = nt, nt.nodes['Principled BSDF']; x = t.n('SeparateXYZ', Vector=t.obj()); q = t.n('MapRange', Value=x.outputs[0], From_Min=0., From_Max=1., To_Min=1.5, To_Max=0.); q.interpolation_type = 'SMOOTHSTEP'; nt.links.new(q.outputs[0], t.b.inputs['Emission Strength']); G['sweep'] = q.inputs
    rg = bpy.data.objects.new('rig', None); sc.collection.objects.link(rg); rg.rotation_mode = 'QUATERNION'; G['rig'] = rg
    for o in list(sc.objects):
        if o.type == 'MESH': o.parent = rg
    c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(c); sc.camera = c; c.data.sensor_fit = 'HORIZONTAL'; c.data.sensor_width = 36; c.data.clip_start = .05; c.data.clip_end = 1000; G['cam'] = c; G['L'] = {n: P(n, *a) for n, a in dict(top=(.15, .35), left=(.2,), right=(.3,), front=(.5,), low=(.5,)).items()}
    rg_ = np.random.default_rng(4); from shapely import contains_xy; pts = np.column_stack([rg_.uniform(62, 438, 900), rg_.uniform(-418, -120, 900)]); pts = pts[contains_xy(g['O'].buffer(-6), pts[:, 0], pts[:, 1])][:46]; G['mote'] = np.c_[pts, rg_.random(len(pts)), rg_.uniform(.7, 1.9, len(pts)), rg_.uniform(-1, 1, (len(pts), 2))]; t = NT('mote'); t.nt.links.new(t.n('Emission', Color=hexc('#FFC25A'), Strength=7.).outputs[0], t.out.inputs[0]); G['motem'] = t.m
HOME = (1500, 560, -44, 8, (258, -226, 40), 930)
def cam(n, t):
    u = t - CUT[n - 1]; m = lambda a, b, k: tuple(mix(p, q, k) if np.isscalar(p) else tuple(mix(x, y, k) for x, y in zip(p, q)) for p, q in zip(a, b)); jolt = lambda t0, a: a * math.exp(-15 * (t - t0)) * math.sin(62 * (t - t0)) if t >= t0 else 0.
    if n == 1: return m(HOME, (1500, 532, -45, 10, (256, -232, 34), 930), max(0., u / 1.6) ** 1.4)
    if n == 2: return m((1300, 372, -52, 22, (250, -286, 14), 900), (1300, 292, -47, 11, (246, -292, 2), 900), ss(.12 + .88 * u / 2.27) * .96)
    if n == 3: a = m((1200, 250, -36, -11, (292, -230, 0), 880), (1200, 296, -33, -5, (282, -222, 0), 880), ss(u / 1.5)); return (*a[:5], a[5] + jolt(CLICK, 9) + jolt(DASH[0], 4) + jolt(DASH[1], 4))
    if n == 4: a = m((3000, 1470, -42, -11, (738, -262, 60), 900), (3000, 1400, -37, -5, (728, -262, 20), 900), ss(u / 1.5)); return (*a[:5], a[5] + jolt(SLAM, 15))
    if n == 5: return m((4600, 2560, -14, 0, (1141, -262, 0), 800), (4600, 2450, -8, 0, (1141, -262, 0), 800), 1 - (1 - cl(u / 2.1)) ** 2)
    return m((2400, 1010, -40, 2, (500, -246, 40), 900), HOME, ss(u / 1.4))
def pose(c): D_, W, tilt, yaw, aim, py = c; M = Matrix.Rotation(rad(tilt), 4, 'X') @ Matrix.Rotation(rad(yaw), 4, 'Y') @ Matrix.Diagonal((U, U, U, 1)) @ Matrix.Translation([-a for a in aim]); return M.decompose()
def state(t):                                                            # where every chrome part is
    o = zO(t); tp = ss((o - 24) / 126); z = zZ(t); k = cl(z / 330); up = max(0., t - LIFT)
    return dict(O=((250, -250, o), (-7 * tp, 9 * tp, 0)), D0=((250, -250, zD(0, t)), (0, 0, 0)), D1=((250, -250, zD(1, t)), (0, 0, 0)), Z=((250 + 900 * up ** 2.2, -250 + 300 * up ** 2.2, z), (6 * k, 7 * k, 0) if t < LIFT else (-16 * up ** 2, 22 * up ** 2, 0)))
def seam(o, head, power):
    nt = o.data.materials[0].node_tree; nt.nodes['head'].inputs[1].default_value = -head; nt.nodes['power'].inputs[1].default_value = power; o.hide_render = power <= 0
def build(f):
    t = f / FPS; n = shot(f); rg = G['rig']; rg.animation_data_clear(); [o.animation_data_clear() for o in G['p'].values()]
    for k in (-1, 0, 1):
        l, q, s = pose(cam(n, t + k / FPS)); rg.location, rg.rotation_quaternion, rg.scale = l, q, s; [rg.keyframe_insert(c, frame=k) for c in ('location', 'rotation_quaternion', 'scale')]
        for name, (l, q) in state(t + k / FPS).items(): o = G['p'][name]; o.location, o.rotation_euler = l, tuple(rad(a) for a in q); o.keyframe_insert('location', frame=k); o.keyframe_insert('rotation_euler', frame=k)
    G['p']['Z'].hide_render = t < CUT[3] - 1e-6 or t > 9.62; D_, W, *_, py = cam(n, t); c = G['cam']; c.location = (0, 0, D_ * U); c.data.lens = D_ * 36 / W; c.data.shift_y = -(960 - py) / 1080
    G['flow'].hide_render = n != 5; sunny = n == 5; G['block'].data.materials[0] = G['sun' if sunny else 'stone']; rise = ss((t - 6.66) / .95)
    if sunny: nt = G['sun'].node_tree; nt.nodes['rise'].inputs[1].default_value = .34 * (1 - rise); nt.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .25 + .70 * rise
    p = 5.5 if t < CLICK else mix(4.2, 5.5, ss((t - 5.1) / .1)) * (1 - ss((t - SLAM) / .25)) if t < LIFT else 5.5 * ss((t - LIFT + .04) / .1) + 5 * math.exp(-6 * (t - LIFT)); nt = G['under'].data.materials[0].node_tree; next(x for x in nt.nodes if x.type == 'EMISSION').inputs['Strength'].default_value = p; G['under'].hide_render = p < .01
    u = t - CLICK; seam(G['seam']['O'], 1.2 * (1 - (1 - cl(u / .85)) ** 1.7) + .05, (40 * (1 - ss((u - .45) / .45)) + 40 * math.exp(-12 * u)) if 0 <= u < .9 else 0.); [seam(G['seam'][k], .3, 60 * math.exp(-7 * (t - h)) if 0 <= t - h < .5 else 0.) for k, h in zip(('D0', 'D1'), DASH)]
    u = t - SLAM; seam(G['seamZ'], 360 + 1500 * cl(u / .5), (46 * (1 - ss((u - .25) / .3)) + 30 * math.exp(-12 * u)) if 0 <= u < .6 else 0.)
    head = mix(1400, 2420, cl((t - GLOW) / .42)) if sunny else 1300; G['sweep']['From Min'].default_value, G['sweep']['From Max'].default_value = head - 90, head
    k = {1: .42, 2: .40, 3: .55, 4: .5, 5: .35 + .65 * rise, 6: .42}[n] * (1 - .93 * ss((t - DIM) / .2) * (n == 4)); w = math.sin(2 * math.pi * t / 10); L = G['L']; v = (t - CUT[n - 1]) if n in (2, 3, 4, 5) else 0
    place(L['top'], 96 + 10 * w, 50 if n != 5 else 74, 3000, *((1300, 1000) if n != 5 else (2600, 700)), WHITE, 5. * k); place(L['left'], 182 - 16 * v * (n == 3) - 9 * v * (n in (2, 5)), 62, 3000, 420, 1800, ICE, 5. * k, 8); place(L['right'], -8 + 14 * v * (n in (3, 4, 5)), 58, 3000, 420, 1600, WARM, 5. * k); place(L['front'], 92, 20, 3000, 2600, 800, (.34, .48, 1.), 1.1 * k if n != 5 else 0.); place(L['low'], -90, 34, 3000, 2600, 900, (1., .66, .32), 1.5 * k)
    [bpy.data.worlds.remove(x) for x in list(bpy.data.worlds)]; S.world(.22 * k, (.7, .8, 1.))
    for o in [o for o in sc.objects if o.name.startswith('motes')]: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    fade = (1 - ss((t - 3.3) / .6)) if t < 5 else ss((t - 8.95) / .5)
    if fade > 0:                                                         # gold dust drifting up out of the slot
        q = G['mote']; a = (t / 2.5 + q[:, 2]) % 1; V, F = [], []; oc = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); tr = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
        for (x, y, _, s, dx, dy), b in zip(q, a): e = s * fade * math.sin(math.pi * b) ** .7; F += [[len(V) + i for i in z] for z in tr]; V += list(oc * e + [x + dx * 40 * b + 5 * math.sin(7 * b + dy * 3), y + dy * 30 * b, -30 + 300 * b])
        o = link('motes', mesh('motes', V, F, None, G['motem'])); o.parent = rg
    sc.frame_set(0); return 1.
def box(f): return {1: (430, 1420), 2: None, 3: None, 4: (480, 1300), 5: (600, 1010), 6: None}[shot(f)]
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); A = ap.add_argument; A('out'); A('font'); A('metal'); A('--frames', default='0:300'); A('--list'); A('--pct', type=int, default=100); A('--samples', type=int, default=16); A('--step', type=int, default=1); a = ap.parse_args(); X.METAL = np.load(a.metal); os.makedirs(a.out, exist_ok=True); setup(a.font)
    for f in ([int(x) for x in a.list.split(',')] if a.list else range(*map(int, a.frames.split(':')), a.step)):
        p = f'{a.out}/{f:04d}.png'
        if os.path.exists(p): continue
        q = time.time(); e = build(f); w = time.time(); S.shoot(p, e, a.samples, a.pct, box(f)); print('FRAME', f, 'build %.1f render %.1f' % (w - q, time.time() - w), flush=True)
