# "One sentence": Claude Opus 5.6 spec ad. One lump of clay, one tabletop, one light, one camera that only orbits one way and rises.
# python scene.py -- <out> <width> <samples> [times...]      (python with the bpy wheel, or blender -b -P scene.py -- ...)
import sys, os, math; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, kit, tracks as T, random
from mathutils import Vector, Euler
from svgelements import Path
OUT, WIDTH, SAMPLES, _, TIMES = kit.args(); FPS = 24
# ---------------- every beat time, in one place ----------------
END = 36.0
B = dict(type0=1.9, type1=4.9, caret2btn=5.0, press=6.1, tower=6.7, step=0.42, lampon=11.4, dusk0=11.0, dusk1=12.6, page=11.6, bars=14.0, fix=18.6,
         dawn0=20.6, dawn1=22.4, island=23.3, grow=23.5, sink=30.0, word=31.5)
sm = T.sm
def k(t, a, d): return sm((t - a) / d)                               # soft start and landing
def out(t, a, d): u = max(0, min(1, (t - a) / d)); return 1 - (1 - u) ** 3   # fast, then slow for longer
def lerp(a, b, u): return a + (b - a) * u
# ---------------- look ----------------
sc = kit.fresh(); sc = kit.setup(WIDTH, SAMPLES, FPS); sc.render.use_motion_blur = False; sc.render.film_transparent = False; sc.cycles.max_bounces = 5
sc.cycles.denoising_quality = 'BALANCED'; sc.cycles.denoising_prefilter = 'FAST'; sc.cycles.adaptive_threshold = 0.1; sc.render.threads_mode = 'AUTO'; sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.look = 'None'
def srgb(h): h = h.lstrip('#'); return tuple(((c / 12.92) if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)))
def clay(name, hexc, rough=0.62, bump=0.12, scale=7.0, sss=0.06):   # matte modelling clay: soft thumb dents plus a fine grain
    m = kit.mat(name, srgb(hexc), rough, sss=sss); nt = m.node_tree; p = nt.nodes['Principled BSDF']; tc = nt.nodes.new('ShaderNodeTexCoord'); prev = None
    p.inputs['Subsurface Radius'].default_value = (0.12, 0.06, 0.04)
    for s, st, dist in ((scale, bump, 0.06), (scale * 14, bump * 0.7, 0.008)):
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = s; n.inputs['Detail'].default_value = 3; nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
        b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = st * 2.2; b.inputs['Distance'].default_value = dist; nt.links.new(n.outputs['Fac'], b.inputs['Height'])
        if prev: nt.links.new(prev.outputs['Normal'], b.inputs['Normal'])
        prev = b
    nt.links.new(prev.outputs['Normal'], p.inputs['Normal']); return m
