"""intelli8 Body Composition Scale + ribbon + body figure, built to the measurements of the product photos.
Units: glass face is 2.0 x 2.0, top surface at z = 0, +y is the display end."""
import bpy, math, os, sys
from mathutils import Vector, Matrix, Quaternion
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'tex') + '/'
CYAN, DEEP, CORAL, RED = (0.0, .50, .60), (0.0, .13, .20), (1.0, .125, .04), (.62, .015, .02)
def F(x, y): return ((x - 1000) / 1000, (1000 - y) / 1000)          # flattened-photo pixels -> face units
def link(o, parent=None): bpy.context.scene.collection.objects.link(o); o.parent = parent; o.rotation_mode = 'QUATERNION'; return o
def mesh(name, V, Fc, m, parent=None, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], Fc); me.materials.append(m); me.update()
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    return link(bpy.data.objects.new(name, me), parent)
def rrect(w, h, r, n=14):
    P = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(n + 1): a = math.radians(a0 + 90 * i / n); P.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return P
def dense(P, step=.006):                                            # extra points on straight runs, so a patch can wrap a cylinder
    out = []
    for (ax, ay), (bx, by) in zip(P, P[1:] + P[:1]):
        k = max(1, int(math.hypot(bx - ax, by - ay) / step)); out += [(ax + (bx - ax) * i / k, ay + (by - ay) * i / k) for i in range(k)]
    return out
def loft(name, rings, m, parent=None, caps=True, side=None):        # stack outlines [(pts, z)]; `side` = other material for the walls
    n = len(rings[0][0]); V = [(x, y, z) for P, z in rings for x, y in P]; Fc = []
    for k in range(len(rings) - 1): Fc += [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for i in range(n)]
    ns = len(Fc)
    if caps: Fc += [tuple(range(n - 1, -1, -1)), tuple(range((len(rings) - 1) * n, len(rings) * n))]
    o = mesh(name, V, Fc, m, parent)
    if side:
        o.data.materials.append(side)
        for p in o.data.polygons[:ns]: p.material_index = 1
    for p in o.data.polygons[:ns]: p.use_smooth = True
    return o
def uv_plane(o, x0, y0, x1, y1):                                    # flat projection from above
    uv = o.data.uv_layers.new(name='uv')
    for l in o.data.loops: v = o.data.vertices[l.vertex_index].co; uv.data[l.index].uv = ((v.x - x0) / (x1 - x0), (v.y - y0) / (y1 - y0))
def emit(m, col, s): p = m.node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value = (*col, 1); p.inputs['Emission Strength'].default_value = s; return m
def tex(m, img, to, colorspace='sRGB'):
    nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(TEX + img, check_existing=True); t.interpolation = 'Cubic'; nt.links.new(t.outputs[0], nt.nodes['Principled BSDF'].inputs[to]); return t
def steel(name):                                                    # pale brushed electrodes, grain runs across the pad as in the photo
    m = kit.mat(name, (.93, .93, .91), .34, metal=.8); nt = m.node_tree; p = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (5, 260, 260); no = nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 1.0; no.inputs['Detail'].default_value = 5
    r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = .24; r.inputs['To Max'].default_value = .52; b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .10; b.inputs['Distance'].default_value = .002
    nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], no.inputs['Vector']); nt.links.new(no.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], p.inputs['Roughness']); nt.links.new(no.outputs[0], b.inputs['Height']); nt.links.new(b.outputs[0], p.inputs['Normal']); return m

