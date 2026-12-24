"""Ozen Flow scene kit for Blender (bpy). Real logo outlines, brand chrome, one key light."""
import bpy, json, math, os, sys, numpy as np
from mathutils import Vector, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); BR = os.path.join(HERE, '..', 'brand'); TEX = os.path.join(HERE, 'tex'); sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
from grad import STOPS, hexc
lin = lambda c: tuple(np.where(np.array(c) <= .04045, np.array(c) / 12.92, ((np.array(c) + .055) / 1.055) ** 2.4))
hx = lambda h: lin(hexc(h))
def fresh(w, h, samples, env='studio', env_strength=1.0, rot=(0, 0, 0)):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; r0 = sc.render; r0.threads_mode = 'FIXED'; r0.threads = int(os.environ.get('OZ_THREADS', 4)); c.samples = samples; c.use_denoising = True; c.adaptive_threshold = .03; c.max_bounces = 8; c.transmission_bounces = 8; c.sample_clamp_indirect = 6
    r = sc.render; r.resolution_x, r.resolution_y = w, h; r.film_transparent = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.use_persistent_data = True
    sc.view_settings.view_transform = 'Standard'
    W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; nt = W.node_tree; bg = nt.nodes['Background']; e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = envmap(env); m = nt.nodes.new('ShaderNodeMapping'); t = nt.nodes.new('ShaderNodeTexCoord'); m.inputs['Rotation'].default_value = rot
    nt.links.new(t.outputs['Generated'], m.inputs[0]); nt.links.new(m.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = env_strength; return sc
def envmap(kind):
    """Studio with hard soft-boxes. R and B are shifted apart, which gives the blue/orange fringes seen on the brand chrome."""
    W, H = 2048, 1024; u = np.linspace(0, 1, W, endpoint=False)[None, :]; v = np.linspace(0, 1, H)[:, None]   # v=0 bottom of the sky
    def field(dv):
        vv = v + dv + .012 * np.sin(2 * np.pi * 3 * u) + .02 * np.sin(2 * np.pi * 2 * u + 1); s = lambda a, b, k: 1 / (1 + np.exp(-(vv - a) / k)) * (1 / (1 + np.exp((vv - b) / k)))
        return .035 + 2.2 * s(.60, .72, .004) + 1.5 * s(.78, .97, .012) + .75 * s(.40, .47, .004) + .55 * s(.12, .30, .02) + .22 * s(.47, .60, .03)
    im = np.stack([field(-.007), field(0), field(.007)], -1); warm = np.array([1.0, .97, .93])
    if kind == 'dim': im = im * .5
    im = np.concatenate([im * warm, np.ones((H, W, 1))], -1).astype(np.float32); i = bpy.data.images.new('env', W, H, float_buffer=True); i.colorspace_settings.name = 'Non-Color'; i.pixels.foreach_set(im.ravel()); i.pack(); return i
def mat(name, base, rough=.4, metal=0., coat=0., emit=None, es=1., trans=0., sheen=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; I = p.inputs; I['Base Color'].default_value = (*base, 1); I['Roughness'].default_value = rough; I['Metallic'].default_value = metal; I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = .05; I['Transmission Weight'].default_value = trans; I['Sheen Weight'].default_value = sheen
    if emit: I['Emission Color'].default_value = (*emit, 1); I['Emission Strength'].default_value = es
    return m
def chrome(): return mat('chrome', (.93, .935, .95), .045, 1.)
def texmat(name, path, rough=.45, emit=0., coat=0.):
    m = mat(name, (1, 1, 1), rough, coat=coat); nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path); t.extension = 'EXTEND'; p = nt.nodes['Principled BSDF']; nt.links.new(t.outputs[0], p.inputs['Base Color'])
    if emit: nt.links.new(t.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = emit
    return m
def link(o, parent=None): bpy.context.scene.collection.objects.link(o); o.parent = parent; return o
def empty(parent=None): return link(bpy.data.objects.new('e', None), parent)
def outline(j, idx=None, scale=1/100, extrude=.12, bevel=.035, m=None, parent=None, name='logo'):
    """Traced beziers to a bevelled solid, centred on its bounding box."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.resolution_u = 10; P = [p for i, p in enumerate(j['paths']) if idx is None or i in idx]
    A = np.array([q for p in P for q in [p['start']] + [g[-1] for g in p['segs']]]); c = (A.min(0) + A.max(0)) / 2; f = lambda q: ((q[0] - c[0]) * scale, -(q[1] - c[1]) * scale, 0)
    for p in P:
        pts = [p['start']] + [g[-1] for g in p['segs']]; n = len(p['segs']); s = cu.splines.new('BEZIER'); s.bezier_points.add(n - 1); s.use_cyclic_u = True
        for b in s.bezier_points: b.handle_left_type = b.handle_right_type = 'FREE'
        for i, b in enumerate(s.bezier_points): b.co = b.handle_left = b.handle_right = f(pts[i])
        for i, g in enumerate(p['segs']):
            a, b = s.bezier_points[i], s.bezier_points[(i + 1) % n]; a.handle_right, b.handle_left = (f(g[1]), f(g[2])) if g[0] == 'C' else (f(np.array(pts[i]) * .67 + np.array(pts[i + 1]) * .33), f(np.array(pts[i]) * .33 + np.array(pts[i + 1]) * .67))
    cu.extrude = extrude; cu.bevel_depth = bevel; cu.bevel_resolution = 5; cu.offset = -bevel * .85; o = link(bpy.data.objects.new(name, cu), parent)
    if m: cu.materials.append(m)
    return o
def logo(name): return json.load(open(f'{BR}/{name}.json'))
def star(size=1., thick=.34, m=None, parent=None):
    """The four-point star from inside the Ö, pillowed so it catches light. Tips and waists read off the mark."""
    tips = np.array([[299, 163], [360, 270], [200, 382], [140, 264]], float); waist = np.array([[289, 243], [267, 297], [212, 293], [232, 242]], float); c = (tips.mean(0) + waist.mean(0)) / 2; tips = (tips - c) * [1, -1] / 100 * size; waist = (waist - c) * [1, -1] / 100 * size
    ring = [];  # rounded outline: tip, waist, tip ...
    for i in range(4):
        t, w1, w0 = tips[i], waist[i], waist[i - 1]; e = .06
        for k in np.linspace(0, 1, 7): a, b = t + (w0 - t) * e, t + (w1 - t) * e; ring.append((1 - k) ** 2 * a + 2 * k * (1 - k) * t + k * k * b)
        n = tips[(i + 1) % 4]
        for k in np.linspace(0, 1, 9): a, b = w1 + (t - w1) * .22, w1 + (n - w1) * .22; ring.append((1 - k) ** 2 * a + 2 * k * (1 - k) * w1 + k * k * b)
    R = np.array(ring); n = len(R); L = 22; V = []; F = []
    for side in (1, -1):
        for l in range(L): s = 1 - l / L; z = thick * size * side * (1 - s ** 2.2) ** .62; V += [(x * s, y * s, z) for x, y in R]
        V.append((0, 0, side * thick * size))
    N = n * L + 1
    for s in (0, 1):
        o = s * N
        for l in range(L - 1):
            for i in range(n): q = (o + l * n + i, o + l * n + (i + 1) % n, o + (l + 1) * n + (i + 1) % n, o + (l + 1) * n + i); F.append(q if s == 0 else q[::-1])
        for i in range(n): q = (o + (L - 1) * n + i, o + (L - 1) * n + (i + 1) % n, o + n * L); F.append(q if s == 0 else q[::-1])
    return mesh('star', V, F, m, parent, merge=True, subsurf=1)
def mesh(name, V, F, m=None, parent=None, uv=None, merge=False, subsurf=0):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in V], [], F)
    if uv is not None:
        l = me.uv_layers.new()
        for lp in me.loops: l.data[lp.index].uv = uv[lp.vertex_index]
    me.shade_smooth(); o = link(bpy.data.objects.new(name, me), parent)
    if m: me.materials.append(m)
    if merge: w = o.modifiers.new('w', 'WELD'); w.merge_threshold = 1e-4
    if subsurf: s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = subsurf
    return o
def card(w, h, r=.12, d=.05, face=None, edge=None, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Rounded slab in the XY plane, facing +Z, with a UV-mapped front."""
    g = empty(parent); g.location = loc; g.rotation_euler = rot; cs = [(w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)]; ring = [(cx + r * math.cos(math.radians(a + k)), cy + r * math.sin(math.radians(a + k))) for cx, cy, a in cs for k in np.linspace(0, 90, 13)]; n = len(ring)
    f = mesh('face', [(x, y, d / 2 + .0015) for x, y in ring], [tuple(range(n))], face, g, uv=[(x / w + .5, y / h + .5) for x, y in ring]); f.data.shade_flat()
    b = mesh('body', [(x, y, d / 2) for x, y in ring] + [(x, y, -d / 2) for x, y in ring], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], edge, g); b.data.shade_flat(); v = b.modifiers.new('b', 'BEVEL'); v.width = min(.012, d * .3); v.segments = 3; v.limit_method = 'ANGLE'; return g
def ribbon(path, width, twist, m, parent=None, n=420, k=28):
    """Satin strip along path(t). UV.y runs across the width so the heat gradient sits on it."""
    T = np.linspace(0, 1, n); P = np.array([path(t) for t in T]); D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1)[:, None]; up = np.array([0., 0, 1.]); V = []; U = []
    for i, t in enumerate(T):
        s = np.cross(D[i], up); s /= np.linalg.norm(s) + 1e-9; q = np.cross(s, D[i]); a = twist(t); w = np.cos(a) * s + np.sin(a) * q; b = np.cross(D[i], w)
        for j in range(k): e = j / (k - 1) - .5; V.append(P[i] + w * e * width(t) + b * .10 * width(t) * math.cos(e * math.pi)); U.append((t, j / (k - 1)))
    F = [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(n - 1) for j in range(k - 1)]; o = mesh('ribbon', V, F, m, parent, uv=U); s = o.modifiers.new('t', 'SOLIDIFY'); s.thickness = .012; return o
