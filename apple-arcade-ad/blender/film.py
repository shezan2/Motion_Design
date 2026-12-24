# "Press play": the whole film. python film.py <out dir> <width> <samples> <shot 1-6> [step=1] [times: t,t,...]
# Shots 1-5 are scenes; 6 is the pull-back and the end card in one scene. All times are global seconds. Frames are named by global frame number per shot.
import sys, os, math, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from worlds import *; import worlds as WD
from tracks import mono, tracks
FPS, OV = 24, 3
CUT = [0, 3.5, 9, 14.5, 20, 25.5, 34]
V, Q = Vector, Quaternion
def sm(a, b, t): k = max(0, min(1, (t - a) / (b - a))); return k * k * (3 - 2 * k)
def out(a, b, t, p=3): k = max(0, min(1, (t - a) / (b - a))); return 1 - (1 - k) ** p
def lin(a, b, t): return max(0, min(1, (t - a) / (b - a)))
def lp(a, b, k): return a + (b - a) * k
def mixc(a, b, k): return tuple(lp(x, y, k) for x, y in zip(a, b))
def H(*h): return [hexc(x) for x in h]
def spring(t, a, f=3.2, d=7): return 0 if t < a else math.exp(-d * (t - a)) * math.sin(math.tau * f * (t - a))
def aim(eye, tgt): return (V(tgt) - V(eye)).to_track_quat('-Z', 'Y')
def polar(c, az, el, d): a, e = math.radians(az), math.radians(el); return V(c) + V((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * d
def reach(r, lens, frac): return lens * r / (36 * frac)   # camera distance at which a ball of radius r spans 2*frac of the frame width
class Cam:
    def __init__(s, lens, f=None): s.o = cam((0, -5, 0), (0, 0, 0), lens, f); s.o.rotation_mode = 'QUATERNION'
    def set(s, eye, tgt, lens=None, focus=None):
        s.eye = V(eye); s.o.location = eye; s.q = aim(eye, tgt); s.o.rotation_quaternion = s.q
        if lens: s.o.data.lens = lens
        s.o.data.dof.focus_distance = (V(focus if focus is not None else tgt) - V(eye)).length
TURN = mono([(0, 0), (3.5, 7), (8.6, 16.5), (10, 18.4), (14, 20.2), (16, 21.4), (18, 23), (20, 26), (25.5, 36)])
def spin(c, t): return c.q @ Euler((.5, .3, 0)).to_quaternion() @ Q((1, 0, 0), -TURN(t))   # the shared camera-space spin, so the marble matches across every cut
class Marble:   # one mesh that is a sphere at cap=0 and the arcade button cap at cap=1 (radius 1.25 r)
    def __init__(s, emit=0):
        n, m = 96, 64; v, k, f = [], [], []
        for j in range(m + 1):
            th = math.pi * j / m; x, z = math.sin(th), math.cos(th); q = ((abs(x) / 1.25) ** 4.5 + (abs(z) / .39) ** 4.5) ** (-1 / 4.5); X, Z = x * q, z * q; Z += .16 * max(0, 1 - (X / 1.25) ** 2) if z > 0 else 0
            for i in range(n): a = math.tau * i / n; v.append((x * math.cos(a), x * math.sin(a), z)); k.append((X * math.cos(a), X * math.sin(a), Z))
        for j in range(m):
            for i in range(n): f.append((j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n))
        me = bpy.data.meshes.new('marble'); me.from_pydata(v, [], f); s.g = empty(); s.o = bpy.data.objects.new('marble', me); bpy.context.scene.collection.objects.link(s.o); s.o.parent = s.g; s.red = mat(CORAL, .16, .8 if not emit else 0, 0, emit or .001); me.materials.append(s.red)
        for p in me.polygons: p.use_smooth = True
        s.o.shape_key_add(name='B'); kb = s.o.shape_key_add(name='cap')
        for i, c in enumerate(k): kb.data[i].co = c
        s.kb = kb; s.gold = mat('#FFC94D', .25, .5 if not emit else 0, 0, emit * .8 or .001); s.st = empty(s.g); s.g.rotation_mode = 'QUATERNION'
        for z, w in ((.22, .05), (.46, .085), (.72, .04)): torus(s.gold, math.sqrt(1 - z * z) * .985, w, (0, 0, z), s.st)
    def set(s, pos, r, q=Q(), cap=0, sq=(1, 1, 1)):
        s.pos = V(pos); s.g.location = pos; s.g.rotation_quaternion = q; s.g.scale = [r * x for x in sq]; s.kb.value = cap; k = max(.02, 1 - cap * 1.6) if cap else 1; s.st.scale = (k, k, k); s.st.hide_render = False
        for c in s.st.children: c.hide_render = cap > .55
    def glow(s, e): s.red.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = e; s.gold.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = e * .8
def base(par=None):
    squircle(mat(CREAM, .3, .5), 5.6, 1.1, (0, 0, -.55), par, bev=.28); cyl(mat('#E9DCCB', .35), 1.95, .16, (0, 0, .06), par, bev=.07); cyl(mat(INK, .3, .5), 1.66, .2, (0, 0, .08), par, bev=.05)
CAPZ, CAPR = .42, 1.2
def floodmat(top, bot):   # unlit, painted in window space: exactly the next shot's backdrop
    m = bpy.data.materials.new('flood'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); tc, sp, r, e, o = [N.new('ShaderNode' + x) for x in ('TexCoord', 'SeparateXYZ', 'ValToRGB', 'Emission', 'OutputMaterial')]; r.color_ramp.interpolation = 'EASE'; r.color_ramp.elements[0].color = (*hexc(bot), 1); r.color_ramp.elements[1].color = (*hexc(top), 1)
    L.new(tc.outputs['Window'], sp.inputs[0]); L.new(sp.outputs['Y'], r.inputs[0]); L.new(r.outputs[0], e.inputs[0]); L.new(e.outputs[0], o.inputs[0]); return m
def show(o, k): o.scale = (max(k, 1e-4),) * 3
def hide(g, h):
    for o in [g, *g.children_recursive]: o.hide_render = h
MINT, DUSK, NIGHT, FOREST, PINK, PURPLE, PEACH = ('#8DE8DC', '#C9F7E9'), ('#4B2A8C', '#FF9A6B'), ('#0A1A33', '#0E2440'), ('#1E4C86', '#4C9CB8'), ('#FFC4DD', '#FFE6EF'), ('#2B1C5E', '#6A3BC0'), ('#FFE3D3', '#FFB9A8')
def ink_lights(k=1): return light((-5, -4, 8), size=4, power=900 * k), light((6, 3, 4), size=5, power=200 * k, col='#FFB0C8')

def s1(a):
    reset(*a, *PEACH, .75, '#FFF3EC'); ink_lights(); b = empty(); base(b); box(mat('#FFC9B8', .6, 0), (200, 200, .1), (0, 0, -1.16), bev=0); d = cyl(floodmat(*MINT), 1, .02, (0, 0, -1.09), bev=0, seg=128); m = Marble(); c = Cam(55, 4)
    ey = tracks([(0, (0, -7.15, 25)), (1.4, (0, -11.3, 8.4)), (2.3, (0, -11.0, 7.4)), (3.5, (0, -10.8, 9.5)), (4, (0, -10.8, 9.6))]); tg = tracks([(0, (0, -2.75, 0)), (1.4, (0, .25, .9)), (2.3, (0, .2, .95)), (3.5, (0, 0, 3.2)), (4, (0, 0, 3.2))]); le = mono([(0, 45), (1.4, 58), (2.3, 60), (4, 60)])
    def f(t):
        press = .42 * sm(1.42, 1.56, t) + .1 * sm(1.95, 2.1, t); k = out(2.1, 3.5, t, 2.6); z = CAPZ - press * (1 - sm(2.1, 2.16, t)) + (3.2 - CAPZ) * k; cp = 1 - sm(2.14, 2.62, t); s = .13 * math.sin(math.pi * lin(2.1, 2.5, t)) - .12 * sm(1.95, 2.1, t) * (1 - sm(2.1, 2.16, t))
        c.set(ey(t), tg(t), le(t)); q = Q().slerp(spin(c, t), sm(2.15, 3.1, t)); m.set((0, 0, z), CAPR, q, cp, (1 - s / 2, 1 - s / 2, 1 + s)); show(b, 1 - sm(2.3, 2.75, t)); hide(b, t > 2.75)
        R = 60 * lin(2.28, 3.2, t) ** 2.4; d.scale = (max(R, .001), max(R, .001), 1); d.hide_render = R < .01
    return f

def s2(a):
    reset(*a, *MINT, .75, '#EFFFFB'); g = None; y, mm, w, b = mat('#FFC22E'), mat('#12B5A6'), mat('#FFFFFF'), mat('#2F6BFF')
    P = [(4.4 * math.cos(2.2 + i * .62) * (1 - .035 * i), 3.1 * math.sin(2.2 + i * .62) * (1 - .035 * i), 5.3 - .36 * i) for i in range(14)] + [(-.2, -1.75, .3), (1.5, -1.95, -.15), (3.1, -1.9, .2), (4.3, -1.8, 1.35)]
    path = spline(P, 14); sweep(y, path, halfpipe(.55, .12)); squircle(mm, 13, .8, (0, 0, -1.6), bev=.25, d=9.5)
    for i in range(6, len(path) - 60, 27):
        p = path[i]; h = p.z - .62 + 1.2
        if p.y < -1.6 and abs(p.x) < 2.2: continue
        cyl(w, .15, h, (p.x, p.y, p.z - .62 - h / 2), bev=.02, seg=32); cyl(mm, .42, .22, (p.x, p.y, -1.1), bev=.08)
    for x, yy, h, c in ((-.9, .2, 2.4, '#2F6BFF'), (.5, .7, 1.9, '#FF7A3D'), (3.0, .9, 1.4, '#8B5CF6')): cyl(mat(c), .62, h, (x, yy, -1.2 + h / 2), bev=.14); ball(w, .3, (x, yy, -1.1 + h + .15))
    L = [0]
    for i in range(1, len(path)): L.append(L[-1] + (path[i] - path[i - 1]).length)
    rq = [Q()]
    for i in range(1, len(path)): T, s, u = frames(path, i); rq.append(Q(s, -(L[i] - L[i - 1]) / .44) @ rq[-1])
    rings, beads = [], []
    for i in (40, 74, 122): g = empty(None, path[i] + V((0, 0, .1))); g.rotation_mode = 'QUATERNION'; g.rotation_quaternion = frames(path, i)[0].to_track_quat('Z', 'Y'); torus(b, .95, .1, par=g); rings.append((L[i], g))
    for i in list(range(82, 114, 6)) + list(range(140, 176, 7)): beads.append((L[i], ball(mat('#FFF1A8', .2, .6, 0, .6), .13, path[i] + V((0, 0, .1)), seg=32)))
    light((-7, -7, 12), size=6, power=2600); light((8, 0, 5), size=6, power=350, col='#FFE1A8'); m = Marble(); c = Cam(46, 5); top = V((path[4].x, path[4].y, 9)); F = V((6.8, -1.8, 9.5)); D0, D1 = reach(.44, 46, .16), reach(.44, 46, .1)
    s = mono([(4.15, L[4]), (5.0, L[-1] * .2), (6.6, L[-1] * .58), (7.95, L[-1])]); ey = tracks([(3.3, top + V((0, -D0, 0))), (3.6, top + V((0, -D0, 0))), (4.7, (-2.9, -11.6, 9.9)), (6.3, (.3, -11.6, 11.2)), (7.75, (3.6, -11.2, 6.6)), (8.9, F + V((0, -D1, 0))), (9.2, F + V((0, -D1, 0)))]); A, B = H(*MINT), H(*DUSK)
    def on(l):
        i = 0
        while i < len(L) - 2 and L[i + 1] < l: i += 1
        k = (l - L[i]) / (L[i + 1] - L[i]); u = frames(path, i)[2]; return path[i].lerp(path[i + 1], k) - u * .11, rq[i].slerp(rq[i + 1], k)
    end = on(L[-1] - 1e-4)[0]; vel = (end - on(L[-1] - .4)[0]).normalized()
    ho = mono([(3.3, 1), (3.65, 1), (4.6, .55), (7.8, .62), (8.6, 1), (9.2, 1)])
    def f(t):
        l = s(t); p, q = on(min(l, L[-1] - 1e-4))
        if t < 4.15: k = lin(3.55, 4.15, t); p = V((top.x, top.y, lp(top.z, on(L[4])[0].z, k * k)))
        if t > 7.95: k = lin(7.95, 8.9, t); u = 1 - (1 - k) ** 2; p = end.lerp(F, u) + vel * 1.2 * k * (1 - k) ** 2
        c.set(ey(t), V((.4, 0, 2.3)).lerp(p, ho(t)), focus=p); w = max(1 - sm(3.6, 4.15, t), sm(7.95, 8.6, t)); m.set(p, .44, q.slerp(spin(c, t), w)); k = sm(8.0, 8.85, t); sky(mixc(A[0], B[0], k), mixc(A[1], B[1], k))
        for l0, g in rings: x = l - l0; show(g, 1 + .28 * math.exp(-x * 1.1) * math.sin(min(x * 2.4, math.pi * 2)) if x > 0 and t > 4.1 else 1)
        for l0, o in beads: x = l - l0; show(o, 1 if x < -.3 else max(0, 1.7 - (x + .3) * 3))
    return f

def s3(a):
    reset(*a, *DUSK, .55, '#E9B8FF', fog=('#FF8E77', 14, 48, .8)); random.seed(4)
    path = spline([(1, -62, 0), (-1.5, -52, .3), (1.6, -42, 0), (-1.2, -32, .6), (.8, -22, .1), (-.2, -13, 0), (.2, -4, 0), (-.6, 0, .15), (1.4, 5, .8), (5.0, 9.5, 1.4), (3.0, 16, 1.1), (-3.5, 22, .5), (-1, 30, .2)], 20)
    sweep(mat('#3A2C73', .4), path, [(-1.75, -.1), (1.75, -.1), (1.75, -.35), (-1.75, -.35)])
    for s in (-1, 1): sweep(mat('#FFB13D', .3), path, [(s * 1.75 + x, y) for x, y in ((-.14, -.36), (.14, -.36), (.14, .08), (.07, .14), (-.07, .14), (-.14, .08))])
    for i in range(3, len(path) - 6, 4): T, s, u = frames(path, i); o = box(mat('#FF8FB1', .3), (.14, .9, .03), path[i] + u * -.09, bev=.01); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = T.to_track_quat('Y', 'Z')
    cols = ['#FF7B54', '#F25C78', '#C84B8E']
    for k in range(120):
        yy = random.uniform(-52, 36); near = min(path, key=lambda p: abs(p.y - yy)); x = near.x + random.choice((-1, 1)) * random.uniform(3.4, 13); h = random.uniform(.8, 3.2); r = random.uniform(.7, 1.6); z = -.9
        if min((V((x, yy)) - p.xy).length for p in path) < r + 2.1: continue
        for j in range(3): hh = h * (.5, .3, .2)[j]; cyl(mat(cols[(k + j) % 3], .55, .1), r * (1 - .17 * j), hh, (x, yy, z + hh / 2), bev=.1, seg=48); z += hh
    box(mat('#7A3E8E', .6, .1), (120, 160, .3), (0, 10, -1.05), bev=0)
    def at(y):
        i = 0
        while i < len(path) - 2 and path[i + 1].y < y: i += 1
        return path[i].lerp(path[i + 1], max(0, min(1, (y - path[i].y) / (path[i + 1].y - path[i].y)))), frames(path, i)
    pods = [pod(None, col, (0, 0, 0), (0, 0, 0)) for col in ('#19D3C5', '#FFD23F', '#FFFFFF')]
    off = [mono([(9, 5), (11, 7.2), (12.4, 11.5), (13.6, 15), (14.7, 26)]), mono([(9, 9), (11, 11), (12.4, 8.6), (13.6, 10.5), (14.7, 21)]), mono([(9, 14), (11, 15), (12.4, 14.4), (13.6, 17.5), (14.7, 30)])]
    dx = [mono([(9, -.8), (11.2, -.8), (12.2, .8), (14.7, .2)]), mono([(9, .7), (11.2, .7), (12.2, -.75), (14.7, -.6)]), mono([(9, -.3), (11.5, .5), (14.7, .6)])]
    lk = light((-8, -20, 13), (0, -20, 0), 6, 3000, '#FFC59A'); lf = light((5, -34, 7), (0, -26, 0), 5, 600, '#C9A8FF'); m = Marble(.75); c = Cam(34, 5); D = 51
    cy = mono([(8.8, -45), (10, -38), (12, -24), (13.7, -12.5), (14.7, -8.5)]); cx = mono([(8.8, -.6), (11, -.55), (13.7, .7), (14.7, .8)]); el = mono([(8.8, .5), (9.1, .48), (11.0, .0), (13.3, -.035), (14.4, .035), (14.7, .035)]); hz = mono([(8.8, 6), (11, 2.9), (14.7, 3.1)]); ho = mono([(8.8, 1), (9.15, 1), (10.9, 0), (13.3, 0), (14.35, 1), (14.7, 1)])
    A, N = H(*DUSK), H(*NIGHT); fg = hexc('#FF8E77'); fn = hexc('#0D2140'); glow = mat('#8FF3FF', .3, 0, 0, 7).node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    r1 = .035 * 36 * D / 34
    def f(t):
        y = cy(t); rp = at(y + 3)[0]; e = V((rp.x * .75 + cx(t), y, rp.z + hz(t))); E = el(t); s = e + V((-.004 * D, math.cos(E) * D, math.sin(E) * D)); c.set(e, (e + V((0, 12.6, -.75))).lerp(s, ho(t)), focus=e.lerp(s, 1) if t < 9.6 or t > 14 else e + V((0, 9, -2)))
        n = sm(13.35, 14.4, t); m.set(s, lp(5.4 * lp(34 * 1, 34, 1) / 34, r1, sm(13.5, 14.45, t)), spin(c, t)); m.glow(lp(.75, 1.6, n)); sky(mixc(A[0], N[0], n), mixc(A[1], N[1], n), .55 * (1 - n) + .01); fogcol(mixc(fg, fn, n)); glow.default_value = 7 * (1 - n)
        lk.location = (-8, y + 14, 13); lf.location = (5, y, 7); lk.data.energy = 3000 * (1 - n); lf.data.energy = 600 * (1 - n)
        for k, g in enumerate(pods): p, (T, sd, u) = at(y + off[k](t)); b = dx[k](t + .05) - dx[k](t - .05); g.location = p + sd * dx[k](t) + V((0, 0, .26 + .04 * math.sin(t * 7 + k * 2))); g.rotation_euler = (math.atan2(T.z, T.xy.length), b * 3.2, math.atan2(-T.x, T.y) - b * 1.4)
    return f

def pim2():   # Pim with a head and body that move separately
    g = empty(); bd = empty(g); hd = empty(bd, (0, 0, 1.0)); W, Gm = mat('#F4E9D8', .5), mat('#1FA37A', .5); ball(W, .5, (0, 0, .62), bd, sc=(1, .92, 1.15)); cyl(Gm, .74, .8, (0, .03, .52), bd, r2=.36, bev=.07); ball(W, .44, (0, 0, .24), hd, sc=(1.12, .98, .92)); eyes = []
    for x in (-.16, .16): eyes.append(ball(mat(INK, .1, 1), .062, (x, -.41, .24), hd, sc=(1, .6, 1.35), seg=32)); ball(mat('#FF9DAE', .6), .062, (x * 1.62, -.337, .12), hd, sc=(1.2, .3, .72), rot=(0, 0, math.copysign(.62, x)), seg=24)
    lv = [(ball(mat('#35C48F', .45), .3 * k, (a * .3, .02, .72 - abs(a) * .06), hd, sc=(.42, .16, 1), rot=(0, a, 0)), a) for a, k in ((-1.0, .8), (-.15, 1), (.8, .85))]; ft = [ball(mat('#5B3A2E', .5), .15, (x, -.08, .08), g, sc=(1, 1.4, .7), seg=32) for x in (-.2, .2)]
    arm = empty(bd, (.5, -.3, .72)); ball(W, .11, par=arm, seg=32); cyl(mat('#8A5A44', .5), .032, .95, (.2, -.06, .28), arm, rot=(.12, .5, 0), bev=.01, seg=20); return g, bd, hd, lv, ft, arm, eyes
def s4(a):
    reset(*a, *NIGHT, .02, '#6FA6FF', fog=('#0D2140', 7, 34, .9)); random.seed(11); box(mat('#123A5C', .7, 0), (90, 90, .4), (0, 20, -.2), bev=0)
    for k in range(64):
        x, yy = random.uniform(-15, 14), random.uniform(1.5, 26)
        if abs(x + .3 * math.sin(yy)) < 2.0 + (yy > 5) * .1 or (yy < 3.5 and abs(x) < 4): continue
        h = random.uniform(3.2, 7.6); cyl(mat('#1D2F5E', .7, 0), .3, h, (x, yy, h / 2), r2=.12, bev=.02, seg=24)
        for j in range(3): ball(mat(random.choice(('#1E7F7A', '#17607A', '#2A9B86')), .75, 0), random.uniform(.8, 1.35), (x + random.uniform(-.6, .6), yy + random.uniform(-.5, .5), h + (j - 1) * .7), sc=(1, 1, .72), seg=32)
    mush = []
    for k in range(46):
        x, yy = random.uniform(-5.2, 4.6), random.uniform(-2.2, 8.5); h = random.uniform(.25, .75); col = random.choice(('#FF6FA8', '#8B7BFF', '#46D6E8'))
        if abs(yy) < 1.15 and x < 1.7 or (yy < -1 and abs(x) < 1.6): continue
        cyl(mat('#E8F3FF', .5), .07, h, (x, yy, h / 2), bev=.01, seg=16); mt = mat(col, .4, .2).copy(); p = mt.node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value = (*hexc(col), 1); S['fogn'] += [n for n in mt.node_tree.nodes if n.type == 'EMISSION']; mush.append((x, yy, p.inputs['Emission Strength'], ball(mt, .26, (x, yy, h), sc=(1, 1, .55), seg=32)))
    fly = [(V((random.uniform(-5, 5), random.uniform(-2, 8), random.uniform(.5, 5))), random.random() * 9) for _ in range(40)]; fo = [ball(mat('#FFE9A0', .5, 0, 0, 9), .03, p, seg=12) for p, _ in fly]; fe = mat('#FFE9A0', .5, 0, 0, 9).node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    g, bd, hd, lv, ft, arm, eyes = pim2(); l1 = light((-7, 9, 12), (0, 2, 0), 6, 0, '#A9D4FF'); l2 = light((-3, -8, 4), (0, 0, 1), 3, 0, '#BFD8FF'); l3 = light((-7, -9, 24), (0, 0, 17), 5, 0); pt = point((0, 0, 0), 95, '#FF8A5C', .25); m = Marble(1.6); c = Cam(46, 2.8)
    px = mono([(14.2, -2.5), (14.6, -2.35), (17.2, -.15), (17.5, 0), (20.3, 0)]); yaw = mono([(14.2, .85), (16.9, .75), (17.7, .3), (20.3, .3)]); top = V((.5, -.3, 17)); D1 = reach(.24, 46, .1); Dn = reach(.24, 46, .035)
    def hang(t): return V((px(t), 0, 0)) + Euler((0, 0, yaw(t))).to_matrix() @ V((.98, -.42, 1.16)) + V((.03 * math.sin(t * 5), 0, .03 * math.sin(t * 9)))
    e0 = hang(14.5) + V((0, -Dn * .995, .1 * Dn)); ey = tracks([(14.2, e0), (14.55, e0), (16, (-.7, -7.9, 1.8)), (18.1, (.8, -7.4, 1.8)), (19.85, top + V((0, -D1, 0))), (20.3, top + V((0, -D1, 0)))]); ho = mono([(14.2, 1), (14.6, 1), (15.9, 0), (18.1, 0), (19.0, .95), (19.7, 1), (20.3, 1)]); rel = 18.0
    N, F_, P = H(*NIGHT), H(*FOREST), H(*PINK); f0, f1, f2 = H('#0D2140', '#3B86AE', '#FFD6E6')
    def f(t):
        up = sm(14.5, 15.7, t); day = sm(18.55, 19.75, t); x = px(t); wk = sm(14.3, 14.8, t) * (1 - sm(17.0, 17.5, t)); st = t * math.tau * 1.0
        look = sm(17.35, 17.9, t); g.location = (x, 0, 0); g.rotation_euler = (0, 0, yaw(t)); bd.location = (0, 0, abs(math.sin(st)) * .08 * wk); bd.rotation_euler = (0, math.sin(st) * .07 * wk, 0); hd.rotation_euler = (-.3 * look - .28 * sm(18.0, 18.6, t), math.sin(st + .5) * .06 * wk + .12 * look, .35 * look); arm.rotation_euler = (-.5 * sm(17.9, 18.3, t), .1 * math.sin(st) * wk, 0)
        for k, o in enumerate(ft): o.location.y = -.08 + .16 * math.sin(st + k * math.pi) * wk; o.location.z = .08 + max(0, math.cos(st + k * math.pi)) * .1 * wk
        bl = 1 - .9 * max(0, 1 - abs(t - 16.4) / .07) - .9 * max(0, 1 - abs(t - 18.05) / .07)
        for o in eyes: o.scale = (1, .6, 1.35 * max(.1, bl))
        for o, an in lv: o.rotation_euler = (0, an + math.sin(st * 1 + an) * .1 * wk + .04 * math.sin(t * 3 + an), 0)
        p = hang(min(t, rel)); k = lin(rel, 19.8, t); p = p.lerp(top, k * k * (2.2 - 1.2 * k)) + V((.18 * math.sin(k * math.tau), 0, 0)) if t > rel else p
        c.set(ey(t), V((x + .35, 0, 1.62)).lerp(p, ho(t)), focus=p); m.set(p, .24, spin(c, t)); m.glow(lp(1.6, .001, day)); pt.location = p + V((0, -.2, 0)); pt.data.energy = 95 * (1 - day) * (.02 + .98 * sm(14.5, 15.3, t))
        sky(mixc(mixc(N[0], F_[0], up), P[0], day), mixc(mixc(N[1], F_[1], up), P[1], day), (.02 + .24 * up) * (1 - day) + .75 * day); fogcol(mixc(mixc(f0, f1, up), f2, day)); l1.data.energy = 900 * up; l2.data.energy = 90 * up; l3.data.energy = 1900 * day; S['amb'].inputs[0].default_value = (*mixc(hexc('#6FA6FF'), hexc('#FFF6FA'), day), 1); fe.default_value = 9 * up
        for mx, my, e, o in mush: d = lin(-1.0, .5, (x + 1.1) - mx + (0 if my < 2 else -.2 * my) + 5 * lin(17.2, 18.6, t)); e.default_value = (.04 + 1.15 * d) * up; o.scale = [v * (1 + .22 * math.sin(math.pi * d)) for v in (1, 1, .55)]
        for (q, ph), o in zip(fly, fo): show(o, up * (1 - day)); o.location = q + V((.25 * math.sin(t * .9 + ph), 0, .2 * math.sin(t * 1.3 + ph * 2)))
    return f

def s5(a):
    reset(*a, *PINK, .75, '#FFF6FA'); random.seed(3); T = 1.5; grid = ['GWGHG', 'HWWGG', 'GGOWW', 'GHGGW', 'GGHGG']; Z = .2; sc = .2536; squircle(mat('#FFFFFF', .3, .5), 8.7, .5, (0, 0, -.45), bev=.2, e=7); tiles = []
    cells = sorted([(r, c) for r in range(5) for c in range(5) if (r, c) != (2, 2)], key=lambda x: (-max(abs(x[0] - 2), abs(x[1] - 2)), math.atan2(x[0] - 2, x[1] - 2)))
    for n, (r, c) in enumerate(cells):
        k = grid[r][c]; g = empty(None, ((c - 2) * T, (2 - r) * T, 0)); top = empty(g, (0, 0, .17)); col = {'G': ('#7BDB6A', '#64CC62')[(r + c) % 2], 'H': '#FFD15C', 'W': '#35B7F1'}[k]; squircle(mat(col, .4 if k != 'W' else .1, .3 if k != 'W' else 1), 1.42, .36 if k != 'W' else .26, (0, 0, 0 if k != 'W' else -.05), g, e=8, bev=.08)
        if k == 'H': house(top, (0, 0, 0), random.choice(('#FF5D73', '#FF8A3D', '#8B5CF6')), random.uniform(-.3, .3))
        if k == 'G' and random.random() < .8:
            for _ in range(random.choice((1, 2, 3))): tree(top, (random.uniform(-.42, .42), random.uniform(-.42, .42), -.02), random.uniform(.7, 1.15))
        tiles.append((g, top, 20.75 + n * .125, V(g.location), math.atan2(2 - r, c - 2)))
    bg = empty(None, (0, 0, Z), s=sc); base(bg); light((-7, -5, 11), size=5, power=2000); light((7, 3, 5), size=6, power=250, col='#FFD0E8'); m = Marble(); cam_ = Cam(48, 5.6); B0 = V((0, 0, 13)); D0 = reach(.46, 48, .1); C = V((0, 0, Z + CAPZ * sc)); land = 24.75
    az = mono([(19.8, -22), (20.1, -23), (22, -38), (24, -52), (25.5, -60), (25.8, -61)]); el = mono([(19.8, 0), (20.1, 1), (21.6, 34), (23.9, 38), (25.45, 51), (25.8, 51)]); ds = mono([(19.8, math.log(D0)), (20.1, math.log(D0)), (21.6, math.log(16.6)), (23.8, math.log(15.6)), (25.45, math.log(4.6 * sc)), (25.8, math.log(4.6 * sc))]); tz = mono([(19.8, 13), (20.1, 13), (21.5, 1.0), (23.9, .8), (25.2, C.z), (25.8, C.z)]); bz = mono([(19.8, 13), (20.1, 13), (21.4, 2.3), (24.1, 2.1), (24.42, 2.5)])
    def f(t):
        tg = V((0, 0, tz(t))); cam_.set(polar(tg, az(t), el(t), math.exp(ds(t))), tg, focus=tg if t > 24.6 or t < 21 else V((0, 0, .8)))
        z = bz(t) + .07 * math.sin((t - 21) * 4) * sm(21.2, 21.8, t) * (1 - sm(24, 24.3, t)); cp = 0; r = .46; sq = 0
        if t > 24.42: k = lin(24.42, land, t); z = lp(2.5, C.z, k * k); cp = sm(land - .06, land + .16, t); r = lp(.46, CAPR * sc, sm(land - .2, land + .02, t)); z -= .11 * math.sin(math.pi * lin(land, land + .3, t)); sq = .2 * k * (t < land)
        q = spin(cam_, t).slerp(Q(), sm(24.2, land - .05, t)); m.set((0, 0, z), r, q, cp, (1 - sq / 2, 1 - sq / 2, 1 + sq)); show(bg, sc * out(20.6, 21.2, t))
        for g, top, t0, p, an in tiles:
            k = out(t0 - .42, t0, t, 2.2); j = lin(t0 - .42, t0, t); g.location = p + V((math.cos(an) * 1.8 * (1 - k), math.sin(an) * 1.8 * (1 - k), 3.4 * (1 - j * j))) + V((0, 0, -.12 * math.exp(-9 * (t - t0)) * math.sin(22 * (t - t0)) if t > t0 else 0)); w = math.pi * (1 - k); ax = V((-math.sin(an), math.cos(an), 0)); g.rotation_mode = 'QUATERNION'; g.rotation_quaternion = Q(ax, w); show(g, sm(t0 - .42, t0 - .2, t)); show(top, (lambda u: 0 if u <= 0 else 1 - math.exp(-9 * u) * math.cos(16 * u))(t - t0)); hide(g, t < t0 - .42)
            if land < t: d = p.length; g.location.z += .16 * math.exp(-6 * max(0, t - land - d * .05)) * math.sin(14 * max(0, t - land - d * .05))
    return f

def s6(a):
    reset(*a, *PURPLE, .6, '#E6DBFF'); b = empty(); base(b); m = Marble(); K = .72; W = []
    for i, fn in enumerate((lambda g: w_roll(g, False), lambda g: w_race(g, False), lambda g: w_wander(g, False), lambda g: w_build(g, False))): g = empty(s=K); W.append((g, math.radians((212, 328, 32, 148)[i]), (0, 0, .6, .6)[i], (.25, -.25, -.3, .3)[i], fn(g)))
    rp = W[0][4][0]; hb = hero(.44, (0, 0, 0), W[0][0]); rc = W[1][4]; pd = [pod(W[1][0], col, (0, 0, 0), (0, 0, 0)) for col in ('#19D3C5', '#FFD23F')]
    for p in pd: p.scale = (.8,) * 3
    A1 = light((-14, -14, 22), size=12, power=9200); A2 = light((16, 8, 12), size=12, power=2400, col='#FF9EC4'); K1, K2 = ink_lights(0); disc = cyl(mat('#FFC9B8', .6, 0), 1, .02, (0, 0, -1.12), bev=0, seg=128); c = Cam(48, 8); pl = [o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'POINT']; C = V((0, 0, CAPZ))
    az = mono([(25.2, -59), (25.5, -60), (28, -86), (30, -90), (34, -90)]); el = mono([(25.2, 51), (25.55, 51), (27.6, 38.5), (29.4, 36.3), (30.95, 80), (34, 80)]); ds = mono([(25.2, math.log(4.6)), (25.55, math.log(4.6)), (27.2, math.log(41)), (29.5, math.log(51)), (30.95, math.log(25.4)), (34, math.log(25.4))]); tg = tracks([(25.2, C), (25.55, C), (27.6, (0, 2.9, 1.2)), (29.4, (0, 2.9, 1.2)), (30.95, (0, -2.75, 0)), (34, (0, -2.75, 0))]); le = mono([(25.2, 48), (27.6, 47), (29.4, 47), (30.95, 45), (34, 45)])
    def f(t):
        T = V(tg(t)); c.set(polar(T, az(t), el(t), math.exp(ds(t))), T, le(t), focus=C); x = sm(29.7, 30.7, t); A1.data.energy = 9200 * (1 - x); A2.data.energy = 2400 * (1 - x); K1.data.energy = 900 * x; K2.data.energy = 200 * x; S['amb'].inputs[1].default_value = lp(.6, .75, x); S['amb'].inputs[0].default_value = (*mixc(hexc('#E6DBFF'), hexc('#FFF3EC'), x), 1)
        gulp = sum(.16 * math.exp(-9 * (t - g)) * math.sin(16 * (t - g)) for g in (30.02, 30.12, 30.22, 30.32) if t > g); press = .42 * (sm(32.44, 32.58, t) - sm(32.85, 33.0, t)) - .1 * spring(t, 33.0) + gulp * .8; m.set((0, 0, CAPZ - press), CAPR, Q(), 1); show(b, 1 + gulp * .2)
        for i, (g, a0, z, ry, _) in enumerate(W):
            s0 = 29.3 + i * .1; k = lin(s0, s0 + .72, t); k = k * k * (3 - 2 * k); e = out(25.6, 27.2, t); an = a0 + .035 * (t - 28) + 1.7 * k * k; R = 1 - k; g.location = (9.4 * math.cos(an) * R, 10.4 * math.sin(an) * R - .0, z + .25 * math.sin(t * 1.3 + i * 1.7) + 1.6 * math.sin(math.pi * k)); g.rotation_euler = (0, 0, ry + .05 * math.sin(t * .8 + i) + 1.7 * k * k); show(g, K * (.75 + .25 * e) * (1 - k ** 1.5)); hide(g, k >= .999)
        for o in pl: o.data.energy = 60 * (1 - sm(29.4, 30.0, t)); o.hide_render = t > 30.05
        u = (t - 25.5) * 26 % (len(rp) - 30) + 8; i = int(u); hb.location = rp[i].lerp(rp[i + 1], u - i) + V((0, 0, -.1)); hb.rotation_euler = (t * 6, 0, 0)
        for j, p in enumerate(pd): u = ((t - 25.5) * 20 + j * 34) % (len(rc) - 12) + 5; i = int(u); Tn, sd, up = frames(rc, i); p.location = rc[i].lerp(rc[i + 1], u - i) + sd * (.7 - 1.4 * j) + V((0, 0, .22)); p.rotation_euler = (0, 0, math.atan2(-Tn.x, Tn.y)); e = min(1, (u - 5) / 5, (len(rc) - 7 - u) / 5); show(p, .8 * max(.01, e))
        R = 70 * lin(29.95, 30.85, t) ** 2.2; disc.scale = (max(R, .001), max(R, .001), 1); disc.hide_render = R < .01
    return f

if __name__ == '__main__':
    od, W, SP, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); step = int(sys.argv[5]) if len(sys.argv) > 5 else 1; ts = [float(x) for x in sys.argv[6].split(',')] if len(sys.argv) > 6 else None
    fn = globals()[f's{n}']((W, W * 9 // 16, SP)); sc = bpy.context.scene; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('THREADS', 1)); os.makedirs(od, exist_ok=True)
    a, b = round(CUT[n - 1] * FPS), round(CUT[n] * FPS); F = [round(t * FPS) for t in ts] if ts else [f for f in range(max(0, a - OV), min(b + OV, 34 * FPS)) if f % step == 0]; t0 = time.time()
    for f in F:
        p = os.path.join(od, f's{n}_{f:04d}.png')
        if os.path.exists(p) and os.path.getsize(p): continue
        fn(f / FPS); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
    print(f'DONE shot {n}: {len(F)} frames, {(time.time() - t0) / max(1, len(F)):.1f} s each', flush=True)
