"""Typing dots: the set, the chat bubble, three chrome balls and a very heavy reply. python dots.py OUTDIR FONT.ttf [--list 1,2] [--pct 50]: storyboard stills. (SHAPES=shapes.npz)"""
import sys, os, math, argparse, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../ozen-six-materials')); import scene as S
from scene import U, Vector, Matrix, N, NT, place, P, WHITE, ICE, WARM, hexc, bpy, cy, r, sc, mesh, link, marching_cubes
FL = -92.                                                                # floor height; the picture is 480 units wide
def cyc(col, rough=.55):                                                 # floor curving up into the back wall, seamless
    a = np.linspace(0, math.pi / 2, 40); R = 260; z = np.concatenate([[900], -240 - R * np.sin(a), [-240 - R]]); y = np.concatenate([[FL], FL + R - R * np.cos(a), [1900]]); x = np.array([-2600, 2600]); V = np.array([(q, y[i], z[i]) for i in range(len(y)) for q in x]); F = [t for i in range(len(y) - 1) for t in ((2 * i, 2 * i + 1, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 2))]
    t = NT('set'); t.set(Base_Color=col, Roughness=rough, Specular_IOR_Level=.3); return link('set', mesh('set', V, F, None, t.m))
def bubble(col, s=1., squash=1.):                                        # an inflated speech bubble with its little tail
    st = 2.2; X, Y, Q = np.meshgrid(np.arange(-190, 190, st), np.arange(-110, 100, st), np.arange(-44, 44, st), indexing='ij')
    def box(x, y, w, h, rr): a, b = np.abs(x) - w + rr, np.abs(y) - h + rr; return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - rr
    d = box(X, Y, 160, 78, 74); c1 = np.hypot(X + 128, Y + 54) - 34; c2 = np.hypot(X + 154, Y + 84) - 13; k = 26.
    for c in (c1, c2): h = np.clip(.5 + .5 * (c - d) / k, 0, 1); d = c * (1 - h) + d * h - k * h * (1 - h)
    e = 24.; f = e - np.hypot(np.maximum(d + e + 6, 0), np.abs(Q) * 1.12) ; f = N.gaussian_filter(f, 1.); v, t, n, _ = marching_cubes(f.astype('f4'), 0., gradient_direction='ascent'); v = v * st + [-190, -110, -44]; fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); n = n if (fn * n[t].sum(1)).sum() > 0 else -n
    if np.einsum('ij,ij->i', fn, v[t].mean(1)).sum() < 0: t = t[:, ::-1]; n = -n
    m = NT('bubble'); m.set(Base_Color=col, Roughness=.16, Specular_IOR_Level=.6, Coat_Weight=1., Coat_Roughness=.02, Subsurface_Weight=.08, Subsurface_Radius=(.1, .2, .9), Subsurface_Scale=.08); o = link('bubble', mesh('bubble', v, t, n, m.m)); o.scale = (s, s * squash, s); return o
def ball(x, y, z, rr, blur=None, sq=1.):
    import bmesh; me = bpy.data.meshes.new('ball'); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=128, v_segments=80, radius=1); [setattr(q, 'smooth', True) for q in bm.faces]; bm.to_mesh(me); bm.free(); m = bpy.data.materials.get('chrome') or NT('chrome').set(Metallic=1., Base_Color=(.93, .935, .945, 1), Roughness=.012).m; me.materials.append(m); o = link('ball', me); o.scale = (rr / math.sqrt(sq), rr * sq, rr / math.sqrt(sq))
    for k in (0, 1): o.location = (x, y + (blur or 0) * k, z); o.keyframe_insert('location', frame=k)
    return o
def stone():
    t = NT('stone'); n1 = t.noise(.012, 8., .6, dist=1.6); n2 = t.noise(.05, 10., .72); n3 = t.noise(.4, 6., .7); vein = t.n('Math', operation='ABSOLUTE'); t.nt.links.new(t.add(n1, -.5), vein.inputs[0]); vn = t.ramp(vein.outputs[0], (0., .75), (.012, .3), (.05, 0.)); base = t.ramp(n2, (.25, hexc('#A79F92')), (.5, hexc('#D6CFC2')), (.75, hexc('#EFEAE0'))); mx = t.n('Mix', data_type='RGBA'); t.nt.links.new(vn, mx.inputs[0]); t.nt.links.new(base, mx.inputs[6]); mx.inputs[7].default_value = hexc('#7C7468'); pit = t.ramp(t.noise(.22, 5., .65), (.30, 0.), (.40, 1.)); hh = t.add(t.add(t.mul(n2, 1.2), t.mul(n3, .35)), t.mul(pit, .9)); return t.set(Base_Color=mx.outputs[2], Roughness=.88, Specular_IOR_Level=.25, Normal=t.bump(hh, .75, 2.6)).m
