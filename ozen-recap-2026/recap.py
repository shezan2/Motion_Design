"""2026 recap: four objects, four worlds. python recap.py OUTDIR TEXDIR FONT.ttf [--list 1,2] [--pct 50] [--samples 20]: storyboard stills. (SHAPES=shapes.npz)"""
import sys, os, math, argparse, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../ozen-typing-dots')); import dots as D
from dots import bpy, S, sc, r, cy, U, P, place, NT, link, mesh, hexc, WHITE, ICE, WARM, cyc, rig, clear, FL
TEX = ''; NAVY, GOLD, COB, CREAM, GREEN, PALE = map(hexc, ('#0A1440', '#C98A3A', '#1E3FD0', '#F4EBDC', '#1C3B34', '#DDE3E8'))
def mat(n, col, rough=.35, metal=0., coat=0., spec=.5): return NT(n).set(Base_Color=col, Roughness=rough, Metallic=metal, Coat_Weight=coat, Coat_Roughness=.03, Specular_IOR_Level=spec).m
def gold(): return mat('gold', (1., .66, .27, 1), .13, 1.)
def chrome(): return mat('chrome', (.93, .935, .945, 1), .02, 1.)
def slab(w, h, rad, depth, bev, m, name='slab'):                         # rounded rectangle with thickness
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH' if depth else 'FRONT'; s = c.splines.new('POLY'); pts = [(sx * (w / 2 - rad) + rad * math.cos(a), sy * (h / 2 - rad) + rad * math.sin(a)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in np.radians(np.linspace(a0, a0 + 90, 20))]; s.points.add(len(pts) - 1); [setattr(p, 'co', (x, y, 0, 1)) for p, (x, y) in zip(s.points, pts)]; s.use_cyclic_u = True; c.extrude = max(0, depth / 2 - bev); c.bevel_depth = bev; c.bevel_resolution = 5; o = link(name, c); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.materials.clear(); me.materials.append(m); o = link(name, me); return o
def picture(file, w, h, glow=1., rough=.08, paper=False):                # an image laid over an object, w x h units
    t = NT('pic'); nt = t.nt; tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Location'].default_value = (.5, .5, 0); mp.inputs['Scale'].default_value = (1 / w, 1 / h, 1); im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.join(TEX, file), check_existing=True); im.extension = 'EXTEND'; nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], im.inputs[0])
    if paper: t.set(Base_Color=im.outputs[0], Roughness=.75)
    else: t.set(Base_Color=(0, 0, 0, 1), Roughness=rough, Specular_IOR_Level=.5, Emission_Color=im.outputs[0], Emission_Strength=glow)
    return t.m
def group(objs, loc, rot=(0, 0, 0), s=1.):
    e = bpy.data.objects.new('grp', None); sc.collection.objects.link(e); [setattr(o, 'parent', e) for o in objs]; e.location, e.rotation_euler, e.scale = loc, tuple(math.radians(a) for a in rot), (s,) * 3; e['rig'] = 1; return e
