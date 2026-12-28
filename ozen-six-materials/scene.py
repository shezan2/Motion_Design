"""Six materials, one logo: builds each set in Blender Cycles. Used by render.py."""
import math, os, numpy as np, bpy
from mathutils import Vector, Matrix
from scipy import ndimage as N
from skimage.measure import marching_cubes
U, DIST, C0 = .01, 1500, (250, -250); DX = (0, 120.4)            # logo units to metres, camera distance, logo centre, the two dashes
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; cy = sc.cycles
cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; cy.sample_clamp_indirect = 6; cy.blur_glossy = .3; cy.caustics_refractive = False; cy.caustics_reflective = False
if os.environ.get('GPU'):                                                  # GPU=1: render on an NVIDIA card (Colab); stops with a clear message if there is none
    _p = bpy.context.preferences.addons['cycles'].preferences
    for _k in ('OPTIX', 'CUDA'):
        try: _p.compute_device_type = _k; _p.refresh_devices()
        except Exception: continue
        _d = [d for d in _p.devices if d.type == _k]
        if _d: break
    else: raise SystemExit('NO GPU: in Colab choose Runtime > Change runtime type > T4 GPU, then run again')
    for d in _p.devices: d.use = d.type == _k
    cy.device = 'GPU'; cy.denoising_use_gpu = True; print('GPU', _k, _d[0].name, flush=True)
r.use_persistent_data = False; sc.view_settings.view_transform = 'Raw'; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '16'; r.image_settings.color_mode = 'RGB'; r.resolution_x, r.resolution_y = 1080, 1920
def hexc(h, k=1.): return tuple(((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 * k if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 255 / 12.92 * k for i in (1, 3, 5)) + (1,)
COB, CREAM, AMB, INK = map(hexc, ('#2748C0', '#F5F4F1', '#E0A24A', '#050609'))
class NT:                                                      # tiny helper so materials read like recipes
    def __init__(s, name): s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.nt = s.m.node_tree; s.b = s.nt.nodes.get('Principled BSDF'); s.out = s.nt.nodes.get('Material Output')
    def n(s, kind, **kw):
        x = s.nt.nodes.new('ShaderNode' + kind)
        for k, v in kw.items():
            k = k.replace('_', ' ')
            if hasattr(v, 'links'): s.nt.links.new(v, x.inputs[k])
            elif k in x.inputs: x.inputs[k].default_value = v
            else: setattr(x, k.replace(' ', '_'), v)
        return x
    def set(s, **kw):
        for k, v in kw.items():
            k = k.replace('_', ' '); s.nt.links.new(v, s.b.inputs[k]) if hasattr(v, 'links') else setattr(s.b.inputs[k], 'default_value', v)
        return s
    def obj(s): return s.n('TexCoord').outputs['Object']
    def noise(s, scale, detail=4., rough=.55, vec=None, stretch=None, dist=0.):
        v = vec or s.obj()
        if stretch: v = s.n('Mapping', Vector=v, Scale=stretch).outputs[0]
        return s.n('TexNoise', Vector=v, Scale=scale, Detail=detail, Roughness=rough, Distortion=dist).outputs[0]
    def ramp(s, fac, *stops, mode='LINEAR'):
        x = s.n('ValToRGB'); s.nt.links.new(fac, x.inputs[0]); e = x.color_ramp.elements; x.color_ramp.interpolation = mode
        while len(e) < len(stops): e.new(.5)
        for q, (p, c) in zip(e, stops): q.position = p; q.color = c if hasattr(c, '__len__') else (c, c, c, 1)
        return x.outputs[0]
    def mul(s, a, b): x = s.n('Math', operation='MULTIPLY'); [s.nt.links.new(q, x.inputs[i]) if hasattr(q, 'links') else setattr(x.inputs[i], 'default_value', q) for i, q in enumerate((a, b))]; return x.outputs[0]
    def add(s, a, b): x = s.n('Math', operation='ADD'); [s.nt.links.new(q, x.inputs[i]) if hasattr(q, 'links') else setattr(x.inputs[i], 'default_value', q) for i, q in enumerate((a, b))]; return x.outputs[0]
    def bump(s, h, strength, dist): return s.n('Bump', Height=h, Strength=strength, Distance=dist).outputs[0]
def mesh(name, v, f, n=None, mat=None):
    me = bpy.data.meshes.new(name); v = np.asarray(v, 'f4'); f = np.asarray(f, 'i4'); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 3, 'i4')); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool))
    if n is not None: me.normals_split_custom_set_from_vertices(np.asarray(n, 'f4').tolist())
    if mat: me.materials.append(mat)
    return me