CORAL = clay('coral', '#D97757'); CREAM = clay('cream', '#F4F1E8', 0.7); PAPER = clay('paper', '#E6E0D0', 0.85, 0.05, 2.0, 0); INK = clay('ink', '#1F1E1B', 0.55, 0.08); BLUE = clay('blue', '#6A9BCC'); GREEN = clay('green', '#788C5D'); SAND = clay('sand', '#DDD3BD'); SLAB = clay('slab', '#FCFBF8', 0.6, 0.04, 3.0, 0)
def emit(name, col, s):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = s; o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0]); return m
LAMP = emit('lamp', (1, 0.72, 0.4), 0)
# ---------------- modelling helpers ----------------
def link(o, parent=None): sc.collection.objects.link(o); o.parent = parent; return o
def bevel(o, w, n=4): b = o.modifiers.new('b', 'BEVEL'); b.width = w; b.segments = n; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(40); return o
def mesh(name, V, F, m, parent=None, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update(); me.materials.append(m); o = link(bpy.data.objects.new(name, me), parent)
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    return o
def lathe(name, prof, m, parent=None, n=96):   # (radius, z) profile, first and last close on the axis
    V = []; F = []
    for r, z in prof: V += [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    for j in range(len(prof) - 1): F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    F.append(tuple(range(n))[::-1]); F.append(tuple((len(prof) - 1) * n + i for i in range(n))); return mesh(name, V, F, m, parent)
def drum(name, r0, r1, h, m, parent=None, e=0.05):   # a tapered cylinder with soft shoulders
    P = [(r0 - e, 0)] + [(r0 - e + e * math.sin(a), e - e * math.cos(a)) for a in (0.5, 1.0, 1.57)] + [(r1 - e + e * math.cos(a), h - e + e * math.sin(a)) for a in (0, 0.5, 1.0, 1.57)]; return lathe(name, P, m, parent)
def box(name, w, d, h, m, parent=None, b=0.05): x, y = w / 2, d / 2; return bevel(mesh(name, [(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0), (-x, -y, h), (x, -y, h), (x, y, h), (-x, y, h)], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, parent), b)
def svg(path): import re; return Path(re.search(r' d="([^"]+)"', open(path).read()).group(1))
def curve(name, path, m, scale, depth, bev, cx, cy, parent=None, step=0.12):   # real vector logo -> solid clay
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = depth / 2 - bev; cu.bevel_depth = bev; cu.bevel_resolution = 3; cu.offset = -bev; outl = []
    for sub in path.as_subpaths():
        pts = []; 
        for seg in Path(sub):
            if type(seg).__name__ == 'Move': continue
            n = max(1, int(seg.length() / step)) if type(seg).__name__ != 'Line' else max(1, int(seg.length() / 0.6))
            for i in range(n): p = seg.point(i / n); q = ((p.x - cx) * scale, -(p.y - cy) * scale); (not pts or math.dist(pts[-1], q) > 1e-3) and pts.append(q)
        if len(pts) > 1 and math.dist(pts[0], pts[-1]) < 1e-3: pts.pop()
        sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1); [setattr(sp.points[i], 'co', (*q, 0, 1)) for i, q in enumerate(pts)]; sp.use_cyclic_u = True; outl.append(pts)
    cu.materials.append(m); o = link(bpy.data.objects.new(name, cu), parent); return o, outl
def text(name, s, font, size, m, depth, parent=None, bev=0.012):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = s; cu.font = font; cu.size = size; cu.extrude = depth / 2; cu.bevel_depth = bev; cu.bevel_resolution = 2; cu.materials.append(m); return link(bpy.data.objects.new(name, cu), parent)
# ---------------- the table ----------------
floor = mesh('floor', [(-400, -400, 0), (400, -400, 0), (400, 400, 0), (-400, 400, 0)], [(0, 1, 2, 3)], PAPER, smooth=False)
# ---------------- 1-2: the sentence ----------------
FONT = bpy.data.fonts.load(os.path.join(HERE, 'fonts/Newsreader-Display.ttf')); LINE = 'Build me a lighthouse.'; SIZE = 1.25; X0 = -12.0; SH = 0.34
def rrect(w, h, r, z0, z1, m, name, n=14):   # rounded slab as a mesh
    P = [(sx * (w / 2 - r) + r * math.cos(a), sy * (h / 2 - r) + r * math.sin(a)) for sx, sy, q in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for a in [(q + i / n) * math.pi / 2 for i in range(n + 1)]]; N = len(P)
    return bevel(mesh(name, [(x, y, z0) for x, y in P] + [(x, y, z1) for x, y in P], [tuple(range(N))[::-1], tuple(range(N, 2 * N))] + [(i, (i + 1) % N, N + (i + 1) % N, N + i) for i in range(N)], m), 0.07)
BW, BX = 14.6, -5.85; slab = rrect(BW, 2.9, 0.85, -SH, 0, SLAB, 'slab'); slab.location = (BX, 0, SH)
probe = text('probe', LINE, FONT, SIZE, INK, 0.1); adv = [0.0]
for i in range(1, len(LINE) + 1): probe.data.body = LINE[:i] + '|'; bpy.context.view_layer.update(); w1 = probe.dimensions.x; probe.data.body = '|'; bpy.context.view_layer.update(); adv.append(w1 - probe.dimensions.x)
bpy.data.objects.remove(probe); letters = []
for i, c in enumerate(LINE):
    if c != ' ': o = text(f'L{i}', c, FONT, SIZE, INK, 0.12); o.location = (X0 + adv[i], -0.38, 0); letters.append((i, o))
XC = lambda i: X0 + adv[i] + 0.20
# caret that becomes the send button: a rounded bar whose width, height and corner radius are free, so a pill turns into a disc
CN = 16
def bar_pts(w, h, r): r = min(r, w / 2 - 1e-4, h / 2 - 1e-4); return [(sx * (w / 2 - r) + r * math.cos(a), sy * (h / 2 - r) + r * math.sin(a)) for sx, sy, q in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for a in [(q + i / CN) * math.pi / 2 for i in range(CN + 1)]]
E = [(0.0, 0.0), (0.0, 1.0)] ; RN = 6; NP = 4 * (CN + 1)
def bar_mesh(w, h, r, th, e=0.05):
    V = []; e = min(e, w * 0.45)
    for j in range(RN + 1): a = j / RN * math.pi / 2; V += [(x, y, th - e + e * math.sin(a)) for x, y in bar_pts(w - 2 * e * (1 - math.cos(a)), h - 2 * e * (1 - math.cos(a)), r - e * (1 - math.cos(a)))]
    return [(x, y, 0) for x, y in bar_pts(w, h, r)] + V
caret = mesh('caret', bar_mesh(0.14, 1.15, 0.07, 0.2), [(j * NP + i, j * NP + (i + 1) % NP, (j + 1) * NP + (i + 1) % NP, (j + 1) * NP + i) for j in range(RN + 1) for i in range(NP)] + [tuple((RN + 1) * NP + i for i in range(NP))], CORAL)
AR = [(0, .40), (.36, .04), (.24, -.08), (.085, .075), (.085, -.40), (-.085, -.40), (-.085, .075), (-.24, -.08), (-.36, .04)]
arrow = bevel(mesh('arrow', [(x, y, 0) for x, y in AR] + [(x, y, .06) for x, y in AR], [tuple(range(9)), tuple(range(17, 8, -1))] + [(i, 9 + i, 9 + (i + 1) % 9, (i + 1) % 9) for i in range(9)], SLAB, smooth=False), 0.015)
# ---------------- 3: the lighthouse, telescoping out of the button ----------------
RB = 0.92; tower = kit.empty('tower'); SEG = 5; HS = 0.86; R0, R1 = 0.80, 0.50; segs = []
rad = lambda i: lerp(R0, R1, i / SEG)
for i in range(SEG): segs.append(drum(f'seg{i}', rad(i), rad(i + 1) + 0.012, HS + 0.02, CREAM if i % 2 == 0 else CORAL, tower, 0.03))
top = kit.empty('top', tower); drum('gallery', 0.70, 0.74, 0.13, INK, top)
for i in range(14): a = 2 * math.pi * i / 14; p = drum(f'post{i}', 0.022, 0.022, 0.26, INK, top, 0.005); p.location = (0.67 * math.cos(a), 0.67 * math.sin(a), 0.12)
bpy.ops.mesh.primitive_torus_add(major_radius=0.67, minor_radius=0.022, major_segments=72, minor_segments=10); rail = bpy.context.object; rail.parent = top; rail.location = (0, 0, 0.38); rail.data.materials.append(INK)
drum('lampbase', 0.40, 0.40, 0.12, CORAL, top, 0.02).location = (0, 0, 0.12)
for i in range(6): a = 2 * math.pi * i / 6 + 0.3; p = drum(f'mull{i}', 0.026, 0.026, 0.56, INK, top, 0.005); p.location = (0.36 * math.cos(a), 0.36 * math.sin(a), 0.22)
bulb = lathe('bulb', [(0.02, 0)] + [(0.19 * math.sin(a), 0.24 - 0.24 * math.cos(a)) for a in [math.pi * j / 14 for j in range(1, 14)]] + [(0.02, 0.48)], LAMP, top); bulb.location = (0, 0, 0.25)
lathe('dome', [(0.46, 0)] + [(0.48 * math.cos(a), 0.05 + 0.40 * math.sin(a)) for a in [math.pi / 2 * j / 12 for j in range(12)]] + [(0.02, 0.45)], CORAL, top).location = (0, 0, 0.76)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.075, segments=32, ring_count=16); fin = bpy.context.object; fin.parent = top; fin.location = (0, 0, 1.27); fin.data.materials.append(INK); bpy.ops.object.shade_smooth()
door = box('door', 0.30, 0.16, 0.5, INK, segs[0], 0.06); door.location = (0, -R0 + 0.03, 0.0)
wins = [box(f'win{i}', 0.15, 0.10, 0.24, INK, segs[i], 0.04) for i in (2, 4)]
for w, i in zip(wins, (2, 4)): w.location = (0, -rad(i) + 0.04, 0.32)
door.visible_shadow = True
# the beam: a real spot light for the light on the page, and a soft cone you can see in the air
sd = bpy.data.lights.new('beam', 'SPOT'); sd.color = (1, 0.78, 0.52); sd.spot_blend = 0.55; sd.shadow_soft_size = 0.12; beam = link(bpy.data.objects.new('beam', sd)); beam.rotation_mode = 'XYZ'
cm = bpy.data.materials.new('cone'); cm.use_nodes = True; nt = cm.node_tree; nt.nodes.clear(); N = nt.nodes.new
outn, mix, tr, em, tc, sep, fall, lw, mul, amp, pw = N('ShaderNodeOutputMaterial'), N('ShaderNodeMixShader'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeEmission'), N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeMapRange'), N('ShaderNodeLayerWeight'), N('ShaderNodeMath'), N('ShaderNodeMath'), N('ShaderNodeMath')
em.inputs[0].default_value = (1, 0.76, 0.5, 1); em.inputs[1].default_value = 1.0; fall.inputs['From Min'].default_value = 0; fall.inputs['From Max'].default_value = 1; fall.inputs['To Min'].default_value = 1; fall.inputs['To Max'].default_value = 0; mul.operation = amp.operation = 'MULTIPLY'; pw.operation = 'POWER'; pw.inputs[1].default_value = 2.2
lw.inputs['Blend'].default_value = 0.5; inv = N('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; nt.links.new(lw.outputs['Facing'], inv.inputs[1]); nt.links.new(inv.outputs[0], pw.inputs[0])
nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['X'], fall.inputs['Value']); nt.links.new(fall.outputs[0], mul.inputs[0]); nt.links.new(pw.outputs[0], mul.inputs[1]); nt.links.new(mul.outputs[0], amp.inputs[0]); nt.links.new(amp.outputs[0], mix.inputs[0]); nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], outn.inputs[0])
CL = 9.0; CR = 1.35; NC = 96; cone = mesh('cone', [(0.05, 0.17 * math.cos(2 * math.pi * i / NC), 0.17 * math.sin(2 * math.pi * i / NC)) for i in range(NC)] + [(CL, CR * math.cos(2 * math.pi * i / NC), CR * math.sin(2 * math.pi * i / NC)) for i in range(NC)], [(i, (i + 1) % NC, NC + (i + 1) % NC, NC + i) for i in range(NC)], cm); cone.rotation_mode = 'XYZ'; cone.visible_shadow = False; cone.visible_diffuse = False; cone.visible_glossy = False
# ---------------- 7: the island is the Claude mark (real vector) ----------------
MS = 1.25; IH = 0.42; isle, ol = curve('isle', svg(os.path.join(HERE, 'assets/claude-mark.svg')), CORAL, MS, IH, 0.05, 12, 12); O = ol[0]
def inside(x, y, P=O):
    c = False
    for i in range(len(P)): (x1, y1), (x2, y2) = P[i], P[i - 1]; c ^= ((y1 > y) != (y2 > y)) and (x < (x2 - x1) * (y - y1) / (y2 - y1) + x1)
    return c
