"""Shots 1-5 of the film (0-23 s) as one continuous move. Every beat time is in B.
python film.py <out dir> <width> <samples> [frame,frame,... | start:stop:step]     finished frames are skipped, so it can be stopped and resumed"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, kit, math, time, numpy as np, model as M
from tracks import mono, sm
from mathutils import Vector, Quaternion, Matrix
OUT, W, SP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); FPS = 25; END = 23.0; NF = int(END * FPS)
B = dict(digits=.06, lift=(3.25, 4.75), ribbon=(3.7, 6.5), shift=(5.3, 8.2), sweep=(8.2, 10.7), drop=(8.5, 10.1), room=(8.4, 10.6), drain=(10.5, 13.0), rise=(12.9, 14.9), pads=[14.3, 14.56, 14.82, 15.08, 15.34, 15.60, 16.45, 16.75], roll=(15.7, 17.0), hold=(17.1, 18.8), strands=(17.3, 18.5), climb=(17.9, 19.7), level=(19.5, 21.3))
def rng(t, a, b=None): a, b = a if b is None else (a, b); return max(0.0, min(1.0, (t - a) / (b - a)))
def ease(t, a, b=None): u = rng(t, a, b); return u * u * u * (u * (6 * u - 15) + 10)            # smooth both ends
def out(t, a, b=None): return 1 - (1 - rng(t, a, b)) ** 3                                       # fast, then slow for longer
kit.fresh(); sc = kit.setup(W, SP, FPS, .0); sc.render.film_transparent = False; sc.render.image_settings.color_mode = 'RGB'; sc.cycles.transparent_max_bounces = 10; sc.cycles.adaptive_threshold = .06; sc.render.motion_blur_shutter = .5
s = M.scale('display_status.png', 1.8); floor = M.stage((.012, .030, .025), .6)
# --- the number: real geometry, one mesh per LCD segment, so it can switch on, lift off and land again
DX, DY = M.F(1024.5, 322.5); num = kit.empty('number'); segs = []
SEG = {'7': 'abc', '2': 'abged', '4': 'fgbc', '0': 'abcdef'}
def seg_polys(ch, x, y, w=70, h=167, t=14):
    c = t * .55; m = y + h / 2; x2, y2 = x + w, y + h; q = t * .5; g = t * .28
    P = {'a': [(x + t, y), (x2 - t, y), (x2 - t - c * .4, y + t), (x + t + c * .4, y + t)], 'd': [(x + t + c * .4, y2 - t), (x2 - t - c * .4, y2 - t), (x2 - t, y2), (x + t, y2)], 'g': [(x + t + g, m), (x + t + c + g, m - q), (x2 - t - c - g, m - q), (x2 - t - g, m), (x2 - t - c - g, m + q), (x + t + c + g, m + q)], 'f': [(x, y + t * .8), (x + t, y + t + c), (x + t, m - c - g), (x, m - g)], 'e': [(x, m + g), (x + t, m + c + g), (x + t, y2 - t - c), (x, y2 - t * .8)], 'b': [(x2, y + t * .8), (x2 - t, y + t + c), (x2 - t, m - c - g), (x2, m - g)], 'c': [(x2, m + g), (x2 - t, m + c + g), (x2 - t, y2 - t - c), (x2, y2 - t * .8)]}
    return [P[k] for k in SEG[ch]]
polys = [p for i, ch in enumerate('7240') for p in seg_polys(ch, 1143 - 104.5 * (3 - i), 239)]; polys.append([(1021.5 + 6 * math.cos(a), 400 + 6 * math.sin(a)) for a in [2 * math.pi * k / 20 for k in range(20)]])
for i, p in enumerate(polys):
    m = M.emit(kit.mat(f'seg{i}', (.02, .02, .02), .3), (1, 1, 1), 0); o = M.mesh('seg', [((x - 1024.5) / 1000, (322.5 - y) / 1000, 0) for x, y in p], [tuple(range(len(p)))], m, num); o.visible_shadow = False; segs.append(m)
rnd = np.random.default_rng(8); order = rnd.permutation(len(segs))
# --- camera: azimuth only ever moves one way, distance only ever grows
LIFT = Vector((DX, DY - .16, .60)); cam = kit.camera(); cam.data.lens = 60; cam.data.dof.use_dof = True
az = mono([(0, -31), (3.2, -24), (6.5, -20.5), (11, -16.5), (15, -11), (19, -4.5), (22.8, 0), (23.2, 0)]); el = mono([(0, 15), (3.2, 26), (6.5, 29.5), (10.8, 31), (14, 28), (18.5, 17), (22.8, 13), (23.2, 13)])
dist = mono([(0, math.log(.86)), (3.2, math.log(1.10)), (5.2, math.log(1.52)), (8.1, math.log(1.86)), (10.9, math.log(6.1)), (13.4, math.log(6.6)), (15, math.log(7.2)), (19.6, math.log(8.1)), (22.8, math.log(8.45)), (23.2, math.log(8.45))])
tx = mono([(0, DX - .10), (3.2, DX - .01), (8, DX), (10.9, .03), (15, .0), (23, 0)]); ty = mono([(0, DY - .02), (3.2, DY - .06), (5.2, DY - .16), (8, DY - .16), (10.9, .12), (16, .20), (19.6, .05), (23, 0)]); tz = mono([(0, 0), (3.2, 0), (5.0, .53), (8.1, .55), (10.9, .08), (12.6, .14), (14.8, .50), (16.4, .53), (19.6, .90), (22.8, .92), (23.2, .92)])
fst = mono([(0, 1.6), (3.2, 1.6), (6, 2.0), (8.3, 2.4), (10.9, 6), (23, 7)])
def num_pos(t): return Vector((DX, DY, .0022)).lerp(LIFT, ease(t, B['lift']) * (1 - ease(t, B['drop'])))
def cam_at(t):
    a, e, d = math.radians(az(t)), math.radians(el(t)), math.exp(dist(t)); k = ease(t, 8.3, 10.9); up = Vector((0, 0, 1)); n = Vector((DX, DY, .0022)).lerp(LIFT, ease(t, B['lift'])); g = (n + Vector((0, -.055 + .055 * ease(t, B['lift']), -.075 * ease(t, B['lift'])))).lerp(Vector((tx(t), ty(t), tz(t))), k); return g + d * Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))), g
def quat(eye, tgt): return (tgt - eye).to_track_quat('-Z', 'Y')
e6, g6 = cam_at(6.4); Q6 = quat(e6, g6); RIGHT, UP, FWD = Q6 @ Vector((1, 0, 0)), Q6 @ Vector((0, 1, 0)), Q6 @ Vector((0, 0, -1))
def number_at(t):
    k = ease(t, B['lift']) * (1 - ease(t, B['drop'])); eye, g = cam_at(t); loc = Vector((DX, DY, .0022)).lerp(LIFT, k); return loc, Quaternion().slerp(quat(eye, g), k)
# --- ribbon
RN = 420; rib = M.ribbon([Vector((i * .01, 0, 0)) for i in range(RN)], .2, 0, False, mats=M.ribbon_mats(.10)); rm = rib.data; rm.edges.foreach_get
ed = np.zeros(len(rm.edges) * 2, np.int32); rm.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2); sharp = (ed[:, 0] // 8) != (ed[:, 1] // 8); at = rm.attributes.get('sharp_edge') or rm.attributes.new('sharp_edge', 'BOOLEAN', 'EDGE'); at.data.foreach_set('value', sharp)
WAVE = [(-3.4, -.30, -.6), (-2.3, .30, -.25), (-1.35, .42, -.1), (-.45, .10, -.35), (.45, -.32, -.15), (1.35, -.12, -.3), (2.3, .36, -.1), (3.4, .1, -.5)]
lx, ly = M.F(1113, 1812); SWEEP = [(-4.6, 1.2, 1.5), (-2.9, 1.9, 1.25), (-1.2, 1.95, .92), (.55, 1.95, .66), (1.62, 1.25, .48), (1.72, .15, .34), (1.18, -.62, .22), (.55, -.84, .11), (lx, ly + .02, .012)]
G = 1200; wv = np.array([tuple(p) for p in M.smooth_path(WAVE, G, False)]); sw = np.array([tuple(p) for p in M.smooth_path(SWEEP, G, False)]); gu = np.linspace(0, 1, G + 1)
R3 = np.array([tuple(RIGHT), tuple(UP), tuple(-FWD)]); C0 = np.array(tuple(LIFT + FWD * .30))
QX = np.array([(1, .84), (.84, 1), (-.84, 1), (-1, .84), (-1, -.84), (-.84, -1), (.84, -1), (1, -.84)])
def ribbon_at(t):
    g = ease(t, B['ribbon']); m = ease(t, B['sweep']); d = rng(t, B['drain']); d = d * d * (3 - 2 * d)
    if g <= 0 or d >= .999: rib.hide_render = True; return
    rib.hide_render = False; u0, u1 = .5 - .5 * g, .5 + .5 * g; u0 = max(u0, d); u = u0 + (u1 - u0) * np.linspace(0, 1, RN)
    w = np.stack([np.interp(u, gu, wv[:, k]) for k in range(3)], 1) * np.array([.5, .46, .5]); w[:, 1] += .055 * np.sin(2 * math.pi * (u * 1.4 - t * .16)); w[:, 2] += .05 * np.sin(2 * math.pi * (u * 1.1 - t * .11) + 1); w = C0 + w @ R3
    v = np.stack([np.interp(u, gu, sw[:, k]) for k in range(3)], 1); v[:, 2] += .05 * (1 - u) * np.sin(2 * math.pi * (u * 1.6 - t * .22)); P = w * (1 - m) + v * m; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    n0 = R3[2] * (1 - m) + np.array([0, 0, 1.]) * m; n0 /= np.linalg.norm(n0); S_ = np.cross(T, n0); S_ /= np.linalg.norm(S_, axis=1, keepdims=True) + 1e-9; U = np.cross(S_, T)
    k = ease(t, B['shift']); tw = 1.35 * (1 - m) + 2.35 * m; a = 2 * math.pi * tw * u + .28 + .95 * k * (1 - .6 * m) - .06 * t
    side = np.clip((u - .5) * 5, -1, 1); wide = .235 * (1 + side * (-.10 + .28 * k)) * (1 - m) + .24 * (1 - .9 * u ** 1.3) * m; e = np.minimum(1, np.minimum((u - u0) / .05, np.where(m > .5, 1, (u1 - u) / .05))); wide = wide * (1 - (1 - np.clip(e, 0, 1)) ** 2) + 1e-4
    ca, sa = np.cos(a)[:, None], np.sin(a)[:, None]; sx = S_ * ca + U * sa; sy = -S_ * sa + U * ca; V = P[:, None] + sx[:, None] * QX[None, :, :1] * wide[:, None, None] / 2 + sy[:, None] * QX[None, :, 1:] * wide[:, None, None] * .5 / 2; rm.vertices.foreach_set('co', V.astype(np.float32).ravel()); rm.update()
# --- bar, cord, lights in the contacts
BAR0, BAR1, BAR2 = Vector((0, 1.095, -.055)), Vector((0, .80, 1.10)), Vector((0, .40, .87)); bar = s['bar']; cord = M.cord((0, 1.0, -.05), (0, 1.0, 0)); PADC = (0, .62, .78)
def bar_at(t):
    r = ease(t, B['rise']); h = ease(t, B['hold']); y = BAR0.y + (BAR1.y - BAR0.y) * ease(t, B['rise'][0] + .8, B['rise'][1] + .3); p = Vector((0, y, BAR0.z + (BAR1.z - BAR0.z) * r)); return p.lerp(BAR2, h), .80 * r + (3.28 - .80) * ease(t, B['roll']) + (2 * math.pi + .75 - 3.28) * h
fig = M.figure(glow=.75, height=2.05); fig['root'].location = (0, -.05, .03); fm = [m for m in bpy.data.materials if m.name.startswith('g_')]; strands = []
def strand(p0, h0, h1, p1, col=(0, .75, .95)):                      # one clean bezier per contact, so nothing kinks
    cu = bpy.data.curves.new('st', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .0042; cu.bevel_resolution = 3; cu.resolution_u = 48; sp = cu.splines.new('BEZIER'); sp.bezier_points.add(1); a, b = sp.bezier_points
    for q in (a, b): q.handle_left_type = q.handle_right_type = 'FREE'
    a.co, a.handle_right, a.handle_left = p0, h0, p0; b.co, b.handle_left, b.handle_right = p1, h1, p1
    m = M.emit(kit.mat('st', (0, 0, 0), .5), col, 1.6); cu.materials.append(m); o = M.link(bpy.data.objects.new('st', cu)); strands.append((cu, m, o))
for px, py in ((-.6325, .4975), (.635, .5), (-.6325, -.498), (.636, -.498)): sg = math.copysign(1, px); strand((px * .80, py, .010), (sg * .12, py, .010), (sg * .134, -.05 + (py + .05) * .35, .010), (sg * .134, -.05, .03))
for sg in (-1, 1): strand((sg * .55, .36, .93), (sg * .55, .30, 1.10), (sg * .402, -.05, 1.05), (sg * .402, -.05, 1.24))
# --- light: one soft key from behind; the room only comes up when the product is revealed
def L(loc, size, tgt, col=(1, 1, 1), hide=False): l = kit.key_light(loc, size, 0, tgt); l.data.color = col; l.visible_glossy = not hide; return l
streak = L((-.4, 5.2, 3.1), (11, .32), (0, .8, 0), (.75, 1, .92)); green0 = L((0, 3, 3), (6, 3), (0, 1, 0), (.35, .85, .68), True); green = L((0, 5, 6), (9, 5), (0, 2.2, 0), (.35, .85, .68), True); key = L((-3.2, 4.2, 3.4), (3.2, .9), (0, .1, 0)); fill = L((4.5, -2.5, 2.8), (1.2, 3.5), (0, 0, 0), (.7, 1, .93))
rk = L(tuple(LIFT - RIGHT * 1.5 + UP * 1.5 - FWD * .6), (1.3, 1.3), tuple(LIFT)); rf = L(tuple(LIFT + RIGHT * 1.8 - UP * .5 - FWD * .9), (.9, .9), tuple(LIFT), (.6, .95, 1)); under = L((0, -2.5, 3.2), (3, .5), (0, .4, .87))
pf = s['face'].node_tree; pf.links.new([n for n in pf.nodes if n.type == 'TEX_IMAGE'][0].outputs[0], pf.nodes['Principled BSDF'].inputs['Emission Color'])
def moving(t):
    eye, g = cam_at(t); cam.location = eye; cam.rotation_quaternion = quat(eye, g); num.location, num.rotation_quaternion = number_at(t); p, a = bar_at(t); bar.location = p; bar.rotation_quaternion = Quaternion((1, 0, 0), a); streak.location = (-.4, 5.2, 3.5 - .28 * t)
def static(t):                                                     # things set straight before each frame
    eye, g = cam_at(t); nl = num.location; k = ease(t, B['drop'][0], B['room'][1]); fp = nl.lerp(Vector((0, .0 if t < 17 else 0, .35 if t < 13 else .5)), k); cam.data.dof.focus_distance = (fp - eye).dot((g - eye).normalized()); cam.data.dof.aperture_fstop = fst(t)
    for r, i in enumerate(order): x = t - B['digits'] - r * .036; v = 0 if x < 0 else (2.6 if x < .04 else .3 if x < .10 else 2.0 + 1.2 * math.exp(-(x - .1) * 5)); M.emit(segs[i], (1, 1, 1), v)
    M.emit(s['display'], (1, 1, 1), 1.8 * rng(t, 1.15, 1.6) * (1 - .85 * ease(t, 3.2, 4.2) * (1 - ease(t, 9.4, 10.4))))
    M.emit(s['face'], (1, 1, 1), .015 + .9 * rng(t, 11.9, 12.8) * math.exp(-max(0, t - 12.8) * 1.6)); room = ease(t, B['room']); dim = 1 - .55 * ease(t, 18, 20)
    streak.data.energy = 9 * (1 - ease(t, 3.0, 4.6)) * rng(t, -.4, .6); green0.data.energy = 75 * (1 - room) * (1 - .75 * ease(t, 3.2, 4.6)); green.data.energy = 330 * room; key.data.energy = 150 * room; fill.data.energy = 45 * room; rk.data.energy = 26 * ease(t, 3.8, 5) * (1 - room); rf.data.energy = 7 * ease(t, 3.8, 5) * (1 - room); under.data.energy = 40 * ease(t, 17.5, 19.5)
    ribbon_at(t)
    for i, tp in enumerate(B['pads']): x = t - tp; M.emit(s['mats'][i], PADC, 0 if x < 0 else (.24 + .75 * math.exp(-x * 5)) * min(1, x / .06) * (1 - .25 * ease(t, 19, 20.5)))
    b = bar_at(t)[0]; pts = cord.data.splines[0].bezier_points; cord.hide_render = b.z < .06
    pa, pb = Vector((0, 1.0 if b.z > .2 else 1.02, -.05)), b - Vector((0, 0, .085)); d = (pb - pa) / 3
    for bp, q in ((pts[0], pa), (pts[1], pb)): bp.co = q; bp.handle_left = q - d; bp.handle_right = q + d
    for i, (cu, m, o) in enumerate(strands): g_ = ease(t, B['strands'][0] + (1.2 if i > 3 else 0), B['strands'][1] + (.9 if i > 3 else 0)); fade = 1 - ease(t, 19.6, 20.6); o.hide_render = g_ <= 0 or fade <= 0.01; cu.bevel_factor_end = g_; cu.bevel_factor_start = max(0, ease(t, 18.7 + (.5 if i > 3 else 0), 20.2)) ; M.emit(m, (0, .75, .95), 1.6 * fade)
    zr = .02 + 2.75 * ease(t, B['climb']); show = t > B['climb'][0]
    for o in bpy.data.objects:
        if o.parent == fig['root']: o.hide_render = not show
    for m in fm:
        r = m.node_tree.nodes['reveal']; r.inputs['From Min'].default_value = zr - .55; r.inputs['From Max'].default_value = zr
        lv = m.node_tree.nodes.get('level')
        if lv: key_ = m.name.split('.')[0][2:]; f = M.FAT[key_] * out(t, B['level']); lv.inputs['From Min'].default_value = f - .012; lv.inputs['From Max'].default_value = f + .012
def main():
    anim = [cam, num, bar, streak]
    for f in range(-1, NF + 1): moving(f / FPS); kit.keyframe(anim, f + 1)
    a = sys.argv[4] if len(sys.argv) > 4 else f'0:{NF}:1'; fr = range(*map(int, a.split(':'))) if ':' in a else map(int, a.split(',')); os.makedirs(OUT, exist_ok=True)
    for f in fr:
        p = f'{OUT}/{f:04d}.png'
        if os.path.exists(p) and os.path.getsize(p) > 0: continue
        t0 = time.time(); sc.frame_set(f + 1); static(f / FPS); sc.render.filepath = p + '.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(p + '.tmp.png', p); print('FRAME', f, round(time.time() - t0, 1), flush=True)
if __name__ == '__main__': main()
