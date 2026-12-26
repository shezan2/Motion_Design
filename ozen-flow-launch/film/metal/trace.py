"""Ray-traces the metal pieces listed by calls.js: real solids in a physical light studio (Blender Cycles), one RGBA PNG per piece.
python trace.py --mesh metal.npz --calls calls.json --out DIR --frames 0:1230 [--still 168,282] [--samples 64] [--scale 100] [--gpu]"""
import argparse, json, math, os, sys, time, numpy as np, bpy
from mathutils import Vector, Matrix
ap = argparse.ArgumentParser(); A = ap.add_argument; A('--mesh', required=True); A('--calls', required=True); A('--out', required=True); A('--frames', default='0:1230'); A('--still'); A('--samples', type=int, default=64); A('--scale', type=int, default=100); A('--threads', type=int, default=0); A('--gpu', action='store_true'); a = ap.parse_args()
T0 = time.time(); U = .01; DIST = 2600; os.makedirs(a.out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; cy = sc.cycles
cy.samples = a.samples; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .02; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
cy.max_bounces = 6; cy.glossy_bounces = 5; cy.diffuse_bounces = 0; cy.transmission_bounces = 0; cy.caustics_reflective = True; cy.sample_clamp_indirect = 8; cy.blur_glossy = .2
r.film_transparent = True; r.use_persistent_data = True; r.use_motion_blur = True; r.motion_blur_shutter = 1.; sc.frame_start = 0; sc.frame_end = 1; r.motion_blur_position = 'START'
if a.threads: r.threads_mode = 'FIXED'; r.threads = a.threads
if a.gpu:
    p = bpy.context.preferences.addons['cycles'].preferences
    for k in ('OPTIX', 'CUDA'):
        try: p.compute_device_type = k; p.get_devices(); break
        except TypeError: pass
    for d in p.devices: d.use = True
    cy.device = 'GPU'
sc.view_settings.view_transform = 'Raw'; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '16'; r.image_settings.color_mode = 'RGBA'; r.resolution_percentage = a.scale

def node(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items(): n.inputs[k.replace('_', ' ')].default_value = v
    return n
def chrome():                                          # polished steel: a mirror, with the faint haze and wipe marks a real one has
    m = bpy.data.materials.new('chrome'); m.use_nodes = True; nt = m.node_tree; L = nt.links.new; b = nt.nodes['Principled BSDF']; b.inputs['Metallic'].default_value = 1; b.inputs['Base Color'].default_value = (.86, .87, .885, 1)
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, .5); mp.inputs['Scale'].default_value = (1, 5, 1); L(tc.outputs['Object'], mp.inputs[0])
    wipe = node(nt, 'ShaderNodeTexNoise', Scale=.045, Detail=6., Roughness=.62); L(mp.outputs[0], wipe.inputs['Vector']); mr = node(nt, 'ShaderNodeMapRange', From_Min=.42, From_Max=.78, To_Min=.018, To_Max=.055); L(wipe.outputs[0], mr.inputs['Value']); L(mr.outputs[0], b.inputs['Roughness'])
    return m
def solid(name, z, mat):
    v, n, f = z[name + 'v'], z[name + 'n'], z[name + 'f']; me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 3, 'i4')); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool)); me.normals_split_custom_set_from_vertices(n.tolist()); me.materials.append(mat); return me
def panel(name, soft=.18, hot=.5):                       # a real softbox: diffusion cloth, brighter near the bulb, falling off at the border, seams of the frame just visible
    me = bpy.data.meshes.new(name); me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); uv.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); L(tc.outputs['UV'], sx.inputs[0]); fac = None
    def M(op, *v):
        n = nt.nodes.new('ShaderNodeMath'); n.operation = op
        for i, q in enumerate(v): L(q, n.inputs[i]) if hasattr(q, 'links') else setattr(n.inputs[i], 'default_value', q)
        return n.outputs[0]
    for ax in (0, 1):
        e = M('MINIMUM', sx.outputs[ax], M('SUBTRACT', 1., sx.outputs[ax])); q = node(nt, 'ShaderNodeMapRange', From_Min=0., From_Max=soft); q.interpolation_type = 'SMOOTHERSTEP'; L(e, q.inputs['Value']); fac = q.outputs[0] if fac is None else M('MULTIPLY', fac, q.outputs[0])
    dx, dy = M('SUBTRACT', sx.outputs[0], hot), M('SUBTRACT', sx.outputs[1], .55); d2 = M('ADD', M('MULTIPLY', dx, dx), M('MULTIPLY', dy, dy)); fac = M('MULTIPLY', fac, M('ADD', .42, M('MULTIPLY', .85, M('EXPONENT', M('MULTIPLY', d2, -7.)))))
    em = nt.nodes.new('ShaderNodeEmission'); L(fac, em.inputs['Strength']); mul = nt.nodes.new('ShaderNodeVectorMath'); mul.operation = 'SCALE'; mul.inputs[0].default_value = (1, 1, 1); L(mul.outputs[0], em.inputs['Color']); geo = nt.nodes.new('ShaderNodeNewGeometry'); mix = nt.nodes.new('ShaderNodeMixShader'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); L(geo.outputs['Backfacing'], mix.inputs[0]); L(em.outputs[0], mix.inputs[1]); L(tr.outputs[0], mix.inputs[2]); o = nt.nodes.new('ShaderNodeOutputMaterial'); L(mix.outputs[0], o.inputs[0])
    m.cycles.emission_sampling = 'NONE'; me.materials.append(m); ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); ob.visible_camera = False; ob.visible_shadow = False; return ob, mul