def link(name, me): o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
Z = np.load(os.environ['SHAPES'])
def blade(mat):
    V, Nn, F, b = [], [], [], 0
    for p, dxs in (('O', (0,)), ('D', DX)):
        for dx in dxs: v = Z[p + 'bv'] - [C0[0] - dx, C0[1], -8 if p == 'O' else -6]; V.append(v); Nn.append(Z[p + 'bn']); F.append(Z[p + 'bf'] + b); b += len(v)
    return link('logo', mesh('blade', np.vstack(V), np.vstack(F), np.vstack(Nn), mat))
PU, (GX, GY, GS) = Z['pu'].astype(float), Z['pg']
def puff(mat, fat=1., wob=None, drops=(), step=1.6, zmax=46, pad=0):     # marching cubes on f = u*fat - z^2; wob(x, y, z) displaces it, drops = [(x, y, z, r)] melt into it
    xs, ys, zs = np.arange(GX - pad, GX + PU.shape[1] * GS + pad, step), np.arange(GY - pad, GY + PU.shape[0] * GS + pad, step), np.arange(-zmax, zmax + step, step); X, Y, Q = np.meshgrid(xs, ys, zs, indexing='ij'); dx = dy = dz = 0
    if wob: dx, dy, dz = wob(X, Y, Q)
    u = N.map_coordinates(PU, [(Y + dy - GY) / GS, (X + dx - GX) / GS], order=1, mode='nearest'); f = u * fat - (Q + dz) ** 2; f = f / np.sqrt(4 * np.abs(u * fat) + 4 * (Q + dz) ** 2 + 60)     # roughly a distance
    for x, y, z_, rr in drops: g = rr - np.sqrt((X - x) ** 2 + (Y - y) ** 2 + (Q - z_) ** 2); k = 9.; h = np.clip(.5 + .5 * (g - f) / k, 0, 1); f = f * (1 - h) + g * h + k * h * (1 - h)
    f = N.gaussian_filter(f, .7); v, t, n, _ = marching_cubes(f.astype('f4'), 0., gradient_direction='ascent'); v = v * step + [xs[0], ys[0], zs[0]]; v = np.c_[v[:, 0] - C0[0], -v[:, 1] - C0[1], v[:, 2]]; n = np.c_[n[:, 0], -n[:, 1], n[:, 2]]
    fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); g = n[t].sum(1); s = np.sign((fn * g).sum()); c = v[t].mean(1)
    if (fn[:, 2] * c[:, 2]).sum() < 0: t = t[:, ::-1]
    if (n[:, 2] * v[:, 2]).sum() < 0: n = -n
    return link('logo', mesh('puff', v, t, n, mat))
