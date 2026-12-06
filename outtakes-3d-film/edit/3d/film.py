"""Outtakes, "The game happens once" (v2, Nike-style cut). Every shot of the film, built and rendered in Blender (Cycles).

Each shot in ../timeline.json is its own small 3D scene, built fresh and rendered over its frame range. Frames are written
with global numbers (f_0000.png ... f_0899.png), so shots can be rendered, re-rendered or resumed independently.

  python film.py -- --format portrait --out DIR [--frames A-B] [--shots S01,S07] [--scale 0.5] [--samples 16]
  python film.py -- --format portrait --out DIR --still 10,300,880 --scale 0.33 --samples 6
"""
import argparse
import json
import math
import os
import random
import sys

import bpy
from mathutils import Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
TL = json.load(open(os.path.join(HERE, "..", "timeline.json")))
PLATES = os.path.join(HERE, "plates")
PRINTS = os.path.join(HERE, "prints")
FONT_PATH = os.path.join(HERE, "..", "brand", "fonts", "BarlowCondensed-BlackItalic.ttf")
BADGE_PATH = os.path.join(HERE, "..", "brand", "logo", "badge_2048.png")


def s2l(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hexl(h):
    return tuple(s2l(int(h[i:i + 2], 16)) for i in (1, 3, 5))


GREEN = hexl("#94FF83")       # site accent
BADGE_GREEN = hexl("#AFFC92")  # badge disc

# ------------------------------------------------------------------------------------------------ args
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--format", default="portrait")
ap.add_argument("--out", required=True)
ap.add_argument("--frames", default=None)
ap.add_argument("--shots", default=None)
ap.add_argument("--still", default=None)
ap.add_argument("--scale", type=float, default=1.0)
ap.add_argument("--samples", type=int, default=16)
ap.add_argument("--gpu", action="store_true", help="render on the GPU (OptiX, CUDA, HIP, Metal or oneAPI, whichever is present)")
A = ap.parse_args(argv)
P = A.format == "portrait"
W, H = (1080, 1920) if P else (1920, 1080)
ASPECT = W / H


# ------------------------------------------------------------------------------------------------ eases
def clamp01(x):
    return 0.0 if x < 0 else 1.0 if x > 1 else x


def ramp(t, a, b):
    return clamp01((t - a) / float(b - a))


def lerp(a, b, u):
    return a + (b - a) * u


def vlerp(a, b, u):
    return Vector(a).lerp(Vector(b), u)


def out_expo(u):
    u = clamp01(u)
    return 1.0 if u >= 1 else (1 - 2 ** (-10 * u)) / (1 - 2 ** -10)


def in_expo(u):
    u = clamp01(u)
    return 0.0 if u <= 0 else (2 ** (10 * (u - 1)) - 2 ** -10) / (1 - 2 ** -10)


def out_cubic(u):
    u = clamp01(u)
    return 1 - (1 - u) ** 3


def in_cubic(u):
    return clamp01(u) ** 3


def io_cubic(u):
    u = clamp01(u)
    return 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2


def io_sine(u):
    return 0.5 - 0.5 * math.cos(math.pi * clamp01(u))


def back_out(u, s=1.0):
    u = clamp01(u)
    c3 = s + 1
    return 1 + c3 * (u - 1) ** 3 + s * (u - 1) ** 2


def bez(p1x, p1y, p2x, p2y):
    def f(u):
        u = clamp01(u)
        lo, hi = 0.0, 1.0
        for _ in range(28):
            s = (lo + hi) / 2
            x = 3 * (1 - s) ** 2 * s * p1x + 3 * (1 - s) * s ** 2 * p2x + s ** 3
            lo, hi = (s, hi) if x < u else (lo, s)
        s = (lo + hi) / 2
        return 3 * (1 - s) ** 2 * s * p1y + 3 * (1 - s) * s ** 2 * p2y + s ** 3
    return f


# ------------------------------------------------------------------------------------------------ scene basics
SC = None


def use_gpu():
    """Enable the first GPU backend this machine has (factory settings are reloaded per shot, so this runs each time)."""
    cp = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
        try:
            cp.compute_device_type = kind
            cp.get_devices()
        except Exception:
            continue
        devs = [d for d in cp.devices if d.type == kind]
        if devs:
            for d in cp.devices:
                d.use = d.type == kind
            if not GPU_SAID:
                print("GPU:", kind, ", ".join(d.name for d in devs), flush=True)
                GPU_SAID.append(1)
            return True
    print("GPU: none found, rendering on the CPU", flush=True)
    return False


GPU_SAID = []


def new_scene():
    global SC
    bpy.ops.wm.read_factory_settings(use_empty=True)
    FONT.clear(); _PAPER.clear(); IMGS.clear(); SIDE.clear()
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    sc = bpy.context.scene
    SC = sc
    sc.render.engine = "CYCLES"
    cy = sc.cycles
    cy.device = "GPU" if A.gpu and use_gpu() else "CPU"
    cy.samples = A.samples
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.035
    cy.adaptive_min_samples = min(4, A.samples)
    cy.use_denoising = True
    cy.denoiser = "OPENIMAGEDENOISE"
    try:
        cy.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    except Exception:
        pass
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces = 4, 2, 2
    cy.transmission_bounces, cy.volume_bounces, cy.transparent_max_bounces = 0, 0, 8
    cy.caustics_reflective = cy.caustics_refractive = False
    cy.blur_glossy = 1.0
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.resolution_percentage = int(round(A.scale * 100))
    sc.render.fps = TL["fps"]
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5
    for owner in (sc.render, sc.cycles):
        if hasattr(owner, "motion_blur_position"):
            owner.motion_blur_position = "START"
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.color_depth = "16"
    w = bpy.data.worlds.new("W")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.0016, 0.0022, 0.0026, 1)
    bg.inputs[1].default_value = 1.0
    sc.world = w
    return sc


def link(ob):
    SC.collection.objects.link(ob)
    return ob


def empty(name, parent=None, loc=(0, 0, 0)):
    e = link(bpy.data.objects.new(name, None))
    e.parent = parent
    e.location = loc
    return e


def make_cam(lens=35, name="Cam"):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_fit = "AUTO"
    cd.sensor_width = 36
    cd.clip_start = 0.01
    cd.clip_end = 600
    co = link(bpy.data.objects.new(name, cd))
    co.rotation_mode = "QUATERNION"
    SC.camera = co
    return co


def vis_wh(lens, d):
    """Visible width/height of the frame at distance d (sensor fit AUTO: 36 mm on the long side)."""
    long_ = d * 36.0 / lens
    return (long_ * ASPECT, long_) if P else (long_, long_ / ASPECT)


def look_q(pos, tgt, roll_deg=0.0):
    q = (Vector(tgt) - Vector(pos)).to_track_quat("-Z", "Y")
    if roll_deg:
        q = q @ Quaternion((0, 0, 1), math.radians(roll_deg))
    return q


def frames_of(f0, f1, step=0.5):
    out, t = [], float(f0)
    while t <= f1 + 1e-6:
        out.append(t)
        t += step
    return out


def bake(ob, fn, f0, f1, step=0.5):
    """fn(t) -> dict(prop -> value). Keys every half frame (motion blur samples [f, f+0.5])."""
    prevq = None
    for t in frames_of(f0, f1, step):
        d = fn(t)
        for k, v in d.items():
            if k == "rotation_quaternion":
                q = Quaternion(v)
                if prevq is not None and q.dot(prevq) < 0:
                    q.negate()
                prevq = q.copy()
                ob.rotation_quaternion = q
            elif k.startswith("["):
                ob[k[2:-2]] = v
            else:
                setattr(ob, k, v)
            ob.keyframe_insert(k, frame=t)


def bake_val(owner, path, fn, f0, f1, step=0.5):
    for t in frames_of(f0, f1, step):
        setattr(owner, path, fn(t))
        owner.keyframe_insert(path, frame=t)


def bake_socket(sock, fn, f0, f1, step=0.5, constant=False):
    for t in frames_of(f0, f1, step):
        sock.default_value = fn(t)
        sock.keyframe_insert("default_value", frame=t)


def vis(ob, on=None, off=None):
    """Render-visible from frame `on` (inclusive) until `off` (exclusive)."""
    ob.hide_render = on is not None
    ob.keyframe_insert("hide_render", frame=-100)
    if on is not None:
        ob.hide_render = False
        ob.keyframe_insert("hide_render", frame=on)
    if off is not None:
        ob.hide_render = True
        ob.keyframe_insert("hide_render", frame=off)