Z = np.load(a.mesh); mat = chrome(); ME = {k: solid(k, Z, mat) for k in 'ODZ'}; pool = {k: [] for k in 'ODZ'}
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.location = (0, 0, DIST * U); cam.data.sensor_fit = 'HORIZONTAL'; cam.data.sensor_width = 36; cam.data.clip_end = 1000; cam.data.clip_start = .1
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.cycles.sampling_method = 'NONE'; nt = w.node_tree; bg = nt.nodes['Background']; env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(os.path.join(bpy.utils.resource_path('LOCAL'), 'datafiles/studiolights/world/studio.exr')); tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (math.pi / 2, 0, 0); nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], env.inputs[0])
tint = nt.nodes.new('ShaderNodeMix'); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'; tint.inputs[0].default_value = 1; nt.links.new(env.outputs[0], tint.inputs[6]); nt.links.new(tint.outputs[2], bg.inputs[0])
LT = {k: panel(k, *v) for k, v in dict(top=(.10, .35), edge=(.3, .5), left=(.14, .5), right=(.35, .4), low=(.4, .5), rimA=(.3, .5), rimB=(.3, .5), key=(.22, .5), fill=(.5, .5), front=(.45, .3)).items()}
def place(name, az, off, R, sx, sy, col, power, spin=0., at=(0, 0, 0)):   # az around the view axis, off = angle away from the camera
    ob, c = LT[name]; ob.hide_render = power <= 0
    if power <= 0: return
    az, off = math.radians(az), math.radians(off); d = Vector((math.cos(az) * math.sin(off), math.sin(az) * math.sin(off), math.cos(off))); p = Vector(at) + d * R; z_ = -d; up = Vector((-math.sin(az), math.cos(az), 0)); up = (up - z_ * up.dot(z_)).normalized(); x_ = up.cross(z_).normalized(); m = Matrix((x_, up, z_)).transposed().to_4x4() @ Matrix.Rotation(math.radians(spin), 4, 'Z')
    ob.matrix_world = Matrix.Translation(p) @ m @ Matrix.Diagonal((sx, sy, 1, 1)); c.inputs[0].default_value = col; c.inputs['Scale'].default_value = power
