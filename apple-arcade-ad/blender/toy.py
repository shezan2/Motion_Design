# Toy-set helpers: glossy materials with optional distance haze, bevelled primitives, swept tracks, studio light.
import bpy, math, random
from mathutils import Vector, Quaternion, Euler, Matrix
S = {'fog': None, 'mats': {}}
def hexc(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)
def reset(w=1280, h=720, samples=48, top='#ffffff', bottom='#dddddd', ambient=0.7, amb='#ffffff', fog=None):
    bpy.ops.wm.read_factory_settings(use_empty=True); S['mats'] = {}; S['fog'] = fog; S['fogn'] = []
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples
    sc.cycles.use_denoising = True; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .04
    sc.cycles.max_bounces = 5; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.caustics_reflective = False
    sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.use_persistent_data = True
    sc.view_settings.view_transform = 'Khronos PBR Neutral'
    # the camera sees a vertical gradient; the objects are lit by a flat ambient colour
    sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; n = sc.world.node_tree; N = n.nodes; L = n.links; N.clear()
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); r = N.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'EASE'
    r.color_ramp.elements[0].color = (*hexc(bottom), 1); r.color_ramp.elements[1].color = (*hexc(top), 1)
    a, b, mx, lp, o = N.new('ShaderNodeBackground'), N.new('ShaderNodeBackground'), N.new('ShaderNodeMixShader'), N.new('ShaderNodeLightPath'), N.new('ShaderNodeOutputWorld')
    a.inputs[0].default_value = (*hexc(amb), 1); a.inputs[1].default_value = ambient
    L.new(tc.outputs['Window'], sep.inputs[0]); L.new(sep.outputs['Y'], r.inputs[0]); L.new(r.outputs[0], b.inputs[0])
    L.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); L.new(a.outputs[0], mx.inputs[1]); L.new(b.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0])
    S['ramp'], S['amb'] = r.color_ramp, a; return sc
def sky(top, bottom, k=None):   # linear-rgb tuples, so shots can fade the backdrop
    S['ramp'].elements[0].color = (*bottom, 1); S['ramp'].elements[1].color = (*top, 1)
    if k is not None: S['amb'].inputs[1].default_value = k
def fogcol(c):
    for n in S['fogn']: n.inputs[0].default_value = (*c, 1)
def mat(col, rough=.35, coat=.3, metal=0, emit=0):
    k = (col, rough, coat, metal, emit)
    if k in S['mats']: return S['mats'][k]
    m = bpy.data.materials.new(col); m.use_nodes = True; n = m.node_tree; p = n.nodes['Principled BSDF']; c = (*hexc(col), 1)
    p.inputs['Base Color'].default_value = c; p.inputs['Roughness'].default_value = rough; p.inputs['Coat Weight'].default_value = coat; p.inputs['Coat Roughness'].default_value = .12; p.inputs['Metallic'].default_value = metal
    if emit: p.inputs['Emission Color'].default_value = c; p.inputs['Emission Strength'].default_value = emit
    if S['fog'] and not emit:
        fc, d0, d1, mxv = S['fog']; cd = n.nodes.new('ShaderNodeCameraData'); mr = n.nodes.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'
        for i, v in ((1, d0), (2, d1), (3, 0), (4, mxv)): mr.inputs[i].default_value = v
        e = n.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*hexc(fc), 1); S['fogn'].append(e); x = n.nodes.new('ShaderNodeMixShader'); out = n.nodes['Material Output']
        n.links.new(cd.outputs['View Distance'], mr.inputs[0]); n.links.new(mr.outputs[0], x.inputs[0]); n.links.new(p.outputs[0], x.inputs[1]); n.links.new(e.outputs[0], x.inputs[2]); n.links.new(x.outputs[0], out.inputs[0])
    S['mats'][k] = m; return m
def empty(par=None, loc=(0, 0, 0), rot=(0, 0, 0), s=1):
    o = bpy.data.objects.new('g', None); bpy.context.scene.collection.objects.link(o); o.parent = par; o.location = loc; o.rotation_euler = rot; o.scale = (s, s, s); return o