def letter(ch, font, size, mat, depth=46):
    c = bpy.data.curves.new('k', 'FONT'); c.body = ch; c.font = bpy.data.fonts.load(font, check_existing=True); c.size = size; c.extrude = depth; c.bevel_depth = 5; c.bevel_resolution = 4; c.resolution_u = 24; o = link('k', c); bpy.context.view_layer.update(); b = np.array(o.bound_box); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.materials.clear(); me.materials.append(mat); o = link('k', me); o['low'], o['mid'] = float(b[:, 1].min()), float((b[:, 0].min() + b[:, 0].max()) / 2); return o
def carve(o, x, y, wide, deep, front):                                   # cut the logo into the stone's front face, with a chisel-shaped floor
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
    dark = me.materials[0].copy(); b = dark.node_tree.nodes['Principled BSDF']; mx = b.inputs['Base Color'].links[0].from_socket; g = dark.node_tree.nodes.new('ShaderNodeMix'); g.data_type = 'RGBA'; g.blend_type = 'MULTIPLY'; g.inputs[0].default_value = 1.; dark.node_tree.links.new(mx, g.inputs[6]); g.inputs[7].default_value = (.66, .58, .52, 1); dark.node_tree.links.new(g.outputs[2], b.inputs['Base Color'])
    c = S.puff(dark, 1.15, None, (), 2.4); k = wide / 382.; zs = np.empty(len(c.data.vertices) * 3, 'f4'); c.data.vertices.foreach_get('co', zs); zs = zs.reshape(-1, 3); zs *= [k, k, deep / np.abs(zs[:, 2]).max()]; zs += [x, y, front]; c.data.vertices.foreach_set('co', zs.ravel()); c.data.update()
    c.location, c.rotation_euler, c.scale = o.location, o.rotation_euler, o.scale; m = o.modifiers.new('cut', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.material_mode = 'TRANSFER'; m.object = c; bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me; bpy.data.objects.remove(c)
def rubble(mat, n, spread, seed=3, air=0.):
    import bmesh; rg = np.random.default_rng(seed)
    for i in range(n):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1); [setattr(q, 'co', q.co * float(rg.uniform(.7, 1.2))) for q in bm.verts]; me = bpy.data.meshes.new('chip'); bm.to_mesh(me); bm.free(); me.materials.append(mat); o = link('chip', me); a = rg.uniform(0, 2 * math.pi); d = spread * (.55 + .8 * rg.random()); s = 1.6 + 8 * rg.random() ** 3; up = air * rg.random() ** 1.6 * 200; o.location = (math.cos(a) * d * 1.05, FL + s * .7 + up, math.sin(a) * d * .8 + 20); o.scale = (s, s * .8, s); o.rotation_euler = tuple(rg.uniform(0, 6, 3))
STEM = (51, 196)                                                         # where the mark sits on the letter
CREAM, HEAT, NIGHT, COB = hexc('#F2DFC0'), hexc('#D9772B'), hexc('#5A2411'), hexc('#1E3FD0')
def beam(x=0, z=10, size=17, power=3.8e4):                                 # one hard spotlight from straight above
    l = bpy.data.lights.new('beam', 'SPOT'); l.spot_size = math.radians(size); l.spot_blend = .35; l.shadow_soft_size = .12; l.energy = power; l.color = (1., .84, .62); o = bpy.data.objects.new('beam', l); sc.collection.objects.link(o); o.location = (x, 900, z); o.rotation_euler = (-math.pi / 2, 0, 0); o['rig'] = 1
def light(mood):
    if mood == 'day': place(P('top', .2, .35), 100, 48, 1000, 380, 420, WHITE, 8.5); place(P('left', .2), 184, 66, 1000, 120, 520, WHITE, 4., 8); place(P('right', .3), -6, 62, 1000, 90, 460, WARM, 4.); S.world(.62, (1., .94, .84)); return 1.05
    if mood == 'heat': place(P('top', .15, .35), 118, 60, 1000, 220, 360, (1., .78, .5), 12.); place(P('left', .2), 188, 72, 1000, 70, 520, (1., .5, .22), 7., 8); place(P('right', .3), -8, 66, 1000, 60, 460, WHITE, 6.); S.world(.22, (1., .7, .5)); return 1.
    if mood == 'spot': place(P('front', .3), 90, 40, 1000, 260, 90, (1., .80, .55), 3.); place(P('rim', .2), 186, 70, 1000, 60, 420, (1., .5, .22), 9.); place(P('rim2', .2), -6, 70, 1000, 60, 420, (.4, .55, 1.), 7.); S.world(.05); beam(); return 1.1