def fur(logo, count, lag=(0, 0, 0), length=8.5):          # plush: strands grown from the surface, clumped, curled and combed by the movement (lag, in logo space)
    me = logo.data; nv = len(me.vertices); co = np.empty(nv * 3, 'f4'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); f = np.empty(len(me.polygons) * 3, 'i4'); me.loops.foreach_get('vertex_index', f); f = f.reshape(-1, 3); rg = np.random.default_rng(7); A, B, C = co[f[:, 0]], co[f[:, 1]], co[f[:, 2]]; cr = np.cross(B - A, C - A); ar = np.linalg.norm(cr, axis=1); vn = np.zeros((nv, 3)); [np.add.at(vn, f[:, i], cr) for i in range(3)]; vn /= np.maximum(np.linalg.norm(vn, axis=1), 1e-9)[:, None]
    # roots are chosen in fixed logo space, so the coat does not crawl from frame to frame
    t = np.sort(rg.choice(len(f), count, p=ar / ar.sum())); a, b = rg.random((2, count, 1)); q = a + b > 1; a, b = np.where(q, 1 - a, a), np.where(q, 1 - b, b); p = A[t] * (1 - a - b) + B[t] * a + C[t] * b; n = vn[f[t, 0]] * (1 - a - b) + vn[f[t, 1]] * a + vn[f[t, 2]] * b; n /= np.linalg.norm(n, axis=1)[:, None]
    sn = lambda w, h: np.stack([np.sin(p @ np.array(k) + i + h) for i, k in enumerate(((.21, .13, .05), (-.11, .24, .09), (.17, -.19, .12)))], 1) * w; comb = sn(.30, 0) + sn(.12, 9) + np.array([.10, -.38, 0]) + np.asarray(lag); L = length * (.55 + .6 * rg.random((count, 1))); jit = rg.normal(0, .16, (count, 3)); P = [p + (n * u + (comb + jit) * u * u * .9 + jit[:, [1, 2, 0]] * np.sin(u * 5) * .35) * L for u in np.linspace(0, 1, 5)]
    pts = np.stack(P, 1).astype('f4'); hc = bpy.data.hair_curves.new('fur'); hc.add_curves([5] * count); hc.position_data.foreach_set('vector', pts.ravel()); rd = hc.attributes.new('radius', 'FLOAT', 'POINT'); rd.data.foreach_set('value', np.tile(np.array([.17, .17, .15, .11, .04], 'f4'), count)); h = NT('hair'); hb = h.n('BsdfHairPrincipled'); hb.parametrization = 'COLOR'; hb.inputs['Color'].default_value = hexc('#F2A541'); hb.inputs['Roughness'].default_value = .45; hb.inputs['Radial Roughness'].default_value = .7; h.nt.links.new(hb.outputs[0], h.out.inputs[0]); hc.materials.append(h.m); ob = bpy.data.objects.new('fur', hc); sc.collection.objects.link(ob); ob.parent = logo; sc.cycles_curves.shape = 'RIBBONS'; return ob
def panel(name, soft=.18, hot=.5, mis=True):             # softbox with a real falloff
    me = bpy.data.meshes.new(name); me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); uv.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); t = NT(name); nt = t.nt; L = nt.links.new; sx = t.n('SeparateXYZ', Vector=t.n('TexCoord').outputs['UV']); fac = None
    for ax in (0, 1):
        a = sx.outputs[ax]; i = t.add(t.mul(a, -1.), 1.); e = t.n('Math', operation='MINIMUM'); L(a, e.inputs[0]); L(i, e.inputs[1]); q = t.n('MapRange', From_Min=0., From_Max=soft, Value=e.outputs[0]); q.interpolation_type = 'SMOOTHERSTEP'; fac = q.outputs[0] if fac is None else t.mul(fac, q.outputs[0])
    dx, dy = t.add(sx.outputs[0], -hot), t.add(sx.outputs[1], -.55); g = t.n('Math', operation='EXPONENT'); L(t.mul(t.add(t.mul(dx, dx), t.mul(dy, dy)), -7.), g.inputs[0]); fac = t.mul(fac, t.add(t.mul(g.outputs[0], .85), .42))
    em = t.n('Emission'); s = t.mul(fac, 1.); L(s, em.inputs['Strength']); mx = t.n('MixShader'); L(t.n('NewGeometry').outputs['Backfacing'], mx.inputs[0]); L(em.outputs[0], mx.inputs[1]); L(t.n('BsdfTransparent').outputs[0], mx.inputs[2]); L(mx.outputs[0], t.out.inputs[0])
    t.m.cycles.emission_sampling = 'FRONT' if mis else 'NONE'; me.materials.append(t.m); o = link(name, me); o.visible_camera = False; o.visible_shadow = False; return o, em, s.node
def place(p, az, off, R, sx, sy, col, power, spin=0., at=(0, 0, 0)):  # az = clock angle seen from the camera, off = angle away from the camera
    o, em, s = p; az, off = math.radians(az), math.radians(off); d = Vector((math.cos(az) * math.sin(off), math.sin(az) * math.sin(off), math.cos(off))); z_ = -d; up = Vector((-math.sin(az), math.cos(az), 0)); up = (up - z_ * up.dot(z_)).normalized(); m = Matrix((up.cross(z_).normalized(), up, z_)).transposed().to_4x4() @ Matrix.Rotation(math.radians(spin), 4, 'Z')
    o.matrix_world = Matrix.Translation((Vector(at) + d * R) * U) @ m @ Matrix.Diagonal((sx * U, sy * U, 1, 1)); em.inputs['Color'].default_value = (*col[:3], 1); s.inputs[1].default_value = power
