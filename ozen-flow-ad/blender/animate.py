"""Ozen Flow, the film. python animate.py <out dir> <width> <samples> <first> <last> [step] | <f,f,f>   (24 fps; finished frames are skipped)
One stage, one camera, one star. Every transform is a function of time from tools/film.py, keyed half a frame either side so Cycles gives true motion blur."""
import sys, time; sys.path.insert(0, __file__.rsplit('/', 1)[0]); from ozkit import *; import film as K; from mathutils import Matrix
OUT, W, SPP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); H = W * 9 // 16; os.makedirs(OUT, exist_ok=True); tx = lambda n: f'{TEX}/{n}.png'; PI = math.pi
sc = fresh(W, H, SPP); sc.cycles.adaptive_threshold = .04; sc.cycles.max_bounces = 5; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .5; bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
cam = camera((0, 0, 20), (0, 0, 0), lens=78, fstop=8, focus=20); KEY = key((-6, 7.5, 9), (6, 6), 500); nt = sc.world.node_tree; MAP = next(n for n in nt.nodes if n.type == 'MAPPING'); BGN = nt.nodes['Background']
CH = chrome(); GROUPS = {}
def group(name, a, b): g = empty(); GROUPS[name] = (g, a, b); return g
def kids(o): return [o] + [c for x in o.children for c in kids(x)]
# ---- 1. wall
def darkmat(name, tex=None, base=None):
    m = texmat(name, tex, .7) if tex else mat(name, base, .6); t = m.node_tree; p = t.nodes['Principled BSDF']; mx = t.nodes.new('ShaderNodeMixRGB'); mx.name = 'DARK'; mx.inputs[2].default_value = (0, 0, 0, 1)
    if tex: t.links.new(p.inputs['Base Color'].links[0].from_socket, mx.inputs[1])
    else: mx.inputs[1].default_value = (*base, 1)
    t.links.new(mx.outputs[0], p.inputs['Base Color']); p.inputs['Emission Color'].default_value = (*hx('#0c0c0d'), 1); return m
wall = group('wall', 0, 3.62); scroll = empty(wall); DM = [darkmat(f'p{i}', tx(f'post{i}')) for i in range(5)] + [darkmat('hero', tx('hero')), darkmat('edge', None, hx('#b9b9b5'))]
for c in range(-4, 5):
    for r in range(-3, 6): h = c == 0 and r == 0; card(2.0, 2.5, .13, .07, DM[5] if h else DM[(c * 3 + r * 2) % 5], DM[6], scroll, (c * 2.3, r * 2.8 + (.7 if c % 2 else 0), .55 if h else 0))