def phone(file, h=330, glow=.95): w = h * 390 / 844; a = slab(w + 13, h + 13, 30 * h / 330, 17, 4, mat('titan', (.32, .33, .36, 1), .22, 1.)); f = slab(w + 7, h + 7, 27 * h / 330, 1, .4, mat('bezel', (.004, .004, .005, 1), .05), 'bezel'); f.location.z = 8.6; s = slab(w, h, 24 * h / 330, 0, 0, picture(file, w, h, glow), 'screen'); s.location.z = 9.6; return [a, f, s]
def arc(R, rr, a0, a1, m, n=64, k=48):
    u, v = np.radians(np.linspace(a0, a1, n)), np.linspace(0, 2 * math.pi, k, endpoint=False); A, B = np.meshgrid(u, v, indexing='ij'); V = np.stack([(R + rr * np.cos(B)) * np.cos(A), (R + rr * np.cos(B)) * np.sin(A), rr * np.sin(B)], -1).reshape(-1, 3); Nn = np.stack([np.cos(B) * np.cos(A), np.cos(B) * np.sin(A), np.sin(B)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(n - 1), np.arange(k), indexing='ij'); i, j = i.ravel(), j.ravel(); q = lambda a, b: a * k + b % k; F = np.concatenate([np.stack([q(i, j), q(i + 1, j), q(i + 1, j + 1)], 1), np.stack([q(i, j), q(i + 1, j + 1), q(i, j + 1)], 1)]); return link('arc', mesh('arc', V, F, Nn, m))
def buoy(R=70, rr=22):                                                   # ResQFinancing: a lifebuoy, navy with gold bands
    n, g = mat('navy', hexc('#14246E'), .28, 0, 1.), gold(); return [arc(R, rr, 45 + 90 * i + 13, 45 + 90 * i + 77, n) for i in range(4)] + [arc(R, rr + 1.8, 45 + 90 * i - 13, 45 + 90 * i + 13, g) for i in range(4)] + [arc(R + rr + 7, 2.6, 0, 360, mat('rope', hexc('#EFE7D8'), .8), 160, 16)]
def key(m):                                                              # CP Homes: a key whose head is a little house
    pts = [(-46, -34), (46, -34), (46, 22), (0, 62), (-46, 22)]; c = bpy.data.curves.new('house', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'
    for q in (pts, [(x * .62, y * .62 + 2) for x, y in pts]): s = c.splines.new('POLY'); s.points.add(len(q) - 1); [setattr(p, 'co', (x, y, 0, 1)) for p, (x, y) in zip(s.points, q)]; s.use_cyclic_u = True
    c.extrude = 5; c.bevel_depth = 4; c.bevel_resolution = 5; o = link('house', c); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.materials.clear(); me.materials.append(m); h = link('house', me); out = [h]
    for x, y, w, hh in ((0, -108, 17, 148), (18, -164, 30, 14), (15, -140, 24, 12), (0, -42, 34, 12)): b = slab(w, hh, 4, 16, 3, m); b.location = (x, y, 0); out.append(b)
    return out
def football(rad=60):
    import bmesh; g = (1 + 5 ** .5) / 2; A = np.array([v for a in (-1, 1) for b in (-g, g) for v in ((0, a, b), (a, b, 0), (b, 0, a))]); A /= np.linalg.norm(A[0]); fc = []
    for i in range(12):
        for j in range(i + 1, 12):
            for k in range(j + 1, 12):
                if min(A[i] @ A[j], A[j] @ A[k], A[i] @ A[k]) > .4: q = A[i] + A[j] + A[k]; fc.append(q / np.linalg.norm(q))
    C = np.concatenate([A, fc]); w = np.array([.9393] * 12 + [.9150] * 20); me = bpy.data.meshes.new('ball'); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=7, radius=1); bm.to_mesh(me); bm.free(); V = np.array([v.co for v in me.vertices]); d = V @ C.T / w; o = np.sort(d, 1); near = np.argmax(d, 1); gap = o[:, -1] - o[:, -2]; e = np.clip(gap / .045, 0, 1); hgt = 1 - .035 * (1 - np.sqrt(1 - (1 - e) ** 2)); me.vertices.foreach_set('co', (V * hgt[:, None] * rad).astype('f4').ravel()); ca = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); c = np.where((near < 12)[:, None], np.array([[.012, .012, .014, 1]]), np.array([[.86, .87, .88, 1]])) * np.where(e < .16, .35, 1.)[:, None]; c[:, 3] = 1; ca.data.foreach_set('color', c.astype('f4').ravel()); [setattr(f, 'use_smooth', True) for f in me.polygons]
    t = NT('leather'); n = t.nt.nodes.new('ShaderNodeVertexColor'); n.layer_name = 'col'; t.set(Base_Color=n.outputs[0], Roughness=.32, Coat_Weight=.5, Coat_Roughness=.08); me.materials.append(t.m); return [link('ball', me)]