ICE, BLUE, WHITE, GOLD, AMBER = (.72, .84, 1.), (.09, .20, 1.), (1., .985, .96), (1., .74, .40), (1., .42, .12)
lerp = lambda p, q, k: tuple(x + (y - x) * k for x, y in zip(p, q))
def light(c):
    o = c['o']; m = c['parts'][0]['m'] * U * 100 / 100; R = 1000 * m; t = math.degrees(o.get('turn') or 0); s = o.get('soft') or 0
    if o.get('dark'):                                    # close-up: one long softbox glides over the form in a dark room
        p = c['parts'][0]; w_ = o.get('warm') or 0; l = o['lamp']; k = l[3] / 1.7; q = ((l[0] - p['pivot'][0]) * m, -(l[1] - p['pivot'][1]) * m, 0); K = lerp(ICE, GOLD, w_); B = lerp(BLUE, AMBER, w_)
        for n in ('edge', 'low', 'front'): place(n, 0, 0, 1, 1, 1, WHITE, 0)
        az = 100 - 60 * ((l[0] - 60) / 380); place('key', az + t, 42, R * .55, 150 * m, 330 * m, K, 5.5 * k, 8, q); place('fill', az + 170, 44, R * .8, 330 * m, 420 * m, lerp(B, K, .05), 1.0 * k, 0, q)
        place('right', -8 + t, 44, R, 210 * m, 640 * m, lerp(B, K, .10), 1.9 * k, 8); place('left', 196 + t, 60, R, 90 * m, 640 * m, lerp(B, K, .05), .9 * k, 0); place('top', 80 + t, 78, R * 1.4, 900 * m, 420 * m, lerp(B, K, .25), .13 * k); place('rimA', az + 25, 112, R * .8, 90 * m, 420 * m, K, 6 * k, 0, q); place('rimB', az - 150, 118, R * .8, 60 * m, 300 * m, B, 5 * k, 0, q)
        bg.inputs[1].default_value = .5 * k; tint.inputs[7].default_value = (*lerp((.40, .36, 1.), (1., .46, .20), w_), 1); return 1.25
    place('key', -38 + t, 62, R, 170 * m, 520 * m, lerp(BLUE, ICE, .12), 1.9 + .6 * s, 0); place('fill', -150 + t, 50, R, 200 * m, 420 * m, lerp(GOLD, AMBER, .35), 1.0 + .3 * s)       # the sunrise behind the logo, seen in the metal
    place('top', 78 + t, 47, R, 380 * m, 820 * m, WHITE, 3.2 + 1.1 * s); place('edge', 78 + t, 70, R, 22 * m, 700 * m, WHITE, 3.2); place('left', 176 + t, 52, R, 190 * m, 560 * m, ICE, 2.6 + .8 * s, 14); place('right', -14 + t, 50, R, 300 * m, 460 * m, lerp(ICE, BLUE, .25), 1.5 + .9 * s, -10)
    f_ = max(0, s - .3); place('front', 0, 26, R, 620 * m, 520 * m, WHITE, 1.5) if o.get('lift') == .14 else place('front', 105 + t, 16, R, 420 * m, 300 * m, WHITE, .85 * f_)                        # small pieces get a broad front light so they stay readable
    place('low', -98 + t, 57, R, 130 * m, 620 * m, GOLD, 1.2 + .4 * s); place('rimA', 128 + t, 122, R, 150 * m, 700 * m, WHITE, 5); place('rimB', -48 + t, 120, R, 120 * m, 700 * m, BLUE, 4)
    bg.inputs[1].default_value = 1.0 + .8 * s; tint.inputs[7].default_value = (.95, .78, .96, 1); return o.get('expo') or 1
def pose(c, p):
    g = c['o'].get('pivot') or [0, 0]; tx, ty = c['o'].get('tilt') or [0, 0]; cb, sb, ca, sa = math.cos(ty), math.sin(ty), math.cos(tx), math.sin(tx); F = Matrix.Diagonal((1, -1, 1))
    R = Matrix(((cb, 0, sb), (0, 1, 0), (-sb, 0, cb))) @ Matrix(((1, 0, 0), (0, ca, -sa), (0, sa, ca))); R = (F @ R @ F).to_4x4(); cr, sr = math.cos(p['r']), math.sin(p['r'])
    P = Matrix(((cr, sr, 0), (-sr, cr, 0), (0, 0, 1))).to_4x4(); dz = (c['o'].get('depth') or 0) / 24          # y is up here, so the turn flips
    return Matrix.Scale(U, 4) @ R @ Matrix.Translation((p['x'] - g[0], -(p['y'] - g[1]), 0)) @ P @ Matrix.Diagonal((p['m'] * p['sx'], p['m'] * p['sy'], max(dz, p['m'] * .15 if dz else .02), 1)) @ Matrix.Translation((-p['pivot'][0], p['pivot'][1], 0))
def show(c, c2):
    used = {k: 0 for k in 'ODZ'}; same = c2 and len(c2['parts']) == len(c['parts']) and all(p['s'] == q['s'] for p, q in zip(c['parts'], c2['parts']))
    for i, p in enumerate(c['parts']):
        s = p['s']
        if used[s] == len(pool[s]): ob = bpy.data.objects.new(s, ME[s]); sc.collection.objects.link(ob); pool[s].append(ob)
        ob = pool[s][used[s]]; used[s] += 1; ob.hide_render = False; ob.animation_data_clear()
        for f, m in ((0, pose(c, p)), (1, pose(c2, c2['parts'][i]) if same else pose(c, p))):
            l, q, sca = m.decompose(); ob.rotation_mode = 'QUATERNION'; ob.location, ob.rotation_quaternion, ob.scale = l, q, sca
            for ch in ('location', 'rotation_quaternion', 'scale'): ob.keyframe_insert(ch, frame=f)
    for s in pool:
        for ob in pool[s][used[s]:]: ob.hide_render = True