def scale(display='display_full.png', glow=3.0):
    """Returns dict: root, bar (empty you can move), pads[8] in order feet 1-4, hands 5-8, and their materials for lighting up."""
    root = kit.empty('scale'); body = kit.mat('tray', (.012, .013, .013), .42); rim = kit.mat('rim', (.30, .36, .35), .06, coat=1.0); fm = kit.mat('face', (.01, .01, .01), .09, coat=.6)
    tex(fm, 'face.png', 'Base Color')
    R = lambda s, r: rrect(2 * s, 2 * s, r)
    loft('tray', [(R(.952, .10), -.185), (R(.985, .115), -.170), (R(.993, .118), -.13), (R(.985, .115), -.075), (R(.962, .10), -.060), (R(.962, .10), -.034)], body, root)
    g = loft('glass', [(R(.996, .115), -.036), (R(1.0, .117), -.032), (R(1.0, .117), -.006), (R(.994, .112), 0)], fm, root, side=rim); uv_plane(g, -1, -1, 1, 1)
    dm = emit(kit.mat('display', (0, 0, 0), .06, coat=1.0), (1, 1, 1), glow); tex(dm, display, 'Emission Color')
    x0, y1 = F(757, 118); x1, y0 = F(1246, 897); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; P = [(x + cx, y + cy) for x, y in rrect(x1 - x0, y1 - y0, .028)]
    d = mesh('display', [(x, y, .0012) for x, y in P], [tuple(range(len(P)))], dm, root); uv_plane(d, x0, y0, x1, y1)
    pads = []; mats = []
    for i, (px, py) in enumerate(((367.5, 502.5), (1635, 500), (367.5, 1498), (1636, 1498))):
        X, Y = F(px, py); m = steel(f'pad{i + 1}'); c = rrect(.270, .672, .1349, 20); c2 = rrect(.262, .664, .1309, 20); o = loft(f'pad{i + 1}', [(c, 0), (c, .003), (c2, .006)], m, root); o.location = (X, Y, 0); pads.append(o); mats.append(m)
    bar = kit.empty('bar', root); Rb, L = .092, 1.74; bm = kit.mat('barskin', (.010, .011, .011), .16, coat=.5); prof = [(-L / 2, 0)]; e = .075
    for i in range(1, 13): a = math.pi / 2 * i / 12; prof.append((-L / 2 + e * (1 - math.cos(a)), Rb - e + e * math.sin(a)) if i > 0 else (-L / 2, 0))
    prof = prof[:1] + [(-L / 2, (Rb - e) * .6)] + prof[1:]; prof += [(-x, r) for x, r in reversed(prof)]; n = 64
    V = [(x, r * math.cos(2 * math.pi * j / n), r * math.sin(2 * math.pi * j / n)) for x, r in prof for j in range(n)]; Fc = [(k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n, (k + 1) * n + j) for k in range(len(prof) - 1) for j in range(n)]; mesh('barbody', V, Fc, bm, bar, True)
    def rad(x): d = L / 2 - abs(x); return Rb if d >= e else Rb - e + math.sqrt(max(0, e * e - (e - max(d, 0)) ** 2))   # bar profile, so contacts can follow the rounded ends
    def contact(name, x0, x1, mid, half, rc, m):            # plate wrapped on the bar from x0 to x1, centred on angle `mid`, corner radius rc
        nx, ny = 72, 22; V, Fc = [], []; us = [.5 - .5 * math.cos(math.pi * i / nx) for i in range(nx + 1)]
        for u in us:
            x = x0 + (x1 - x0) * u; d = min(x - x0, x1 - x); h = half - (0 if d >= rc else (rc - math.sqrt(max(0, rc * rc - (rc - d) ** 2))) / Rb); r = rad(x) + .0024
            V += [(x, r * math.cos(mid + h * (2 * j / ny - 1)), r * math.sin(mid + h * (2 * j / ny - 1))) for j in range(ny + 1)]
        for i in range(nx): Fc += [(i * (ny + 1) + j, (i + 1) * (ny + 1) + j, (i + 1) * (ny + 1) + j + 1, i * (ny + 1) + j + 1) for j in range(ny)]
        o = mesh(name, V, Fc, m, bar, True); pads.append(o); mats.append(m)
    for i, sx in enumerate((-1, 1)): contact(f'pad{i + 5}', sx * .182 - .14, sx * .182 + .14, math.pi / 2, .0575 / Rb, .032, steel(f'pad{i + 5}'))   # thumbs: two short contacts on top (product photos)
    for i, sx in enumerate((-1, 1)):                        # fingers: two long polished plates underneath, 1% to 42% of the bar (customer photo of the underside)
        m = kit.mat(f'pad{i + 7}', (.78, .76, .70), .17, metal=1.0); xs = sorted((sx * L * .49, sx * L * .09)); contact(f'pad{i + 7}', xs[0], xs[1], math.radians(-45), math.radians(57), .035, m)
    for fx, fy in ((-.80, .84), (.80, .84), (-.82, -.80), (.82, -.80)): loft('foot', [([(fx + .11 * k * math.cos(t), fy + .11 * k * math.sin(t)) for t in [2 * math.pi * q / 40 for q in range(40)]], z) for k, z in ((.92, -.222), (1, -.214), (1, -.17))], body, root)
    bar.location = (0, 1.095, -.055)                                  # parked behind the glass, as in the front photo
    return dict(root=root, bar=bar, pads=pads, mats=mats, display=dm, face=fm)
