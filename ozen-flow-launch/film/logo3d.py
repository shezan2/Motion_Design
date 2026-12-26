"""The Ö as a real 3D object: builds the scene, animates light and camera per shot, renders frames with Cycles.

  python logo3d.py --shot macro --aspect 16x9 --out frames/ --frames 0-119 [--still 60] [--samples 48] [--scale 100] [--gpu]
"""
import argparse, json, math, os, re, sys
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
SHOTS = {'macro': 120, 'core': 90, 'reveal': 75}     # length in frames


def clamp(x): return max(0., min(1., x))
def mix(a, b, k): return a + (b - a) * k
def io(x): x = clamp(x); return x * x * (3 - 2 * x)
def out(x): x = clamp(x); return 1 - 2 ** (-10 * x) if x < 1 else 1.


def svg_curve(name, d, cx, cy, s, depth, bevel):
    """An SVG path of M/L/C/Z in absolute coordinates becomes a bevelled, extruded curve object, centred on (cx, cy)."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
    cu.extrude = depth; cu.bevel_depth = bevel; cu.bevel_resolution = 7; cu.resolution_u = 5; cu.offset = -bevel
    P = lambda x, y: Vector(((x - cx) * s, (cy - y) * s, 0))
    for sub in d.split('Z'):
        if not sub.strip(): continue
        tok = re.findall(r'([MLC])([^MLC]*)', sub); pts = []; cur = None
        for c, a in tok:
            n = [float(v) for v in a.split()]
            if c == 'M': cur = P(*n); pts = [[cur, None, None]]          # [co, handle_left, handle_right]
            elif c == 'L':
                q = P(*n)
                if (q - cur).length < 1e-5: continue
                pts[-1][2] = cur.lerp(q, 1 / 3); pts.append([q, q.lerp(cur, 1 / 3), None]); cur = q
            else:
                a1, a2, q = P(*n[:2]), P(*n[2:4]), P(*n[4:]); pts[-1][2] = a1; pts.append([q, a2, None]); cur = q
        if (pts[-1][0] - pts[0][0]).length < 1e-4: pts[0][1] = pts.pop()[1]
        else: a, b = pts[-1][0], pts[0][0]; pts[-1][2] = a.lerp(b, 1 / 3); pts[0][1] = b.lerp(a, 1 / 3)
        sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1); sp.use_cyclic_u = True
        for bp, (co, hl, hr) in zip(sp.bezier_points, pts):
            bp.handle_left_type = bp.handle_right_type = 'FREE'; bp.co = co; bp.handle_left = hl or co; bp.handle_right = hr or co
    ob = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(ob); return ob


def metal(name, base, rough, aniso=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; nt = m.node_tree
    b.inputs['Base Color'].default_value = (*base, 1); b.inputs['Metallic'].default_value = 1; b.inputs['Roughness'].default_value = rough
    # a whisper of machining texture so the light breaks up like it does on real metal
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 220; n.inputs['Detail'].default_value = 3
    bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .035; bu.inputs['Distance'].default_value = .002
    tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
    nt.links.new(n.outputs[0], bu.inputs['Height']); nt.links.new(bu.outputs['Normal'], b.inputs['Normal'])
    return m


def area(name, size, sizey, col, power):
    l = bpy.data.lights.new(name, 'AREA'); l.shape = 'RECTANGLE'; l.size = size; l.size_y = sizey; l.color = col; l.energy = power
    o = bpy.data.objects.new(name, l); bpy.context.collection.objects.link(o); return o


def aim(o, at): o.rotation_euler = (Vector(at) - o.location).to_track_quat('-Z', 'Y').to_euler()


def build(portrait, scale, samples, gpu):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    L = json.loads(re.sub(r'^.*?const LOGO=\{O:"(.*?)",\s*ZEN:"(.*?)"\};\s*$', r'{"O":"\1","ZEN":"\2"}', open(os.path.join(HERE, '../storyboard/logo.js')).read(), flags=re.S))
    s = 1 / 100                                                        # icon units -> metres; O is about 3.8 across
    o = svg_curve('O', L['O'], 250, 268, s, .16, .055); o.data.materials.append(metal('Dark', (.055, .06, .075), .27))
    D = 'M228 82L298 82L275 104.3L205 104.3Z'
    dashes = [svg_curve(f'dash{i}', D.replace('228', str(228 + 120.7 * i)).replace('298', str(298 + 120.7 * i)).replace('275', str(275 + 120.7 * i)).replace('205', str(205 + 120.7 * i)), 250, 268, s, .16, .03) for i in (0, 1)]
    for d in dashes: d.data.materials.append(o.data.materials[0])
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); bpy.context.collection.objects.link(cam); sc.camera = cam
    cam.data.sensor_width = 36; cam.data.sensor_fit = 'HORIZONTAL'; cam.data.dof.use_dof = True
    r = sc.render; r.engine = 'CYCLES'; r.fps = FPS; r.resolution_x, r.resolution_y = (1080, 1920) if portrait else (1920, 1080); r.resolution_percentage = scale
    c = sc.cycles; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = 4; c.glossy_bounces = 3; c.diffuse_bounces = 1; c.caustics_reflective = False; c.sample_clamp_indirect = 4
    r.use_motion_blur = True; r.motion_blur_shutter = .5; r.use_persistent_data = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    if gpu:
        p = bpy.context.preferences.addons['cycles'].preferences
        for k in ('OPTIX', 'CUDA'):
            try: p.compute_device_type = k; p.get_devices(); break
            except TypeError: pass
        for d in p.devices: d.use = True
        c.device = 'GPU'
    return sc, o, dashes, cam


def key(o, f, **kw):
    for k, v in kw.items(): setattr(o, k, v); o.keyframe_insert(k, frame=f)


BLUE, ICE, WARM, GOLD = (.10, .22, 1.), (.62, .76, 1.), (1., .43, .12), (1., .72, .38)


def stage(shot, portrait, o, dashes, cam):
    """Keys every frame directly, so the motion is exactly the curve written here."""
    n = SHOTS[shot]; q = 1.0 if not portrait else 1.0
    if shot == 'macro':                                                 # the light runs along one enormous curved edge
        cam.data.lens = 58 if not portrait else 42; cam.data.dof.aperture_fstop = .35
        a, b = area('key', .5, 2.6, ICE, 0), area('fill', 3, 3, BLUE, 0)
        for f in range(-1, n + 2):
            u = f / n; e = u
            th = mix(2.25, 4.0, e); edge = Vector((1.95 * math.cos(th), 1.5 * math.sin(th), 0))
            pos = Vector((mix(-1.15, -1.55, e), mix(-1.25, -.75, e), mix(2.35, 2.75, e))); tgt = Vector((mix(-1.02, -.62, e), mix(.42, .3, e), 0))
            if portrait: pos.z += .9; tgt += Vector((.05, -.25, 0))
            key(cam, f, location=pos); aim(cam, tgt); cam.keyframe_insert('rotation_euler', frame=f)
            cam.data.dof.focus_distance = (pos - Vector((-1.35, .4, .2))).length; cam.data.dof.keyframe_insert('focus_distance', frame=f)
            env = io(u / .22) * (1 - io((u - .9) / .1))
            key(a, f, location=edge * 1.75 + Vector((0, 0, .9))); aim(a, edge * .7); a.keyframe_insert('rotation_euler', frame=f); key(a.data, f, energy=95 * env)
            key(b, f, location=edge * .3 + Vector((.8, 1.2, 3.2))); aim(b, edge * .8); b.keyframe_insert('rotation_euler', frame=f); key(b.data, f, energy=70 * env)
    if shot == 'core':                                                  # over the star, blue turning to sunrise
        cam.data.lens = 50 if not portrait else 40; cam.data.dof.aperture_fstop = .5
        a, b, d = area('key', .35, 3.4, GOLD, 0), area('fill', 3, 3, BLUE, 0), area('sun', 1.6, 1.6, WARM, 0)
        for f in range(-1, n + 2):
            u = f / n; e = u
            pos = Vector((mix(.5, .12, e), mix(-2.3, -1.65, e), mix(3.0, 2.7, e)));  tgt = Vector((0, mix(-.12, -.16, e), 0))
            if portrait: pos *= 1.32; tgt.y -= .35
            key(cam, f, location=pos); aim(cam, tgt); cam.keyframe_insert('rotation_euler', frame=f)
            cam.data.dof.focus_distance = (pos - Vector((0, 0, .2))).length; cam.data.dof.keyframe_insert('focus_distance', frame=f)
            env = io(u / .2) * (1 - io((u - .88) / .12)); x = mix(-2.6, 2.3, io(u * .92 + .04))
            key(a, f, location=(x, 2.3, 1.5)); aim(a, (x * .3, 0, .1)); a.keyframe_insert('rotation_euler', frame=f); key(a.data, f, energy=150 * env * mix(.6, 1, u), color=[mix(p, r, io(u * 1.5)) for p, r in zip(ICE, GOLD)])
            key(b, f, location=(-2.6, 1.5, 3)); aim(b, (-.8, 0, 0)); b.keyframe_insert('rotation_euler', frame=f); key(b.data, f, energy=70 * env * (1 - .75 * io(u * 1.2)))
            key(d, f, location=(x * .7 + .5, 1.8, 2.6)); aim(d, (.2, 0, 0)); d.keyframe_insert('rotation_euler', frame=f); key(d.data, f, energy=150 * env * io(u * 1.3))


def main():
    p = argparse.ArgumentParser(); p.add_argument('--shot', required=True, choices=SHOTS); p.add_argument('--aspect', default='16x9'); p.add_argument('--out', required=True)
    p.add_argument('--frames'); p.add_argument('--still', type=int, nargs='*'); p.add_argument('--samples', type=int, default=48); p.add_argument('--scale', type=int, default=100); p.add_argument('--gpu', action='store_true')
    a = p.parse_args(); portrait = a.aspect == '9x16'
    sc, o, dashes, cam = build(portrait, a.scale, a.samples, a.gpu); stage(a.shot, portrait, o, dashes, cam)
    lo, hi = map(int, a.frames.split('-')) if a.frames else (0, SHOTS[a.shot] - 1)
    for f in (a.still if a.still else range(lo, hi + 1)):
        path = os.path.join(a.out, f'{a.shot}_{a.aspect}_{f:04d}.png')
        if os.path.exists(path) and not a.still: continue               # resumable
        sc.frame_set(f); sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_depth = '16' if not a.still else '8'; sc.render.filepath = path; bpy.ops.render.render(write_still=True)


if __name__ == '__main__': main()