def _fin(m, par, loc, rot, sc, bev=0, seg=4):
    o = bpy.context.object; o.data.materials.append(m); o.parent = par; o.location = loc; o.rotation_euler = rot; o.scale = sc
    for p in o.data.polygons: p.use_smooth = True
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = seg; b.limit_method = 'ANGLE'; b.harden_normals = True
    return o
def box(m, size, loc=(0, 0, 0), par=None, rot=(0, 0, 0), bev=.06):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object
    for v in o.data.vertices: v.co = Vector(a * b for a, b in zip(v.co, size))
    return _fin(m, par, loc, rot, (1, 1, 1), bev)
def ball(m, r, loc=(0, 0, 0), par=None, sc=(1, 1, 1), rot=(0, 0, 0), seg=64): bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=seg // 2); return _fin(m, par, loc, rot, sc)
def cyl(m, r, h, loc=(0, 0, 0), par=None, rot=(0, 0, 0), bev=.04, r2=None, seg=64):
    bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r if r2 is None else r2, depth=h, vertices=seg); return _fin(m, par, loc, rot, (1, 1, 1), bev)
def torus(m, R, r, loc=(0, 0, 0), par=None, rot=(0, 0, 0)): bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=96, minor_segments=24); return _fin(m, par, loc, rot, (1, 1, 1))
def squircle(m, w, h, loc=(0, 0, 0), par=None, e=4.5, bev=.12, d=None, rot=(0, 0, 0)):   # a rounded slab
    d = d or w; P = []
    for i in range(128): a = i / 128 * math.tau; c, s = math.cos(a), math.sin(a); P.append((math.copysign(abs(c) ** (2 / e), c) * w / 2, math.copysign(abs(s) ** (2 / e), s) * d / 2))
    v = [(x, y, -h / 2) for x, y in P] + [(x, y, h / 2) for x, y in P]; n = len(P)
    f = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    me = bpy.data.meshes.new('sq'); me.from_pydata(v, [], f); o = bpy.data.objects.new('sq', me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o
    o = _fin(m, par, loc, rot, (1, 1, 1), bev, 6); o.modifiers['b'].angle_limit = 1.0; return o
def spline(P, n=24):   # Catmull-Rom through the points
    P = [Vector(p) for p in P]; Q = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for k in range(n): t = k / n; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P[-1]]
def frames(path, i):
    a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]; T = (b - a).normalized(); side = T.cross(Vector((0, 0, 1))).normalized(); return T, side, side.cross(T)
def sweep(m, path, prof, par=None):   # closed profile (side, up) swept along a path
    v, f, n = [], [], len(prof)
    for i, p in enumerate(path): _, s, u = frames(path, i); v += [p + s * x + u * y for x, y in prof]
    for i in range(len(path) - 1): f += [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for j in range(n)]
    f += [tuple(range(n)), tuple(range((len(path) - 1) * n, len(path) * n))[::-1]]
    me = bpy.data.meshes.new('sw'); me.from_pydata(v, [], f); me.materials.append(m); o = bpy.data.objects.new('sw', me); bpy.context.scene.collection.objects.link(o); o.parent = par
    bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(); bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.shade_smooth_by_angle(angle=.7); return o
def halfpipe(r=.55, th=.1, n=14):
    A = [math.pi + math.pi * i / n for i in range(n + 1)]; return [(math.cos(a) * r, math.sin(a) * r) for a in A] + [(math.cos(a) * (r + th), math.sin(a) * (r + th)) for a in reversed(A)]
def light(loc, target=(0, 0, 0), size=6, power=1200, col='#ffffff'):
    d = bpy.data.lights.new('l', 'AREA'); d.shape = 'DISK'; d.size = size; d.energy = power; d.color = hexc(col); o = bpy.data.objects.new('l', d); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def point(loc, power, col, r=.2, par=None):
    d = bpy.data.lights.new('p', 'POINT'); d.energy = power; d.color = hexc(col); d.shadow_soft_size = r; o = bpy.data.objects.new('p', d); bpy.context.scene.collection.objects.link(o); o.location = loc; o.parent = par; return o
def cam(eye, tgt, lens=60, f=None, focus=None):
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera = o; c.lens = lens; o.location = eye
    o.rotation_euler = (Vector(tgt) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
    if f: c.dof.use_dof = True; c.dof.aperture_fstop = f; c.dof.focus_distance = (Vector(focus or tgt) - Vector(eye)).length
    return o