polar = [max((r / 20 for r in range(20, 340) if inside(r / 20 * math.cos(math.radians(a)), r / 20 * math.sin(math.radians(a)))), default=0) for a in range(360)]
rays = []
for a in range(360):
    win = [polar[(a + q) % 360] for q in range(-9, 10)]
    if polar[a] == max(win) and polar[a] > 7 and not any(min(abs(a - b), 360 - abs(a - b)) < 10 for b, _ in rays): rays.append((a, polar[a]))
print('RAYS', rays, flush=True)
def spine(a, r):   # middle of the ray at this radius, so houses sit on the clay
    hits = [q / 4 for q in range(-44, 45) if inside(r * math.cos(math.radians(a + q / 4)), r * math.sin(math.radians(a + q / 4)))]
    if not hits: return None
    b = a + min(hits, key=abs) ; run = [q for q in hits if abs(q - min(hits, key=abs)) < 7]; m = a + (min(run) + max(run)) / 2; return m, math.radians(max(run) - min(run)) * r
# ---------------- 4-6: bars that stand up out of the page, then get roofs and become the town ----------------
rnd = random.Random(4); ROW = min(rays, key=lambda q: abs(q[0] - 158)) ; houses = []
def house(a, r, w, h, wall, roofm, born, hero=False):
    s = spine(a, r)
    if s is None or s[1] < 0.55: return
    m, width = s; w = min(w, width * 0.78); g = kit.empty('house'); g.location = (r * math.cos(math.radians(m)), r * math.sin(math.radians(m)), 0); g.rotation_quaternion = Euler((0, 0, math.radians(m))).to_quaternion()
    b = box('wall', w, w, h, wall, g, 0.035); p = w * 0.62; q = w / 2 + 0.05; rf = kit.empty('roofpivot', g); rf.location = (0, 0, h)
    bevel(mesh('roof', [(-q, -q, 0), (q, -q, 0), (q, q, 0), (-q, q, 0), (-q, 0, p * .8), (q, 0, p * .8)], [(3, 2, 1, 0), (0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)], roofm, rf, False), 0.03, 3)
    dr = [box('w', 0.03, w * 0.20, w * 0.30, INK, g, 0.01), box('w', w * 0.20, 0.03, w * 0.30, INK, g, 0.01), box('w', w * 0.20, 0.03, w * 0.30, INK, g, 0.01)]; dr[0].location = (w / 2, 0, h * 0.45); dr[1].location = (0, -w / 2, h * 0.45); dr[2].location = (0, w / 2, h * 0.45)
    houses.append(dict(g=g, h=h, p=p, born=born, hero=hero, roof=rf, wins=dr, base=g.location.copy(), rot=math.radians(m), r=r, a=m, w=w))