def tone(x, e):                                        # film-like shoulder: highlights roll off to white instead of clipping
    x = np.maximum(x, 0) * e * .82; y = (x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14); return np.clip(y, 0, 1) ** (1 / 2.2)
def shoot(c, c2, path):
    from PIL import Image; from scipy.ndimage import gaussian_filter
    W, H, k = c['W'], c['H'], c['k']; g = c['o'].get('pivot') or [0, 0]; px, py = g[0] * k + c['e'], g[1] * k + c['f']; show(c, c2); e = light(c)
    r.resolution_x, r.resolution_y = W, H; cam.data.lens = DIST * 36 / (W / k); cam.data.shift_x = (W / 2 - px) / W; cam.data.shift_y = (py - H / 2) / W
    dk = c['o'].get('dark'); cam.data.dof.use_dof = bool(dk)
    if dk: cam.data.dof.focus_distance = (DIST - 6 * c['parts'][0]['m']) * U; cam.data.dof.aperture_fstop = cam.data.lens / 1000 / (2 * .010 * DIST * U)
    import itertools
    def corners(cc, p): z_ = Z[p['s'] + 'v']; M_ = pose(cc, p); return [((px + v.x / U * q_ * k) / W, 1 - (py - v.y / U * q_ * k) / H) for q in itertools.product(*[(float(z_[:, i].min()) - 1, float(z_[:, i].max()) + 1) for i in range(3)]) for v in (M_ @ Vector(q),) for q_ in (DIST / (DIST - v.z / U),)]
    bx = [b for p in c['parts'] for b in corners(c, p)] + ([b for p in c2['parts'] for b in corners(c2, p)] if c2 and len(c2['parts']) == len(c['parts']) else [])
    n8 = 8 * len(c['parts']); mv = max((math.hypot((p[0] - q[0]) * W, (p[1] - q[1]) * H) for p, q in zip(bx[:n8], bx[n8:])), default=0); r.use_motion_blur = mv > 1.2      # blur only what visibly moves
    pad = .012; r.use_border = True; r.use_crop_to_border = False; r.border_min_x, r.border_max_x = max(0, min(b[0] for b in bx) - pad), min(1, max(b[0] for b in bx) + pad); r.border_min_y, r.border_max_y = max(0, min(b[1] for b in bx) - pad), min(1, max(b[1] for b in bx) + pad)
    if r.border_max_x <= r.border_min_x or r.border_max_y <= r.border_min_y:
        Image.new('RGBA', (1, 1)).save(path); return False                                                       # off screen: an empty picture, so a missing file always means unfinished
    t0 = time.time(); sc.frame_set(0); r.filepath = path + '.exr'; bpy.ops.render.render(write_still=True); print('  cycles %.1fs' % (time.time() - t0)); im = bpy.data.images.load(path + '.exr'); w_, h_ = im.size; v = np.empty(w_ * h_ * 4, 'f4'); im.pixels.foreach_get(v); bpy.data.images.remove(im); os.remove(path + '.exr'); v = v.reshape(h_, w_, 4)[::-1]
    al = np.clip(v[..., 3:], 0, 1); rgb = v[..., :3]; hot = np.maximum(rgb - 1.6, 0); sz = W * a.scale / 100 / 1920; glow = sum(np.stack([gaussian_filter(np.minimum(hot[..., i], 6), s * sz) for i in range(3)], -1) * k_ for s, k_ in ((3, .05), (14, .035)))      # a little lens glare around the hottest reflections
    rgb = tone(rgb / np.maximum(al, 1e-4), e) * (al > 1e-4); gl = np.clip(tone(glow, e) * .55, 0, 1); out = rgb * al + gl * (1 - rgb * al); A_ = np.maximum(al[..., 0], gl.max(-1))
    Image.fromarray(np.round(np.dstack([np.clip(out / np.maximum(A_[..., None], 1e-4), 0, 1), A_]) * 255).astype('u1')).save(path, compress_level=2); return True
print('setup %.1fs' % (time.time() - T0), flush=True)
if __name__ == '__main__':
    C = json.load(open(a.calls)); lo, hi = map(int, a.frames.split(':'))
    for f in ([int(x) for x in a.still.split(',')] if a.still else range(lo, hi)):
        for i, c in enumerate(C[f][0]):
            path = f'{a.out}/{f:04d}_{i}.png'; c2 = C[f][1][i] if i < len(C[f][1]) else None
            if os.path.exists(path) and not a.still: continue
            t = time.time(); ok = shoot(c, c2, path); print(f, i, ok, '%.1fs' % (time.time() - t), flush=True)