WHITE, ICE, WARM = (1, .985, .96), (.72, .84, 1.), (1., .80, .55)
def world(strength, tint=(1, 1, 1), img='studio.exr', rot=0.):
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(os.path.join(bpy.utils.resource_path('LOCAL'), 'datafiles/studiolights/world', img), check_existing=True); tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (math.pi / 2, 0, rot); nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], env.inputs[0]); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; mx.inputs[7].default_value = (*tint, 1); nt.links.new(env.outputs[0], mx.inputs[6]); nt.links.new(mx.outputs[2], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = strength
def wall(mat, z=-150, size=2600):
    me = bpy.data.meshes.new('wall'); s = size; me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); uv.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); me.materials.append(mat); o = link('wall', me); o.scale = (U,) * 3; o.location = (0, 0, z * U); return o
def plain(col, rough=.55, spec=.3, grain=0.): t = NT('wall'); t.set(Base_Color=col, Roughness=rough, Specular_IOR_Level=spec); grain and t.set(Normal=t.bump(t.noise(.09, 6., .7), grain, .4)); return t.m
def sunrise():                                         # the brand gradient as a glowing wall: glass needs something worth bending
    t = NT('sun'); tc = t.n('TexCoord').outputs['Object']; sx = t.n('SeparateXYZ', Vector=tc); wv = t.n('Math', operation='SINE'); t.nt.links.new(t.add(t.mul(sx.outputs[0], .0062), .7), wv.inputs[0]); y = t.add(t.add(t.mul(sx.outputs[1], 1 / 1250.), .5), t.add(t.mul(wv.outputs[0], .085), t.mul(sx.outputs[0], -.00038)))
    c = t.ramp(y, (0., hexc('#F3EEDD')), (.17, hexc('#EACB85')), (.32, hexc('#D29558')), (.45, hexc('#7C78BE')), (.58, hexc('#2748C0')), (.76, hexc('#101B4E')), (.95, hexc('#050609')), mode='EASE'); em = t.n('Emission', Color=c, Strength=1.15); t.nt.links.new(em.outputs[0], t.out.inputs[0]); return t.m
def metal(col, lo=.03, hi=.09, aniso=0.):
    t = NT('metal'); t.set(Metallic=1., Base_Color=col); w = t.noise(.045, 6., .62, stretch=(1, 5, 1)); mr = t.n('MapRange', From_Min=.42, From_Max=.78, To_Min=lo, To_Max=hi, Value=w); return t.set(Roughness=mr.outputs[0]).m