HT = [1.0, 1.55, 1.25, 2.0, 1.7, 2.35, 1.4]; n = 0
for j in range(7): house(ROW[0], 3.3 + j * 1.18, 0.74, HT[j], [CREAM, CORAL, BLUE, CREAM, GREEN, CREAM, CORAL][j], CORAL, B['bars'] + 0.2 * (6 - j), True)
heroes = [h for h in houses]; CROOK = heroes[3]
for (a, L) in rays:
    if a == ROW[0]: continue
    r = 3.1 + rnd.random() * 0.4
    while r < L - 0.8:
        w = 0.55 + rnd.random() * 0.25; house(a, r, w, 0.55 + rnd.random() * 1.0, rnd.choice([CREAM, CREAM, SAND, BLUE, GREEN]), rnd.choice([INK, CREAM, SAND, BLUE]) , B['grow'] + 0.32 * (r - 3) + 1.6 * (((a - ROW[0]) % 360) / 360)); r += 1.05 + rnd.random() * 0.35
trees = []
for i in range(400):
    a, L = rnd.choice(rays); r = 2.2 + rnd.random() * (L - 2.6); s = spine(a + 0.0, r)
    if not s: continue
    m = s[0] + (rnd.choice([-1, 1]) * math.degrees(s[1] * 0.34 / r)); x, y = r * math.cos(math.radians(m)), r * math.sin(math.radians(m))
    if not inside(x, y) or math.hypot(x, y) < 1.5 or any(math.hypot(x - h['base'].x, y - h['base'].y) < h['w'] * 0.72 + 0.16 for h in houses) or any(math.hypot(x - q.location.x, y - q.location.y) < 0.5 for q, _ in trees): continue
    g = kit.empty('tree'); g.location = (x, y, 0); z = 0.16 + rnd.random() * 0.07; lathe('leaf', [(0.02, 0.10)] + [(z * math.sin(u), 0.10 + z * 1.35 * (1 - math.cos(u))) for u in [math.pi * j / 12 for j in range(1, 12)]] + [(0.02, 0.10 + z * 2.7)], GREEN, g, 32); drum('trunk', 0.035, 0.03, 0.14, INK, g, 0.005); trees.append((g, B['grow'] + 0.32 * r + 1.6 * (((m - ROW[0]) % 360) / 360)))
    if len(trees) > 44: break