# ---- star: stone that is wiped to chrome by the glint
WK = CH.copy(); WK.name = 'wake'; t = WK.node_tree; stone = t.nodes.new('ShaderNodeBsdfPrincipled'); stone.inputs['Base Color'].default_value = (*hx('#a3a39f'), 1); stone.inputs['Roughness'].default_value = .7; co = t.nodes.new('ShaderNodeTexCoord'); sx = t.nodes.new('ShaderNodeSeparateXYZ'); ad = t.nodes.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .45; SW = t.nodes.new('ShaderNodeMath'); SW.operation = 'SUBTRACT'; rg = t.nodes.new('ShaderNodeMapRange'); rg.inputs[1].default_value = -.10; rg.inputs[2].default_value = .10; ms = t.nodes.new('ShaderNodeMixShader')
em = t.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (1, .96, .86, 1); band = t.nodes.new('ShaderNodeMath'); band.operation = 'MULTIPLY'; inv = t.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; bs = t.nodes.new('ShaderNodeMath'); bs.operation = 'MULTIPLY'; bs.inputs[1].default_value = 7; add = t.nodes.new('ShaderNodeAddShader'); L = t.links.new
L(co.outputs['Object'], sx.inputs[0]); L(sx.outputs[1], ad.inputs[0]); L(sx.outputs[0], ad.inputs[2]); L(ad.outputs[0], SW.inputs[1]); L(SW.outputs[0], rg.inputs[0]); L(rg.outputs[0], ms.inputs[0]); L(stone.outputs[0], ms.inputs[1]); L(t.nodes['Principled BSDF'].outputs[0], ms.inputs[2]); L(rg.outputs[0], inv.inputs[1]); L(inv.outputs[0], band.inputs[0]); L(rg.outputs[0], band.inputs[1]); L(band.outputs[0], bs.inputs[0]); L(bs.outputs[0], em.inputs[1]); L(ms.outputs[0], add.inputs[0]); L(em.outputs[0], add.inputs[1]); L(add.outputs[0], next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0])
STAR = star(1., m=WK)
# ---- 3. ribbon: each strip of cloth is left behind by the star and carried to the left
RN, RK = 300, 26; HM = heatmat(.42); rib = mesh('ribbon', [(0, i, j) for i in range(RN) for j in range(RK)], [(i * RK + j, (i + 1) * RK + j, (i + 1) * RK + j + 1, i * RK + j + 1) for i in range(RN - 1) for j in range(RK - 1)], HM, None, uv=[(i / RN, j / (RK - 1)) for i in range(RN) for j in range(RK)]); s_ = rib.modifiers.new('t', 'SOLIDIFY'); s_.thickness = .012; GROUPS['ribbon'] = (rib, 6.95, 12.6); rib.shape_key_add(name='a'); KB = rib.shape_key_add(name='b')
def ribbon_at(t):
    hi = min(t, 11.25); tau = np.linspace(6.9, max(hi, 6.95), RN)[::-1]; age = t - tau; S = np.array([[K.star_x(u), K.star_y(u)] for u in tau]); extra = 7. * max(0, t - 10.95) ** 2
    P = np.stack([S[:, 0] - K.RV * age - extra - .10, S[:, 1] * (1 + .30 * np.minimum(age, 2)) + .10 * np.sin(1.7 * age) - .02 * age, -.25 + .8 * np.sin(1.9 * tau) * np.minimum(age, 1.2)], 1); D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1)[:, None] + 1e-9
    wd = (.05 + 1.62 * (1 - np.exp(-age / .8))) * (1 + .5 * K.smo(10.7, 11.6)(t)); tw = .10 + .72 * np.sin(1.9 * tau + 1.2); up = np.array([0, 0, 1.]); s = np.cross(D, up); s /= np.linalg.norm(s, axis=1)[:, None] + 1e-9; q = np.cross(s, D); w = np.cos(tw)[:, None] * s * -1 + np.sin(tw)[:, None] * q; w = -w; b = np.cross(D, w); e = np.linspace(-.5, .5, RK)
    return (P[:, None] + w[:, None] * (e[None, :, None] * wd[:, None, None]) + b[:, None] * (.10 * wd[:, None] * np.cos(e * PI)[None])[..., None]).reshape(-1, 3)
