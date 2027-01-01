"""The perfect fit: the chrome logo sinks into a block cut to its exact shape and seals the light in.
python fit.py OUTDIR FONT.ttf METAL.npz [--list 1,2] [--pct 50] [--samples 20]: storyboard stills. (SHAPES=shapes.npz)"""
import sys, os, re, math, argparse, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../ozen-typing-dots')); import dots as D
from dots import bpy, S, sc, r, cy, U, P, place, NT, link, mesh, hexc, WHITE, ICE, WARM, rig, clear
from shapely.geometry import Polygon, MultiPolygon, box
from shapely.ops import unary_union
LOGO = open(f'{HERE}/../ozen-flow-launch/storyboard/logo.js').read(); DX = (0, 120.4)
def contours(key):                                                       # the traced outline of the real logo, as closed loops
    out = []
    for sub in re.search(key + ':"([^"]+)"', LOGO).group(1).split('M')[1:]:
        q = []
        for c, a in re.findall(r'([LC]?)([^LCZ]+)', sub):
            v = np.array(re.findall(r'-?\d+\.?\d*', a), float).reshape(-1, 2)
            if c == 'C':
                for b in v.reshape(-1, 3, 2): t = np.linspace(0, 1, 5)[1:, None]; p0 = q[-1]; q += list((1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * b[0] + 3 * (1 - t) * t * t * b[1] + t ** 3 * b[2])
            else: q += list(v)
        out.append(np.array(q))
    return out
def shape(loops):
    g = Polygon()
    for q in loops: g = g.symmetric_difference(Polygon(q).buffer(0))
    return g
def outlines():
    O = shape([q * [1, -1] for q in contours('O')]); Zc = contours('ZEN'); lo = np.vstack(Zc).min(0); Z = shape([((q - lo) * [1.2757, 1.2713] + [365.8, 157.2]) * [1, -1] for q in Zc])
    dv = S.Z['Dbv'][:, :2]; h = MultiPolygon([Polygon()]).union(Polygon(dv[np.unique(np.linspace(0, len(dv) - 1, 4000).astype(int))]).convex_hull) if False else __import__('shapely').geometry.MultiPoint(dv[::7]).convex_hull
    from shapely.affinity import translate; return dict(O=O, D0=translate(h, DX[0]), D1=translate(h, DX[1]), Z=Z)
def block(holes, m, c=.9, bev=1.1, depth=34, size=7000):                 # a solid plate with every letter cut clean through it
    g = box(250 - size, -250 - size, 1100 + size, -250 + size).difference(unary_union(holes).buffer(c)).buffer(-bev).simplify(.04); cu = bpy.data.curves.new('block', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'FRONT'
    for p in (g.geoms if hasattr(g, 'geoms') else [g]):
        for ring in [p.exterior, *p.interiors]: q = np.array(ring.coords)[:-1]; s = cu.splines.new('POLY'); s.points.add(len(q) - 1); s.points.foreach_set('co', np.c_[q, np.zeros(len(q)), np.ones(len(q))].astype('f4').ravel()); s.use_cyclic_u = True
    cu.extrude = depth; cu.bevel_depth = bev; cu.bevel_resolution = 3; o = link('b', cu); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.materials.clear(); me.materials.append(m); o = link('block', me); o.location.z = -depth - bev; return o
METAL = None
def piece(k, m, z=0., tip=(0, 0)):                                       # one chrome part, z above its resting place
    if k == 'Z': v, n, f, dx = METAL['Zv'], METAL['Zn'], METAL['Zf'], 0
    else: p = 'O' if k == 'O' else 'D'; v, n, f, dx = S.Z[p + 'bv'], S.Z[p + 'bn'], S.Z[p + 'bf'], 0 if k != 'D1' else DX[1]
    c = np.array([250, -250, 0.]); o = link('piece' + k, mesh('p' + k, v + [dx, 0, 0] - c, f, n, m)); o.location = (c[0], c[1], z); o.rotation_euler = (math.radians(tip[0]), math.radians(tip[1]), 0); return o
def seam(g, head, power, along=False):                                                 # the last of the light running round the edge as it shuts; head = where it is, in turns
    q = g.buffer(1.5).difference(g.buffer(-.3)).simplify(.05); from shapely import constrained_delaunay_triangles as tri; V, F = [], []
    for t_ in tri(q).geoms: c = list(t_.exterior.coords)[:3]; F.append([len(V) + k for k in range(3)]); V += [(x, y, .35) for x, y in c]
    t = NT('seam'); sx = t.n('SeparateXYZ', Vector=t.obj()); a = t.n('Math', operation='ARCTAN2'); L = t.nt.links.new; L(t.add(sx.outputs[1], 250.), a.inputs[0]); L(t.add(sx.outputs[0], -250.), a.inputs[1]); fr = t.n('Math', operation='FRACT'); hd = t.n('Math', operation='ADD'); hd.name = 'head'; hd.inputs[1].default_value = -head; L(sx.outputs[0] if along else t.add(t.mul(a.outputs[0], 1 / (2 * math.pi)), 3.), hd.inputs[0])
    L(t.add(t.mul(hd.outputs[0], -1 / 500.), 0.) if along else hd.outputs[0], fr.inputs[0]); fr.operation = 'ADD' if along else 'FRACT'; fr.inputs[1].default_value = 0.       # along: the light runs left to right instead
    k = t.ramp(fr.outputs[0], *(((0., 0.), (.02, 1.), (.30, .55), (.62, .10), (1., 0.)) if along else ((0., 1.), (.30, .55), (.62, .10), (.9, 0.), (1., 0.)))); col = t.ramp(fr.outputs[0], (0., hexc('#FFF3D6')), (.25, hexc('#FFC062')), (.55, hexc('#F0813A')), (1., hexc('#5A6BFF'))); pw = t.n('Math', operation='MULTIPLY'); pw.name = 'power'; L(k, pw.inputs[0]); pw.inputs[1].default_value = power; em = t.n('Emission', Color=col, Strength=pw.outputs[0]); tr = t.n('BsdfTransparent'); mx = t.n('MixShader'); L(k, mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], t.out.inputs[0]); return link('seam', mesh('seam', V, F, None, t.m))
def under(power, x0=40, x1=460, y0=-430, y1=-70):                        # the sunrise, waiting below
    t = NT('light'); sx = t.n('SeparateXYZ', Vector=t.obj()); y = t.add(t.mul(t.add(sx.outputs[1], -y0), 1 / (y1 - y0)), t.mul(t.add(sx.outputs[0], -250.), .00045)); c = t.ramp(y, (0., hexc('#FFD27A')), (.25, hexc('#FFAE3C')), (.5, hexc('#F0702A')), (.72, hexc('#8C7BE0')), (1., hexc('#3F66FF')), mode='EASE'); em = t.n('Emission', Color=c, Strength=power); t.nt.links.new(em.outputs[0], t.out.inputs[0])
    return link('light', mesh('light', [(x0 - 60, y0 - 60, -66), (x1 + 60, y0 - 60, -66), (x1 + 60, y1 + 60, -66), (x0 - 60, y1 + 60, -66)], [(0, 1, 2), (0, 2, 3)], None, t.m))
def flow(font, on):                                                      # the word Flow, set as on the launch film's end card
    c = bpy.data.curves.new('flow', 'FONT'); c.body = 'Flow'; c.font = bpy.data.fonts.load(font, check_existing=True); c.size = 332; c.space_character = .96; o = link('f', c); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); v = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); h = v[:, 1].max(); k = 246 / h
    v = v * k + [1449 - v[:, 0].min() * k, -377, .25]; me.vertices.foreach_set('co', v.ravel().astype('f4')); t = NT('flow'); t.set(Base_Color=(.02, .03, .09, 1), Roughness=.3, Emission_Color=(1, .985, .95, 1), Emission_Strength=1.5 * on); me.materials.clear(); me.materials.append(t.m); print('flow', v.min(0), v.max(0)); return link('flow', me)