print('HOUSES', len(houses), 'TREES', len(trees), flush=True)
# the report page lies under the row of bars; its printed axis runs along them
PW, PH = 11.4, 11.4 * 1500 / 2400; ang = math.radians(ROW[0]) ; page = mesh('page', [(-PW / 2, -PH / 2, 0), (PW / 2, -PH / 2, 0), (PW / 2, PH / 2, 0), (-PW / 2, PH / 2, 0), (-PW / 2, -PH / 2, .035), (PW / 2, -PH / 2, .035), (PW / 2, PH / 2, .035), (-PW / 2, PH / 2, .035)], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], SLAB, smooth=False)
pm = kit.mat('print', (1, 1, 1), 0.8); im = pm.node_tree.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.join(HERE, 'assets/report-page.png')); pm.node_tree.links.new(im.outputs[0], pm.node_tree.nodes['Principled BSDF'].inputs['Base Color']); page.data.materials.append(pm); page.data.polygons[1].material_index = 1
uv = page.data.uv_layers.new(); [setattr(uv.data[li], 'uv', q) for li, q in zip(page.data.polygons[1].loop_indices, [(0, 0), (1, 0), (1, 1), (0, 1)])]
# printed baseline sits at 1180/1500 down the page; the bars' line is 0.42 above it. The page reads from the camera's side in shots 4-5
PAGEROT = ang; MID = 3.3 + 3 * 1.18; yb = (0.5 - 1180 / 1500) * PH + 0.5; PCX = MID * math.cos(ang) + yb * math.sin(ang); PCY = MID * math.sin(ang) - yb * math.cos(ang); page.rotation_mode = 'XYZ'
# ---------------- 8: wordmark, real vector ----------------
wm, _ = curve('word', svg(os.path.join(HERE, 'assets/claude-wordmark.svg')), INK, 0.80, 0.34, 0.03, 0, 12, step=0.35)
# ---------------- light and camera ----------------
key = kit.key_light((-10, -8, 12), size=(6, 6), power=2600); wbg = sc.world.node_tree.nodes['Background']; cam = kit.camera(); cam.data.lens = 60; cam.data.dof.use_dof = True; cam.rotation_mode = 'XYZ'; cam.data.clip_end = 2000
CX, CY = CROOK['base'].x, CROOK['base'].y
#            t     target x,y,z            dist  azim  elev  f-stop
CAM = T.tracks([
    (0.0,  (-11.3, 0.0, 0.35,   6.4,  -24,  26,  0.9)),
    (2.0,  (-10.6, 0.0, 0.35,   8.0,  -20,  29,  1.0)),
    (5.0,  (-6.0,  0.0, 0.30,   27.0, -11,  38,  2.4)),
    (6.5,  (-4.6,  0.0, 0.70,   28.5, 0,    36,  2.4)),
    (9.8,  (0.0,   0.0, 3.75,   29.0, 46,   18,  1.8)),
    (12.0, (-0.8,  0.6, 3.20,   27.0, 84,   21,  2.0)),
    (15.5, (CX * .86, CY * .86, 1.70, 23.0, 126, 34, 2.4)),
    (19.2, (CX,    CY,  1.35,   16.5, 158,  31,  1.6)),
    (22.6, (CX * .20, CY * .20, 2.9, 36.5, 214, 32, 2.6)),
    (26.0, (0.0,   0.0, 1.0,    46.0, 292,  46,  4.0)),
    (29.8, (0.0,   0.0, 0.0,    98.0, 360,  90,  9.0)),
    (33.6, (43.0,  0.0, 0.0,    285.0, 360, 90,  9.0)),
    (END,  (43.0,  0.0, 0.0,    285.0, 360, 90,  9.0))])