# ---- 4. phone
phone = group('phone', 11.45, 16.3); metal = mat('metal', (.35, .35, .37), .25, 1.); wh = mat('wh', hx('#cfccc4'), .4); card(3.2, 5.6, .42, .20, texmat('scr', tx('screen'), .3), metal, phone); paper = mat('paper', hx('#faf9f6'), .5); blue = mat('blue', hx('#2748C0'), .45); grey = mat('grey', hx('#b9b6ac'), .5); LAY = []
for n, w, h, x, y, z in (('chart', 2.75, 1.65, 0, .85, .75), ('curve', 1.30, 1.04, -.74, -.65, 1.45), ('toggle', 1.30, 1.04, .74, -.65, 1.10), ('button', 2.75, .66, 0, -1.75, 1.8)): LAY.append((card(w, h, .2, .06, {'chart': paper, 'toggle': blue}.get(n) or texmat(n, tx(n), .5), wh, phone, (x, y, .13)), z))
BARS = [];
for i, v in enumerate((34, 48, 42, 61, 55, 74, 68, 90)): b_ = empty(LAY[0][0]); b_.location = (-1.085 + i * .31, -.68, .035); hh = v / 100 * 1.36; card(.23, hh, .045, .05, blue if i > 5 else grey, blue if i > 5 else grey, b_, (0, hh / 2, 0)); BARS.append(b_)
card(.71, .37, .18, .03, paper, paper, LAY[2][0], (0, 0, .045)); KNOB = card(.29, .29, .14, .05, blue, blue, LAY[2][0], (0, 0, .07))
# ---- 5. letters
letters = group('letters', 16.3, 20.5); fnt = bpy.data.fonts.load(f'{BR}/Geist-Medium.ttf'); LET = []
for s, m in (('A', mat('flat', hx('#2748C0'), .4)), ('a', mat('ink', hx('#141414'), .3, coat=.5))): c = bpy.data.curves.new(s, 'FONT'); c.body = s; c.font = fnt; c.size = 3.0; c.extrude = .16; c.bevel_depth = .045; c.bevel_resolution = 5; c.resolution_u = 20; c.align_x = 'CENTER'; o = link(bpy.data.objects.new(s, c), letters); c.materials.append(m); LET.append(o)
# ---- 6. ad screens with the brand gradient running live
def adscreen(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = lambda op, a=None, b=None, c=None: _m(t, op, a, b, c); tc = t.nodes.new('ShaderNodeTexCoord'); s1 = t.nodes.new('ShaderNodeSeparateXYZ'); s2 = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(tc.outputs['UV'], s1.inputs[0]); t.links.new(tc.outputs['Window'], s2.inputs[0]); V = {}
    for k in ('win', 'base', 'slope', 'amp', 'phase', 'freq', 'spread'): V[k] = t.nodes.new('ShaderNodeValue')
    u = N('ADD', N('MULTIPLY', s1.outputs[0], N('SUBTRACT', 1., V['win'])), N('MULTIPLY', s2.outputs[0], V['win'])); v = N('SUBTRACT', 1., N('ADD', N('MULTIPLY', s1.outputs[1], N('SUBTRACT', 1., V['win'])), N('MULTIPLY', s2.outputs[1], V['win'])))
    c = N('ADD', N('ADD', V['base'], N('MULTIPLY', V['slope'], N('SUBTRACT', u, .5))), N('MULTIPLY', V['amp'], N('SINE', N('MULTIPLY', N('ADD', N('MULTIPLY', V['freq'], u), V['phase']), 2 * PI)))); d = N('ADD', N('DIVIDE', N('SUBTRACT', v, c), V['spread']), .5)
    r = t.nodes.new('ShaderNodeValToRGB'); t.links.new(d.outputs[0], r.inputs[0]); cr = r.color_ramp
    for p, col in STOPS[1:-1]: cr.elements.new(p).color = (*hexc(col), 1)
    cr.elements[0].color = (*hexc(STOPS[0][1]), 1); cr.elements[-1].color = (*hexc(STOPS[-1][1]), 1); g = t.nodes.new('ShaderNodeGamma'); g.inputs[1].default_value = 2.24; e = t.nodes.new('ShaderNodeEmission'); o = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(r.outputs[0], g.inputs[0]); t.links.new(g.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], o.inputs[0]); return m, V
def _m(t, op, a=None, b=None, c=None):
    n = t.nodes.new('ShaderNodeMath'); n.operation = op
    for i, x in enumerate((a, b, c)):
        if x is None: continue
        if isinstance(x, float) or isinstance(x, int): n.inputs[i].default_value = x
        else: t.links.new(x.outputs[0] if hasattr(x, 'outputs') else x, n.inputs[i])
    return n
screens = group('screens', 20.45, 25.09); SCR = []; edge = mat('edge2', (.02, .02, .022), .35); Q = .80
for i, (n, w, h, x, y, z) in enumerate((('ad169', 4.0, 2.25, -3.42, 0, -.3), ('ad916', 2.3, 4.09, 0, 0, .5), ('ad11', 2.8, 2.8, 2.86, 0, -.3))):
    m, V = adscreen(n); g = card(w, h, .18, .1, m, edge, screens, (x * Q, -.30, z * Q)); st = star(.46, m=CH, parent=g) if i != 1 else None
    if st: st.location = (0, 0, .42)
    SCR.append((g, V, n, st, (x * Q, z * Q)))
# ---- 8, 9. the mark, split where the star's points meet the arcs, and the rest of the wordmark
d_ = np.load(f'{BR}/mark.npz'); v_ = d_['v']; px = lambda p: np.array([(p[0] - 253.09) / 100, -(p[1] - 250.155) / 100]); TIPS = [px(p) for p in ([299, 163], [360, 270], [200, 382], [140, 264])]; WAIST = [px(p) for p in ([289, 243], [267, 297], [212, 293], [232, 242])]; SC = (sum(TIPS) / 4 + sum(WAIST) / 4) / 2
def sub(npz, F, m, parent, off=(0, 0)):
    v = npz['v']; ids = sorted({i for f in F for i in f}); ix = {i: k for k, i in enumerate(ids)}; o = mesh('part', [(v[i][0] - off[0], v[i][1] - off[1], v[i][2]) for i in ids], [tuple(ix[i] for i in f) for f in F], m, parent); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False); o.data.set_sharp_from_angle(angle=math.radians(62)); return o