def stone(sun=0.):                                                       # sun: the brand sunrise washing up the block
    t = NT('stone'); g = t.noise(.35, 3., .6); t.set(Base_Color=t.ramp(t.noise(.004, 3., .6), (.3, hexc('#1A34BC')), (.7, hexc('#2140CC'))), Roughness=.30, Specular_IOR_Level=.45, Normal=t.bump(g, .10, .25))
    if sun: t.nt.links.remove(t.b.inputs['Base Color'].links[0]); sx = t.n('SeparateXYZ', Vector=t.obj()); wv = t.n('Math', operation='SINE'); t.nt.links.new(t.mul(sx.outputs[0], .0016), wv.inputs[0]); y = t.add(t.mul(t.add(sx.outputs[1], 2900.), 1 / 4500.), t.mul(wv.outputs[0], .05)); ri = t.n('Math', operation='ADD'); ri.name = 'rise'; ri.inputs[1].default_value = 0.; t.nt.links.new(y, ri.inputs[0]); y = ri.outputs[0]; t.set(Emission_Color=t.ramp(y, (0., hexc('#FFE6B0')), (.10, hexc('#F2B458')), (.23, hexc('#D67A30')), (.35, hexc('#5B4AA0')), (.47, hexc('#1E3FD0')), (.68, hexc('#0C1858')), (.95, hexc('#04050C')), mode='EASE'), Emission_Strength=sun, Base_Color=hexc('#03050F'), Specular_IOR_Level=.12)
    return t.m