def P(n, *a): return panel(n, *a)
def build(name, k=0., **o):                              # k: 0..1 through the shot, moves the light
    for col in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.worlds, bpy.data.curves, bpy.data.lights, bpy.data.hair_curves): [col.remove(x) for x in list(col)]
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces = 6, 2, 4, 2; expo = 1.; sw = (k - .5)
    if name in ('chrome', 'gold'):
        g = name == 'gold'; logo = blade(metal((1., .60, .27, 1) if g else (.90, .91, .925, 1), .022 if g else .018, .065 if g else .055)); wall(plain((.020, .0065, .0018, 1) if g else hexc('#2748C0', .62), .42 if g else .6, .12 if g else .25))
        a, b, c = ((1, .86, .68), (1, .60, .32), (1, .90, .78)) if g else (WHITE, ICE, (1., .72, .42))
        place(P('top', .10, .35), 78 + 34 * sw, 50, 1000, 330, 820, a, 5.5 if g else 5.); place(P('left', .14), 178 + 30 * sw, 56, 1000, 150, 560, b, 3.6, 14); place(P('low', .4), -95 + 30 * sw, 62, 1000, 150, 620, c, 2.6 if g else 2.2); place(P('right', .3, .4), -20 + 40 * sw, 58, 1000, 90, 560, a, 5., -8); place(P('sky', .5), 90, 20, 1500, 500, 260, a, .15 if g else .3)
        if not g: place(P('front', .45, .3), 118 + 60 * sw, 24, 1000, 520, 300, ICE, 1.5); place(P('low2', .4), -140, 48, 1000, 170, 480, (.35, .5, 1.), 2.4)
        world(.55 if g else 1.3, (1., .64, .42) if g else (.8, .85, 1.)); expo = 1.25 if g else 1.
    if name == 'glass':
        t = NT('glass'); L = t.nt.links.new; lp = t.n('LightPath'); lw = t.n('LayerWeight', Blend=.35).outputs['Facing']; gl = t.n('BsdfGlass', IOR=o.get('ior', 1.45), Roughness=0., Color=(.97, .985, 1, 1)); mx = t.n('MixShader'); L(lp.outputs['Is Shadow Ray'], mx.inputs[0]); L(gl.outputs[0], mx.inputs[1]); L(t.n('BsdfTransparent', Color=(.80, .85, .95, 1)).outputs[0], mx.inputs[2]); L(mx.outputs[0], t.out.inputs[0]); logo = blade(t.m) if o.get('cut', 1) else puff(t.m, 1.25)
        wall(sunrise(), -420); place(P('top', .10, .35), 100 + 40 * sw, 52, 1000, 210, 420, WHITE, 11.); place(P('left', .2), 186 + 30 * sw, 66, 1000, 60, 620, WHITE, 10., 10); place(P('low', .3), -60, 66, 1000, 60, 460, WARM, 7.); world(.12, (.8, .86, 1.)); cy.max_bounces, cy.transmission_bounces, cy.glossy_bounces = 10, 9, 4
    if name == 'liquid':
        t = NT('liquid'); t.set(Base_Color=hexc('#1E3FD0'), Roughness=.035, Specular_IOR_Level=.62, Coat_Weight=1., Coat_Roughness=.0, Subsurface_Weight=.12, Subsurface_Radius=(.1, .2, .9), Subsurface_Scale=.08); logo = puff(t.m, 1.1, o.get('wob'), o.get('drops', ()), o.get('step', 1.7), 64, o.get('pad', 0)); wall(plain(CREAM, .5, .3))
        place(P('top', .08, .4), 104 + 40 * sw, 46, 1000, 300, 420, WHITE, 9.); place(P('left', .2), 190, 64, 1000, 60, 560, WHITE, 8., 8); place(P('right', .3), -18 + 30 * sw, 60, 1000, 110, 460, ICE, 5.); place(P('sky', .5), 90, 15, 1500, 700, 700, WHITE, .8); world(.5); expo = .98
    if name == 'fabric':
        t = NT('felt'); f = t.noise(.05, 5., .6); t.set(Base_Color=t.ramp(f, (.3, hexc('#D9822B')), (.7, hexc('#EFA545'))), Roughness=1., Specular_IOR_Level=.1, Sheen_Weight=.8, Sheen_Roughness=.45, Sheen_Tint=(1, .82, .6, 1), Normal=t.bump(t.noise(.35, 3., .6), .6, 1.4)); logo = puff(t.m, 1.18, o.get('wob'), (), 2.); wall(plain(hexc('#B9BDE6'), .9, .1))
        fur(logo, o.get('hairs', 110000), o.get('lag', (0, 0, 0)))
        place(P('top', .2, .4), 112 + 30 * sw, 52, 1000, 330, 420, WARM, 13.); place(P('right', .3), -10, 68, 1000, 160, 560, (.72, .76, 1.), 5.); place(P('rim', .3), 60, 118, 900, 260, 500, WHITE, 12.); world(.55); cy.max_bounces = 5; cy.transmission_bounces = 3; cy.glossy_bounces = 3
    if name == 'stone':
        t = NT('stone'); v = t.obj(); n1 = t.noise(.012, 8., .6, dist=1.6); n2 = t.noise(.05, 10., .72); n3 = t.noise(.4, 6., .7); vein = t.n('Math', operation='ABSOLUTE'); t.nt.links.new(t.add(n1, -.5), vein.inputs[0]); vn = t.ramp(vein.outputs[0], (0., .75), (.012, .3), (.05, 0.)); base = t.ramp(n2, (.25, hexc('#A79F92')), (.5, hexc('#D6CFC2')), (.75, hexc('#EFEAE0')))
        mx = t.n('Mix', data_type='RGBA'); t.nt.links.new(vn, mx.inputs[0]); t.nt.links.new(base, mx.inputs[6]); mx.inputs[7].default_value = hexc('#7C7468'); pit = t.ramp(t.noise(.22, 5., .65), (.30, 0.), (.40, 1.)); hh = t.add(t.add(t.mul(n2, 1.2), t.mul(n3, .35)), t.mul(pit, .9)); t.set(Base_Color=mx.outputs[2], Roughness=.88, Specular_IOR_Level=.25, Normal=t.bump(hh, .75, 2.6)); logo = blade(t.m)
        tx = bpy.data.textures.new('chip', 'CLOUDS'); tx.noise_scale = 34; tx.noise_depth = 4; md = logo.modifiers.new('chip', 'DISPLACE'); md.texture = tx; md.texture_coords = 'LOCAL'; md.strength = 5.; md.mid_level = .5; logo.data.normals_split_custom_set_from_vertices(np.zeros((len(logo.data.vertices), 3)).tolist())
        w = NT('plaster'); w.set(Base_Color=hexc('#B07A55'), Roughness=.95, Specular_IOR_Level=.1, Normal=w.bump(w.noise(.02, 9., .68), .35, 6.)); wall(w.m, -100)
        if o.get('chips'):
            import bmesh; rg = np.random.default_rng(3)
            for x, y, z_, s_, a_ in o['chips']:
                bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); [setattr(q, 'co', q.co * float(rg.uniform(.55, 1.25))) for q in bm.verts]; me = bpy.data.meshes.new('chip'); bm.to_mesh(me); bm.free(); me.materials.append(t.m); c_ = link('chip', me); c_.location = (x * U, y * U, z_ * U); c_.scale = (s_ * U,) * 3; c_.rotation_euler = (a_, a_ * 1.7, a_ * .6)
        place(P('sun', .05), 130 + 16 * sw, 56, 1500, 45, 45, (1., .88, .72), 1500.); place(P('sky', .5), 60, 40, 1500, 900, 900, (.70, .80, 1.), .35); world(.16, (.8, .88, 1.)); expo = 1.
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.location = (0, 0, DIST * U); cam.data.sensor_fit = 'HORIZONTAL'; cam.data.sensor_width = 36; cam.data.lens = DIST * 36 / (1080 / o.get('zoom', 2.25)); cam.data.shift_y = -(960 - 760) / 1080; cam.data.clip_end = 1000
    return logo, expo