allF = lambda d: [tuple(map(int, f)) for f in d['tri']] + [tuple(map(int, f)) for f in d['quad']]
F = allF(d_); cen = np.array([v_[list(f)].mean(0)[:2] for f in F]); hi = cen[:, 1] > 1.40
mark = group('mark', 28.45, 99); da = np.load(f'{BR}/arcs.npz'); va = da['v']; FA = allF(da); mid = lambda f: np.mean([va[i][:2] for i in f], 0)
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
kk = np.unique(np.round(va, 4), axis=0, return_inverse=True)[1].ravel(); E_ = np.array([(kk[f[i]], kk[f[i - 1]]) for f in FA for i in range(len(f))]); lab = connected_components(coo_matrix((np.ones(len(E_)), (E_[:, 0], E_[:, 1])), (kk.max() + 1,) * 2), False)[1]; big = sorted(np.unique(lab[E_[:, 0]]), key=lambda l: np.mean([mid(f)[0] for f in FA if lab[kk[f[0]]] == l])); print('arcs', len(big), flush=True)
ARC = [sub(da, [f for f in FA if lab[kk[f[0]]] == l], CH, mark) for l in big]; DASH = [sub(d_, [f for f, a, c in zip(F, hi, cen) if a and (c[0] < .62) == (i == 0)], CH, mark) for i in (0, 1)]; WHOLE = sub(d_, [f for f, a in zip(F, hi) if not a], CH, mark)
wd = np.load(f'{BR}/wordmark.npz'); vw = wd['v']; kk = np.unique(np.round(vw, 4), axis=0, return_inverse=True)[1].ravel(); FW = allF(wd); E_ = np.array([(kk[f[i]], kk[f[i - 1]]) for f in FW for i in range(len(f))]); lab = connected_components(coo_matrix((np.ones(len(E_)), (E_[:, 0], E_[:, 1])), (kk.max() + 1,) * 2), False)[1]; use, cnt = np.unique(lab[E_[:, 0]], return_counts=True); zl = use[np.argmax(cnt)]
CZ = CH.copy(); t = CZ.node_tree; ge = t.nodes.new('ShaderNodeNewGeometry'); sp = t.nodes.new('ShaderNodeSeparateXYZ'); ln = _m(t, 'MULTIPLY_ADD', None, -.45, None); t.links.new(ge.outputs['Position'], sp.inputs[0]); t.links.new(sp.outputs[1], ln.inputs[0]); t.links.new(sp.outputs[0], ln.inputs[2]); CLIP = _m(t, 'GREATER_THAN', ln, 0.); tr = t.nodes.new('ShaderNodeBsdfTransparent'); mi = t.nodes.new('ShaderNodeMixShader'); t.links.new(CLIP.outputs[0], mi.inputs[0]); t.links.new(tr.outputs[0], mi.inputs[1]); t.links.new(t.nodes['Principled BSDF'].outputs[0], mi.inputs[2]); t.links.new(mi.outputs[0], next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0])
ZEN = sub(wd, [f for f in FW if lab[kk[f[0]]] == zl], CZ, None); GROUPS['zen'] = (ZEN, 30.95, 99)
# ---- the state of everything at time t: {object: (location, rotation, scale)}
def state(t):
    S = {}; a = K.wall_a(t); k = K.wall_k(t); R = Euler((-.10 * a, -.20 * a, .06 * a)); star_l = Vector((0, .56, .62 if a > 0 else .62)); home = Vector((0, K.star_y(3.9), 0)); base = Vector((.05, -.05, 0)); q = R.to_matrix(); pos = base.lerp(home - q @ (star_l * k), 1 - a); sy = K.wall_scroll(t)
    if t < 3.95: S[wall] = (pos, R, (k,) * 3); S[scroll] = ((0, sy, 0), (0, 0, 0), (1, 1, 1)); p = pos + q @ (Vector((0, .56 + sy, .62)) * k); S[STAR] = (p, R, (.38 * k,) * 3)
    else:
        z0 = 0.
        x, y, z = K.star_x(t), K.star_y(t), K.star_front(t); s = K.star_s(t); rx, ry, rz = K.star_rx(t), K.star_ry(t), K.star_rz(t)
        if t > 25.0:
            j = K.sm((t - 28.45) / .95); ms_ = K.mark_s(t); mx, my = K.mark_x(t), K.mark_y(t); mr = K.mark_ry(t); mz = .3 * (1 - j); x = K.mix(x, mx + SC[0] * ms_ * math.cos(mr), j); y = K.mix(y, my + SC[1] * ms_, j); z = K.mix(z, -SC[0] * ms_ * math.sin(mr), j); s = K.mix(s, ms_, j); ry += mr * j
        S[STAR] = ((x, y, z), (rx, ry, rz), (max(s, 1e-4),) * 3)
    if 11.4 < t < 16.4:
        o = 1 - K.smo(15.7, 16.25)(t); S[phone] = ((0, -.42, 0), (-.18 * o, K.phone_ry(t), .08 * o), (K.phone_s(t),) * 3)
        for (g, z), f in zip(LAY, K.lift): l = g.location; S[g] = ((l[0], l[1], .10 + (z - .10) * f(t)), (0, 0, 0), (1, 1, 1))
        for i, b in enumerate(BARS): S[b] = (tuple(b.location), (0, 0, 0), (1, K.bars(t, i), 1))
        S[KNOB] = ((-.17 + .34 * K.knob(t), 0, .07), (0, 0, 0), (1, 1, 1))
    if 16.2 < t < 20.6:
        for i, o in enumerate(LET): S[o] = (((-2.45, 2.45)[i] * K.let_x(t), -.58 - 1.05 * K.let_s(t), 0), (0, K.let_ry[i](t), 0), (K.let_s(t), K.let_s(t), K.let_s(t) * K.let_d[i](t)))
    if 20.4 < t < 25.2:
        gr = K.grow(t)
        for i, (g, V, n, st, (x, z)) in enumerate(SCR):
            sc_ = Q * K.out(20.45, 21.2, 3)(t) if i == 1 else Q * (.6 + .4 * K.out(20.45, 21.2, 3)(t)); sc_ = Q * (.55 + .45 * K.out(20.45, 21.2, 3)(t)); S[g] = ((x * (.35 + .65 * K.out(20.45, 21.25, 3)(t)) + (0 if i == 1 else (-7, 0, 7)[i] * gr), -.30 + (.30 * gr if i == 1 else 0), z if i != 1 else z * (1 - gr) - 1.1 * gr), (0, K.scr_ry[i](t) * (1 - gr), 0), ((sc_ * (1 + 5.6 * gr) if i == 1 else sc_),) * 3)
            if st: S[st] = ((0, 0, K.side_front(t)), (.12, K.star_ry(t), 0), (1.1,) * 3)
    if t > 28.4:
        S[mark] = ((K.mark_x(t), K.mark_y(t), 0), (0, K.mark_ry(t), 0), (K.mark_s(t),) * 3)
        for i, o in enumerate(ARC): k = K.arc[i](t); an = (1 - k) * 2.7; r = 1 + 2.4 * (1 - k); q = Matrix.Rotation(an, 3, 'Z') @ Vector((SC[0], SC[1], 0)); S[o] = ((SC[0] - q[0] * r, SC[1] - q[1] * r, 1.2 * (1 - k)), (0, 0, an), (r,) * 3)
        for i, o in enumerate(DASH): k = K.dash[i](t); S[o] = (((1 - k) * 1.0, (1 - k) * 2.0, (1 - k) * 2.5), (0, 0, 0), (1,) * 3)
    if t > 30.9: S[ZEN] = ((-1.256 - 2.9 * (1 - K.zen(t)), .54, 0), (0, 0, 0), (.436,) * 3)
    return S