def scale(font, s=1.):                                                   # intelli8: the glass scale, lying in the xy plane
    b = slab(210, 210, 26, 13, 4, mat('glass', (.006, .010, .012, 1), .06, 0, 1.)); pads = [slab(42, 66, 19, 3, 1.2, mat('steel', (.62, .66, .68, 1), .28, 1.)) for _ in range(4)]
    for p, (x, y) in zip(pads, ((-72, 52), (72, 52), (-72, -56), (72, -56))): p.location = (x, y, 6.5)
    t = NT('lcd'); t.set(Base_Color=(0, 0, 0, 1), Emission_Color=(.85, 1., .95, 1), Emission_Strength=1.1); c = bpy.data.curves.new('n', 'FONT'); c.body = '72.4'; c.font = bpy.data.fonts.load(font, check_existing=True); c.size = 40; c.align_x = 'CENTER'; n = link('n', c); bpy.context.view_layer.update(); q = bpy.data.meshes.new_from_object(n.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(n); q.materials.clear(); q.materials.append(t.m); n = link('n', q); n.data.transform(D.Matrix.Translation((0, 40, 7.0))); return [b, n] + pads
def card(file, w, h): a = slab(w + 12, h + 12, 9, 4, 1.4, mat('white', (.93, .94, .95, 1), .4)); p = slab(w, h, 5, 0, 0, picture(file, w, h, .9, .25), 'photo'); p.location.z = 2.6; return [a, p]
def receipt(w=190, h=294):                                               # paper with a torn zigzag end, curling away from the slot
    nx, ny = 97, 120; x = np.linspace(-w / 2, w / 2, nx); V = []; T = []
    for j in range(ny):
        v = j / (ny - 1)
        for i in range(nx): zig = 7 * abs(((i / 8) % 1) * 2 - 1) if j == ny - 1 else 0; yy = v * h + zig; V.append((x[i], yy, 26 * math.sin(v * 2.6) - 34 * v * v)); T.append((x[i], yy))
    F = [t for j in range(ny - 1) for i in range(nx - 1) for a in [j * nx + i] for t in ((a, a + 1, a + nx + 1), (a, a + nx + 1, a + nx))]; m = picture('receipt.png', w, h, paper=True); mp = next(n for n in m.node_tree.nodes if n.type == 'MAPPING'); mp.inputs['Location'].default_value = (.5, 0, 0); mp.inputs['Scale'].default_value = (1 / w, 1 / (h + 7), 1); o = link('paper', mesh('paper', np.array(V), np.array(F), None, m)); [setattr(f, 'use_smooth', True) for f in o.data.polygons]; return [o]
def day(col=.62, k=1.): place(P('top', .2, .35), 100, 48, 1000, 380, 420, WHITE, 8.5 * k); place(P('left', .2), 184, 66, 1000, 120, 520, WHITE, 4. * k, 8); place(P('right', .3), -6, 62, 1000, 90, 460, WARM, 4. * k); S.world(col * k, (1., .97, .92))
def board(i, font):
    clear(); r.use_motion_blur = False; e = 1.; D.FL = {1: -215, 2: -118, 3: -123, 4: -124, 5: -205, 7: -215}.get(i, -92)      # floor height
    if i == 1:
        cyc(COB, .45); group(buoy(), (-92, 92, 10), (12, 26, 8), .84); group(key(gold()), (104, 118, 0), (8, -24, -24), .74); group(football(), (-88, -84, 40), (20, 30, 10), 1.02); group(scale(font), (92, -78, 20), (-38, -18, 10), .70); day(.35); rig(1100, 440, 4, 0, (0, 12, 0), 890)
    if i == 2:
        cyc(NAVY, .4); group(buoy(104, 30), (0, -52, 0), (-68, 0, 14), 1.08); group(phone('resq.png', 330), (0, 40, 0), (-4, -16, 3)); place(P('top', .15, .35), 118, 60, 1000, 220, 360, (1., .80, .5), 11.); place(P('left', .2), 188, 40, 1000, 60, 520, (1., .62, .25), 9., 8); place(P('right', .3), -8, 50, 1000, 60, 460, (.45, .6, 1.), 8.); S.world(.20, (.6, .7, 1.)); rig(900, 462, 8, 0, (0, 28, 0), 910)
    if i == 3:
        cyc(CREAM, .5); group(phone('cp.png', 318), (52, 46, -30), (0, -20, 3)); group(key(gold()), (-108, 62, 60), (6, 28, 14), 1.04); day(); rig(900, 455, 7, 0, (-6, 36, 0), 910)
    if i == 4:
        cyc(PALE, .5); group(phone('out.png', 318), (-62, 40, -40), (0, 20, -4)); group(football(72), (88, -52, 70), (25, 10, 30)); group(card('p3c.png', 96, 133), (112, 118, 0), (4, -22, 7), 1.); day(.6); rig(900, 455, 6, 0, (6, 32, 0), 910)
    if i == 5:
        cyc(hexc('#0B0D0C'), .35); group(card('p2c.png', 230, 166), (0, 86, 0), (0, 0, -3)); group(card('p1c.png', 190, 137), (-84, -74, 50), (0, 14, 5)); group(card('p3c.png', 122, 169), (112, -66, 66), (0, -14, -6)); place(P('flash', .02), 80, 28, 900, 120, 90, WHITE, 60.); place(P('g1', .2), 186, 30, 1000, 70, 520, hexc('#8CFF7A')[:3], 14.); place(P('g2', .2), -6, 30, 1000, 70, 520, hexc('#8CFF7A')[:3], 10.); S.world(.10); rig(900, 455, 5, 0, (0, 10, 0), 890)
    if i == 6:
        cyc(GREEN, .4); a = slab(338, 193, 12, 12, 4, mat('titan', (.2, .21, .22, 1), .25, 1.)); p = slab(326, 181, 6, 0, 0, picture('film.png', 326, 181.5, 1.), 'photo'); p.location.z = 6.6; group([a, p], (0, 96, -40), (-3, 0, 0)); group(scale(font), (0, -76, 50), (-84, 0, 0), 1.02); place(P('top', .15, .35), 110, 62, 1000, 260, 340, (.8, 1., .93), 9.); place(P('left', .2), 188, 40, 1000, 60, 520, (1., .45, .2), 8., 8); place(P('right', .3), -8, 40, 1000, 60, 460, (.25, .85, 1.), 9.); S.world(.22, (.75, 1., .9)); rig(900, 440, 14, -10, (0, 36, 0), 910)
    if i == 7:
        cyc(COB, .4); o = S.puff(chrome(), 1.15, None, (), 1.6); group([o], (0, 6, 0), (0, -14, 0), .78); [group(g, p, q, k) for g, p, q, k in ((buoy(), (-176, 128, -60), (30, 40, 0), .5), (key(gold()), (182, 140, -60), (0, -20, -40), .46), (football(), (-178, -118, 60), (0, 0, 20), .52), (scale(font), (182, -104, 40), (-50, -20, 20), .36))]; day(.55, 1.05); rig(1100, 470, 5, 0, (0, 0, 0), 900)
    if i == 8:
        cyc(PALE, .5); b = slab(290, 86, 22, 130, 12, mat('printer', hexc('#1C1E24'), .38, 0, .4)); group([b], (0, -96, 0)); sl = slab(222, 9, 4, 4, 1, mat('slot', (0, 0, 0, 1), .6)); group([sl], (0, -52.6, 6), (-90, 0, 0)); group(receipt(), (0, -56, 6), (-6, 0, 0)); ic = slab(84, 84, 20, 22, 6, mat('blue', hexc('#2A3BF0'), .2, 0, 1.)); group([ic], (150, 26, 60), (0, -26, 10)); day(.62); rig(900, 440, 9, 10, (12, 44, 0), 890)
    sc.frame_set(0); return e
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); A = ap.add_argument; A('out'); A('tex'); A('font'); A('--list', default='1,2,3,4,5,6,7,8'); A('--pct', type=int, default=50); A('--samples', type=int, default=20); a = ap.parse_args(); TEX = a.tex; os.makedirs(a.out, exist_ok=True)
    for i in map(int, a.list.split(',')): S.shoot(f'{a.out}/{i}.png', board(i, a.font), a.samples, a.pct); print('BOARD', i, flush=True)