def cord(p0, p1, sag=0.0, r=.011, parent=None):
    cu = bpy.data.curves.new('cord', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 6; cu.resolution_u = 24; s = cu.splines.new('BEZIER'); s.bezier_points.add(1); a, b = Vector(p0), Vector(p1); d = (b - a) / 3
    for bp, q, dr in ((s.bezier_points[0], a, 1), (s.bezier_points[1], b, -1)): bp.co = q; bp.handle_left = q - d + Vector((sag, 0, 0)); bp.handle_right = q + d + Vector((sag, 0, 0))
    cu.materials.append(kit.mat('cord', (.012, .012, .012), .45)); return link(bpy.data.objects.new('cord', cu), parent)

# ---- the ribbon: one strip, two sides (cyan = muscle, coral = fat), swept along any path
EIGHT = [(440, 62), (590, 118), (648, 255), (585, 375), (447, 467), (300, 555), (222, 712), (290, 868), (447, 938), (610, 868), (682, 712), (600, 555), (447, 462), (295, 362), (235, 240), (300, 115)]   # centre line traced from the logo file
def smooth_path(P, n=400, closed=True):
    out = []; N = len(P); segs = N if closed else N - 1
    for i in range(n if closed else n + 1):
        t = i / n * segs; k = min(int(t), segs - 1); u = t - k; g = lambda j: Vector(P[(k + j) % N] if closed else P[max(0, min(N - 1, k + j))]); a, b, c, d = g(-1), g(0), g(1), g(2)
        out.append(.5 * ((2 * b) + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return out
def eight_path(size=1.0, depth=.09):                                # size = height
    P = []
    for i, (x, y) in enumerate(EIGHT): z = -depth if i in (4,) else depth if i == 12 else 0; P.append(((x - 447) / 1000 * size, (500 - y) / 1000 * size, z * size))
    return smooth_path(P)
def ribbon_mats(strength=.35): return [emit(kit.mat(n, c, .28, coat=.5), c, strength * k) for n, c, k in (('cyan', CYAN, 1), ('deep', DEEP, .6), ('coral', CORAL, 1), ('red', RED, .8))]
def ribbon(path, width=.10, twist=1.0, closed=True, taper=None, mats=None, parent=None, normal=(0, 0, 1), thick=.62, phase=0.0):
    n = len(path); V, Fc, idx = [], [], []; bev = .16; up0 = Vector(normal)
    for i, p in enumerate(path):
        t = ((path[(i + 1) % n] if closed or i < n - 1 else p) - (path[i - 1] if closed or i else p)).normalized(); s = t.cross(up0).normalized(); u = s.cross(t).normalized(); a = 2 * math.pi * twist * i / n + phase; w = width * (taper(i / (n - 1)) if taper else 1); sx = s * math.cos(a) + u * math.sin(a); sy = -s * math.sin(a) + u * math.cos(a)
        for qx, qy in ((1, 1 - bev), (1 - bev, 1), (-1 + bev, 1), (-1, 1 - bev), (-1, -1 + bev), (-1 + bev, -1), (1 - bev, -1), (1, -1 + bev)): V.append(tuple(p + sx * qx * w / 2 + sy * qy * w * thick / 2))
    colour = [0, 0, 1, 1, 2, 2, 3, 3]
    for i in range(n if closed else n - 1):
        for j in range(8): Fc.append((i * 8 + j, i * 8 + (j + 1) % 8, ((i + 1) % n) * 8 + (j + 1) % 8, ((i + 1) % n) * 8 + j)); idx.append(colour[j])
    mats = mats or ribbon_mats(); o = mesh('ribbon', V, Fc, mats[0], parent, False)
    for m in mats[1:]: o.data.materials.append(m)
    o.data.polygons.foreach_set('material_index', idx); o.data.polygons.foreach_set('use_smooth', [True] * len(idx)); o.data.set_sharp_from_angle(angle=math.radians(24)); return o

# ---- the five-segment figure, same proportions as the app's Segmental Analysis diagram
FAT = dict(larm=.142, rarm=.148, trunk=.191, lleg=.203, rleg=.211)          # Segmental Analysis, app-ios-overview.jpg
def figure(fat=None, glow=1.0, height=2.0):
    """Capsule body: head/neck neutral, five lit segments. Origin at the feet, facing -y."""
    root = kit.empty('figure'); s = height / 222.0; X = lambda px: (px - 973) * s; Z = lambda py: (490 - py) * s   # measured off the app screen
    def glassy(name, col, k, fat=None):
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35; e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = .28 * k; mr.inputs['To Max'].default_value = 2.3 * k
        g = nt.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .12; g.inputs['Color'].default_value = (.35, .35, .35, 1); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); mr2 = nt.nodes.new('ShaderNodeMapRange'); mr2.inputs['To Min'].default_value = .38; mr2.inputs['To Max'].default_value = .97; ad = nt.nodes.new('ShaderNodeAddShader')
        if fat is not None:
            tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); st = nt.nodes.new('ShaderNodeMapRange'); st.name = 'level'; st.inputs['From Min'].default_value = fat - .012; st.inputs['From Max'].default_value = fat + .012; cm = nt.nodes.new('ShaderNodeMix'); cm.data_type = 'RGBA'; cm.inputs[6].default_value = (*CORAL, 1); cm.inputs[7].default_value = (*CYAN, 1); nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs[1], st.inputs[0]); nt.links.new(st.outputs[0], cm.inputs[0]); nt.links.new(cm.outputs[2], e.inputs[0])
        nt.links.new(lw.outputs['Facing'], mr.inputs[0]); nt.links.new(lw.outputs['Facing'], mr2.inputs[0]); nt.links.new(mr.outputs[0], e.inputs[1]); nt.links.new(e.outputs[0], ad.inputs[0]); nt.links.new(g.outputs[0], ad.inputs[1]); nt.links.new(mr2.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(ad.outputs[0], mx.inputs[2]); geo = nt.nodes.new('ShaderNodeNewGeometry'); sz = nt.nodes.new('ShaderNodeSeparateXYZ'); rv = nt.nodes.new('ShaderNodeMapRange'); rv.name = 'reveal'; rv.inputs['To Min'].default_value = 1; rv.inputs['To Max'].default_value = 0; rv.inputs['From Min'].default_value = 98; rv.inputs['From Max'].default_value = 99
        t2 = nt.nodes.new('ShaderNodeBsdfTransparent'); m2 = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(geo.outputs['Position'], sz.inputs[0]); nt.links.new(sz.outputs[2], rv.inputs[0]); nt.links.new(rv.outputs[0], m2.inputs[0]); nt.links.new(t2.outputs[0], m2.inputs[1]); nt.links.new(mx.outputs[0], m2.inputs[2]); nt.links.new(m2.outputs[0], o.inputs[0]); return m
    def pill(name, x0, x1, y0, y1, r, depth, m):
        w, h = (x1 - x0) * s, (y1 - y0) * s; r *= s; d = depth * s; rings = []; q = 9
        for i in range(-q, q + 1): a = math.pi / 2 * i / q; k = d / 2 * (1 - math.cos(a)) * .8; rings.append((rrect(w - 2 * k, h - 2 * k, max(r - k, .004), 10), d / 2 * math.sin(a)))
        o = loft(name, rings, m, root); o.rotation_quaternion = Quaternion((1, 0, 0), math.pi / 2); o.location = (X((x0 + x1) / 2), 0, Z((y0 + y1) / 2)); return o
    c = {k: CYAN for k in FAT}; ft = fat or FAT; seg = {}
    seg['trunk'] = pill('trunk', 948, 998, 309, 379, 9, 30, glassy('g_trunk', c['trunk'], glow, ft['trunk'])); seg['larm'] = pill('larm', 917, 943, 311, 369, 9, 22, glassy('g_larm', c['larm'], glow, ft['larm'])); seg['rarm'] = pill('rarm', 1003, 1029, 311, 369, 9, 22, glassy('g_rarm', c['rarm'], glow, ft['rarm'])); seg['lleg'] = pill('lleg', 947, 970, 391, 482, 9, 22, glassy('g_lleg', c['lleg'], glow, ft['lleg'])); seg['rleg'] = pill('rleg', 977, 1000, 391, 482, 9, 22, glassy('g_rleg', c['rleg'], glow, ft['rleg']))
    neutral = glassy('g_neutral', (.45, .62, .58), glow * .35); pill('head', 959, 987, 268, 300, 13.9, 26, neutral); pill('neck', 968, 978, 300, 308, 2, 9, neutral); pill('hip', 948, 998, 381, 389, 3, 18, neutral)
    return dict(root=root, seg=seg)
def stage(col=(.010, .020, .018), rough=.32, z=-.222):
    m = kit.mat('floor', col, rough); o = mesh('floor', [(-30, -30, z), (30, -30, z), (30, 30, z), (-30, 30, z)], [(0, 1, 2, 3)], m); return o