def still(t):       # things that are set, not blurred
    vis = {n: a <= t < b for n, (g, a, b) in GROUPS.items()}
    for n, (g, a, b) in GROUPS.items():
        for o in kids(g): o.hide_render = not vis[n]
    locked = t >= 29.62
    if vis['mark']:
        for o in ARC: o.hide_render = locked
        WHOLE.hide_render = not locked
        for i, o in enumerate(DASH): o.hide_render = t < K.EV[f'dash{i + 1}'] - .30
    STAR.hide_render = locked or 11.45 <= t < 16.3 or 20.53 <= t < 20.8; STAR.data.materials[0] = WK if t < 5.2 else CH; SW.inputs[0].default_value = K.mix(-1.6, 1.9, K.sm((t - 3.62) / 1.15))
    dk = K.wall_dark(t)
    if t < 4:
        for m in DM: n = m.node_tree.nodes; n['DARK'].inputs[0].default_value = dk; p = n['Principled BSDF'].inputs; p['Specular IOR Level'].default_value = .5 * (1 - dk); p['Emission Strength'].default_value = dk
    KEY.data.energy = K.key_p(t); BGN.inputs[1].default_value = K.env_s(t); MAP.inputs['Rotation'].default_value = (K.env_rx(t), .3 * K.smo(16, 17)(t), K.env_rz(t)); cam.data.dof.aperture_fstop = K.fstop(t); cam.data.dof.use_dof = K.fstop(t) < 20
    if vis['screens']:
        tgt = K.heat_at(t); w = K.win(t)
        for i, (g, V, n, st, _) in enumerate(SCR):
            b, sl, am, fr, spd = K.SCR[n]; vals = [b, sl, am, K.scr_phase(t), fr, spd]; kk_ = w if i == 1 else 0
            if i == 1: vals = [K.mix(p, q, kk_) for p, q in zip(vals, tgt)]
            for k, x in zip(('base', 'slope', 'amp', 'phase', 'freq', 'spread'), vals): V[k].outputs[0].default_value = x
            V['win'].outputs[0].default_value = kk_
    sc.cycles.denoising_prefilter = 'FAST' if t < 3.55 or 11.5 < t < 16.2 else 'ACCURATE'      # fast is clean on matte shots but speckles chrome
    CLIP.inputs[1].default_value = -1.256 + .436 * -2.13 - .45 * .54
    if vis['ribbon']:
        for kb, tt in ((rib.data.shape_keys.key_blocks[0], t - .25 / K.FPS), (KB, t + .25 / K.FPS)): kb.data.foreach_set('co', ribbon_at(tt).ravel())
        rib.data.update()