def isle_scale(t): return lerp(0.07, 1, sm((t - B['island']) / 3.7))
def reached(r): return next(i / 50 for i in range(int(B['island'] * 50), int(END * 50)) if isle_scale(i / 50) * 14.6 > min(r + 0.7, 14.4))
def isle_top(t, r): return sm((isle_scale(t) * 14.6 - r - 0.1) / 1.6) if t >= B['island'] else 0
for h_ in houses:
    if not h_['hero']: h_['born'] = max(h_['born'], reached(h_['r']) + 0.1)
trees = [(g, max(b, reached(g.location.length) + 0.15)) for g, b in trees]
def beam_az(t): return math.radians(ROW[0]) - 2.1 + out(t, B['lampon'], 7.2) * 2.1 + 0.0   # one slow sweep that arrives on the crooked house
def setf(t_cam):
    t = math.floor(t_cam * 12 + 1e-4) / 12
    # sentence
    typed = k(t, B['type0'], B['type1'] - B['type0']); u = max(0.0, min(1.0, (t - B['type0']) / (B['type1'] - B['type0']))); pos = u * len(LINE); i = min(int(pos), len(LINE)); sinkbox = k(t, B['tower'] + 0.2, 1.8); boxz = -sinkbox * 0.75
    slab.location.z = SH + boxz; slab.hide_render = sinkbox >= 1
    for j, o in letters: q = out(pos, j, 1.0) if pos < len(LINE) else 1; o.location.z = SH + boxz + 0.05 - (1 - q) * 0.2; o.hide_render = q <= 0.01 or sinkbox >= 1
    # caret -> send button
    f = i + 0 if i >= len(LINE) else i; cx = XC(min(int(pos) + 1, len(LINE)) if pos > 0 else 0); m = k(t, B['caret2btn'], 0.95); blink = 1.0
    if t < B['type0']: ph = (t / 0.95) % 1; blink = 1 if ph < 0.55 else (1 - k(ph, 0.55, 0.09) if ph < 0.86 else k(ph, 0.86, 0.12))
    x = lerp(cx, 0, m); w = lerp(0.15, 2 * RB, m ** 1.5); h = lerp(1.18, 2 * RB, m); r = lerp(0.07, RB, m ** 0.8); pr = k(t, B['press'], 0.2) * (1 - k(t, B['press'] + 0.24, 0.3)); th = lerp(0.2, 0.24, m) - 0.15 * pr
    for v, q in zip(caret.data.vertices, bar_mesh(w, h, r, max(0.02, th * max(blink, 0.02)))): v.co = q
    caret.data.update(); caret.location = (x, 0, max(0, SH + boxz)); caret.hide_render = blink < 0.03 or t > B['sink'] + 1.5
    a = k(t, B['caret2btn'] + 0.55, 0.4); arrow.location = (0, 0, SH + th - 0.055 + 0.03 * a); arrow.hide_render = a < 0.02 or t > B['tower'] + 0.25; arrow.scale = (a, a, 1)
    # lighthouse telescopes up, then at the end settles back into the clay
    down = k(t, B['sink'], 1.3); tower.location.z = max(0, SH + boxz) + 0.05 - down * (SEG * HS + 2.4); tower.hide_render = False; z = -HS * 1.02
    base = -HS - 1.6
    for j, s in enumerate(segs):
        p = out(t, B['tower'] + B['step'] * j, 1.15); z += HS * p; s.location.z = z - 0.004 * j; s.hide_render = t < B['tower'] or down >= 1; [setattr(c, 'hide_render', s.hide_render) for c in s.children]
    p = out(t, B['tower'] + B['step'] * SEG, 1.1); top.location.z = z + HS + (p - 1) * 1.45; q = lerp(0.55, 1, k(t, B['tower'] + B['step'] * SEG + 0.25, 0.8)); top.scale = (q, q, 1)
    for o in top.children: o.hide_render = t < B['tower'] or down >= 1
    # day to dusk to day: the one light travels; it never jumps
    dusk = k(t, B['dusk0'], B['dusk1'] - B['dusk0']) * (1 - k(t, B['dawn0'], B['dawn1'] - B['dawn0'])); sun = -128 + 205 * k(t, B['dawn0'], B['sink'] + 0.8 - B['dawn0']); se = lerp(46, 58, k(t, 24, 6))
    if t < B['dawn0']: sun = -128 - 22 * k(t, 0, B['dawn0'])
    else: sun = -150 + 285 * k(t, B['dawn0'], B['sink'] + 0.8 - B['dawn0']); 
    big = max(1.0, CAM(t)[3] / 26); D = 17 * big; tx = CAM(t)[0]; e = math.radians(se); key.location = (tx + D * math.cos(e) * math.cos(math.radians(sun)), D * math.cos(e) * math.sin(math.radians(sun)), D * math.sin(e)); key.rotation_quaternion = (Vector((tx, 0, 0)) - key.location).to_track_quat('-Z', 'Y')
    key.data.size = key.data.size_y = 5.0 * big; key.data.energy = 3900 * big ** 2 * (1 - 0.965 * dusk); key.data.energy *= lerp(1, 0.76, k(t, 23, 5)); key.data.color = [lerp(q, w_, dusk) for q, w_ in zip((1, 0.955, 0.90), (0.45, 0.6, 1.0))]
    wbg.inputs[0].default_value = (lerp(1.0, 0.16, dusk), lerp(0.95, 0.24, dusk), lerp(0.89, 0.48, dusk), 1); wbg.inputs[1].default_value = lerp(0.36, 0.13, dusk)
    if t > B['word'] - 1: g = k(t, B['word'] - 1.0, 2.2); wbg.inputs[1].default_value = lerp(0.36, 0.40, g); pass
    lamp = k(t, B['lampon'], 0.7) * (1 - k(t, B['dawn0'], 1.4)); LAMP.node_tree.nodes['Emission'].inputs[1].default_value = 0.6 + 22 * lamp
    lz = tower.location.z + top.location.z + 0.48; az = beam_az(t); reach = lerp(9.0, CROOK['r'], k(t, 14, 3.5)); tilt = math.atan2(lz - 0.9, reach); beam.location = (0.5 * math.cos(az), 0.5 * math.sin(az), lz); beam.rotation_euler = Euler((math.pi / 2 - tilt, 0, az - math.pi / 2)); sd.energy = 9000 * lamp; sd.spot_size = math.radians(lerp(38, 26, k(t, 15, 3)))
    cone.location = beam.location; cone.rotation_euler = Euler((0, tilt, az)); amp.inputs[1].default_value = 0.20 * lamp; cone.hide_render = lamp < 0.01
    # page and town
    isl = k(t, B['island'], 0.9); iss = isle_scale(t); isle.scale = (iss, iss, 1); pg = out(t, B['page'], 1.3) * (1 - k(t, B['dawn0'], 1.5)); page.location = (PCX, PCY, -0.06 + 0.065 * pg); page.rotation_euler = (0, 0, PAGEROT); page.hide_render = pg <= 0
    isle.location.z = -IH / 2 - 0.02 + isl * (IH); isle.hide_render = isl <= 0; ground = max(0, isle.location.z + IH / 2) if isl > 0 else 0
    fx = k(t, B['fix'], 1.3)
    for h_ in houses:
        q = out(t, h_['born'], 1.0); g = h_['g']; sinkh = k(t, B['sink'] - 0.5 + 0.05 * h_['r'], 1.2); full = h_['h'] + h_['p'] + 0.1; g.location = h_['base'] + Vector((0, 0, ground * isle_top(t, h_['r'] - (0.6 if h_['hero'] else 0)) - (1 - q) * full - sinkh * (full + 0.5))); vis = q > 0.001 and sinkh < 1; rq = h_['rot']
        if h_ is CROOK: lift = math.sin(math.pi * max(0, min(1, (t - B['fix']) / 1.3))) * 0.35; off = (1 - fx); rq += math.radians(36) * off; n_ = Vector((-math.sin(h_['rot']), math.cos(h_['rot']), 0)); g.location += n_ * -0.55 * off + Vector((0, 0, lift))
        g.rotation_quaternion = Euler((0, 0, rq)).to_quaternion(); rfp = out(t, h_['born'] + (2.3 if h_['hero'] else 0.0), 0.9); h_['roof'].scale = (max(rfp, .01),) * 3
        for c_ in g.children_recursive: c_.hide_render = not vis
        for c_ in h_['roof'].children: c_.hide_render = not vis or rfp < 0.02
        for c_ in h_['wins']: c_.hide_render = not vis or rfp < 0.3
    for g, born in trees: q = out(t, born, 0.8); s2 = k(t, B['sink'], 1.2); g.location.z = ground - s2 * 1.2; g.scale = (max(q, .01),) * 3; [setattr(c_, 'hide_render', q < 0.02 or s2 >= 1) for c_ in g.children]
    # wordmark rises out of the paper
    wq = max(0, min(1, (t - B['word']) / 1.6)); wm.rotation_euler = (0, 0.032 * (1 - wq) ** 2, 0); wm.location = (20.5, 0, -0.2 + k(t, B['word'], 0.5) * 0.40); wm.scale = (1, 1, 1); wm.hide_render = wq <= 0
    # camera
    x, y, zc, d, azc, el, fs = CAM(t_cam); a, e = math.radians(azc), math.radians(el); cam.location = (x + d * math.cos(e) * math.sin(a), y - d * math.cos(e) * math.cos(a), zc + d * math.sin(e)); cam.rotation_euler = Euler((math.pi / 2 - e, 0, a)); cam.data.dof.focus_distance = d; cam.data.dof.aperture_fstop = fs * 0.12
if __name__ == '__main__':
    import time; os.makedirs(OUT, exist_ok=True)
    for t in (TIMES or [i / FPS for i in range(int(END * FPS))]):
        p = os.path.join(OUT, f'{t:06.3f}.png')
        if os.path.exists(p) and os.path.getsize(p) > 0: continue
        t0 = time.time(); setf(t); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print(f'FRAME {t:.3f} {time.time() - t0:.1f}s', flush=True)