# ------------------------------------------------------------------------------------------------ materials
IMGS = {}


def img(path):
    if path not in IMGS:
        im = bpy.data.images.load(path, check_existing=True)
        IMGS[path] = im
    return IMGS[path]


def nodes_of(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    return nt, out


def bright_attr(nt):
    a = nt.nodes.new("ShaderNodeAttribute")
    a.attribute_type = "OBJECT"
    a.attribute_name = "bright"
    return a.outputs["Fac"]


def mat_plate(path, name=None):
    """Full-bleed photo: pure emission, brightness from the object's 'bright' property (exact photo colour at 1.0)."""
    m = bpy.data.materials.new(name or ("plate_" + os.path.basename(path)))
    nt, out = nodes_of(m)
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = img(path)
    tx.interpolation = "Cubic"
    tx.extension = "EXTEND"
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(tx.outputs["Color"], em.inputs["Color"])
    nt.links.new(bright_attr(nt), em.inputs["Strength"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def mat_print(path, name=None, gloss=0.45):
    """Print face: the photo as emission (brightness from 'bright') over a glossy coated paper that catches the lights."""
    m = bpy.data.materials.new(name or ("print_" + os.path.basename(path)))
    nt, out = nodes_of(m)
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = img(path)
    tx.interpolation = "Cubic"
    tx.extension = "EXTEND"
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(tx.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.42
    p.inputs["Coat Weight"].default_value = gloss
    p.inputs["Coat Roughness"].default_value = 0.12
    nt.links.new(tx.outputs["Color"], p.inputs["Emission Color"])
    nt.links.new(bright_attr(nt), p.inputs["Emission Strength"])
    nt.links.new(p.outputs[0], out.inputs["Surface"])
    return m


def mat_principled(name, rgb, rough=0.5, metal=0.0, emit=0.0, emit_rgb=None, coat=0.0, spec=0.5):
    m = bpy.data.materials.new(name)
    nt, out = nodes_of(m)
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    p.inputs["Base Color"].default_value = (*rgb, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    p.inputs["Specular IOR Level"].default_value = spec
    p.inputs["Coat Weight"].default_value = coat
    p.inputs["Coat Roughness"].default_value = 0.1
    if emit:
        p.inputs["Emission Color"].default_value = (*(emit_rgb or rgb), 1)
        p.inputs["Emission Strength"].default_value = emit
    nt.links.new(p.outputs[0], out.inputs["Surface"])
    return m


def mat_type(name="type", emit=0.3):
    """White display type: lit face with a soft self-glow, kept below clipping so edges stay crisp under bloom."""
    return mat_principled(name, (0.78, 0.79, 0.8), rough=0.4, emit=emit, emit_rgb=(1, 1, 1), coat=0.25)


def mat_green(name="green", emit=0.9, rgb=GREEN):
    return mat_principled(name, rgb, rough=0.3, emit=emit, emit_rgb=rgb, coat=0.5)


def mat_emit(name, rgb, strength):
    m = bpy.data.materials.new(name)
    nt, out = nodes_of(m)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m, em.inputs["Strength"]


def mat_glow(rgb, name="glow"):
    """Radial emission falloff (object coords -1..1), strength from the object's 'alpha' property."""
    m = bpy.data.materials.new(name)
    nt, out = nodes_of(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    gr = nt.nodes.new("ShaderNodeTexGradient")
    gr.gradient_type = "SPHERICAL"
    nt.links.new(tc.outputs["Object"], gr.inputs["Vector"])
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 2.2
    nt.links.new(gr.outputs["Fac"], pw.inputs[0])
    a = nt.nodes.new("ShaderNodeAttribute")
    a.attribute_type = "OBJECT"
    a.attribute_name = "alpha"
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(pw.outputs[0], mul.inputs[0])
    nt.links.new(a.outputs["Fac"], mul.inputs[1])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1)
    nt.links.new(mul.outputs[0], em.inputs["Strength"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(tr.outputs[0], add.inputs[0])
    nt.links.new(em.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs["Surface"])
    return m


def mat_shade(name="shade", alpha=0.6):
    """Soft dark ellipse behind type (never a box): black emission over transparency, radial falloff."""
    m = bpy.data.materials.new(name)
    nt, out = nodes_of(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (0, 0, 0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    gr = nt.nodes.new("ShaderNodeTexGradient")
    gr.gradient_type = "SPHERICAL"
    nt.links.new(mp.outputs[0], gr.inputs["Vector"])
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 0.8
    nt.links.new(gr.outputs["Fac"], pw.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(pw.outputs[0], mul.inputs[0])
    a = nt.nodes.new("ShaderNodeAttribute")
    a.attribute_type = "OBJECT"
    a.attribute_name = "alpha"
    nt.links.new(a.outputs["Fac"], mul.inputs[1])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.002, 0.003, 0.004, 1)
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mul.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


# ------------------------------------------------------------------------------------------------ meshes
def plane_obj(name, w, h, mat, uv=(0, 0, 1, 1)):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)])
    u0, v0, u1, v1 = uv
    lay = me.uv_layers.new()
    for li, (u, v) in zip(range(4), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
        lay.data[li].uv = (u, v)
    me.materials.append(mat)
    ob = link(bpy.data.objects.new(name, me))
    ob["bright"] = 1.0
    return ob


def cover_uv(path, plane_aspect):
    iw, ih = img(path).size
    ia = iw / ih
    if ia > plane_aspect:
        k = plane_aspect / ia
        return (0.5 - k / 2, 0, 0.5 + k / 2, 1)
    k = ia / plane_aspect
    return (0, 0.5 - k / 2, 1, 0.5 + k / 2)


def plate_obj(name, path, w, h):
    return plane_obj(name, w, h, mat_plate(path), cover_uv(path, w / h))


def img_aspect(path):
    iw, ih = img(path).size
    return iw / ih


def card_obj(name, path, w, h, t, face_mat=None, paper=None):
    """A physical print: front face carries the photo (UV 0..1), sides and back are paper."""
    me = bpy.data.meshes.new(name)
    x, y, z = w / 2, h / 2, t / 2
    v = [(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z), (-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z)]
    f = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    me.from_pydata(v, [], f)
    lay = me.uv_layers.new()
    for poly in me.polygons:
        for li in poly.loop_indices:
            vv = me.vertices[me.loops[li].vertex_index].co
            lay.data[li].uv = (vv.x / w + 0.5, vv.y / h + 0.5)
        poly.material_index = 0 if poly.index == 0 else 1
    me.materials.append(face_mat or mat_print(path))
    me.materials.append(paper or PAPER())
    ob = link(bpy.data.objects.new(name, me))
    ob["bright"] = 1.0
    return ob


_PAPER = {}


def PAPER():
    if "m" not in _PAPER:
        _PAPER["m"] = mat_principled("paper", (0.62, 0.62, 0.6), rough=0.55, emit=0.12, emit_rgb=(0.9, 0.9, 0.88))
    return _PAPER["m"]


def fit_card(path, box_w, box_h):
    a = img_aspect(path)
    return (box_w, box_w / a) if a > box_w / box_h else (box_h * a, box_h)


def disc_light(name, loc, rot, size, energy, rgb=(1, 1, 1), kind="AREA", spot=None):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = rgb
    if kind == "AREA":
        ld.shape = "DISK"
        ld.size = size
    elif kind == "SPOT":
        ld.spot_size = math.radians(spot or 40)
        ld.shadow_soft_size = size
    else:
        ld.shadow_soft_size = size
    ob = link(bpy.data.objects.new(name, ld))
    ob.location = loc
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = rot if isinstance(rot, Quaternion) else look_q(loc, rot)
    return ob


# ------------------------------------------------------------------------------------------------ type
FONT = {}


def font():
    if "f" not in FONT:
        FONT["f"] = bpy.data.fonts.load(FONT_PATH, check_existing=True)
    return FONT["f"]


def text_mesh(body, extrude=0.07, bevel=0.012):
    cu = bpy.data.curves.new("tmp", "FONT")
    cu.body = body
    cu.font = font()
    cu.size = 1.0
    cu.extrude = extrude
    cu.bevel_depth = bevel
    cu.offset = -bevel          # bevel rounds the edge inward: glyphs keep the font's true weight and open counters
    cu.space_character = 1.05   # a little tracking so the Black weight's letters don't merge
    cu.bevel_resolution = 2
    cu.resolution_u = 5
    cu.align_x = "LEFT"
    ob = link(bpy.data.objects.new("tmp", cu))
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    bpy.data.curves.remove(cu)
    return me


def islands(me):
    parent = list(range(len(me.vertices)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    seen = {}
    for v in me.vertices:   # caps and sides are separate pieces with coincident vertices: weld by position
        k = (round(v.co.x, 4), round(v.co.y, 4), round(v.co.z, 4))
        if k in seen:
            ra, rb = find(seen[k]), find(v.index)
            if ra != rb:
                parent[rb] = ra
        else:
            seen[k] = v.index
    for p in me.polygons:
        r = find(p.vertices[0])
        for v in p.vertices[1:]:
            rv = find(v)
            if rv != r:
                parent[rv] = r
    groups = {}
    for p in me.polygons:
        groups.setdefault(find(p.vertices[0]), []).append(p.index)
    return list(groups.values())


def smooth(me):
    try:
        me.set_sharp_from_angle(angle=math.radians(35))
    except Exception:
        pass
    try:
        me.shade_smooth()
    except Exception:
        for p in me.polygons:
            p.use_smooth = True


SIDE = {}


def side_mat():
    if "m" not in SIDE:
        SIDE["m"] = mat_principled("type_side", (0.06, 0.065, 0.075), rough=0.5, coat=0.2)
    return SIDE["m"]


class Line:
    """A line of display type split into glyph objects (exact kerning from the font), centred on the cap box.

    Glyph meshes are in line space: x right, y up, front face toward +z. Object origin = glyph centre."""

    def __init__(self, text, scale, mat, name="line", extrude=0.11, bevel=0.0065, mats=None, mat_from=None):
        me = text_mesh(text, extrude, bevel)
        xs = [v.co.x for v in me.vertices]
        ys = [v.co.y for v in me.vertices]
        zs = [v.co.z for v in me.vertices]
        self.x0, self.x1 = min(xs), max(xs)
        self.y0, self.y1 = min(ys), max(ys)
        cx, cy, cz = (self.x0 + self.x1) / 2, (self.y0 + self.y1) / 2, (min(zs) + max(zs)) / 2
        self.w = (self.x1 - self.x0) * scale
        self.h = (self.y1 - self.y0) * scale
        self.glyphs = []
        chars = [c for c in text if c != " "]
        groups = islands(me)
        groups.sort(key=lambda g: sum(me.vertices[me.polygons[g[0]].vertices[0]].co.x for _ in [0]))
        # sort by island x-centre
        def gx(g):
            vs = {v for pi in g for v in me.polygons[pi].vertices}
            return sum(me.vertices[v].co.x for v in vs) / len(vs)
        groups.sort(key=gx)
        if len(groups) != len(chars):
            chars = ["?"] * len(groups)
        for gi, g in enumerate(groups):
            vs = sorted({v for pi in g for v in me.polygons[pi].vertices})
            remap = {v: i for i, v in enumerate(vs)}
            co = [((me.vertices[v].co.x - cx) * scale, (me.vertices[v].co.y - cy) * scale, (me.vertices[v].co.z - cz) * scale) for v in vs]
            gxc = (min(c[0] for c in co) + max(c[0] for c in co)) / 2
            gyc = (min(c[1] for c in co) + max(c[1] for c in co)) / 2
            co = [(c[0] - gxc, c[1] - gyc, c[2]) for c in co]
            faces = [[remap[v] for v in me.polygons[pi].vertices] for pi in g]
            gm = bpy.data.meshes.new(f"{name}_{gi}")
            gm.from_pydata(co, [], faces)
            smooth(gm)
            m = (mats or {}).get(chars[gi], mat)
            if mat_from and gi >= mat_from[0] and chars[gi] != ".":
                m = mat_from[1]
            gm.materials.append(m)
            if chars[gi] != ".":
                # dark extrusion walls: the letter fronts read as clean shapes from any angle instead of merging with lit sides
                gm.materials.append(side_mat())
                gm.update()
                for poly in gm.polygons:
                    if abs(poly.normal.z) < 0.6:
                        poly.material_index = 1
            ob = link(bpy.data.objects.new(f"{name}_{gi}_{chars[gi]}", gm))
            ob["rest"] = (gxc, gyc, 0.0)
            ob["char"] = chars[gi]
            ob.location = (gxc, gyc, 0)
            ob.rotation_mode = "XYZ"
            self.glyphs.append(ob)
        bpy.data.meshes.remove(me)

    def parent_to(self, par):
        for g in self.glyphs:
            g.parent = par


def em_scale_for(text, width):
    me = text_mesh(text)
    xs = [v.co.x for v in me.vertices]
    w = max(xs) - min(xs)
    bpy.data.meshes.remove(me)
    return width / w


def cap_h(scale):
    me = text_mesh("H")
    ys = [v.co.y for v in me.vertices]
    h = max(ys) - min(ys)
    bpy.data.meshes.remove(me)
    return h * scale


def stack(cam, lines, D, frac_w, yc, xc=0.0, mat=None, name="w", max_cap_frac=None, lead=1.16):
    """Lines of camera-locked display type at distance D (same scale for every line, widest line = frac_w of frame).
    yc: block centre in half-frame units (-1 bottom .. 1 top); lines are spaced by the cap height x lead."""
    vw, vh = vis_wh(cam.data.lens, D)
    s = min(em_scale_for(t, frac_w * vw) for t in lines)
    if max_cap_frac:
        s = min(s, max_cap_frac * vh / (cap_h(1.0)))
    pitch = cap_h(s) * lead
    n = len(lines)
    mat = mat or mat_type()
    out = []
    for i, t in enumerate(lines):
        grp = empty(f"{name}{i}", cam, (xc * vw / 2, yc * vh / 2 + ((n - 1) / 2 - i) * pitch, -D))
        ln = Line(t, s, mat, name=f"{name}{i}", mats={".": mat_green("dot")})
        ln.parent_to(grp)
        out.append((grp, ln))
    return out, s


def slam(grp, ln, t_in, t_out=None, D=10.0, kind="slam", f_end=None, drift=0.012, exit_kind="drop", vh=10.0):
    """Animate a camera-locked line: lands at t_in, lives with a slow creep, leaves at t_out."""
    base = Vector(grp.location)
    f_end = f_end or (t_out + 8 if t_out else 900)

    def fn(t):
        u = (t - t_in) / 6.0
        loc = Vector(base)
        rot = (0.0, 0.0, 0.0)
        sc = 1.0
        if kind == "slam":
            e = out_expo(u)
            loc.z = lerp(base.z * 0.55, base.z, e)
            rot = (math.radians(lerp(-14, 0, e)), 0, 0)
        elif kind == "slide":
            e = out_expo(u)
            loc.x = lerp(base.x + abs(base.z) * 0.9, base.x, e)
        elif kind == "rise":
            e = out_cubic((t - t_in) / 12.0)
            loc.y = lerp(base.y - vh * 0.05, base.y, e)
            sc = lerp(0.96, 1.0, e)
        loc.z *= 1 + drift * max(0.0, t - t_in) / 30.0
        if t_out is not None and t >= t_out:
            x = (t - t_out) / 7.0
            if exit_kind == "drop":
                loc.y -= vh * 0.9 * in_cubic(x)
                rot = (math.radians(-25 * in_cubic(x)), 0, 0)
            else:
                loc.z *= 1 - 0.35 * in_expo(x)
        return {"location": loc, "rotation_euler": rot, "scale": (sc, sc, sc)}
    bake(grp, fn, t_in - 1, f_end)
    off = (t_out + 8) if t_out is not None else None
    for g in ln.glyphs:
        vis(g, t_in, off)


def glyph_drop(ln, t0, stagger=0.7, dur=6.0, rise=0.5, toward=0.6, order=None):
    """Glyph-by-glyph landing in line space (each glyph drops from above and from the camera side)."""
    gl = ln.glyphs
    order = order or list(range(len(gl)))
    for k, gi in enumerate(order):
        g = gl[gi]
        r = Vector(g["rest"])
        ts = t0 + k * stagger

        def fn(t, r=r, ts=ts):
            e = out_expo((t - ts) / dur)
            return {"location": (r.x, r.y + rise * (1 - e), r.z + toward * (1 - e)),
                    "rotation_euler": (math.radians(-35 * (1 - e)), 0, 0)}
        bake(g, fn, ts - 1, ts + dur + 1)
        vis(g, int(math.floor(ts)), None)


# ------------------------------------------------------------------------------------------------ shot builders
def lights_type(cam_loc_side=(-1, -1, 1), target=(0, 0, 0), k=1.0):
    disc_light("key", Vector(target) + Vector((-4, -6, 4)), target, 5, 1800 * k, (1, 0.97, 0.94))
    disc_light("rim", Vector(target) + Vector((3, 5, 3)), target, 4, 1400 * k, (0.8, 0.9, 1.0))


def build_photo_word(sh):
    a, b = sh["in"], sh["out"]
    cam = make_cam(35)
    D = 10.0
    vw, vh = vis_wh(35, D)
    path = os.path.join(PLATES, sh["photo"] + ".jpg")
    pw, ph = vw * 1.2, vh * 1.2
    pl = plate_obj("plate", path, pw, ph)
    pl.parent = cam
    pl.location = (0, 0, -D * 1.4)
    pl.scale = (1.4, 1.4, 1.4)
    p0, p1 = sh.get("push", [1.08, 1.0])
    r0, r1 = sh.get("roll", [0.0, 0.0])
    at = sh["words"][0][1]
    dim = sh.get("dim", 0.45)
    slide = sh.get("slide", False)

    def fn_pl(t):
        u = (t - a) / (b - a)
        e = 0.8 * out_expo((t - a) / 8.0) + 0.2 * u
        s = 1.4 * lerp(p0, p1, e)
        x = 0.0
        if slide:
            x = lerp(0.16 * vw, -0.04 * vw, 0.75 * out_expo((t - a) / 6.0) + 0.25 * u) * 1.4
        br = 0.95 if t < at else lerp(0.95, dim, out_cubic((t - at) / 3.0))
        return {"scale": (s, s, s), "location": (x, 0, -D * 1.4), '["bright"]': br}
    bake(pl, fn_pl, a - 1, b)
    bake(cam, lambda t: {"rotation_quaternion": Quaternion((0, 0, 1), math.radians(lerp(r0, r1, out_expo((t - a) / 10.0))))}, a - 1, b)
    lights_type(target=(0, 0, -D))
    fw = 0.86 if P else 0.6
    lines, s = stack(cam, [sh["words"][0][0]], D * 0.6, fw, 0.0, name="w")
    for grp, ln in lines:
        slam(grp, ln, at, None, D * 0.6, kind="slide" if slide else "slam", f_end=b, vh=vh * 0.6)


def build_punch(sh):
    a, b = sh["in"], sh["out"]
    var = sh["var"]
    rnd = random.Random(var * 7 + 3)
    burst = sh.get("burst", False)
    cam = make_cam(35)
    D = 10.0
    vw, vh = vis_wh(35, D)
    cardstyle = False
    if cardstyle:
        path = os.path.join(PRINTS, sh["photo"] + ".jpg")
        cw, ch = fit_card(path, vw * (0.96 if P else 0.7), vh * 0.8)
        card = card_obj("card", path, cw, ch, 0.03)
        card.parent = cam
        side = -1 if rnd.random() < 0.5 else 1
        y0 = rnd.uniform(-25, 25)
        lights_type(target=(0, 0, -D))
        card.rotation_mode = "XYZ"

        def fn(t):
            e = out_expo((t - a) / 4.0)
            return {"location": (side * vw * 0.9 * (1 - e), 0, -D), "rotation_euler": (math.radians(rnd.uniform(-1, 1) * 0 + 8 * (1 - e)),
                    math.radians(side * lerp(38, 10, e) + 0 * y0), math.radians(side * lerp(-8, -3, e)))}
        bake(card, fn, a - 1, b)
        return
    path = os.path.join(PLATES, sh["photo"] + ".jpg")
    pl = plate_obj("plate", path, vw * 1.25, vh * 1.25)
    pl.parent = cam
    mode = var % 4
    sgn = 1 if (var // 4) % 2 == 0 else -1

    def fn(t):
        u = (t - a) / max(1, (b - a))
        e = out_expo((t - a) / 5.0)
        s, x, y, r = 1.0, 0.0, 0.0, 0.0
        if mode == 0:
            s = lerp(1.18, 1.02, e) - 0.03 * u
        elif mode == 1:
            x = sgn * lerp(0.22, 0.0, e) * vw
            s = 1.04
        elif mode == 2:
            y = -sgn * lerp(0.16, 0.0, e) * vh
            s = 1.04
        else:
            r = sgn * lerp(7, 0.8, e)
            s = lerp(1.12, 1.02, e)
        return {"location": (x, y, -D), "scale": (s, s, s), "rotation_euler": (0, 0, math.radians(r))}
    bake(pl, fn, a - 1, b)


def build_once_corridor(sh):
    a, b = sh["in"], sh["out"]
    cam = make_cam(32)
    tmat = mat_type("type_once", emit=0.28)
    D0 = 10.0
    vw0, vh0 = vis_wh(32, D0)
    fw = 0.84 if P else 0.6
    s = em_scale_for(sh["word"], fw * vw0)
    ln = Line(sh["word"], s, tmat, name="once", extrude=0.16, bevel=0.008, mats={".": mat_green("dot")})
    grp = empty("onceG", None, (0, 0, 0))
    grp.rotation_euler = (math.radians(90), 0, 0)
    ln.parent_to(grp)
    O = ln.glyphs[0]
    ox, oy = O["rest"][0], O["rest"][1]
    grp.location = (-ox, 0, -oy)     # O counter on the camera axis (x=0, z=0)
    wx, wz = -ox, -oy                 # word centre in world
    # camera path along +y
    Y_END = 30.0
    dstop = 2.0 if P else 1.75
    S = bez(0.5, 0.0, 0.12, 1.0)

    def cam_y(t):
        if t <= sh["dive"][0]:
            return -D0 + 0.055 * (t - a)
        y68 = -D0 + 0.055 * (sh["dive"][0] - a)
        return lerp(y68, Y_END, S((t - sh["dive"][0]) / float(sh["brake"][1] - sh["dive"][0])))

    def cam_xz(t):
        k = io_cubic(ramp(t, a + 6, sh["dive"][0] + 14))
        return wx * (1 - k), wz * (1 - k)

    def fn_cam(t):
        y = cam_y(t)
        x, z = cam_xz(t)
        q = Quaternion(Vector((0, 1, 0)).to_track_quat("-Z", "Z"))
        roll = 0.0
        return {"location": (x, y, z), "rotation_quaternion": q @ Quaternion((0, 0, 1), math.radians(roll))}
    bake(cam, fn_cam, a - 1, b)
    # letters settle after the flash
    for g in ln.glyphs:
        r = Vector(g["rest"])
        bake(g, lambda t, r=r: {"location": (r.x, r.y, r.z + 0.0), "scale": [lerp(1.07, 1.0, out_expo((t - a) / 10.0))] * 3}, a - 1, a + 12)
    disc_light("key", (-4, -6, 4), (0, 0, 0), 4, 2500, (1, 0.97, 0.94))
    disc_light("rim", (0, 1.5, 3.5), (0, -2, 0), 3, 2500, (0.75, 0.88, 1.0))
    disc_light("under", (2, -3, -3), (0, 0, 0), 3, 600, (0.6, 0.8, 1.0))
    # corridor of prints, each exposed by a flash as the camera reaches it
    names = sh["corridor"]
    flashes = sh["flashes"]
    for i, f in enumerate(flashes):
        last = i == len(flashes) - 1
        path = os.path.join(PRINTS, names[i % len(names)] + ".jpg")
        if last:
            path = os.path.join(PRINTS, "stretch-ball.jpg")
            cw, ch = fit_card(path, 1.0, 0.9)
            pos = Vector((0, Y_END + dstop, 0))
            rot = (math.radians(90), 0, 0)
        else:
            cw, ch = fit_card(path, 0.95, 0.8)
            ahead = 3.2
            yy = cam_y(f) + ahead
            side = -1 if i % 2 == 0 else 1
            xx = side * (0.72 if P else 1.15)
            zz = (0.28 if (i // 2) % 2 == 0 else -0.3)
            pos = Vector((xx, yy, zz))
            rot = (math.radians(90 + (-6 if zz > 0 else 6)), 0, math.radians(-side * 38))
        c = card_obj(f"print{i}", path, cw, ch, 0.012)
        vis(c, sh["dive"][0] + 8, None)   # nothing beside ONCE. until the camera is through the O
        c.location = pos
        c.rotation_mode = "XYZ"
        c.rotation_euler = rot

        def fb(t, f=f, last=last):
            if t < f:
                return {'["bright"]': 0.035}
            return {'["bright"]': (0.95 + 0.9 * math.exp(-(t - f) / 2.2)) if last else 1.0 + 5.0 * math.exp(-(t - f) / 2.2)}
        bake(c, fb, max(a, f - 3), min(b, f + 14))
        c["bright"] = 0.035
        c.keyframe_insert('["bright"]', frame=a - 1)
        # the flash spills onto the corridor
        fl = disc_light(f"flash{i}", pos + Vector((0, -0.8, 0.6)), pos, 0.4, 0.0, (1, 0.98, 0.95), kind="POINT")
        bake_val(fl.data, "energy", lambda t, f=f, last=last: 0.0 if t < f else (150.0 if last else 900.0) * math.exp(-(t - f) / 2.0), max(a, f - 2), min(b, f + 10))
    for k in range(6):
        disc_light(f"ceil{k}", (0, 4 + k * 5, 2.2), (0, 4 + k * 5, 0), 2.5, 40, (0.7, 0.8, 1.0))
    rnd = random.Random(11)
    allp = sorted(os.path.splitext(n)[0] for n in os.listdir(PRINTS))
    amb_mats = {}
    yy = 1.6
    k = 0
    while yy < Y_END - 1.0:
        nm = allp[rnd.randrange(len(allp))]
        path = os.path.join(PRINTS, nm + ".jpg")
        if nm not in amb_mats:
            amb_mats[nm] = mat_print(path, gloss=0.3)
        cw, ch = fit_card(path, 0.7, 0.6)
        slot = k % 4
        xx = (-1, 1, -1, 1)[slot] * rnd.uniform(0.95, 1.5) * (1.0 if P else 1.4)
        zz = (0.75, -0.7, -0.65, 0.8)[slot] * rnd.uniform(0.8, 1.25)
        c = card_obj(f"amb{k}", path, cw, ch, 0.01, face_mat=amb_mats[nm])
        vis(c, sh["dive"][0] + 8, None)
        c.location = (xx, yy, zz)
        c.rotation_mode = "XYZ"
        c.rotation_euler = (math.radians(90 + rnd.uniform(-12, 12)), math.radians(rnd.uniform(-10, 10)), math.radians(-math.copysign(1, xx) * rnd.uniform(25, 50)))
        bake(c, lambda t: {'["bright"]': 0.55 * ramp(t, sh["dive"][0], sh["dive"][0] + 8)}, a - 1, sh["dive"][0] + 9, step=1.0)
        yy += rnd.uniform(0.55, 0.95)
        k += 1


def build_bullet(sh):
    a, b = sh["in"], sh["out"]
    cam = make_cam(45)
    path = os.path.join(PRINTS, sh["photo"] + ".jpg")
    cw, ch = fit_card(path, 1.6, 1.2)
    card = card_obj("hero", path, cw, ch, 0.016)
    card.rotation_mode = "XYZ"
    card.rotation_euler = (math.radians(90), 0, 0)
    card["bright"] = 0.95
    r = 3.3 if P else 3.1
    aim_z = 0.55 if P else 0.18
    if not P:
        cam.data.shift_x = -0.2   # print sits right of centre, the type owns the left third

    def fn(t):
        e = 0.5 * out_expo((t - a) / 30.0) + 0.5 * io_sine(ramp(t, a, b))
        ang = math.radians(lerp(-78, 16, e))
        z = lerp(0.9, 0.2, e)
        pos = (r * math.sin(ang), -r * math.cos(ang), z)
        return {"location": pos, "rotation_quaternion": look_q(pos, (0, 0, aim_z if P else 0.0))}
    bake(cam, fn, a - 1, b)
    # a dim field of prints behind the hero, so the orbit reads as parallax
    rnd = random.Random(21)
    allp = [n for n in sorted(os.path.splitext(n)[0] for n in os.listdir(PRINTS)) if n != sh["photo"]]
    for k in range(34):
        nm = allp[rnd.randrange(len(allp))]
        pth = os.path.join(PRINTS, nm + ".jpg")
        bw, bh = fit_card(pth, 0.9, 0.7)
        ang = math.radians(rnd.uniform(-75, 75))
        rad = rnd.uniform(4.0, 9.0)
        bc = card_obj(f"bg{k}", pth, bw, bh, 0.01)
        bc.location = (rad * math.sin(ang), 1.2 + rad * math.cos(ang), rnd.uniform(-3.4, 4.2) if P else rnd.uniform(-1.8, 2.6))
        bc.rotation_mode = "XYZ"
        bc.rotation_euler = (math.radians(90 + rnd.uniform(-10, 10)), math.radians(rnd.uniform(-8, 8)), -ang * 0.6 + math.radians(rnd.uniform(-15, 15)))
        bc["bright"] = rnd.uniform(0.06, 0.16)
    disc_light("key", (-2.5, -2.5, 2.2), (0, 0, 0), 2.5, 260, (1, 0.96, 0.92))
    disc_light("rim", (1.8, 2.0, 1.5), (0, 0, 0), 2.0, 420, (0.7, 0.85, 1.0))
    disc_light("fill", (2.5, -1.5, -1.0), (0, 0, 0), 2.0, 80, (0.6, 0.75, 1.0))
    D = 1.8
    vw, vh = vis_wh(45, D)
    if P:
        lines, s = stack(cam, ["NO", "RETAKES."], D, 0.84, 0.55, name="w")
    else:
        lines, s = stack(cam, ["NO", "RETAKES."], D, 0.34, 0.24, xc=-0.57 + 2 * cam.data.shift_x, name="w")
    for (grp, ln), (word, t_in) in zip(lines, sh["words"]):
        slam(grp, ln, t_in, None, D, f_end=b, vh=vh)


def build_wall(sh):
    a, b = sh["in"], sh["out"]
    lens = 32
    cam = make_cam(lens)
    rnd = random.Random(42)
    names = sorted(os.path.splitext(n)[0] for n in os.listdir(PRINTS))
    pool = [n for n in names if n != sh["target"]]
    rows, cols = (15, 13) if P else (11, 21)
    cw_, ch_ = 1.9, 1.45
    R = 40.0
    tc, tr = (2, 3) if P else (4, 2)
    mats = {}
    cards = []
    for r in range(rows):
        for c in range(cols):
            ci, ri = c - cols // 2, r - rows // 2
            name = sh["target"] if (ci, ri) == (tc, tr) else pool[rnd.randrange(len(pool))]
            path = os.path.join(PRINTS, name + ".jpg")
            if name not in mats:
                mats[name] = mat_print(path, gloss=0.3)
            w, h = fit_card(path, 1.62, 1.22)
            x = ci * cw_ + rnd.uniform(-0.05, 0.05)
            z = ri * ch_ + rnd.uniform(-0.05, 0.05)
            y = -(x * x) / (2 * R)
            card = card_obj(f"c{r}_{c}", path, w, h, 0.02, face_mat=mats[name])
            card.location = (x, y, z)
            card.rotation_mode = "XYZ"
            card.rotation_euler = (math.radians(90 + rnd.uniform(-1.2, 1.2)), math.radians(rnd.uniform(-1.5, 1.5)), math.atan2(x, R))
            cards.append((card, x, z, (ci, ri) == (tc, tr), w, h))
    target = [cc for cc in cards if cc[3]][0]
    tx, tz, tw, th = target[1], target[2], target[4], target[5]
    ty = -(tx * tx) / (2 * R)
    # green frame behind the found print
    gm, gs = mat_emit("found", GREEN, 0.0)
    gf = plane_obj("foundframe", tw * 1.07, th * 1.06, gm)
    gf.location = (tx, ty + 0.03, tz)
    gf.rotation_mode = "XYZ"
    gf.rotation_euler = (math.radians(90), 0, math.atan2(tx, R))
    bake_socket(gs, lambda t: 0.0 if t < sh["found"] else 6.0 * out_expo((t - sh["found"]) / 3.0), sh["found"] - 2, b)
    # camera: rush back, drift, then the zoom into the found print
    s0x, s0z = 0.0, 0.0
    d_wide = 21.0 if P else 17.0
    vfac = 36.0 / lens
    inner_h = th * (1 - 2 * 0.045 * max(tw, th) / th) * 0.97
    inner_w = tw * (1 - 2 * 0.045 * max(tw, th) / tw) * 0.97
    if P:
        d_end = min(inner_h / vfac, inner_w / (vfac * ASPECT))
    else:
        d_end = min(inner_w / vfac, inner_h * ASPECT / vfac)
    r0, r1 = sh["rush"]
    z0, z1 = sh["zoom"]

    def fn(t):
        if t < z0:
            e = out_expo((t - r0) / float(r1 - r0) * 0.9)
            d = 1.25 * (d_wide / 1.25) ** e
            d += 1.2 * ramp(t, r1, z0)
            x = lerp(s0x, 1.0, ramp(t, r0, z0))
            z = lerp(s0z, 0.8, ramp(t, r0, z0))
            pos = Vector((x, -d, z))
            return {"location": pos, "rotation_quaternion": look_q(pos, (x * 0.6, 0, z * 0.6))}
        u = io_cubic((t - z0) / float(z1 - 1 - z0))
        dA = d_wide + 1.2
        d = dA * (d_end / dA) ** u
        k = io_cubic(clamp01((t - z0) / float(z1 - 1 - z0) * 1.25))
        x = lerp(1.0, tx, k)
        z = lerp(0.8, tz, k)
        yy = lerp(0.0, ty, k)
        pos = Vector((x, yy - d, z))
        tgt = Vector((lerp(0.6, tx, k), lerp(0, ty, k), lerp(0.48, tz, k)))
        return {"location": pos, "rotation_quaternion": look_q(pos, tgt)}
    bake(cam, fn, a - 1, b)
    # brightness: lit after the reveal, scanning band, then only the found print
    sc0, sc1 = sh["scan"]
    xmin, xmax = -cols / 2 * cw_, cols / 2 * cw_
    for card, x, z, is_t, w, h in cards:
        ph = rnd.uniform(0, 6.28)

        def fb(t, x=x, z=z, is_t=is_t, ph=ph):
            if t < sc0:
                return lerp(0.95, 0.2, ramp(t, 274, 288))
            if t < sh["found"]:
                xs = lerp(xmin - 3, xmax + 3, io_sine((t - sc0) / float(sh["found"] - sc0)))
                band = math.exp(-((x - xs + 0.25 * z) ** 2) / (2 * 2.2 ** 2))
                flick = 0.05 * math.sin(t * 1.7 + ph)
                return 0.2 + 1.2 * band + flick
            e = out_expo((t - sh["found"]) / 4.0)
            return lerp(0.2, 1.25 if is_t else 0.06, e)
        bake(card, lambda t, fb=fb: {'["bright"]': fb(t)}, sc0 - 1 if not is_t else a - 1, b, step=1.0)
        card["bright"] = 0.82
    disc_light("key", (-8, -14, 10), (0, 0, 0), 12, 1600, (1, 0.97, 0.94))
    # type
    D = 5.0
    vw, vh = vis_wh(lens, D)
    if P:
        l1, s = stack(cam, [w for w, _ in sh["words"]], D, 0.8, 0.4, name="a", lead=1.24)
        l2, _ = stack(cam, [w for w, _ in sh["words2"]], D, 0.84, 0.42, name="b")
    else:
        l1, s = stack(cam, [w for w, _ in sh["words"]], D, 0.36, 0.1, xc=-0.5, name="a")
        l2, _ = stack(cam, [w for w, _ in sh["words2"]], D, 0.42, 0.1, xc=-0.46, name="b")
    for (grp, ln), (w, t_in) in zip(l1, sh["words"]):
        slam(grp, ln, t_in, sh["words_out"], D, vh=vh)
    for (grp, ln), (w, t_in) in zip(l2, sh["words2"]):
        slam(grp, ln, t_in, sh["words2_out"], D, vh=vh)


def build_hero(sh):
    a, b = sh["in"], sh["out"]
    cam = make_cam(35)
    D = 10.0
    vw, vh = vis_wh(35, D)
    path = os.path.join(PLATES, sh["photo"] + ".jpg")
    pl = plate_obj("plate", path, vw * 1.02, vh * 1.02)
    pl.parent = cam

    def fn(t):
        u = out_cubic((t - a) / float(b - a))
        s = lerp(1.0, 1.16, u)
        return {"location": (0, lerp(0, -0.03 * vh, u), -D), "scale": (s, s, s), "rotation_euler": (0, 0, math.radians(lerp(0, 1.2, u)))}
    bake(pl, fn, a - 1, b)


def build_grand(sh):
    a, b = sh["in"], sh["out"]
    lens = 24
    cam = make_cam(lens)
    path = os.path.join(PLATES, sh["photo"] + ".jpg")
    asp = img_aspect(path)
    Hm = 15.0 if P else 12.0
    Wm = Hm * asp
    yM = 22.0
    mono = plate_obj("mono", path, Wm, Hm)
    mono.rotation_mode = "XYZ"
    mono.rotation_euler = (math.radians(90), 0, 0)
    mono.location = (0, yM, Hm / 2 + 0.6)
    mono["bright"] = 0.92
    frame_m = mat_principled("monoframe", (0.02, 0.02, 0.025), rough=0.4, metal=0.6)
    fr = card_obj("monoback", os.path.join(PRINTS, "team-backs.jpg"), Wm * 1.03, Hm * 1.025, 0.4, face_mat=frame_m, paper=frame_m)
    fr.rotation_mode = "XYZ"
    fr.rotation_euler = (math.radians(90), 0, 0)
    fr.location = (0, yM + 0.22, Hm / 2 + 0.6)
    floor_m = mat_principled("floor", (0.006, 0.007, 0.009), rough=0.42, spec=0.3)
    fl = plane_obj("floor", 400, 400, floor_m)
    fl.location = (0, 0, 0)
    # floodlight banks behind the screen
    lm, _ = mat_emit("lamp", (1, 0.98, 0.94), 60.0)
    for side in (-1, 1):
        for i in range(3):
            for j in range(2):
                bpy.ops.mesh.primitive_circle_add(vertices=32, radius=0.42, fill_type="NGON")
                q = bpy.context.object
                q.data.materials.append(lm)
                q.rotation_mode = "XYZ"
                q.rotation_euler = (math.radians(90), 0, 0)
                q.location = (side * (Wm / 2 + 5 + i * 1.1), yM + 6, Hm + 3 + j * 0.75)
        fl_l = disc_light(f"flood{side}", (side * (Wm / 2 + 6), yM + 6, Hm + 3), (0, 4, 0), 6, 90000, (0.92, 0.96, 1.0))
        fl_l.visible_glossy = False   # the floor keeps the lamp heads' reflections but no white sheen behind the type
    fr_l = disc_light("front", (-7, -4, 9), (0, 8, 2), 6, 2600, (1, 0.96, 0.92))
    fr_l.visible_glossy = False
    # GRAND. on the floor in front of the screen
    yT = 8.0
    dist = yT + 3.2
    vw, vh = vis_wh(lens, dist)
    fw = 0.8 if P else 0.5
    s = em_scale_for(sh["word"], fw * vw)
    tm = mat_type("type_grand", emit=0.22)
    ln = Line(sh["word"], s, tm, name="grand", extrude=0.2, bevel=0.009, mats={".": mat_green("dot")})
    grp = empty("grandG", None, (0, yT, ln.h / 2))
    grp.rotation_euler = (math.radians(90), 0, 0)
    ln.parent_to(grp)
    for i, g in enumerate(ln.glyphs):
        r = Vector(g["rest"])
        tl = a + 1 + i * 1.0

        def fn(t, r=r, tl=tl):
            u = (t - (tl - 5)) / 5.0
            fall = 1 - in_cubic(u) if t < tl else 0.0
            bounce = 0.0 if t < tl else 0.06 * ln.h * math.sin(min(1, (t - tl) / 5.0) * math.pi) * math.exp(-(t - tl) / 4)
            return {"location": (r.x, r.y + ln.h * 2.2 * fall + bounce, r.z)}
        bake(g, fn, a - 1, b)

    def fcam(t):
        e = out_expo((t - a) / 55.0)
        if P:
            pos = Vector((0, lerp(-6.0, -3.2, e), lerp(0.55, 2.4, e)))
            tgt = Vector((0, yM, lerp(6.0, 8.2, e)))
        else:
            pos = Vector((0, lerp(-7.5, -5.0, e), lerp(1.6, 3.0, e)))
            tgt = Vector((0, yM, lerp(3.4, 4.8, e)))
        return {"location": pos, "rotation_quaternion": look_q(pos, tgt, lerp(-3, 0, e))}
    bake(cam, fcam, a - 1, b)


def build_private(sh):
    a, b = sh["in"], sh["out"]
    lens = 85
    cam = make_cam(lens)
    path = os.path.join(PRINTS, sh["photo"] + ".jpg")
    cw, ch = fit_card(path, 0.11, 0.17)
    card = card_obj("small", path, cw, ch, 0.0012)
    card.rotation_mode = "XYZ"
    card["bright"] = 0.92
    d = 0.62 if P else 0.95
    aim = (0, 0, -0.02 if P else 0.0)

    def fc(t):
        e = out_expo((t - a) / 14.0)
        sway = math.sin((t - a) / 60.0 * math.pi) * 3.0
        return {"location": (0, 0, lerp(-0.09, 0.0, e)),
                "rotation_euler": (math.radians(90 + lerp(-12, 0, e)), 0, math.radians(lerp(24, 4, e) - sway))}
    bake(card, fc, a - 1, b)

    def fcam(t):
        u = (t - a) / float(b - a)
        pos = Vector((lerp(0.01, -0.006, u), -d * lerp(1.0, 0.985, io_sine(u)), 0.004))
        return {"location": pos, "rotation_quaternion": look_q(pos, aim)}
    bake(cam, fcam, a - 1, b)
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = d * 0.975
    cam.data.dof.aperture_fstop = 2.4
    disc_light("warm", (-0.35, -0.45, 0.35), (0, 0, 0), 0.35, 9.0, (1.0, 0.86, 0.7))
    disc_light("rim", (0.2, 0.3, 0.25), (0, 0, 0), 0.2, 3.0, (0.75, 0.85, 1.0))
    rnd = random.Random(5)
    bm, _ = mat_emit("bokeh", (1.0, 0.75, 0.45), 18.0)
    bm2, _ = mat_emit("bokeh2", (0.7, 0.85, 1.0), 12.0)
    for i in range(26):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.03, location=(rnd.uniform(-1.6, 1.6), rnd.uniform(2.5, 5.5), rnd.uniform(-1.3, 1.6)), segments=12, ring_count=6)
        o = bpy.context.object
        o.data.materials.append(bm if i % 3 else bm2)
    # OR PRIVATE. : small, soft, below the print; held well in front of it so the swaying print never cuts the type
    D = d * 0.93
    vw, vh = vis_wh(lens, D)
    if P:
        lines, s = stack(cam, ["OR", "PRIVATE."], D, 0.5, -0.66, name="w")
    else:
        lines, s = stack(cam, ["OR", "PRIVATE."], D, 0.3, 0.0, xc=0.55, name="w")
    for (grp, ln), (w, t_in) in zip(lines, sh["words"]):
        slam(grp, ln, t_in, None, D, kind="rise", f_end=b, vh=vh, drift=0.0)


def build_frames_badge(sh):
    a, b = sh["in"], sh["out"]
    lens = 35
    cam = make_cam(lens)
    D = 10.0
    vw, vh = vis_wh(lens, D)
    lines = list(sh["lines_p"] if P else sh["lines_l"])
    lines[-1] = lines[-1] + "."
    fw = 0.84 if P else 0.7
    s = min(em_scale_for(t, fw * vw) for t in lines)
    ch_ = cap_h(s)
    pitch = ch_ * 1.2
    n = len(lines)
    tmat = mat_type("type_end", emit=0.28)
    WYC = [0.5 + ((n - 1) / 2 * pitch - (n - 1) * pitch) / vh]
    # photo-filled letters for the last line (window-mapped: the photo stays put while the letters move)
    fm = bpy.data.materials.new("framesfill")
    nt, out = nodes_of(fm)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    idx = nt.nodes.new("ShaderNodeValue")
    idx.outputs[0].default_value = 0
    col = None
    for k, (ph, _) in enumerate(sh["fill_photos"]):
        path = os.path.join(PLATES, ph + ".jpg")
        ia = img_aspect(path)
        mp = nt.nodes.new("ShaderNodeMapping")
        if ia > ASPECT:
            sx, sy = ASPECT / ia, 1.0
        else:
            sx, sy = 1.0, ia / ASPECT
        kz = 0.62   # zoom into the photo and centre it on the FRAMES line, so the letters carry the subject
        mp.inputs["Scale"].default_value = (sx * kz, sy * kz, 1)
        mp.inputs["Location"].default_value = (0.5 - 0.5 * sx * kz, 0.5 - WYC[0] * sy * kz, 0)
        nt.links.new(tc.outputs["Window"], mp.inputs["Vector"])
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = img(path)
        tx.extension = "EXTEND"
        nt.links.new(mp.outputs[0], tx.inputs["Vector"])
        if col is None:
            col = tx.outputs["Color"]
        else:
            gt = nt.nodes.new("ShaderNodeMath")
            gt.operation = "GREATER_THAN"
            gt.inputs[1].default_value = k - 0.5
            nt.links.new(idx.outputs[0], gt.inputs[0])
            mx = nt.nodes.new("ShaderNodeMix")
            mx.data_type = "RGBA"
            nt.links.new(gt.outputs[0], mx.inputs["Factor"])
            nt.links.new(col, mx.inputs["A"])
            nt.links.new(tx.outputs["Color"], mx.inputs["B"])
            col = mx.outputs["Result"]
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    p.inputs["Base Color"].default_value = (0.05, 0.05, 0.05, 1)
    p.inputs["Roughness"].default_value = 0.3
    p.inputs["Coat Weight"].default_value = 0.6
    nt.links.new(col, p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = 1.9
    nt.links.new(p.outputs[0], out.inputs["Surface"])
    for k, (ph, t) in enumerate(sh["fill_photos"]):
        idx.outputs[0].default_value = k
        idx.outputs[0].keyframe_insert("default_value", frame=t)
    if nt.animation_data and nt.animation_data.action:
        try:
            for fc in nt.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"
        except Exception:
            for layer in nt.animation_data.action.layers:
                for strip in layer.strips:
                    for cb in strip.channelbags:
                        for fc in cb.fcurves:
                            for kp in fc.keyframe_points:
                                kp.interpolation = "CONSTANT"
    green_back = mat_green("dotgreen", emit=0.95, rgb=BADGE_GREEN)
    root = empty("endG", None, (0, 0, 0))
    root.rotation_euler = (math.radians(90), 0, 0)
    LNS = []
    for i, t in enumerate(lines):
        last = i == n - 1
        mf = (len(t.replace(" ", "")) - len("FRAMES."), fm) if last else None
        ln = Line(t, s, tmat, name=f"L{i}", extrude=0.12, bevel=0.007, mats={".": green_back}, mat_from=mf)
        g = empty(f"L{i}g", root, (0, (n - 1) / 2 * pitch - i * pitch, 0))
        ln.parent_to(g)
        LNS.append((g, ln))
    # the period of FRAMES. becomes the badge
    gL, lnL = LNS[-1]
    dot = [g for g in lnL.glyphs if g["char"] == "."][0]
    dx, dy = dot["rest"][0], dot["rest"][1]
    me = dot.data
    dw = max(v.co.x for v in me.vertices) - min(v.co.x for v in me.vertices)
    dh = max(v.co.y for v in me.vertices) - min(v.co.y for v in me.vertices)
    r = 0.5 * min(dw, dh) * 1.12
    lnL.glyphs.remove(dot)
    bpy.data.objects.remove(dot)
    # world position of the dot centre (root rotated: line y -> world z, line z -> world -y)
    dwx = dx
    dwz = gL.location.y + dy
    badge = make_badge(r)
    badge.location = (dwx, 0, dwz)
    # glyph landing per line
    for (g, ln), t0 in zip(LNS, sh["land"]):
        glyph_drop(ln, t0, stagger=0.6, dur=6.0, rise=ch_ * 0.6, toward=ch_ * 0.9)
    vis(badge, sh["land"][-1] + int(len(LNS[-1][1].glyphs) * 0.6) + 1, None)
    # letters fall away (all but the dot), one after another
    rnd = random.Random(9)
    allg = []
    for li, (_, ln) in enumerate(LNS):
        for gg in sorted(ln.glyphs, key=lambda o: o["rest"][0]):
            allg.append((li, gg))
    f0, f1 = sh["fall"]
    N = len(allg)
    for k, (li, gg) in enumerate(allg):
        ts = f0 + (f1 - 10 - f0) * (k / max(1, N - 1)) ** 0.9 + rnd.uniform(-0.4, 0.4)
        r0 = Vector(gg["rest"])
        spin = rnd.uniform(-1, 1)

        def ff(t, ts=ts, r0=r0, spin=spin):
            u = max(0.0, t - ts)
            gdrop = 0.06 * ch_ * u * u
            return {"location": (r0.x, r0.y - gdrop, r0.z - 0.25 * ch_ * u),
                    "rotation_euler": (math.radians(-9 * u), 0, math.radians(spin * 1.5 * u))}
        bake(gg, ff, ts - 1, ts + 14)
        gg.hide_render = True
        gg.keyframe_insert("hide_render", frame=int(ts) + 14)
    # camera: settle on the lines, then the dolly into the dot, the flip, the hold
    c0 = Vector((0, 0, 0))
    yoff = 0.06
    if P:
        d_end = (2 * r) / (0.6 * vis_wh(lens, 1.0)[0])
    else:
        d_end = (2 * r) / (0.5 * vis_wh(lens, 1.0)[1])
    c1 = Vector((dwx, 0, dwz))
    dl0, dl1 = sh["dolly"]

    def fcam(t):
        if t < dl0:
            e = out_cubic((t - a) / float(dl0 - a))
            dd = D * lerp(1.04, 1.0, e)
            pos = c0 + Vector((0, -dd, 0))
            return {"location": pos, "rotation_quaternion": look_q(pos, c0)}
        u = (t - dl0) / float(dl1 - dl0)
        if u <= 1:
            e = io_cubic(u)
            dd = D * (d_end / D) ** e
            k = io_cubic(clamp01(u * 1.15))
        else:
            e2 = out_cubic((t - dl1) / float(b - dl1))
            dd = d_end * lerp(1.0, 0.955, e2)
            k = 1.0
        tgt = c0.lerp(c1, k) - Vector((0, 0, yoff * vis_wh(lens, dd)[1] * k))
        pos = Vector((tgt.x, -dd, tgt.z))
        return {"location": pos, "rotation_quaternion": look_q(pos, tgt)}
    bake(cam, fcam, a - 1, b)
    fl0, fl1 = sh["flip"]

    def fb(t):
        e = back_out((t - fl0) / float(fl1 - fl0), 1.1)
        yaw = lerp(180, 0, e) if t >= fl0 else 180
        wob = 0.0 if t < fl1 + 6 else 2.2 * math.sin((t - fl1 - 6) / 40.0 * math.pi)
        return {"rotation_euler": (math.radians(90), math.radians(wob * 0.5), math.radians(yaw + wob))}
    badge.rotation_mode = "XYZ"
    bake(badge, fb, a - 1, b)
    # lights + sweep
    disc_light("key", (-4, -7, 5), (0, 0, 0), 5, 2600, (1, 0.97, 0.94))
    disc_light("rim", (2, 3, 3), (0, 0, 0), 4, 2200, (0.75, 0.88, 1.0))
    sm_, ss = mat_emit("sweep", (1, 1, 1), 0.0)
    bar = plane_obj("sweep", 0.12 * d_end * 3, 4 * d_end, sm_)
    bar.visible_camera = False
    bar.visible_diffuse = False
    bar.visible_shadow = False
    bar.rotation_mode = "XYZ"
    w0, w1 = sh["sweep"]

    def fbar(t):
        u = io_sine((t - w0) / float(w1 - w0))
        return {"location": (dwx + lerp(-1.4, 1.4, u) * d_end, -d_end * 2.2, dwz + d_end * 0.2),
                "rotation_euler": (math.radians(90), 0, math.radians(-18))}
    bake(bar, fbar, w0 - 2, w1 + 2)
    bake_socket(ss, lambda t: 0.0 if t < w0 or t > w1 else 22.0 * math.sin(math.pi * (t - w0) / (w1 - w0)), w0 - 2, w1 + 2)
    halo = plane_obj("halo", 2, 2, mat_glow(GREEN))
    halo.rotation_mode = "XYZ"
    halo.rotation_euler = (math.radians(90), 0, 0)
    halo.location = (dwx, r * 4, dwz)
    halo.scale = (r * 9, r * 9, 1)
    bake(halo, lambda t: {'["alpha"]': 0.0 if t < fl1 - 2 else 0.075 * out_cubic((t - fl1 + 2) / 24.0) * (1 + 0.06 * math.sin((t - fl1) / 18.0))}, fl1 - 4, b, step=1.0)


def make_badge(r):
    """The OUTTAKES badge as a thick disc. Front (+z) carries the logo texture (cut from the logo, not redrawn); back and
    rim are badge green. Rest pose faces the camera when rotated x=90."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=160, radius=r, depth=r * 0.16, location=(0, 0, 0))
    ob = bpy.context.object
    ob.name = "Badge"
    me = ob.data
    for pl in me.polygons:
        pl.use_smooth = abs(pl.normal.z) < 0.5
    m = bpy.data.materials.new("badge")
    nt, out = nodes_of(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / (2 * r), 1 / (2 * r), 1)
    mp.inputs["Location"].default_value = (0.5, 0.5, 0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = img(BADGE_PATH)
    tx.extension = "EXTEND"
    tx.interpolation = "Cubic"
    nt.links.new(mp.outputs[0], tx.inputs["Vector"])
    gcol = nt.nodes.new("ShaderNodeRGB")
    gcol.outputs[0].default_value = (*BADGE_GREEN, 1)
    over = nt.nodes.new("ShaderNodeMix")
    over.data_type = "RGBA"
    nt.links.new(tx.outputs["Alpha"], over.inputs["Factor"])
    nt.links.new(gcol.outputs[0], over.inputs["A"])
    nt.links.new(tx.outputs["Color"], over.inputs["B"])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Normal"], sep.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath")
    gt.operation = "GREATER_THAN"
    gt.inputs[1].default_value = 0.5
    nt.links.new(sep.outputs["Z"], gt.inputs[0])
    face = nt.nodes.new("ShaderNodeMix")
    face.data_type = "RGBA"
    nt.links.new(gt.outputs[0], face.inputs["Factor"])
    nt.links.new(gcol.outputs[0], face.inputs["A"])
    nt.links.new(over.outputs["Result"], face.inputs["B"])
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(face.outputs["Result"], p.inputs["Base Color"])
    nt.links.new(face.outputs["Result"], p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = 0.82
    p.inputs["Roughness"].default_value = 0.35
    p.inputs["Coat Weight"].default_value = 1.0
    p.inputs["Coat Roughness"].default_value = 0.06
    nt.links.new(p.outputs[0], out.inputs["Surface"])
    me.materials.append(m)
    return ob


BUILDERS = {
    "photo_word": build_photo_word,
    "punch": build_punch,
    "once_corridor": build_once_corridor,
    "bullet": build_bullet,
    "wall": build_wall,
    "hero": build_hero,
    "grand": build_grand,
    "private": build_private,
    "frames_badge": build_frames_badge,
}


def main():
    os.makedirs(A.out, exist_ok=True)
    want_shots = set(A.shots.split(",")) if A.shots else None
    if A.frames:
        r0, r1 = map(int, A.frames.split("-"))
    else:
        r0, r1 = 0, TL["frames"] - 1
    stills = sorted(int(x) for x in A.still.split(",")) if A.still else None
    for sh in TL["shots"]:
        if want_shots and not any(sh["id"].startswith(w) for w in want_shots):
            continue
        a, b = sh["in"], sh["out"] - 1
        if stills is not None:
            fr = [f for f in stills if a <= f <= b]
        else:
            lo, hi = max(a, r0), min(b, r1)
            fr = list(range(lo, hi + 1)) if lo <= hi else []
        fr = [f for f in fr if not os.path.exists(os.path.join(A.out, f"f_{f:04d}.png"))]
        if not fr:
            continue
        sc = new_scene()
        BUILDERS[sh["kind"]](sh)
        print(f"[shot] {sh['id']} {sh['kind']} frames {fr[0]}-{fr[-1]}", flush=True)
        if stills is not None:
            for f in fr:
                sc.frame_set(f)
                sc.render.filepath = os.path.join(A.out, f"f_{f:04d}.png")
                bpy.ops.render.render(write_still=True)
        else:
            sc.frame_start, sc.frame_end = fr[0], fr[-1]
            sc.render.filepath = os.path.join(A.out, "f_####")
            sc.render.use_overwrite = False
            sc.render.use_placeholder = True
            bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