CUT = [3.95, 11.45, 16.3, 20.58, 29.62]     # hand-overs: never blur across one
VISIBLE = [o for o in bpy.data.objects if o.type in ('MESH', 'FONT')]; from bpy_extras.object_utils import world_to_camera_view as w2c
def border(f):      # only trace the part of the frame that has something in it
    lo, hi_ = np.ones(2), np.zeros(2)
    if f >= 3.7 * K.FPS:
        for fr, sb in ((f - 1, .5), (f, .5), (f, 0.)):
            sc.frame_set(fr, subframe=sb); dg = bpy.context.evaluated_depsgraph_get()
            for o in VISIBLE:
                if o.hide_render: continue
                e = o.evaluated_get(dg); P = np.array([w2c(sc, cam, e.matrix_world @ Vector(c)) for c in e.bound_box])
                if (P[:, 2] < 1).any(): lo[:] = 0; hi_[:] = 1; continue
                lo = np.minimum(lo, P[:, :2].min(0)); hi_ = np.maximum(hi_, P[:, :2].max(0))
        lo = np.clip(lo - .025, 0, 1); hi_ = np.clip(hi_ + .025, 0, 1)
    if f < 3.7 * K.FPS or (hi_ - lo).min() < .02: lo, hi_ = np.zeros(2), np.ones(2)
    r = sc.render; r.use_border = True; r.use_crop_to_border = False; r.border_min_x, r.border_min_y = map(float, lo); r.border_max_x, r.border_max_y = map(float, hi_); return (hi_ - lo).prod()
def pose(f):
    t = f / K.FPS; still(t); h = .5 / K.FPS; ts = [t - h, t, t + h]; ts = [x if not any(min(x, t) < c <= max(x, t) for c in CUT) else t for x in ts]; SS = [state(x) for x in ts]
    for o in SS[1]:
        o.animation_data_clear()
        for S, fr in zip(SS, (f - .5, f, f + .5)):
            l, r, s = S.get(o, SS[1][o]); o.location, o.rotation_euler, o.scale = l, r, s
            for c in ('location', 'rotation_euler', 'scale'): o.keyframe_insert(c, frame=fr)
    if not rib.hide_render:
        sk = rib.data.shape_keys; sk.animation_data_clear()
        for v, fr in ((0, f - .25), (1, f + .25)): KB.value = v; KB.keyframe_insert('value', frame=fr)
    sc.frame_set(f)
if __name__ == '__main__':
    fr = [int(x) for x in sys.argv[4].split(',')] if ',' in sys.argv[4] else range(int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]) if len(sys.argv) > 6 else 1)
    for f in fr:
        p = f'{OUT}/{f:04d}.png'
        if os.path.exists(p): continue
        q = p + '.lock'
        try: os.close(os.open(q, os.O_CREAT | os.O_EXCL))
        except FileExistsError: continue
        t1 = time.time(); pose(f); ar = border(f); t2 = time.time(); shoot(f'{OUT}/tmp{f:04d}.png'); os.replace(f'{OUT}/tmp{f:04d}.png', p); os.remove(q); print(f'{f} {time.time() - t1:.1f}s pose {t2 - t1:.1f} area {ar:.2f}', flush=True)