def heatmat(rough=.28, along=.18):
    m = mat('heat', (1, 1, 1), rough, coat=.35, sheen=.2); m.node_tree.nodes['Principled BSDF'].inputs['Coat Roughness'].default_value = .32; nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexCoord'); s = nt.nodes.new('ShaderNodeSeparateXYZ'); w = nt.nodes.new('ShaderNodeMath'); w.operation = 'MULTIPLY_ADD'; w.inputs[1].default_value = 1 - along; r = nt.nodes.new('ShaderNodeValToRGB'); x = nt.nodes.new('ShaderNodeMath'); x.operation = 'MULTIPLY'; x.inputs[1].default_value = along; nt.links.new(t.outputs['UV'], s.inputs[0]); nt.links.new(s.outputs[0], x.inputs[0]); nt.links.new(s.outputs[1], w.inputs[0]); nt.links.new(x.outputs[0], w.inputs[2]); nt.links.new(w.outputs[0], r.inputs[0]); cr = r.color_ramp
    for p, c in STOPS[1:-1]: e = cr.elements.new(p); e.color = (*hx(c), 1)
    cr.elements[0].color = (*hx(STOPS[0][1]), 1); cr.elements[-1].color = (*hx(STOPS[-1][1]), 1); p = nt.nodes['Principled BSDF']; nt.links.new(r.outputs[0], p.inputs['Base Color']); nt.links.new(r.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = .22; return m
def key(loc, size=(5, 5), power=900, target=(0, 0, 0), color=(1, 1, 1)):
    d = bpy.data.lights.new('key', 'AREA'); d.shape = 'RECTANGLE'; d.size, d.size_y = size; d.energy = power; d.color = color; o = link(bpy.data.objects.new('key', d)); o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def camera(eye, target=(0, 0, 0), lens=75, fstop=None, focus=None, roll=0):
    """World is y-up here, so look_at uses y as the up axis."""
    c = bpy.data.cameras.new('cam'); c.lens = lens; o = link(bpy.data.objects.new('cam', c)); bpy.context.scene.camera = o; z = (Vector(eye) - Vector(target)).normalized(); x = Vector((0, 1, 0)).cross(z).normalized(); y = z.cross(x); from mathutils import Matrix; M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = eye; o.matrix_world = M @ Matrix.Rotation(roll, 4, 'Z')
    if fstop: c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = focus or (Vector(eye) - Vector(target)).length
    return o
def shoot(path): bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)
def pillow(name, scale=1., m=None, parent=None, part=None):
    """Pillowed logo mesh. part: 'dots' (the two dashes) or 'ring' (the O), for the mark only."""
    d = np.load(f'{BR}/{name}.npz'); v = d['v'] * scale; F = [tuple(map(int, f)) for f in d['tri']] + [tuple(map(int, f)) for f in d['quad']]
    if part: top = v[:, 1].max() - .28 * scale; F = [f for f in F if (v[f[0], 1] > top) == (part == 'dots')]
    o = mesh(name, v, F, m, parent); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.delete_loose(); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False)
    o.data.set_sharp_from_angle(angle=math.radians(62)); return o