def pose(yaw, pitch=0., roll=0., s=1., z=0., sq=(1, 1, 1)):
    return Matrix.Translation((0, 0, z * U)) @ Matrix.Rotation(math.radians(pitch), 4, 'X') @ Matrix.Rotation(math.radians(yaw), 4, 'Y') @ Matrix.Rotation(math.radians(roll), 4, 'Z') @ Matrix.Diagonal((s * U * sq[0], s * U * sq[1], s * U * sq[2], 1))
def tone(x, e): x = np.maximum(x, 0) * e * .82; y = (x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14); return np.clip(y, 0, 1) ** (1 / 2.2)
# full detail around the logo, a light small render for the empty wall around it
def _render(path, samples, pct, box=None):
    cy.samples = samples; r.resolution_percentage = pct; r.use_border = bool(box); r.use_crop_to_border = False; r.filepath = path
    if box: r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0, 1, 1 - box[1] / 1920, 1 - box[0] / 1920
    bpy.ops.render.render(write_still=True); im = bpy.data.images.load(path); w, h = im.size; v = np.empty(w * h * 4, 'f4'); im.pixels.foreach_get(v); bpy.data.images.remove(im); os.remove(path); return v.reshape(h, w, 4)[::-1, :, :3]
def shoot(path, expo, samples=16, pct=100, box=None):
    from PIL import Image
    if box and pct == 100:
        v = _render(path + '.exr', samples, 100, box); lo = _render(path + '.lo.exr', samples, 30); f = np.stack([np.asarray(Image.fromarray(lo[..., i]).resize((1080, 1920), Image.BICUBIC)) for i in range(3)], -1); y = np.arange(1920); m = np.clip(np.minimum(y - box[0] - 4, box[1] - 4 - y) / 70, 0, 1); m = (m * m * (3 - 2 * m))[:, None, None]; v = v * m + f * (1 - m)
    else: v = _render(path + '.exr', samples, pct)
    v = np.maximum(v, 0); hot = np.minimum(np.maximum(v - 1.8, 0), 6); q = v.shape[1] / 1080; glow = sum(np.stack([N.gaussian_filter(hot[..., i], s * q) for i in range(3)], -1) * k for s, k in ((3, .05), (16, .03))); Image.fromarray(np.round(tone(v + glow, expo) * 255).astype('u1')).save(path + '.tmp.png', compress_level=2); os.replace(path + '.tmp.png', path)