def clear():
    for col in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.worlds, bpy.data.cameras, bpy.data.curves, bpy.data.lights): [col.remove(x) for x in list(col) if not x.name.startswith('keep')]
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces = 8, 3, 5, 2; cy.sample_clamp_direct = cy.sample_clamp_indirect = 2.6
def rig(D, W, tilt, yaw, aim, py):                                       # everything that is not a light turns under a fixed camera
    for o in list(sc.objects):
        if o.type != 'MESH' or o.parent or o.name.split('.')[0] in ('top', 'left', 'right', 'rim', 'rim2', 'sun', 'sky', 'front', 'flash', 'g1', 'g2'): continue
        o['rig'] = 1
    rg = bpy.data.objects.new('rig', None); sc.collection.objects.link(rg); rg.matrix_world = Matrix.Rotation(math.radians(tilt), 4, 'X') @ Matrix.Rotation(math.radians(yaw), 4, 'Y') @ Matrix.Diagonal((U, U, U, 1)) @ Matrix.Translation([-a for a in aim])
    for o in list(sc.objects):
        if o.get('rig'): o.parent = rg
    c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(c); sc.camera = c; c.location = (0, 0, D * U); c.data.sensor_fit = 'HORIZONTAL'; c.data.sensor_width = 36; c.data.lens = D * 36 / W; c.data.shift_y = -(960 - py) / 1080; c.data.clip_start = .05; c.data.clip_end = 1000
def bigk(font, m):                                                       # the reply: a chipped stone k with the logo cut into its stem
    o = letter('k', font, 430, m, 52); tx = bpy.data.textures.new('chip', 'CLOUDS'); tx.noise_scale = 34; tx.noise_depth = 4; rm = o.modifiers.new('r', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 2.2; md = o.modifiers.new('chip', 'DISPLACE'); md.texture = tx; md.strength = 6.; md.mid_level = .5; bpy.context.view_layer.update(); carve(o, *STEM, 49, 7., 57.); return o
def stage(i, font):                                                      # -> exposure
    clear(); D, W, py, tilt, yaw, aim = 1100, 480, 760, 9, 0, (0, 0, 0); X = (-82, 0, 82)
    if i == 1: cyc(CREAM); bubble(COB).location = (0, 22, -34); [ball(x, y, 26, 27, b) for x, y, b in zip(X, (60, 28, 8), (0, 0, 0))]; e = light('day'); yaw = -5; W = 410; aim = (4, 34, 0)
    if i == 2: cyc(CREAM); [ball(x, FL + 27, z, 27) for x, z in ((-128, 40), (-8, -10), (112, 70))]; e = light('day') * .66; W = 400; aim = (0, -40, 0)
    if i == 3: cyc(HEAT, .4); bubble(COB).location = (0, 22, -34); [ball(x, y, 30, 27, b) for x, y, b in zip(X, (4, 58, 22), (0, 0, 0))]; e = light('heat'); D, W, tilt, yaw, aim, py = 520, 240, 6, 34, (34, 34, 20), 700
    if i == 4: cyc(NIGHT, .5); [ball(x, FL + 27, 20, 27) for x in X]; e = light('spot'); W = 340; tilt = 15; aim = (0, -46, 0)
    if i == 5: cyc(HEAT, .4); [ball(x, y, 20, 27, b) for x, y, b in zip(X, (118, -20, 64), (64, -80, 60))]; e = light('heat'); D, W, tilt, yaw, aim = 480, 380, -3, -16, (0, 18, 0)
    if i == 6: cyc(HEAT, .4); ball(0, 44, 0, 124); e = light('heat'); tilt = 5; aim = (0, 20, 0); place(P('front', .4), 70, 30, 1000, 420, 200, (.35, .5, 1.), .8)
    if i == 7: cyc(NIGHT, .5); e = light('spot'); o = letter('k', font, 420, stone()); o.location = (-o['mid'] * .46, 470, 10); o.scale = (.46, .46, .62); tilt = 34; aim = (0, -60, 10); D = 1500
    if i in (8, 9):
        m = stone(); cyc(HEAT if i == 8 else CREAM, .7); o = bigk(font, m); up = 0 if i == 8 else 330; o.location = (-o['mid'], FL - o['low'] - 6 + up, 0); o.rotation_euler = (0, 0, math.radians(-3 if i == 8 else 0))
        if i == 8: rubble(m, 130, 185, air=.7); place(P('sun', .05), 132, 58, 1500, 60, 60, (1., .84, .64), 950.); place(P('sky', .5), 60, 40, 1500, 900, 900, (1., .62, .38), .5); S.world(.12, (1., .75, .6)); e = 1.; aim = (0, 38, 0); yaw = -14; tilt = 5; D = 640; W = 425
        else: bubble(COB, .84, .92).location = (0, 6, 60); [ball(x * .8, y, 112, 20) for x, y in zip(X, (-8, -8, -8))]; e = light('day')
    rig(D, W, tilt, yaw, aim, py)
    sc.frame_set(0); r.use_motion_blur = i == 5; r.motion_blur_shutter = .6; r.motion_blur_position = 'CENTER'; return e
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); A = ap.add_argument; A('out'); A('font'); A('--list', default='1,2,3,4,5,6,7,8,9'); A('--pct', type=int, default=50); A('--samples', type=int, default=24); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    for i in map(int, a.list.split(',')): S.shoot(f'{a.out}/{i}.png', stage(i, a.font), a.samples, a.pct); print('BOARD', i, flush=True)