def board(i, font):
    clear(); r.use_motion_blur = False; cy.max_bounces = 10; cy.glossy_bounces = 6; cy.sample_clamp_direct = cy.sample_clamp_indirect = 8; g = outlines(); m = S.NT('chrome').set(Metallic=1., Base_Color=(.93, .935, .945, 1), Roughness=.02).m
    z = {1: 150, 2: 20, 6: 96}.get(i, 0); zd = {1: 200, 2: 130, 6: 130}.get(i, 0); block(list(g.values()), stone(.95 if i == 5 else 0.)); piece('O', m, z, {1: (-7, 9), 6: (4, -5)}.get(i, (0, 0))); [piece(k, m, zd + 24 * j if zd else 0) for j, k in enumerate(('D0', 'D1'))]
    if i >= 4: piece('Z', m, {4: 150, 6: 190}.get(i, 0), {4: (6, 7)}.get(i, (0, 0)))                 # in the real logo ZEN is one joined shape
    if i != 5: under({3: 4., 4: 6.}.get(i, 5.5), 40, 1420)
    if i == 3: seam(g['O'], .30, 34.); [seam(g[k], .30, 20.) for k in ('D0', 'D1')]
    flow(font, float(i == 5)); k = {1: .42, 2: .40, 3: .55, 4: .5, 6: .42}.get(i, 1.)
    place(P('top', .15, .35), 96, 50, 3000, 1300, 1000, WHITE, 5. * k); place(P('left', .2), 182, 62, 3000, 420, 1800, ICE, 5. * k, 8); place(P('right', .3), -8, 58, 3000, 420, 1600, WARM, 5. * k); place(P('front', .5), 92, 20, 3000, 2600, 800, (.34, .48, 1.), 1.1 * k); place(P('low', .5), -90, 34, 3000, 2600, 900, (1., .66, .32), 1.5 * k); S.world(.22 * k, (.7, .8, 1.))
    if i == 5: place(P('top', .15, .35), 88, 74, 3000, 2600, 700, WHITE, 5.); place(P('front', .5), 90, 44, 3000, 1, 1, WHITE, 0.)
    a = {1: (1500, 560, -44, 8, (258, -226, 40), 930), 2: (1300, 330, -50, 16, (250, -290, 4), 900), 3: (1200, 262, -36, -10, (296, -226, 0), 900), 4: (3000, 1430, -40, -8, (730, -262, 50), 900), 5: (4600, 2520, -12, 0, (1141, -262, 0), 800), 6: (2400, 1000, -42, 4, (480, -240, 60), 900)}[i]; rig(*a); sc.frame_set(0); return 1.
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); A = ap.add_argument; A('out'); A('font'); A('metal'); A('--list', default='1,2,3,4,5,6'); A('--pct', type=int, default=50); A('--samples', type=int, default=20); a = ap.parse_args(); METAL = np.load(a.metal); os.makedirs(a.out, exist_ok=True)
    for i in map(int, a.list.split(',')): S.shoot(f'{a.out}/{i}.png', board(i, a.font), a.samples, a.pct); print('BOARD', i, flush=True)
